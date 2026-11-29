// The one door between the page and the phone. On Android the Kotlin class NativeBridge answers; in a desktop
// browser (preview and tests) the same calls are answered by clearly labelled stand-ins so every screen can be
// looked at without a phone.

const pending = new Map();
const listeners = new Map();
let nextId = 1;

window.spanNative = {
  resolve(id, payload) {
    const entry = pending.get(id);
    if (!entry) return;
    pending.delete(id);
    try {
      entry(typeof payload === "string" ? JSON.parse(payload) : payload);
    } catch (problem) {
      entry({ error: "The phone gave an answer that could not be read." });
    }
  },
  event(name, payload) {
    const data = typeof payload === "string" ? JSON.parse(payload) : payload;
    for (const handler of listeners.get(name) || []) {
      try {
        handler(data);
      } catch (problem) {
        console.error("event handler", name, problem);
      }
    }
  },
};

export const onAndroid = typeof window.Android !== "undefined";

function call(method, ...args) {
  return new Promise((resolve) => {
    const id = nextId++;
    pending.set(id, resolve);
    try {
      window.Android[method](id, ...args);
    } catch (problem) {
      pending.delete(id);
      resolve({ error: "This version of the app cannot do that (" + method + ")." });
    }
  });
}

/** Listens for things the phone reports on its own: "voice", "area", "app". Returns a function that stops listening. */
export function on(name, handler) {
  if (!listeners.has(name)) listeners.set(name, new Set());
  listeners.get(name).add(handler);
  return () => listeners.get(name).delete(handler);
}

const emit = (name, data) => window.spanNative.event(name, data);

async function readJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error("HTTP " + response.status);
  return response.json();
}

export const native = {
  location() {
    if (onAndroid) return call("requestLocation");
    return Promise.resolve({ lat: 17.6144, lon: 121.6864, accuracyM: 20, how: "desktop preview", preview: true });
  },

  /**
   * Downloads the map of a box. `box` = {south, west, north, east}; `query` is the Overpass request for the same
   * area. Resolves to {ok, source, documents: [raw JSON...]} or {error, attempts}.
   */
  async area(key, box, query) {
    if (onAndroid) {
      const answer = await call("fetchArea", key, box.south, box.west, box.north, box.east, query);
      if (answer.error) return answer;
      try {
        answer.documents = [];
        for (const file of answer.files || []) answer.documents.push(await readJson(file));
        return answer;
      } catch (problem) {
        return { error: "The downloaded map could not be read (" + problem.message + ").", attempts: answer.attempts };
      }
    }
    try {                                                 // desktop preview: the OpenStreetMap API allows a browser to ask directly
      emit("area", { stage: "Asking the OpenStreetMap API (desktop preview)" });
      const url = `https://api.openstreetmap.org/api/0.6/map.json?bbox=${box.west.toFixed(6)},${box.south.toFixed(6)},${box.east.toFixed(6)},${box.north.toFixed(6)}`;
      return { ok: true, source: "OpenStreetMap API (desktop preview)", documents: [await readJson(url)] };
    } catch (problem) {
      return { error: "The map could not be downloaded (" + problem.message + ")." };
    }
  },

  async places(text) {
    if (onAndroid) return call("searchPlaces", text);
    try {
      const found = await readJson("https://nominatim.openstreetmap.org/search?format=jsonv2&limit=8&accept-language=en&q=" + encodeURIComponent(text));
      return { results: found.map((item) => ({ name: item.display_name, lat: Number(item.lat), lon: Number(item.lon), kind: item.type, category: item.category })) };
    } catch (problem) {
      return { error: "The name search needs the internet (" + problem.message + ")." };
    }
  },

  device(method, path, form) {
    if (onAndroid) return call("deviceRequest", method, path, form ? new URLSearchParams(form).toString() : "");
    // On a PC the pages can be framed by Code Files/Claude Build/simulator, which keeps a simulated node.
    let simulated = null;
    try {
      simulated = window.parent !== window ? window.parent.shmSimulatedNode || null : null;
    } catch {
      simulated = null;
    }
    if (simulated) return simulated.request(method, path, form || null);
    return Promise.resolve({ error: "no device in a desktop preview" });
  },

  read(key) {
    if (onAndroid) return window.Android.storageGet(key) || null;
    return localStorage.getItem("span." + key);
  },
  write(key, value) {
    if (onAndroid) window.Android.storageSet(key, value);
    else localStorage.setItem("span." + key, value);
  },
  remove(key) {
    if (onAndroid) {
      if (window.Android.storageRemove) window.Android.storageRemove(key);
      else window.Android.storageSet(key, "");
    } else localStorage.removeItem("span." + key);
  },

  share(title, text) {
    if (onAndroid) window.Android.share(title, text);
    else console.info("share", title, text.slice(0, 200));
  },
  saveFile(name, mime, text) {
    if (onAndroid) return call("saveFile", name, mime, text);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([text], { type: mime }));
    link.download = name;
    document.body.append(link);
    link.click();
    setTimeout(() => { URL.revokeObjectURL(link.href); link.remove(); }, 1000);
    return Promise.resolve({ ok: true });
  },
  openUrl(url) {
    if (onAndroid) window.Android.openUrl(url);
    else window.open(url, "_blank", "noopener");
  },
  info() {
    if (onAndroid) {
      try {
        return JSON.parse(window.Android.appInfo());
      } catch {
        return { version: "?", model: "Android" };
      }
    }
    return { version: "preview", android: "-", sdk: 0, model: "desktop browser", webView: navigator.userAgent.replace(/.*(Chrome|Edg)\/([\d.]+).*/, "$1 $2"), debug: true, speech: false, microphone: false, preview: true };
  },
  keepAwake(on) {
    if (onAndroid && window.Android.keepAwake) window.Android.keepAwake(!!on);
  },
  haptic() {
    if (onAndroid && window.Android.haptic) window.Android.haptic();
  },
  log(message) {
    if (onAndroid && window.Android.log) window.Android.log(String(message));
    else console.info("[span]", message);
  },

  // ---------------------------------------------------------------- voice
  voice: {
    start(continuous) {
      if (onAndroid) window.Android.voiceStart(!!continuous);
      else emit("voice", { type: "state", state: "listening", detail: "desktop preview: type instead, or call spanTest.hear('...')", continuous: !!continuous });
    },
    stop() {
      if (onAndroid) window.Android.voiceStop();
      else emit("voice", { type: "state", state: "off" });
    },
    speak(text, id = "say") {
      if (onAndroid) window.Android.voiceSpeak(text, id);
      else {
        if (window.spanTest) window.spanTest.spoken.push(text);
        emit("voice", { type: "state", state: "speaking" });
        setTimeout(() => {
          emit("voice", { type: "spoken", id, failed: false });
          emit("voice", { type: "state", state: "off" });
        }, 400);
      }
    },
    hush() {
      if (onAndroid) window.Android.voiceHush();
    },
    chirp() {
      if (onAndroid) window.Android.voiceChirp();
    },
  },
};

// Desktop tests can put words into VIBE's ears: spanTest.hear("hey vibe open the twin").
if (!onAndroid) {
  window.spanTest = {
    spoken: [],
    hear(text) {
      emit("voice", { type: "final", texts: [text], confidence: 0.9 });
    },
  };
}

export function load(key, fallback) {
  try {
    const raw = native.read(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

export function save(key, value) {
  native.write(key, JSON.stringify(value));
}
