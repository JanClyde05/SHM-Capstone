// Small line charts on a canvas. No library.
(function (global) {
  "use strict";
  const COLORS = { grid: "rgba(126, 231, 135, 0.13)", axis: "#8b98a5", text: "#c6d0d9", frame: "rgba(126, 231, 135, 0.35)" };

  function niceStep(span, target) {
    const raw = span / Math.max(1, target), power = Math.pow(10, Math.floor(Math.log10(raw))), scaled = raw / power;
    return (scaled < 1.5 ? 1 : scaled < 3.5 ? 2 : scaled < 7.5 ? 5 : 10) * power;
  }
  function format(value) {
    const size = Math.abs(value);
    if (size === 0) return "0";
    if (size >= 1e5 || size < 1e-3) return value.toExponential(0);
    return String(Number(value.toPrecision(4)));
  }

  // options: { series: [{x, y, color, label, width}], xLabel, yLabel, xLog, yLog, xMin, xMax, yMin, yMax, markers: [{x, label, color}], title }
  function draw(canvas, options) {
    const ratio = global.devicePixelRatio || 1, box = canvas.getBoundingClientRect();
    const width = Math.max(200, box.width), height = Math.max(120, box.height);
    if (canvas.width !== Math.round(width * ratio) || canvas.height !== Math.round(height * ratio)) {
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, width, height);
    const pad = { left: 62, right: 14, top: options.title ? 24 : 10, bottom: 36 };
    const plotW = width - pad.left - pad.right, plotH = height - pad.top - pad.bottom;
    let xMin = options.xMin, xMax = options.xMax, yMin = options.yMin, yMax = options.yMax;
    const needX = xMin === undefined || xMax === undefined, needY = yMin === undefined || yMax === undefined;
    if (needX || needY) {
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
      for (const s of options.series)
        for (let i = 0; i < s.x.length; i++) {
          const x = s.x[i], y = s.y[i];
          if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
          if (options.xLog && x <= 0) continue;
          if (options.yLog && y <= 0) continue;
          if (!needX && (x < xMin || x > xMax)) continue;
          if (x < x0) x0 = x;
          if (x > x1) x1 = x;
          if (y < y0) y0 = y;
          if (y > y1) y1 = y;
        }
      if (needX) { xMin = x0; xMax = x1; }
      if (needY) {
        if (!Number.isFinite(y0)) { y0 = 0; y1 = 1; }
        if (options.yLog) { yMin = y0 / 1.5; yMax = y1 * 1.5; }
        else { const margin = (y1 - y0) * 0.08 || Math.abs(y1) * 0.1 || 1; yMin = y0 - margin; yMax = y1 + margin; }
      }
    }
    const tx = options.xLog ? Math.log10 : (v) => v, ty = options.yLog ? Math.log10 : (v) => v;
    const X0 = tx(xMin), X1 = tx(xMax), Y0 = ty(yMin), Y1 = ty(yMax);
    const px = (x) => pad.left + (tx(x) - X0) / (X1 - X0 || 1) * plotW;
    const py = (y) => pad.top + plotH - (ty(y) - Y0) / (Y1 - Y0 || 1) * plotH;

    ctx.font = "11px 'IBM Plex Mono', Consolas, monospace";
    ctx.lineWidth = 1;
    ctx.strokeStyle = COLORS.grid;
    ctx.fillStyle = COLORS.axis;
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    const ticks = (lo, hi, log, target) => {
      const out = [];
      if (log) {
        for (let p = Math.floor(Math.log10(lo)); p <= Math.ceil(Math.log10(hi)); p++) { const v = Math.pow(10, p); if (v >= lo * 0.999 && v <= hi * 1.001) out.push(v); }
        return out;
      }
      const step = niceStep(hi - lo, target);
      for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(Math.abs(v) < step * 1e-9 ? 0 : v);
      return out;
    };
    for (const v of ticks(xMin, xMax, options.xLog, plotW / 80)) {
      const x = px(v);
      ctx.beginPath(); ctx.moveTo(x, pad.top); ctx.lineTo(x, pad.top + plotH); ctx.stroke();
      ctx.fillText(format(v), x, pad.top + plotH + 5);
    }
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (const v of ticks(yMin, yMax, options.yLog, plotH / 36)) {
      const y = py(v);
      ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(pad.left + plotW, y); ctx.stroke();
      ctx.fillText(format(v), pad.left - 6, y);
    }
    ctx.strokeStyle = COLORS.frame;
    ctx.strokeRect(pad.left, pad.top, plotW, plotH);

    ctx.save();
    ctx.beginPath();
    ctx.rect(pad.left, pad.top, plotW, plotH);
    ctx.clip();
    for (const marker of options.markers || []) {
      if (!(marker.x >= xMin && marker.x <= xMax)) continue;
      const x = px(marker.x);
      ctx.strokeStyle = marker.color || "#ffb454";
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(x, pad.top); ctx.lineTo(x, pad.top + plotH); ctx.stroke();
      ctx.setLineDash([]);
      if (marker.label) {
        ctx.fillStyle = marker.color || "#ffb454";
        ctx.textAlign = "left";
        ctx.textBaseline = "top";
        ctx.fillText(marker.label, x + 4, pad.top + 4 + (marker.row || 0) * 13);
      }
    }
    for (const s of options.series) {
      ctx.strokeStyle = s.color;
      ctx.lineWidth = s.width || 1.3;
      ctx.beginPath();
      let pen = false;
      for (let i = 0; i < s.x.length; i++) {
        const x = s.x[i], y = s.y[i];
        if (!Number.isFinite(x) || !Number.isFinite(y) || (options.xLog && x <= 0) || (options.yLog && y <= 0)) { pen = false; continue; }
        const X = px(x), Y = py(Math.min(Math.max(y, options.yLog ? yMin : -Infinity), Infinity));
        if (pen) ctx.lineTo(X, Y); else { ctx.moveTo(X, Y); pen = true; }
      }
      ctx.stroke();
    }
    ctx.restore();

    ctx.fillStyle = COLORS.text;
    ctx.textAlign = "center";
    ctx.textBaseline = "bottom";
    if (options.xLabel) ctx.fillText(options.xLabel, pad.left + plotW / 2, height - 2);
    if (options.yLabel) {
      ctx.save();
      ctx.translate(12, pad.top + plotH / 2);
      ctx.rotate(-Math.PI / 2);
      ctx.textBaseline = "middle";
      ctx.fillText(options.yLabel, 0, 0);
      ctx.restore();
    }
    if (options.title) { ctx.textAlign = "left"; ctx.textBaseline = "top"; ctx.fillText(options.title, pad.left, 4); }
    let legendX = pad.left + plotW - 8;
    ctx.textAlign = "right";
    ctx.textBaseline = "top";
    for (const s of options.series.slice().reverse()) {
      if (!s.label) continue;
      ctx.fillStyle = s.color;
      ctx.fillText(s.label, legendX, pad.top + 5);
      legendX -= ctx.measureText(s.label).width + 16;
    }
  }

  global.SHM_CHART = { draw };
})(window);
