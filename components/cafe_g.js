
// =====================================================================
// SWAP A PART: zoom in, compare options against the five stars, take out the old part, fit the new one
// =====================================================================
const CRIT = [["⏱️", "Heats quick"], ["🔋", "Low heat loss"], ["🎯", "Holds temp"], ["🧭", "Right pressure"], ["💰", "Cheap"]];
function openSwap(dev) {
  const S = D.swap[dev]; if (!S) return;
  let tab = 0, pick = null;
  const cur = S.cur;
  const render = () => {
    const prm = S.params[tab];
    openModal(`<button class="x" id="mx">✕</button><h3>${S.icon} ${S.name}</h3><p class="sub">${S.desc}</p>
      ${S.params.length > 1 ? `<div class="tabs">${S.params.map((q, i) => `<button data-i="${i}" class="${i === tab ? "on" : ""}">${q.label}</button>`).join("")}</div>` : ""}
      <div class="opts">${prm.opts.map((o, i) => `<div class="opt ${o.cur ? "cur" : ""} ${pick === i ? "sel" : ""}" data-i="${i}">${o.cur ? '<span class="cb">fitted now</span>' : ""}
        <div class="ol">${o.label}</div><div class="os">${o.ok.map((v, j) => `<span title="${CRIT[j][1]}" style="opacity:${v ? 1 : .3}">${CRIT[j][0]}</span>`).join("")}</div>
        <div style="font-size:12px;color:#8c6a5e">${o.ok.filter(Boolean).length} of 5 stars</div></div>`).join("")}</div>
      <div class="cmpbox" id="cmpbox"><b>Hover over an option</b> to see how it would change each of the five stars compared with the part fitted now.</div>
      <div class="row" style="justify-content:flex-end;margin-top:12px"><button class="btn pri" id="chooseB" ${pick === null || prm.opts[pick].cur ? "disabled" : ""}>🔧 Fit this part</button></div>`);
    $("mx").onclick = closeModal;
    card.querySelectorAll(".tabs button").forEach(b => b.onclick = () => { tab = +b.dataset.i; pick = null; render(); });
    card.querySelectorAll(".opt").forEach(c => {
      c.onmouseenter = () => compare(prm.opts[+c.dataset.i]);
      c.onclick = () => { pick = +c.dataset.i; render(); compare(prm.opts[pick]); }; });
    if (pick !== null) compare(prm.opts[pick]);
    $("chooseB").onclick = () => fitPart(S, prm, prm.opts[pick], dev);
  };
  const compare = (o) => {
    $("cmpbox").innerHTML = `<b>${o.label}</b> vs the part fitted now<div style="margin-top:6px">` + CRIT.map((c, j) => {
      const d = o.score[j] - cur.score[j], tol = [0.1, 0.5, 0.05, 0.02, 0.5][j];
      const cls = Math.abs(d) < tol ? "same" : d < 0 ? "better" : "worse", word = { same: "= same", better: "▲ better", worse: "▼ worse" }[cls];
      return `<div class="crit"><span>${c[0]}</span><span>${c[1]}</span><span style="color:#8c6a5e">now ${cur.vals[j]} ${cur.ok[j] ? "✅" : "❌"}</span>
        <span><b>${o.vals[j]}</b> ${o.ok[j] ? "✅" : "❌"}</span><span class="b ${cls}">${word}</span></div>`; }).join("") + "</div>" +
      (o.why ? `<div style="margin-top:6px;font-size:13.5px">💡 ${o.why}</div>` : "");
  };
  render();
}
// ---------- picture of each part, drawn at 0,0 (about 170 x 120) ----------
function partIcon(dev, label, par) {
  const g = el("g", { "pointer-events": "all", class: "drg" }, par), o = OUT;
  const m = (d, a) => el(d, a, g);
  m("rect", { x: -92, y: -78, width: 184, height: 150, rx: 22, fill: "#fff", "fill-opacity": .92, stroke: o, "stroke-width": 4 });
  const ic = el("g", { transform: "translate(0 -12)" }, g), q = (d, a) => el(d, a, ic);
  if (dev === "boiler") { q("rect", { x: -70, y: -40, width: 140, height: 72, rx: 36, fill: "#f6cf63", stroke: o, "stroke-width": 5 });
    q("rect", { x: -60, y: -6, width: 120, height: 30, rx: 12, fill: "#9fd8ff" }); q("path", { d: "M-60 -6 q10 -6 20 0 t20 0 t20 0 t20 0 t20 0 t20 0", stroke: o, "stroke-width": 2.5, fill: "none" }); }
  else if (dev === "heater") { const pts = []; for (let x = -66, k = 0; x <= 66; x += 11, k++) pts.push([x, k % 2 ? 10 : -10]);
    q("path", { d: pd(pts), stroke: o, "stroke-width": 11, fill: "none", "stroke-linejoin": "round" }); q("path", { d: pd(pts), stroke: "#ff7a45", "stroke-width": 5, fill: "none", "stroke-linejoin": "round" });
    q("rect", { x: -80, y: -22, width: 14, height: 44, rx: 3, fill: "#dfe8ee", stroke: o, "stroke-width": 3 }); }
  else if (dev === "controller") { q("rect", { x: -60, y: -32, width: 120, height: 64, rx: 12, fill: "#2c2f33", stroke: o, "stroke-width": 4 });
    q("rect", { x: -48, y: -20, width: 66, height: 30, rx: 4, fill: "#120303" }); q("text", { x: -15, y: 2, "text-anchor": "middle", style: "font:700 18px monospace;fill:#ff3b2f" }).textContent = "93.5";
    q("circle", { cx: 38, cy: -5, r: 8, fill: "#ff7a45", stroke: o, "stroke-width": 2 }); }
  else if (dev === "hx") { let d = "M-75 0"; for (let k = 0; k < 6; k++) d += ` q12 -30 24 0 t0 0`; q("path", { d: "M-75 0 C-60 -34 -45 34 -30 0 C-15 -34 0 34 15 0 C30 -34 45 34 60 0 L75 0", stroke: o, "stroke-width": 14, fill: "none", "stroke-linecap": "round" });
    q("path", { d: "M-75 0 C-60 -34 -45 34 -30 0 C-15 -34 0 34 15 0 C30 -34 45 34 60 0 L75 0", stroke: "#f2a46b", "stroke-width": 7, fill: "none", "stroke-linecap": "round" }); }
  else if (dev === "loop") { q("path", { d: "M-60 30 V-25 H60 V30", stroke: o, "stroke-width": 15, fill: "none", "stroke-linejoin": "round" }); q("path", { d: "M-60 30 V-25 H60 V30", stroke: "#f2a46b", "stroke-width": 7, fill: "none", "stroke-linejoin": "round" });
    q("circle", { cx: 0, cy: -25, r: 10, fill: "#ffd86b", stroke: o, "stroke-width": 3 }); }
  else if (dev === "group") { q("rect", { x: -50, y: -40, width: 100, height: 18, rx: 6, fill: "#dfe8ee", stroke: o, "stroke-width": 4 });
    q("ellipse", { cx: 0, cy: -6, rx: 52, ry: 22, fill: "#dfe8ee", stroke: o, "stroke-width": 4 }); q("rect", { x: -38, y: 8, width: 76, height: 26, rx: 10, fill: "#dfe8ee", stroke: o, "stroke-width": 4 });
    q("rect", { x: -46, y: 2, width: 92, height: 9, rx: 4, fill: "#ffd86b", stroke: o, "stroke-width": 2 }); }
  else if (dev === "pump") { q("rect", { x: -58, y: -24, width: 116, height: 48, rx: 12, fill: "#dfe8ee", stroke: o, "stroke-width": 4 });
    for (let k = 0; k < 7; k++) q("line", { x1: -42 + k * 14, x2: -42 + k * 14, y1: -16, y2: 16, stroke: "#f2a46b", "stroke-width": 5 });
    q("circle", { cx: 58, cy: -30, r: 11, fill: "#ffd86b", stroke: o, "stroke-width": 3 }); }
  else if (dev === "brewboiler") { q("rect", { x: -24, y: -44, width: 48, height: 88, rx: 24, fill: "#fff3e0", stroke: o, "stroke-width": 5 }); q("rect", { x: -18, y: -10, width: 36, height: 48, rx: 14, fill: "#ff9f5a", opacity: .8 }); }
  else if (dev === "water") { q("rect", { x: -40, y: -40, width: 80, height: 80, rx: 12, fill: "#e9f7ff", stroke: o, "stroke-width": 4 }); q("rect", { x: -34, y: -10, width: 68, height: 44, rx: 8, fill: "#9fd8ff" }); }
  else if (dev === "smart") { q("rect", { x: -64, y: -30, width: 128, height: 60, rx: 10, fill: "#1d2b33", stroke: o, "stroke-width": 4 });
    q("text", { x: 0, y: 6, "text-anchor": "middle", style: "font:700 17px Fredoka,system-ui;fill:#7fe0c8" }).textContent = "🌿 93 °C"; }
  else { q("rect", { x: -60, y: -40, width: 120, height: 78, rx: 16, fill: "#9ce9d6", stroke: o, "stroke-width": 4 }); q("rect", { x: -50, y: -30, width: 60, height: 50, rx: 8, fill: "#fff8f0", stroke: o, "stroke-width": 3 });
    q("rect", { x: 22, y: -18, width: 26, height: 30, rx: 6, fill: "#dfe8ee", stroke: o, "stroke-width": 3 }); }
  const t = m("text", { x: 0, y: 58, "text-anchor": "middle", style: "font:700 15px Fredoka,system-ui;fill:#4a2c2a" }); t.textContent = label.length > 24 ? label.slice(0, 23) + "…" : label;
  return g;
}
// swap the part right in the machine: drag the old one out to the bin, then the new one into its place
let swapping = null;
function fitPart(S, prm, o, dev) {
  closeModal();
  const curOpt = prm.opts.find(x => x.cur) || { label: "old part" };
  const hitEl = HITLIST.find(h => h.getAttribute("data-dev") === dev);
  let bb = { x: 600, y: 300, width: 200, height: 120 }; try { bb = hitEl.getBBox(); } catch (e) {}
  const slot = [bb.x + bb.width / 2, bb.y + bb.height / 2], BIN = [300, 712], BOX = [640, 712];
  const L = el("g", {}, FX);
  el("rect", { x: 0, y: VY, width: VW, height: VHH, fill: "#4a2c2a", opacity: .32, "pointer-events": "none" }, L);
  el("rect", { x: bb.x - 8, y: bb.y - 8, width: bb.width + 16, height: bb.height + 16, rx: 18, fill: "#fff", "fill-opacity": .18, stroke: "#7fe0c8", "stroke-width": 5, "stroke-dasharray": "12 8", class: "pulse", "pointer-events": "none" }, L);
  const binG = el("g", { transform: `translate(${BIN[0]} ${BIN[1]})`, "pointer-events": "none" }, L);
  el("path", { d: "M-70 -50 H70 L58 60 H-58 Z", fill: "#ffd1dc", stroke: OUT, "stroke-width": 5, "stroke-linejoin": "round" }, binG);
  el("rect", { x: -80, y: -62, width: 160, height: 16, rx: 6, fill: "#ff7aa2", stroke: OUT, "stroke-width": 4 }, binG);
  el("text", { x: 0, y: 14, "text-anchor": "middle", style: "font:700 18px Fredoka,system-ui;fill:#4a2c2a" }, binG).textContent = "🗑️ Parts bin";
  const boxG = el("g", { transform: `translate(${BOX[0]} ${BOX[1]})`, "pointer-events": "none" }, L);
  el("rect", { x: -100, y: -40, width: 200, height: 96, rx: 10, fill: "#f6c48f", stroke: OUT, "stroke-width": 5 }, boxG);
  el("path", { d: "M-100 -40 L-80 -66 H80 L100 -40", fill: "#e9a86e", stroke: OUT, "stroke-width": 5, "stroke-linejoin": "round" }, boxG);
  el("text", { x: 0, y: 34, "text-anchor": "middle", style: "font:700 17px Fredoka,system-ui;fill:#4a2c2a" }, boxG).textContent = "📦 New part";
  const mk = (label, at) => { const g = partIcon(dev, label, L); const ob = { g, x: at[0], y: at[1], set(nx, ny) { this.x = nx; this.y = ny; g.setAttribute("transform", `translate(${nx} ${ny})`); } }; ob.set(...at); return ob; };
  const oldP = mk(curOpt.label, slot);
  const newP = mk(o.label, [BOX[0], BOX[1] - 92]); newP.g.style.opacity = .45;
  swapping = { S, o, dev, L, oldP, newP, slot, BIN, BOX, step: 1 };
  const grab = (ob, kind) => ob.g.addEventListener("pointerdown", (e) => { if ((kind === "old" && swapping.step !== 1) || (kind === "new" && swapping.step !== 2)) return;
    e.preventDefault(); e.stopPropagation(); const [x, y] = toSvg(e); dragging = { obj: ob, kind: "part_" + kind, dx: ob.x - x, dy: ob.y - y, from: [ob.x, ob.y] }; $("m").setPointerCapture(e.pointerId); });
  grab(oldP, "old"); grab(newP, "new");
  swapAsk();
  // a cancel button and, at the end, the switch-on button
  const bar = document.createElement("div"); bar.id = "swapBar";
  bar.style.cssText = "position:absolute;right:12px;bottom:12px;z-index:6;display:flex;gap:8px";
  bar.innerHTML = `<button class="btn" id="swCancel">✕ Cancel</button><button class="btn pri" id="swOn" disabled>🔌 Switch on</button>`;
  $("cmp").appendChild(bar);
  $("swCancel").onclick = endSwap;
  $("swOn").onclick = () => { $("swOn").disabled = true; $("swOn").textContent = "Rebuilding the machine…"; send({ type: "swap", changes: o.ch }); };
}
function swapAsk() {
  const s = swapping; if (!s) return;
  if (s.step === 1) ask(`🔧 Step 1: drag the old <b>${s.S.name.toLowerCase()}</b> out of the machine into the parts bin`, s.slot[0], s.slot[1] - 70);
  else if (s.step === 2) ask(`📦 Step 2: drag the new part into the machine`, s.BOX[0], s.BOX[1] - 170);
  else ask(`🔌 Step 3: press <b>Switch on</b> (bottom right). The machine starts cold, so the morning begins again.`, s.slot[0], s.slot[1] - 70);
}
function swapDrop(d) {
  const s = swapping, at = [d.obj.x, d.obj.y];
  if (d.kind === "part_old" && near(at, s.BIN, 130)) { s.oldP.g.remove(); s.step = 2; s.newP.g.style.opacity = 1; swapAsk(); return true; }
  if (d.kind === "part_new" && near(at, s.slot, Math.max(110, 0.6 * Math.hypot(30, 30)))) { s.newP.set(...s.slot); s.step = 3; $("swOn").disabled = false; swapAsk(); return true; }
  d.obj.set(...d.from); return true;
}
function endSwap() { if (!swapping) return; swapping.L.remove(); const b = $("swapBar"); if (b) b.remove(); swapping = null; if (MODE === "free") updatePrompt(); else ask(null); }

