// The engineer's reading of a finished session: the same frequencies, put into the quantities a bridge engineer
// works with. Everything here is arithmetic on the session's own numbers plus textbook beam theory; nothing is a
// verdict on the bridge. The limits of each line are written next to it.
//
//   f  = dominant frequency of the vertical axis (median of ten one-minute windows, median of the three sensors)
//   T  = 1 / f
//   Change against this station's own history:  df = f - mean,  df / mean,  z = df / s
//   Stiffness: for one mode f is proportional to sqrt(k / m), so with the mass unchanged  dk / k = 2 df / f  (small changes)
//   Equivalent simply supported beam of span L (first vertical bending mode):
//       f = (pi / (2 L^2)) sqrt(E I / m)          =>   E I = 4 m L^4 f^2 / pi^2
//       self-weight deflection  d = 5 m g L^4 / (384 E I)   =>   f = 17.75 / sqrt(d in mm)   =>   d = (17.75 / f)^2 mm
//   Rule-of-thumb first vertical frequency of a highway span: about 100 / L and 82 L^-0.9 (L in metres).
//
// Sources and what is still to be checked against the originals are listed in docs/ENGINEERING_INTERPRETATION.md.

import { axisValue, history } from "./records.js";

const fixed = (value, digits) => (Number.isFinite(value) ? value.toFixed(digits) : "–");
const signed = (value, digits) => (Number.isFinite(value) ? (value >= 0 ? "+" : "−") + Math.abs(value).toFixed(digits) : "–");

export const BIN_HZ = 1 / 60;

function sampleSd(values) {
  const list = values.filter((value) => Number.isFinite(value));
  if (list.length < 2) return null;
  const mean = list.reduce((sum, value) => sum + value, 0) / list.length;
  return Math.sqrt(list.reduce((sum, value) => sum + (value - mean) * (value - mean), 0) / (list.length - 1));
}

/** Expected first vertical bending frequency of a span of L metres, from two rules of thumb: [low, high]. */
export function expectedRange(spanM) {
  if (!(spanM > 3)) return null;
  const a = 100 / spanM, b = 82 * Math.pow(spanM, -0.9);
  return [Math.min(a, b), Math.max(a, b)];
}

/**
 * Returns {headline, lines: [{label, value, note, level}], cautions: [text], spoken}.
 * `options` = {spanM, massPerM (kg/m, optional)}.
 */
