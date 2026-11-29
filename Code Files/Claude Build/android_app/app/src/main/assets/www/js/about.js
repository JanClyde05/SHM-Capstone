// The words of the Credits and Legal sections, kept apart from the program so they can be read and corrected easily.
// Anything marked TO CONFIRM has to be checked by the author before the app is published.

export const APP_NAME = "SPAN";
export const APP_LONG = "Field companion for frequency-based bridge monitoring";
export const AUTHOR = "Jan Clyde T. Talosig";
export const POLICY_DATE = "28 November 2026";

export const CREDITS_HTML = `
  <div class="logos">
    <img src="img/shm-logo.png" alt="Project logo">
    <img src="img/csu.png" alt="Cagayan State University">
    <img src="img/coea.png" alt="College of Engineering and Architecture">
    <img src="img/jiecep.png" alt="JIECEP, Cagayan State University">
  </div>
  <dl class="kv">
    <dt>Designed and built by</dt><dd>${AUTHOR}</dd>
    <dt>Programme</dt><dd>BS Electronics Engineering</dd>
    <dt>School</dt><dd>Cagayan State University<br>Carig Campus</dd>
    <dt>College</dt><dd>Engineering and Architecture</dd>
    <dt>Thesis adviser</dt><dd>Engr. Cristopher R. Capili</dd>
    <dt>Student organisation</dt><dd>JIECEP – CSU</dd>
  </dl>
  <p class="note" style="margin-top:12px">Made for the thesis “Development of a Localized Real-Time Frequency Monitoring System for Structural Health Monitoring using MEMS IMUs and ESP32”. Study site: Buntun Bridge, Tuguegarao City – Solana, Cagayan.</p>
  <p class="note">The seals of Cagayan State University, of its College of Engineering and Architecture and of JIECEP belong to those bodies. They are shown to acknowledge where this work was done. This is a student's research tool, not an official application of the university.</p>
  <p class="note">Map data © OpenStreetMap contributors. 3D drawing by three.js. Typefaces: Plus Jakarta Sans and IBM Plex Mono.</p>`;

export const LEGAL_HTML = `
  <div class="legal">
    <h3>What this app is, and is not</h3>
    <p>SPAN works a research instrument that records how fast a bridge deck vibrates. It reports frequencies and compares a session with the same station's own history.</p>
    <p><b>It is not a safety device and not an inspection.</b> It cannot tell whether a bridge is safe, damaged or fit for a load. Decisions about a bridge belong to its owner and to licensed engineers. The app and the device are provided as they are, without any warranty.</p>

    <h3>Privacy policy <span class="note">(${POLICY_DATE})</span></h3>
    <p>The app has no account, no advertising, no analytics and no crash reporting. It does not sell or share personal data.</p>
    <ul>
      <li><b>Location.</b> Read once each time you press “Bridges near me”. The position is used to choose a map area, and that area (not your identity) is sent to OpenStreetMap services to download the map. The app never reads location in the background.</li>
      <li><b>Microphone.</b> Used only while the app is open and you have switched VIBE's listening on, or while you hold a request open with its button. Speech is turned into text by the speech service installed on your phone (on most phones, Google's). Depending on that service and on whether an offline language pack is installed, the audio may be processed on its provider's servers under the provider's own policy. SPAN receives the text only and stores no audio.</li>
      <li><b>What you type.</b> Operator name, weather notes and vehicle counts are stored on the phone with each record. They leave the phone only when you export or share a file.</li>
      <li><b>Map search.</b> A place name you search for is sent to OpenStreetMap's Nominatim service.</li>
      <li><b>The node.</b> The app talks to the measuring node over the node's own Wi-Fi network (192.168.4.1). Nothing from the node is sent to the internet.</li>
    </ul>
    <p><b>Deleting your data.</b> Settings, About, “Erase everything on this phone” removes the pinned bridge, the downloaded maps, the records and the settings. Uninstalling the app does the same.</p>
    <p><b>Children.</b> The app is a technical tool and is not directed at children.</p>
    <p><b>Contact.</b> ${AUTHOR}, College of Engineering and Architecture, Cagayan State University – Carig Campus, Tuguegarao City. <span class="note">(An e-mail address and a public web address for this policy are needed before the app can be listed on Google Play: TO CONFIRM.)</span></p>

    <h3>Permissions, and why</h3>
    <ul>
      <li><b>Location</b>: to find the bridges around you. Optional: you can search by name or use the built-in Buntun Bridge instead.</li>
      <li><b>Microphone</b>: for the voice assistant. Optional: everything can be done by touch, and requests can be typed.</li>
      <li><b>Internet and network state</b>: to download a bridge's map once and to search a name.</li>
      <li><b>Wi-Fi state, change network state</b>: to reach the node on its own access point, which has no internet.</li>
    </ul>

    <h3>Map data</h3>
    <p>Bridges, roads, buildings and water come from OpenStreetMap, © OpenStreetMap contributors, available under the Open Database Licence 1.0. Heights of buildings, river levels and span arrangements that the map does not hold are estimates and are listed as such on the Twin.</p>

    <h3>Open-source components</h3>
    <ul>
      <li>three.js, MIT licence <button class="link" data-licence="vendor/three-LICENSE.txt">read</button></li>
      <li>Plus Jakarta Sans, SIL Open Font Licence 1.1 <button class="link" data-licence="fonts/jakarta-license.txt">read</button></li>
      <li>IBM Plex Mono, SIL Open Font Licence 1.1 <button class="link" data-licence="fonts/plex-license.txt">read</button></li>
      <li>OpenStreetMap data, ODbL 1.0 <button class="link" data-url="https://www.openstreetmap.org/copyright">openstreetmap.org/copyright</button></li>
    </ul>
    <p class="note">© 2026 ${AUTHOR}. The app's own code and drawings are the author's thesis work.</p>
  </div>`;

export const DISCLOSURE = {
  location: {
    title: "Use your location once?",
    html: `<p>To find bridges near you, SPAN reads your position <b>once, now</b>, and asks OpenStreetMap for the map of that area.</p>
      <p>Your position is not stored and is never read in the background. You can also search by name or use the built-in Buntun Bridge.</p>`,
    yes: "Continue",
  },
  microphone: {
    title: "Let VIBE listen?",
    html: `<p>VIBE is the voice assistant. With listening on, SPAN uses the <b>microphone while the app is open</b> so you can say “Hey VIBE” and give a request.</p>
      <p>Your phone's speech service turns the sound into text; depending on that service it may process the audio online. SPAN gets the text only and keeps no audio.</p>
      <p>You can switch listening off at any time, and type instead.</p>`,
    yes: "Allow listening",
  },
};