// =====================================================================
// TIMELINE AND LIVE CHARTS
// =====================================================================
const spark = $("spark"), cur = $("cur"), track = $("track");
function sizeCanvas(c) { const r = c.getBoundingClientRect(), d = window.devicePixelRatio || 1;
  c.width = Math.max(1, r.width * d); c.height = Math.max(1, r.height * d); const g = c.getContext("2d"); g.setTransform(d, 0, 0, d, 0, 0); return [g, r.width, r.height]; }
function drawSpark() {
  const [g, W, H] = sizeCanvas(spark); g.clearRect(0, 0, W, H);
  const X = (t) => t / D.tend * W, Y = (T) => H - 6 - (T - 15) / 120 * (H - 12);
  D.at.forEach(a => { g.fillStyle = "rgba(126,200,255,.35)"; g.fillRect(X(a), 0, Math.max(3, X(D.shot)), H); });
  EV.forEach(e => { if (e.steam) { g.fillStyle = "rgba(255,209,220,.5)"; g.fillRect(X(e.steam[0]), 0, Math.max(2, X(e.steam[1] - e.steam[0])), H); } });
  g.fillStyle = "rgba(255,122,69,.45)"; for (let i = 0; i < N; i++) if (D.Qh[i] > 0) g.fillRect(X(D.t[i]), H - 5, Math.max(1, W / N + .5), 5);
  if (D.ready < D.tend) { g.strokeStyle = "#3fae8c"; g.lineWidth = 2; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(X(D.ready), 0); g.lineTo(X(D.ready), H); g.stroke(); g.setLineDash([]); }
  const line = (key, col) => { g.strokeStyle = col; g.lineWidth = 2.6; g.lineJoin = "round"; g.beginPath(); for (let i = 0; i < N; i++) { const x = X(D.t[i]), y = Y(D[key][i]); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); };
  line("Tb", "#ff5e6c"); line("Tg", "#f2a46b"); if (DUAL) line("Tbb", "#e0a800");
}
function drawCursor(t) {
  const [g, W, H] = cur._ctx || (cur._ctx = sizeCanvas(cur)); g.clearRect(0, 0, W, H);
  const x = t / D.tend * W; g.fillStyle = "rgba(255,122,162,.10)"; g.fillRect(0, 0, x, H);
  g.strokeStyle = OUT; g.lineWidth = 3; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke();
  g.fillStyle = "#ff7aa2"; g.strokeStyle = OUT; g.lineWidth = 2.5; g.beginPath(); g.arc(x, H / 2, 8, 0, Math.PI * 2); g.fill(); g.stroke();
}
const SHOTC = ["#3d9be0", "#e0a800", "#f2a46b", "#b48ead"];
const FONT = "12px Fredoka, 'Trebuchet MS', sans-serif";
const charts = ["c1", "c2", "c3", "c4"].map(id => ({ el: $(id), ctx: null }));
function prep(c) { if (!c.ctx) c.ctx = sizeCanvas(c.el); return c.ctx; }
new ResizeObserver(() => { charts.forEach(c => c.ctx = null); }).observe($("c1"));
function axes(g, W, H, Pd, xr, yr, xt, yt, xlab, ylab) {
  const X = (x) => Pd.l + (x - xr[0]) / (xr[1] - xr[0]) * (W - Pd.l - Pd.r);
  const Y = (y) => H - Pd.b - (y - yr[0]) / (yr[1] - yr[0]) * (H - Pd.t - Pd.b);
  g.clearRect(0, 0, W, H); g.font = FONT; g.lineWidth = 1; g.strokeStyle = "#f6e3d8"; g.fillStyle = "#8c6a5e";
  g.textAlign = "right"; g.textBaseline = "middle";
  yt.forEach(v => { g.beginPath(); g.moveTo(Pd.l, Y(v)); g.lineTo(W - Pd.r, Y(v)); g.stroke(); g.fillText(v, Pd.l - 6, Y(v)); });
  g.textAlign = "center"; g.textBaseline = "top"; xt.forEach(v => g.fillText(v, X(v), H - Pd.b + 5));
  g.strokeStyle = OUT; g.lineWidth = 2; g.beginPath(); g.moveTo(Pd.l, Pd.t); g.lineTo(Pd.l, H - Pd.b); g.lineTo(W - Pd.r, H - Pd.b); g.stroke();
  if (xlab) g.fillText(xlab, (Pd.l + W - Pd.r) / 2, H - 15);
  if (ylab) { g.save(); g.translate(11, (Pd.t + H - Pd.b) / 2); g.rotate(-Math.PI / 2); g.textBaseline = "middle"; g.fillText(ylab, 0, 0); g.restore(); }
  return [X, Y];
}
const idxAt = (t) => clamp(Math.floor(t / DT), 0, N - 1);
function line(g, X, Y, xs, ys, i1, col, w, dash) {
  g.strokeStyle = col; g.lineWidth = w; g.lineJoin = "round"; g.setLineDash(dash || []); g.beginPath(); let started = false;
  for (let i = 0; i <= i1; i++) { const y = ys(i); if (y === null) { started = false; continue; } const x = X(xs(i)), yy = Y(y); started ? g.lineTo(x, yy) : g.moveTo(x, yy); started = true; }
  g.stroke(); g.setLineDash([]);
}
function dot(g, x, y, col, r = 5) { g.fillStyle = col; g.strokeStyle = OUT; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); g.stroke(); }
const SHOTP = D.at.map(a => { const pts = []; for (let i = 0; i < N; i++) if (D.t[i] >= a && D.t[i] < a + D.shot && D.brew[i] >= 0) pts.push([D.t[i] - a, D.brew[i], D.Pb[i]]); return pts; });
const allB = SHOTP.flat().map(p => p[1]);
const B_LO = Math.floor(Math.min(88, ...allB)) - 1, B_HI = Math.ceil(Math.max(97, ...allB)) + 1;
const EMAX = Math.max(0.01, D.E[N - 1]) * 1.08, QMAX = Math.max(P.P + (DUAL ? P.bb_P : 0), P.trim ? P.pt : 0) * 1.1;
function shotChart(c, idx, lo, hi, band, unit, lgId, nowId, fmtv) {
  const [g, W, H] = prep(c), Pd = { l: 44, r: 14, t: 10, b: 40 };
  const yt = []; const st = (hi - lo) > 10 ? 3 : 2; for (let v = Math.ceil(lo / st) * st; v <= hi; v += st) yt.push(v);
  const [X, Y] = axes(g, W, H, Pd, [0, 27], [lo, hi], [0, 5, 10, 15, 20, 25], yt, "Time into shot (s)", unit);
  g.fillStyle = "rgba(127,224,200,.35)"; g.fillRect(Pd.l, Y(band[1]), W - Pd.l - Pd.r, Y(band[0]) - Y(band[1]));
  const lg = [], k = shotAt(T);
  SHOTP.forEach((pts, j) => { if (T < D.at[j] || !pts.length) { lg.push(`<span style="opacity:.45"><i style="--c:${SHOTC[j]}"></i>Shot ${j + 1}</span>`); return; }
    const upto = T - D.at[j], vis = pts.filter(p => p[0] <= upto);
    if (vis.length) { line(g, X, Y, (i) => vis[i][0], (i) => vis[i][idx], vis.length - 1, SHOTC[j], j === k ? 3.6 : 2.4);
      if (j === k) { const lp = vis[vis.length - 1]; dot(g, X(lp[0]), Y(lp[idx]), SHOTC[j], 6); } }
    const done = upto >= D.shot, mean = pts.reduce((a, p) => a + p[idx], 0) / pts.length;
    lg.push(`<span><i style="--c:${SHOTC[j]}"></i>Shot ${j + 1}${done ? ` · ${fmtv(idx === 2 ? SHOTS[j].bar : mean)}` : " · pouring…"}</span>`); });
  const lgh = lg.join(""); if ($(lgId)._h !== lgh) { $(lgId).innerHTML = lgh; $(lgId)._h = lgh; }
  const s = sample(T); $(nowId).textContent = k >= 0 ? `shot ${k + 1}: ${fmtv(idx === 1 ? s.brew : s.Pb)}` : (T < D.at[0] ? `first shot at ${fmt(D.at[0])}` : "");
}
function drawCharts(t) {
  const i1 = idxAt(t);
  drawFlow(t);
  { const [g, W, H] = prep(charts[0]), Pd = { l: 44, r: 14, t: 10, b: 40 };
    const [X, Y] = axes(g, W, H, Pd, [0, 45], [10, 135], [0, 5, 10, 15, 20, 25, 30, 35, 40, 45], [20, 40, 60, 80, 100, 120], "Time (min)", "°C");
    D.at.forEach(a => { g.fillStyle = "rgba(126,200,255,.35)"; g.fillRect(X(a / 60), Pd.t, Math.max(2, X((a + D.shot) / 60) - X(a / 60)), H - Pd.t - Pd.b); });
    const xs = (i) => D.t[i] / 60;
    line(g, X, Y, xs, (i) => D.Tb[i], i1, "#ff5e6c", 2.6);
    line(g, X, Y, xs, (i) => D.hx[i], i1, "#e0a800", 1.8, [4, 4]);
    line(g, X, Y, xs, (i) => D.Tg[i], i1, "#f2a46b", 2.8);
    g.fillStyle = "#3d9be0"; for (let i = 0; i <= i1; i++) if (D.brew[i] >= 0) { g.beginPath(); g.arc(X(xs(i)), Y(D.brew[i]), 2.6, 0, Math.PI * 2); g.fill(); }
    const s = sample(t); dot(g, X(t / 60), Y(s.Tb), "#ff5e6c"); dot(g, X(t / 60), Y(s.Tg), "#f2a46b");
    $("c1now").textContent = `boiler ${s.Tb.toFixed(1)}° · group ${s.Tg.toFixed(1)}°`; }
  shotChart(charts[1], 1, B_LO, B_HI, [92, 95], "°C", "c2lg", "c2now", (v) => v.toFixed(1) + " °C");
  shotChart(charts[2], 2, 0, 13, [8.5, 9.5], "bar", "c3lg", "c3now", (v) => v.toFixed(1) + " bar");
  { const [g, W, H] = prep(charts[3]), Pd = { l: 52, r: 46, t: 10, b: 40 };
    const step = QMAX > 1500 ? 500 : 250, yt = []; for (let v = 0; v <= QMAX; v += step) yt.push(v);
    const [X, Y] = axes(g, W, H, Pd, [0, 45], [0, QMAX], [0, 5, 10, 15, 20, 25, 30, 35, 40, 45], yt, "Time (min)", "W");
    g.fillStyle = "rgba(255,122,69,.35)"; g.strokeStyle = "#ff7a45"; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X(0), Y(0));
    for (let i = 0; i <= i1; i++) { const q = D.Qh[i] + D.Qhb[i]; g.lineTo(X(D.t[i] / 60), Y(q)); if (i < i1) g.lineTo(X(D.t[i + 1] / 60), Y(q)); }
    g.lineTo(X(D.t[i1] / 60), Y(0)); g.closePath(); g.fill(); g.stroke();
    const YE = (e) => H - Pd.b - e / EMAX * (H - Pd.t - Pd.b);
    g.fillStyle = "#8c6a5e"; g.textAlign = "left"; g.textBaseline = "middle";
    [0, .25, .5, .75, 1].forEach(f => g.fillText((EMAX * f).toFixed(2), W - Pd.r + 6, YE(EMAX * f)));
    g.strokeStyle = "#b48ead"; g.lineWidth = 2.8; g.beginPath();
    for (let i = 0; i <= i1; i++) { const x = X(D.t[i] / 60), y = YE(D.E[i]); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    dot(g, X(D.t[i1] / 60), YE(D.E[i1]), "#b48ead");
    $("c4now").textContent = `${D.Qh[i1] + D.Qhb[i1] > 0 ? Math.round(D.Qh[i1] + D.Qhb[i1]) + " W on" : "heater off"} · ${D.E[i1].toFixed(2)} kWh so far`; }
}
const FLOWMAX = Math.max(P.P + (P.trim ? P.pt : 0), 1200);
const LEDC = { stored: "#ffd86b", lost: "#ff9fb8", coffee: "#9a5a32", steam: "#bfe9ff" };
function drawFlow(t) {
  const i = clamp(Math.round(t / DT), 0, N - 1), s = sample(t);
  const pin = D.Qh[i] + D.Qt[i] + D.Qhb[i], pc = D.Pcof[i], pl = D.Ploss[i], ps = D.Pst[i], store = pin - pc - pl - ps;
  const w = (x) => x <= 0.5 ? 0 : 3 + 26 * Math.sqrt(Math.min(1, x / FLOWMAX));
  const box = (x, y, bw, bh, fill, t1, t2) => `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="14" fill="${fill}" stroke="${OUT}" stroke-width="3"/>
    <text x="${x + bw / 2}" y="${y + bh / 2 - 4}" text-anchor="middle" style="font:600 15px Fredoka,system-ui,sans-serif;fill:${OUT}">${t1}</text>
    <text x="${x + bw / 2}" y="${y + bh / 2 + 16}" text-anchor="middle" style="font:500 13.5px Fredoka,system-ui,sans-serif;fill:#8c6a5e">${t2}</text>`;
  const arrow = (x1, y1, x2, y2, ww, col) => ww <= 0 ? `<path d="M${x1} ${y1} L${x2} ${y2}" stroke="#ead8cc" stroke-width="3" stroke-dasharray="4 6" fill="none"/>`
    : `<path d="M${x1} ${y1} C${(x1 + x2) / 2} ${y1} ${(x1 + x2) / 2} ${y2} ${x2 - 14} ${y2}" stroke="${col}" stroke-width="${ww}" fill="none" stroke-linecap="round" opacity=".9"/>
       <path d="M${x2 - 16} ${y2 - ww / 2 - 6} L${x2} ${y2} L${x2 - 16} ${y2 + ww / 2 + 6} Z" fill="${col}" stroke="${OUT}" stroke-width="2"/>`;
  const Wt = (x) => `${Math.round(Math.abs(x))} W`;
  let svg = arrow(160, 115, 300, 115, w(pin), "#ff7a45") + arrow(480, 100, 640, 45, w(pc), "#9a5a32") + arrow(480, 115, 640, 120, w(pl), "#ff9fb8") + arrow(480, 130, 640, 195, w(ps), "#7ec8ff");
  svg += box(20, 85, 140, 60, "#ffe1a8", "⚡ Heaters", pin > 0.5 ? Wt(pin) + " in" : "off");
  svg += box(300, 70, 180, 90, css(mix(tc(s.Tb), [255, 255, 255], .45)), "🔥 Boiler + group", `${s.Tb.toFixed(0)} °C / ${s.Tg.toFixed(0)} °C`);
  svg += `<text x="390" y="186" text-anchor="middle" style="font:600 13.5px Fredoka,system-ui,sans-serif;fill:${store >= 0 ? "#3fae8c" : "#e0577f"}">${store >= 0 ? "📦 storing " + Wt(store) : "📤 releasing " + Wt(store)}</text>`;
  svg += box(640, 15, 230, 60, pc > 0.5 ? "#f3d9c4" : "#fff", "☕ Into the cup", pc > 0.5 ? Wt(pc) : "nothing pouring");
  svg += box(640, 90, 230, 60, "#ffe0e8", "🏠 Lost to the room", Wt(pl) + (P.ins === "none" ? " · no insulation" : ""));
  svg += box(640, 165, 230, 60, ps > 0.5 ? "#dff3ff" : "#fff", "☁️ Steam into the milk", ps > 0.5 ? Wt(ps) : "not steaming");
  $("flowSvg").innerHTML = svg;
  const Ein = D.Ein[i], lost = D.Eloss[i], cof = D.Ecof[i], stm = D.Est[i], stored = Math.max(0, Ein - lost - cof - stm);
  const tot = Math.max(1, stored + lost + cof + stm), pct = (x) => (100 * x / tot).toFixed(1) + "%";
  $("ledger").innerHTML = [["stored", stored], ["lost", lost], ["coffee", cof], ["steam", stm]].map(([k, v]) => `<div style="width:${pct(v)};background:${LEDC[k]}"></div>`).join("");
  $("ltext").innerHTML = `<b>Since switch-on:</b> ${Ein.toFixed(0)} kJ of electricity in = <span style="color:#b8860b">${stored.toFixed(0)} kJ stored</span> in the hot water and metal
    + <span style="color:#e0577f">${lost.toFixed(0)} kJ lost</span> to the room + <span style="color:#7a4426">${cof.toFixed(0)} kJ</span> into the cups
    + <span style="color:#3d9be0">${stm.toFixed(0)} kJ</span> into the milk. Energy is conserved.`;
}