export function interpret(record, options = {}) {
  const vertical = axisValue(record, 2), transverse = axisValue(record, 1), along = axisValue(record, 0);
  const lines = [], cautions = [];
  const f = vertical.hz;
  const tag = record.simulated ? "SIMULATED: made-up signal, not the bridge. " : "";
  if (!Number.isFinite(f)) {
    return { headline: "No vertical frequency in this record", lines: [{ label: "Vertical axis", value: "–", note: tag + "The session has no valid dominant frequency on Z. Check that all ten windows were valid.", level: "warn" }],
      cautions: [], spoken: "This session has no valid vertical frequency." };
  }

  lines.push({ label: "Dominant frequency, vertical (Z)", value: fixed(f, 3) + " Hz", level: "ok",
    note: `${tag}Median of ten one-minute windows. The ${vertical.sensors} sensors differ by ${fixed(vertical.spreadHz, 3)} Hz (one FFT line is ${fixed(BIN_HZ, 4)} Hz).` });
  lines.push({ label: "Period", value: fixed(1 / f, 3) + " s", level: "ok", note: "One full up-and-down cycle of the deck at that frequency." });
  if (Number.isFinite(transverse.hz) || Number.isFinite(along.hz))
    lines.push({ label: "Other axes", value: `Y ${fixed(transverse.hz, 3)} · X ${fixed(along.hz, 3)} Hz`, level: "ok",
      note: "Y is across the deck and X along the span when the node is mounted as marked on its lid." });

  const windowSds = [1, 2, 3].map((sensor) => sampleSd((record.windows && record.windows[sensor + "z"]) || [])).filter((value) => value !== null);
  if (windowSds.length) {
    const worst = Math.max(...windowSds);
    lines.push({ label: "Window-to-window scatter", value: `±${fixed(worst, 3)} Hz (${fixed((100 * worst) / f, 2)} %)`, level: worst / f > 0.05 ? "warn" : "ok",
      note: worst / f > 0.05 ? "The ten windows disagree by more than 5 %: traffic was probably driving the deck at its own rhythm in some minutes. Treat the median with care."
        : "Sample standard deviation of the ten windows on Z (largest of the three sensors). Small scatter means the peak is steady." });
  }

  const past = history(record, 2);
  if (past.n >= 3 && Number.isFinite(past.sd) && past.sd > 0) {
    const shift = f - past.mean, share = shift / past.mean, z = shift / past.sd;
    lines.push({ label: `Against ${past.n} earlier sessions here`, value: `${signed(shift, 3)} Hz (${signed(100 * share, 2)} %)`, level: Math.abs(z) > 2 ? "warn" : "ok",
      note: `Station mean ${fixed(past.mean, 3)} Hz, s = ${fixed(past.sd, 3)} Hz, so this session is ${signed(z, 1)} s from the mean.` +
        (Math.abs(z) > 2 ? " Outside ±2 s: look again at the station, the mounting, the traffic and the weather before reading anything into it." : " Inside ±2 s.") });
    lines.push({ label: "Stiffness equivalent of that shift", value: `${signed(200 * share, 2)} %`, level: "ok",
      note: "2 × Δf / f: what the shift would mean for the stiffness of this mode if the vibrating mass were exactly the same. Traffic on the deck and temperature change the mass and the stiffness too." });
  } else {
    lines.push({ label: "Against earlier sessions here", value: past.n ? `${past.n} so far` : "none yet", level: "ok",
      note: "A comparison needs at least three earlier valid sessions at the same station (the node's own baseline needs five per traffic group)." });
  }

  const spanM = options.spanM;
  const range = expectedRange(spanM);
  if (range) {
    const ratio = f / ((range[0] + range[1]) / 2);
    const verdict = ratio > 2.2 ? "Well above the rule of thumb: more likely a higher mode, a stiff truss, or a vehicle's own bounce than the first bending mode."
      : ratio < 0.5 ? "Well below the rule of thumb: check the span length, or the peak may belong to a longer part of the structure."
        : "Of the size expected for the first vertical bending mode of a span this long.";
    lines.push({ label: `Rule of thumb for a ${fixed(spanM, 0)} m span`, value: `${fixed(range[0], 2)}–${fixed(range[1], 2)} Hz`, level: ratio > 2.2 || ratio < 0.5 ? "warn" : "ok",
      note: `${verdict} (100 / L and 82 · L^−0.9; a guide from collected tests of highway bridges, not a design value.)` });
    const deflectionMm = Math.pow(17.75 / f, 2);
    lines.push({ label: "Equivalent self-weight deflection", value: `${fixed(deflectionMm, 1)} mm  (span / ${fixed((spanM * 1000) / deflectionMm, 0)})`, level: "ok",
      note: "δ = (17.75 / f)²: the mid-span sag under its own weight of a uniform simply supported beam that has this first frequency. A way to picture the stiffness, valid only if the peak is that mode." });
    if (options.massPerM > 0) {
      const ei = (4 * options.massPerM * Math.pow(spanM, 4) * f * f) / (Math.PI * Math.PI);
      lines.push({ label: "Equivalent bending stiffness E·I", value: `${fixed(ei / 1e9, 1)} GN·m²`, level: "ok",
        note: `4 m L⁴ f² / π² with m = ${fixed(options.massPerM, 0)} kg/m. It is only as good as the mass per metre and the simply-supported assumption.` });
    }
  } else {
    lines.push({ label: "Span comparison", value: "span length not set", level: "ok", note: "Set the length of the span the node sits on (Twin, Model) to compare with the rule of thumb and to get the equivalent deflection." });
  }

  if (f >= 1.5 && f <= 4.5)
    lines.push({ label: "Traffic interaction", value: "in the 1.5–4.5 Hz band", level: "ok",
      note: "Loaded trucks bounce on their suspensions at a few hertz. Tests of 226 Swiss highway bridges (Cantieni) found the largest dynamic load increments on bridges with a fundamental frequency between 2 and 4 Hz. This is why sessions are grouped by vehicle count." });

  cautions.push("Frequency moves with temperature and traffic as well as with the structure: about 5 % within one day was measured on the Alamosa Canyon Bridge (Farrar et al., 1997) and 14–18 % over a year on the Z24 bridge (Peeters & De Roeck, 2001).");
  cautions.push("Reviews of the method (Salawu, 1997) conclude that a frequency change alone seldom locates or proves damage. A change is a reason for an engineer to look, not a finding.");
  cautions.push("One station gives frequencies, not mode shapes or damping. Load rating and condition rating remain the bridge owner's inspection work.");
  if (record.simulated) cautions.unshift("This record came from the simulated node: a made-up signal through the firmware's arithmetic. It says nothing about any bridge.");

  const spoken = `${record.simulated ? "Simulated session. " : ""}The vertical axis settled at ${fixed(f, 2)} hertz, a period of ${fixed(1 / f, 2)} seconds.` +
    (past.n >= 3 && Number.isFinite(past.sd) && past.sd > 0 ? ` That is ${Math.abs(f - past.mean) < past.sd * 2 ? "inside" : "outside"} the usual range of this station.` : " There is not enough history at this station yet to compare.") +
    (range ? ` For a ${fixed(spanM, 0)} metre span the rule of thumb is ${fixed(range[0], 1)} to ${fixed(range[1], 1)} hertz.` : "") +
    " This is a description, not a finding about the bridge.";
  return { headline: `${fixed(f, 3)} Hz vertical`, lines, cautions, spoken };
}
