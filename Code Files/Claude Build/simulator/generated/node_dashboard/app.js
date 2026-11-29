(() => {
  "use strict";
  const axes = ["x", "y", "z"], levels = ["NEAR_ZERO", "MEDIUM", "HEAVY"];
  const model = { connected:false, state:"IDLE", sensor:0, live:null, config:null, baseline:null, busy:false, status:null };
  const el = (id) => document.getElementById(id);
  const finite = (v) => typeof v === "number" && Number.isFinite(v);
  const num = (v, n=3) => finite(v) ? v.toFixed(n) : "—";
  const active = () => ["PRECHECK", "ARMED", "RECORDING", "PROCESSING"].includes(model.state);
  const states = ["NO BASELINE YET", "PROVISIONAL (n<5)", "WITHIN BASELINE", "OUTSIDE BASELINE – REVIEW"];
  const stateMap = {NOT_READY:states[0], PROVISIONAL_BASELINE:states[1], WITHIN_BASELINE:states[2], OUTSIDE_BASELINE_REVIEW:states[3]};
  const assessment = (v) => states.includes(v) ? v : stateMap[v] || states[0];
  async function request(url, values) {
    const controller = new AbortController(), timer = setTimeout(() => controller.abort(), 4500);
    try {
      const options = {cache:"no-store", signal:controller.signal};
      if (values) Object.assign(options, {method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded;charset=UTF-8","X-SHM-Request":"local"},body:new URLSearchParams(values)});
      const response = await fetch(url, options), body = await response.json();
      if (!response.ok) throw new Error(body.message || `Request returned ${response.status}`);
      return body;
    } finally { clearTimeout(timer); }
  }
  function controls() {
    el("precheckButton").disabled = !model.connected || active() || model.state === "AWAITING_COUNT";
    const ready=model.status?.hardware_ready!==false && model.status?.psram_ready!==false && model.status?.storage_ready!==false;
    el("startSessionButton").disabled = !model.connected || !ready || model.status?.precheck_ready!==true || active() || model.state === "AWAITING_COUNT";
    el("stopSessionButton").disabled = !model.connected || !["ARMED","RECORDING"].includes(model.state);
    el("countButton").disabled = !model.connected || active();
    el("freezeButton").disabled = !model.connected || active() || model.state === "AWAITING_COUNT" || Boolean(model.config?.frozen);
    document.querySelectorAll(".record-links a").forEach(a => a.setAttribute("aria-disabled",String(active())));
  }
  function connected(value, status) {
    model.connected = value;
    model.status = status || null;
    el("nodeStatus").classList.toggle("is-online", value); el("nodeStatus").classList.toggle("is-offline", !value);
    el("nodeStatusText").textContent = value ? "NODE CONNECTED" : "NODE DISCONNECTED";
    el("sessionPageState").textContent = value ? model.state : "NODE DISCONNECTED";
    el("acquisitionState").textContent = value ? model.state : "AWAITING DATA";
    if (status) {
      el("firmwareVersion").textContent = status.fw_version || "—";
      el("footerHardwareRevision").textContent = `HARDWARE REVISION ${status.hw_rev ?? "—"}`;
      el("nodeMessage").textContent = status.message || `SENSORS ${status.hardware_ready ? "READY" : "NOT READY"} · CAPTURE MEMORY ${status.psram_ready ? "READY" : "NOT READY"} · STORAGE ${status.storage_ready ? "READY" : "NOT READY"}`;
      el("countdownStatus").textContent = model.state === "ARMED" ? `VEHICLE TALLY BEGINS IN ${Math.max(0,Math.min(5,Math.ceil(status.starts_in_s || 0)))} SECONDS` : model.state === "RECORDING" ? `TALLY VEHICLES NOW · ${num(status.elapsed_s,0)} / 600 SECONDS` : "";
    } else {
      el("nodeMessage").textContent = "Node disconnected. Reconnect to view current readiness.";
      el("countdownStatus").textContent = "";
    }
    controls();
  }
  function stateLabel(node, value) {
    const text = assessment(value); node.textContent=text;
    node.classList.toggle("is-valid",text===states[2]); node.classList.toggle("is-review",text===states[3]);
  }
  function availabilityLabel(node, value) {
    if(value === "BASELINE_READY") {node.textContent="BASELINE READY";node.classList.remove("is-valid","is-review");return;}
    stateLabel(node,value);
  }
  function baselineSensor() { return model.baseline?.sensors?.[model.sensor] || model.baseline || {}; }
  function renderLive(data) {
    model.live = data; model.state = data?.state || model.state; controls();
    el("acquisitionState").textContent=data ? model.state : "AWAITING DATA";
    const sensors=data?.sensors || [], selected=sensors[model.sensor] || {};
    const result=selected.axes || data?.axes || {};
    let peaks=0;
    axes.forEach(axis=>{
      const a=result[axis] || {}, valid=a.valid_peak===true; if(valid) peaks++;
      el(`freq${axis.toUpperCase()}`).replaceChildren(document.createTextNode(valid?num(a.f_d_hz):"—"));
      const unit=document.createElement("small"); unit.textContent=" Hz"; el(`freq${axis.toUpperCase()}`).append(unit);
      el(`snr${axis.toUpperCase()}`).textContent=`SNR ${num(a.snr_db,1)} dB`;
      const b=baselineSensor().axes?.[axis] || {};
      stateLabel(el(`baselineState${axis.toUpperCase()}`),a.baseline_state || b.state);
    });
    el("frequencyQuality").textContent=peaks ? `${peaks} AXES WITH PEAK` : "NO VALID PEAK";
    const rates=[];
    for(let i=0;i<3;i++) {
      const s=sensors[i] || {}, rate=s.fs_est_hz ?? data?.fs_est_hz?.[`imu${i+1}`];
      if(finite(rate)&&rate>0) rates.push(rate);
      el(`sensorRate${i+1}`).textContent=`${num(rate,2)} Hz`;
      el(`sensorDot${i+1}`).classList.toggle("is-present",finite(rate)&&rate>0);
      const xyz=model.status?.hardware_ready===false ? [] : s.xyz_g || [];
      el(`sensorXyz${i+1}`).textContent=`X ${num(xyz[0],5)} · Y ${num(xyz[1],5)} · Z ${num(xyz[2],5)} g`;
    }
    el("sampleRateSummary").textContent=rates.length?`${num(Math.min(...rates),2)}–${num(Math.max(...rates),2)} Hz`:"— Hz";
    const id=data?.session_id;
    el("currentSessionText").textContent=id?`${id} · ${model.state} · ${num(data?.elapsed_s ?? model.status?.elapsed_s,0)} s`:"No session is active.";
    el("currentTrafficLevel").textContent=levels.includes(data?.traffic_level)?data.traffic_level.replaceAll("_"," "):"PENDING COUNT";
    if(model.state==="AWAITING_COUNT"&&id) el("countSessionId").value=id;
    const rows=el("channelResults"); rows.replaceChildren();
    if(!sensors.length) { const row=document.createElement("tr"),cell=document.createElement("td");cell.colSpan=4;cell.className="empty-cell";cell.textContent="WAITING FOR A COMPLETED WINDOW";row.append(cell);rows.append(row); }
    sensors.forEach((s,index)=>axes.forEach(axis=>{
      const a=s.axes?.[axis] || {}, row=document.createElement("tr");
      [`SENSOR ${String(index+1).padStart(2,"0")}`,axis.toUpperCase(),a.valid_peak?`${num(a.f_d_hz)} Hz`:"—",a.valid_peak?"VALID PEAK":"NO VALID PEAK"].forEach(v=>{const c=document.createElement("td");c.textContent=v;row.append(c);});rows.append(row);
    }));
    el("windowProgress").textContent=finite(data?.windows_complete)?`${data.windows_complete} / ${data.total_windows || 10} WINDOWS`:"WAITING";
  }
  function renderBaseline(data) {
    model.baseline=data; const body=el("baselineRows");body.replaceChildren();
    const source=baselineSensor().axes || {};
    axes.forEach(axis=>{
      const currentState=model.live?.sensors?.[model.sensor]?.axes?.[axis]?.baseline_state;
      stateLabel(el(`baselineState${axis.toUpperCase()}`),currentState || source[axis]?.state);
      levels.forEach(level=>{
        const a=source[axis]?.levels?.[level] || {}, row=document.createElement("tr");
        [axis.toUpperCase(),level.replaceAll("_"," "),finite(a.n)?String(a.n):"0",`${num(a.mean_hz)} Hz`,`${num(a.sd_hz)} Hz`,`${num(a.cv_pct,1)}%`].forEach(v=>{const c=document.createElement("td");c.textContent=v;row.append(c);});
        const cell=document.createElement("td"),badge=document.createElement("span");badge.className="table-state";availabilityLabel(badge,a.state);cell.append(badge);row.append(cell);body.append(row);
      });
    });
  }
  function renderSessions(data) {
    const sessions=Array.isArray(data)?data:data?.sessions || [],list=el("recordsList");list.replaceChildren();
    el("recordCount").textContent=`${sessions.length} RECORDS`;
    if(!sessions.length) {const p=document.createElement("p");p.className="empty-state";p.textContent="No saved sessions are available.";list.append(p);}
    sessions.forEach(s=>{
      const row=document.createElement("div");row.className="record-row";
      [["record-id",s.session_id || "—"],["record-level",`${String(s.mode || "—").toUpperCase()} / ${s.traffic_level || "PENDING"}`],["record-state",!s.finalized?"COUNT PENDING":s.valid?"QC COMPLETE":"REVIEW QC"],["record-duration",`${num(s.duration_s,0)} s · ${finite(s.vehicle_count)?s.vehicle_count:"—"} vehicles`]].forEach(([cls,val])=>{const span=document.createElement("span");span.className=cls;span.textContent=val;row.append(span);});
      const links=document.createElement("span");links.className="record-links";
      ["raw","summary","windows"].forEach(kind=>{const a=document.createElement("a");a.textContent=kind.toUpperCase();a.href=`/api/sessions/${encodeURIComponent(s.session_id || "")}/${kind}`;a.download="";a.setAttribute("aria-disabled",String(active()));a.addEventListener("click",e=>{if(active())e.preventDefault();});links.append(a);});row.append(links);list.append(row);
    });
  }
  function renderConfig(data) {
    model.config=data;
    el("configStatus").textContent=`${data?.frozen?"FROZEN":"PILOT SETTINGS"} · HASH ${data?.hash || "—"} · BAND ${num(data?.band_lo,2)}–${num(data?.band_hi,2)} Hz · CUTOFFS ${data?.cutoff1 ?? "—"} / ${data?.cutoff2 ?? "—"} · STATION ${data?.station_id || "—"}`;
    if(data?.frozen) {
      const details=el("sessionForm");
      if(!details.elements.station_id.value)details.elements.station_id.value=data.station_id || "";
      if(!details.elements.orientation.value)details.elements.orientation.value=data.orientation || "";
    }
    controls();
  }
  async function refreshExtra() {
    if(active()) return;
    try {renderConfig(await request("/api/config"));}catch{}
    try {renderBaseline(await request("/api/baseline"));}catch{}
    try {renderSessions(await request("/api/sessions"));}catch{}
  }
  async function poll() {
    if(model.busy) return; model.busy=true;
    try {
      const prior=model.state,status=await request("/api/status");model.state=status.state || model.state;connected(true,status);
      renderLive(await request("/api/live"));
      if(prior!==model.state&&!active()) await refreshExtra();
    } catch {connected(false); renderLive(null);} finally {model.busy=false;setTimeout(poll,1000);}
  }
  function showView(name) {
    document.querySelectorAll(".view").forEach(view=>{const yes=view.id===`view-${name}`;view.hidden=!yes;view.classList.toggle("is-visible",yes);});
    document.querySelectorAll("[data-view]").forEach(button=>{const yes=button.dataset.view===name;button.classList.toggle("is-active",yes);if(yes)button.setAttribute("aria-current","page");else button.removeAttribute("aria-current");});
    if(!active()) void refreshExtra();
  }
  async function submit(formId,url,messageId,extra={}) {
    const form=el(formId);if(!form.reportValidity())return;
    const values=Object.fromEntries(new FormData(form));Object.assign(values,extra);
    if(url==="/api/config/freeze") {
      const details=new FormData(el("sessionForm"));
      values.station_id=String(details.get("station_id") || "").trim();values.orientation=String(details.get("orientation") || "").trim();
      if(!values.station_id || !values.orientation) {el(messageId).textContent="Enter the station ID and axis orientation in Session details above before freezing.";return;}
    }
    if(values.station_id!==undefined)values.station_id=String(values.station_id).trim();
    if(values.orientation!==undefined)values.orientation=String(values.orientation).trim();
    if(values.notes!==undefined){values.weather_note=values.notes;delete values.notes;}
    el(messageId).textContent="Submitting…";
    try {
      const response=await request(url,values);el(messageId).textContent=response.message || "Record updated.";
      const status=await request("/api/status");model.state=status.state || model.state;connected(true,status);
      renderLive(await request("/api/live"));await refreshExtra();
    }
    catch(error){el(messageId).textContent=error.message;}
  }
  document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.view)));
  document.querySelectorAll("[data-view-link]").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.viewLink)));
  ["sensorSelect","baselineSensorSelect"].forEach(id=>el(id).addEventListener("change",e=>{model.sensor=Number(e.target.value);el("sensorSelect").value=String(model.sensor);el("baselineSensorSelect").value=String(model.sensor);renderLive(model.live);renderBaseline(model.baseline);}));
  el("sessionForm").addEventListener("submit",e=>{e.preventDefault();void submit("sessionForm","/api/session/start","sessionMessage",{epoch:String(Math.floor(Date.now()/1000))});});
  el("countForm").addEventListener("submit",e=>{e.preventDefault();void submit("countForm","/api/session/finalize","countMessage");});
  el("freezeForm").addEventListener("submit",e=>{e.preventDefault();void submit("freezeForm","/api/config/freeze","freezeMessage");});
  el("precheckButton").addEventListener("click",async()=>{try{const r=await request("/api/session/precheck",{});el("sessionMessage").textContent=r.message || "Precheck requested.";}catch(e){el("sessionMessage").textContent=e.message;}});
  el("stopSessionButton").addEventListener("click",async()=>{if(!window.confirm("Abort this capture? An incomplete run is excluded from formal baselines."))return;try{const r=await request("/api/session/stop",{});el("sessionMessage").textContent=r.message || "Capture stopped.";}catch(e){el("sessionMessage").textContent=e.message;}});
  connected(false);renderLive(null);renderBaseline(null);renderSessions([]);void refreshExtra();void poll();
})();