// =====================================================================
// PLAYBACK
// =====================================================================
const playBtn = $("play");
function setPlayBtn() { const on = MODE === "free" ? G.running : playing; playBtn.textContent = on ? "❚❚" : "▶"; playBtn.setAttribute("aria-label", on ? "Pause" : "Play"); }
let playing = false, last = 0;
function frame(now) {
  const dt = last ? Math.min(.1, (now - last) / 1000) : 0; last = now;
  if (MODE === "free") { if (G.running) { if (["warm", "replay"].includes(G.state)) G.rate = +$("speed").value; gameStep(dt); } }
  else if (playing) { let rate = +$("speed").value; if (shotAt(T) >= 0 || steamAt(T) >= 0) rate = Math.min(rate, 6);
    T += rate * dt; if (T >= D.tend) { T = D.tend; playing = false; setPlayBtn(); } }
  draw(T, dt); if (MODE === "free" && G.state !== "replay") updatePromptPos(); requestAnimationFrame(frame);
}
function updatePromptPos() { if (swapping) return; if (!frame._n || performance.now() - frame._n > 400) { frame._n = performance.now(); if (!prompt.classList.contains("hide")) updatePrompt(); } }
playBtn.onclick = () => {
  if (MODE === "free") {
    if (G.state === "intro") { G.running = true; setState("warm"); }
    else if (["warm", "replay", "shot", "hw", "steaming", "steam_wait"].includes(G.state)) { G.running = !G.running; }
    else { prompt.animate([{ transform: "translate(-50%,-100%) scale(1)" }, { transform: "translate(-50%,-100%) scale(1.12)" }, { transform: "translate(-50%,-100%) scale(1)" }], 400); }
    if (G.state === "replay" && T >= D.tend - 1) T = 0;
    setPlayBtn(); return; }
  if (T >= D.tend - 1) T = 0; playing = !playing; setPlayBtn();
};
document.addEventListener("keydown", (e) => { if (e.code === "Space" && e.target === document.body) { e.preventDefault(); playBtn.click(); } });
let scrub = false;
const seek = (e) => { const r = track.getBoundingClientRect(); T = clamp((e.clientX - r.left) / r.width, 0, 1) * D.tend; };
track.addEventListener("pointerdown", (e) => { if (MODE === "free" && G.state !== "replay") return; scrub = true; track.setPointerCapture(e.pointerId); seek(e); });
track.addEventListener("pointermove", (e) => { if (scrub) seek(e); });
track.addEventListener("pointerup", () => { scrub = false; });
function setMode(m) {
  thermal = m !== "N"; glass = m === "G";
  ["T", "N", "G"].forEach(x => $("m" + x).classList.toggle("on", x === m));
  $("legLab").textContent = { T: "Colours show temperature", N: "Natural colours", G: "Glass view: see-through body · colours show temperature" }[m];
  bodyRect.setAttribute("fill", glass ? "rgba(214,240,255,.38)" : "url(#bodyG)"); panelRect.setAttribute("fill-opacity", glass ? .15 : .86);
  rBody.setAttribute("opacity", glass ? .35 : 1); rPanel.setAttribute("fill-opacity", glass ? .35 : .92);
  draw(T, 0);
}
$("mT").onclick = () => setMode("T"); $("mN").onclick = () => setMode("N"); $("mG").onclick = () => setMode("G");
new ResizeObserver(() => { cur._ctx = null; drawSpark(); setSplit(split); if (MODE === "free") updatePrompt(); }).observe(track);
// tell the page how tall we are
const postH = () => parent.postMessage({ kind: "h", h: Math.ceil(document.querySelector(".wrap").getBoundingClientRect().height) + 12 }, "*");
new ResizeObserver(postH).observe(document.querySelector(".wrap")); setTimeout(postH, 200); setTimeout(postH, 1500);
if (D.hideCharts) $("chartsBox").style.display = "none";
// start
if (MODE === "free") { STACK.forEach(c => c.hide(false)); CUP.hide(true); renderOrders(); setState("intro"); if (D.autostart) $("auto").click(); }
drawSpark(); draw(T, 0); setPlayBtn(); requestAnimationFrame(frame);
}
