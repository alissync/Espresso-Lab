
// =====================================================================
// MOVABLE THINGS: cups and the milk jug (a cute copy and a real copy move together)
// =====================================================================
function cupShape(par, real, face) {
  const g = el("g", {}, par), o = real ? "#2b2f32" : OUT;
  if (real) {
    el("path", { d: "M40 -48 q26 0 22 20 q-4 13 -24 9", stroke: "url(#r-ceramic)", "stroke-width": 6, fill: "none", "stroke-linecap": "round", opacity: .9 }, g);
    el("path", { d: "M-42 -60 L42 -60 Q39 -8 15 -2 L-15 -2 Q-39 -8 -42 -60 Z", fill: "url(#r-glass)", stroke: "#9fb3c0", "stroke-width": 1.5 }, g);
  } else {
    el("path", { d: "M38 -48 q30 0 26 22 q-4 16 -28 12", stroke: OUT, "stroke-width": 13, fill: "none", "stroke-linecap": "round" }, g);
    el("path", { d: "M38 -48 q30 0 26 22 q-4 16 -28 12", stroke: "#fff", "stroke-width": 6, fill: "none", "stroke-linecap": "round" }, g);
    el("path", { d: "M-42 -60 L42 -60 Q39 -8 15 -2 L-15 -2 Q-39 -8 -42 -60 Z", fill: "#fff", "fill-opacity": .55, stroke: o, "stroke-width": 5, "stroke-linejoin": "round" }, g);
  }
  const inner = el("g", { "clip-path": "url(#cupIn)" }, g);
  const cof = el("rect", { x: -44, y: 0, width: 88, height: 0, fill: real ? "url(#r-crema)" : "url(#coffeeG)" }, inner);
  const mlk = el("rect", { x: -44, y: 0, width: 88, height: 0, fill: "#fffaf0", opacity: .95 }, inner);
  const art = el("path", { d: "M0 -50 C-14 -66 -32 -52 0 -34 C32 -52 14 -66 0 -50 Z", fill: "#fffaf0", stroke: "#c98a55", "stroke-width": 1.5, opacity: 0 }, g);
  el("ellipse", { cx: 0, cy: -60, rx: 42, ry: 6, fill: "none", stroke: real ? "#e8eef2" : o, "stroke-width": real ? 2 : 4 }, g);
  let fc = null;
  if (face && !real) { fc = el("g", {}, g);
    el("circle", { cx: -14, cy: -24, r: 3.8, fill: OUT }, fc); el("circle", { cx: 14, cy: -24, r: 3.8, fill: OUT }, fc);
    el("ellipse", { cx: -23, cy: -17, rx: 6, ry: 3.5, fill: "#ff9fb8" }, fc); el("ellipse", { cx: 23, cy: -17, rx: 6, ry: 3.5, fill: "#ff9fb8" }, fc);
    el("path", { d: "M-6 -17 q6 6 12 0", fill: "none", stroke: OUT, "stroke-width": 3, "stroke-linecap": "round" }, fc); }
  const stm = el("g", { opacity: 0, fill: "none", stroke: real ? "#d9d2cc" : "#c9b8ae", "stroke-width": real ? 2.5 : 4, "stroke-linecap": "round" }, g);
  el("path", { class: "swirl", d: "M-14 -66 q-8 -10 0 -20 t0 -20" }, stm); el("path", { class: "swirl", d: "M14 -66 q8 -10 0 -20 t0 -20", style: "animation-delay:-1s" }, stm);
  return { g, cof, mlk, art, stm, fc };
}
function jugShape(par, real) {
  const g = el("g", {}, par), o = real ? "#2c3134" : OUT;
  el("path", { d: "M-40 -86 L40 -86 L54 -98 L46 -78 L33 -8 Q32 -2 26 -2 L-26 -2 Q-32 -2 -33 -8 Z", fill: real ? "url(#r-ss)" : "url(#metalH)", "fill-opacity": real ? .45 : .45, stroke: o, "stroke-width": real ? 1.8 : 5, "stroke-linejoin": "round" }, g);
  el("path", { d: "M-38 -70 q-24 4 -22 28 q2 16 18 18", stroke: o, "stroke-width": real ? 6 : 10, fill: "none", "stroke-linecap": "round" }, g);
  if (!real) el("path", { d: "M-38 -70 q-24 4 -22 28 q2 16 18 18", stroke: "#dfe8ee", "stroke-width": 4, fill: "none", "stroke-linecap": "round" }, g);
  const inner = el("g", { "clip-path": "url(#jugIn)" }, g);
  const milk = el("rect", { x: -40, y: 0, width: 80, height: 0, fill: "#fffdf6", opacity: .95 }, inner);
  const foam = el("rect", { x: -40, y: 0, width: 80, height: 0, fill: "#ffffff" }, inner);
  const bub = el("g", { opacity: 0 }, inner);
  for (let i = 0; i < 9; i++) { const c = el("circle", { cx: -28 + i * 7, cy: -10, r: 2 + (i % 3), fill: "#fff", stroke: real ? "#d8d2c8" : OUT, "stroke-width": 1, class: "bub" }, bub);
    c.style.setProperty("--h", "-50px"); c.style.setProperty("--d", (0.8 + (i % 4) * .3) + "s"); c.style.setProperty("--dl", (-i * .17) + "s"); }
  if (!real) el("path", { d: "M-30 -64 L-27 -14", stroke: "#fff", "stroke-width": 5, "stroke-linecap": "round", opacity: .8 }, g);
  return { g, milk, foam, bub };
}
function pair(make, x, y) {
  const c = make(OC, false), r = make(OR, true), o = { c, r, x, y };
  o.set = (nx, ny) => { o.x = nx; o.y = ny; c.g.setAttribute("transform", `translate(${nx} ${ny})`); r.g.setAttribute("transform", `translate(${nx} ${ny})`); };
  o.hide = (v) => { c.g.style.display = r.g.style.display = v ? "none" : ""; };
  o.set(x, y); return o;
}
// stack of cups peeking in from the left edge
const STACK = [];
for (let i = 0; i < 4; i++) STACK.push(pair((p, r) => cupShape(p, r, false), ST.stack[0], ST.stack[1] - i * 16));
const CUP = pair((p, r) => cupShape(p, r, true), ST.group[0], ST.group[1]);
const JUG = pair((p, r) => jugShape(p, r), ST.jugHome[0], ST.jugHome[1]);
function cupFill(coffee, water, milk, art, steam, mood) {
  for (const s of [CUP.c, CUP.r]) {
    const hc = coffee * 26 + water * 26, hm = milk * 24;
    s.cof.setAttribute("y", -2 - hc); s.cof.setAttribute("height", hc + 2);
    s.cof.setAttribute("opacity", water > 0 ? .78 : 1);
    s.mlk.setAttribute("y", -2 - hc - hm); s.mlk.setAttribute("height", hm);
    s.art.setAttribute("opacity", art ? 1 : 0); s.art.setAttribute("transform", `translate(0 ${Math.min(0, 6 - hc - hm + 34)}) scale(1 .6)`);
    s.stm.setAttribute("opacity", steam ? 1 : 0);
  }
}
function jugFill(level, foam, color, steaming) {
  for (const s of [JUG.c, JUG.r]) {
    const h = level * 62, f = foam * 16;
    s.milk.setAttribute("y", -3 - h); s.milk.setAttribute("height", h); s.milk.setAttribute("fill", color || "#fffdf6");
    s.foam.setAttribute("y", -3 - h - f); s.foam.setAttribute("height", f);
    s.bub.setAttribute("opacity", steaming ? 1 : 0);
  }
}
cupFill(0, 0, 0, false, false); jugFill(0, 0, null, false);

// =====================================================================
// LABELS (outside the machine, with leader lines, so they never cover a part)
// =====================================================================
const RMATN = (k) => RMAT[k][0][0].toUpperCase() + RMAT[k][0].slice(1);
const LABELS = [];
function label(cute, real, anchor, slot) { LABELS.push({ cute, real, anchor, slot }); }
const tubeMid = tubeL.length ? B(...tubeL[Math.floor(tubeL.length / 2)]) : B(400, 300);
label("Controller", { th: "Bimetal thermostat", ps: "Pressurestat", pid: "PID controller" }[P.ctrl], [287, 152], [88, 130]);
if (P.ins !== "none") label("Insulation", { wool: `Ceramic wool ${P.it} mm`, aer: `Aerogel ${P.it} mm`, vac: "Vacuum jacket" }[P.ins], B(110 - insW / 2 - 2, 275), [88, 205]);
label("Heater", `Heating element\n${Math.round(P.P)} W`, B(160, hyL), [88, 280]);
label("Cold water in", "Cold-water line", R_COLD[Math.min(3, R_COLD.length - 1)], [88, 355]);
label("Water tank", "Water reservoir", [TANK.x + 16, TANK.y + 70], [88, 430]);
label(P.pump === "rotary" ? "Rotary pump" : "Pump", `${P.pump === "rotary" ? "Rotary" : "Vibratory"} pump\nOPV ${(+P.opv).toFixed(1)} bar`, [PUMP.x + 40, PUMP.y + 28], [88, 515]);
label(SINGLE ? "Boiler" : "Steam boiler", `${RMATN(P.bm)} ${SINGLE ? "" : "steam "}boiler ${(+P.bv).toFixed(1)} L`, B(410, 152), [430, 62]);
if (HX) label("Heat exchanger", `${RMATN(P.mat)} HX tube Ø${Math.round(P.d)} mm`, tubeMid, [650, 62]);
if (DUAL) label("Brew boiler", `Brew boiler ${(+P.bb_v).toFixed(2)} L`, [BB.x + 35, BB.y + 4], [800, 62]);
if (R_RET) label("Thermosiphon", "Thermosiphon pipes", [R_RET[1][0], 130], [975, 62]);
label("Steam valve", "Steam valve", [WAND_X, WAND_TOP + 10], [1140, 62]);
label("Boiler gauge", "Boiler gauge", [GA[0] + 44, GA[1]], [1410, 172]);
label("Brew gauge", "Brew gauge", [GB[0] + 44, GB[1] + 10], [1410, 244]);
label("Group head", `${SINGLE ? "Brass" : "E61"} group ${(+P.gm).toFixed(1)} kg`, GP(1036, 300), [1410, 330]);
label("Portafilter", "Portafilter\n+ coffee puck", GP(1150, 412), [1410, 430]);
label("Drip tray", "Drip tray", [1240, 604], [1410, 532]);
if (P.screen) label("Smart screen", "Touch display", [SCR.x + SCR.w / 2, SCR.y + SCR.h], [700, 778]);
label("Hot-water tap", "Hot-water tap", [TAP[0] - 12, TAP[1]], [870, 778]);
label("Steam wand", "Steam wand", [WAND_X, 470], [1050, 778]);
label("Milk jug", "Milk pitcher", [ST.jugHome[0] + 30, ST.jugHome[1] - 40], [1210, 778]);
label("Cup", "Glass cup", [ST.group[0] + 40, ST.group[1] - 30], [1350, 778]);
const LABC = ["#ffd86b", "#bfe9ff", "#ffb3c6", "#b8f0dc", "#e3d9ff", "#ffd0a8"];
function drawLabels() {
  LC.innerHTML = ""; LR.innerHTML = "";
  LABELS.forEach((L, i) => {
    for (const real of [false, true]) {
      const par = real ? LR : LC, txt = real ? L.real : L.cute, lines = txt.split("\n");
      const g = el("g", { "pointer-events": "none" }, par);
      const fs = real ? 16.5 : 18;
      const tx = el("text", { "text-anchor": "middle", style: real ? `font:700 ${fs}px system-ui,-apple-system,'Segoe UI',sans-serif;fill:#1a1410` : `font:700 ${fs}px Fredoka,system-ui,sans-serif;fill:${OUT}` }, g);
      lines.forEach((ln, k) => { const ts = el("tspan", { x: 0, dy: k ? fs * 1.15 : 0 }, tx); ts.textContent = ln; });
      let w = 0; try { w = Math.max(...[...tx.querySelectorAll("tspan")].map(t => t.getComputedTextLength())); } catch (e) {}
      if (!w) w = Math.max(...lines.map(s => s.length)) * fs * .55;
      w += 22; const h = fs * 1.15 * lines.length + 12;
      let [sx, sy] = L.slot; sx = clamp(sx, w / 2 + 4, VW - w / 2 - 4); if (sy < 70) sy = 22;
      const [ax, ay] = L.anchor;
      let ex, ey;
      if (Math.abs(ax - sx) > w / 2 + 10 && Math.abs(ay - sy) < 140) { ex = ax > sx ? sx + w / 2 : sx - w / 2; ey = clamp(ay, sy - h / 2 + 8, sy + h / 2 - 8); }
      else { ex = clamp(ax, sx - w / 2 + 12, sx + w / 2 - 12); ey = ay > sy ? sy + h / 2 : sy - h / 2; }
      const lc = real ? "#1a1410" : OUT;
      el("line", { x1: ex, y1: ey, x2: ax, y2: ay, stroke: real ? "#fff" : "#fff", "stroke-width": 6, "stroke-linecap": "round", opacity: .75 }, g);
      el("line", { x1: ex, y1: ey, x2: ax, y2: ay, stroke: real ? "#e0a800" : lc, "stroke-width": 2.6, "stroke-linecap": "round", "stroke-dasharray": real ? "" : "1 0" }, g);
      el("circle", { cx: ax, cy: ay, r: 6, fill: real ? "#ffd86b" : LABC[i % LABC.length], stroke: lc, "stroke-width": 2.5 }, g);
      el("rect", { x: sx - w / 2, y: sy - h / 2, width: w, height: h, rx: real ? 8 : h / 2 > 20 ? 16 : h / 2, fill: real ? "#ffd86b" : LABC[i % LABC.length],
        stroke: lc, "stroke-width": real ? 2.4 : 3.5 }, g);
      g.appendChild(tx);
      tx.setAttribute("transform", `translate(${sx} ${sy - h / 2 + fs + 3})`);
    }
  });
}
let labelsOn = true;
drawLabels(); if (document.fonts) document.fonts.ready.then(drawLabels);
$("labs").onclick = () => { labelsOn = !labelsOn; LC.style.display = LR.style.display = labelsOn ? "" : "none"; $("labs").classList.toggle("on", labelsOn); };
LC.setAttribute("clip-path", "url(#cuteClip)");

// =====================================================================
// CLICKABLE PARTS (open the swap panel, or inspect them in a challenge)
// =====================================================================
const HITLIST = [];
function hit(dev, shape, attrs) { if (!D.swap || !D.swap[dev]) return; const e = el(shape, Object.assign({ class: "hit", "data-dev": dev }, attrs), HITS);
  const t = el("title", {}, e); t.textContent = (MODE === "challenge" ? "Inspect: " : "Change: ") + D.swap[dev].name; HITLIST.push(e); return e; }
{ const [bx0, by0] = B(110, 150), [bx1, by1] = B(710, 400);
  hit("boiler", "rect", { x: bx0 - insW, y: by0 - insW, width: bx1 - bx0 + 2 * insW, height: by1 - by0 + 2 * insW, rx: 120 * BT.s });
  const [hx0, hy0] = B(140, hyL - 16), [hx1, hy1] = B(690, hyL + 16);
  hit("heater", "rect", { x: hx0, y: hy0, width: hx1 - hx0, height: hy1 - hy0, rx: 10 });
  if (HX) hit("hx", "path", { d: pd(tubeL.map(p => B(p[0], p[1]))), fill: "none", "stroke-width": 28, "stroke-linejoin": "round", style: "fill:none" }); }
hit("controller", "rect", { x: 208, y: 108, width: 158, height: 48, rx: 14 });
hit("water", "rect", { x: TANK.x - 4, y: TANK.y - 14, width: TANK.w + 8, height: TANK.h + 18, rx: 14 });
hit("pump", "rect", { x: PUMP.x - 4, y: PUMP.y - 20, width: PUMP.w + 30, height: PUMP.h + 24, rx: 12 });
if (R_RET) hit("loop", "path", { d: pd(R_RET), "stroke-width": 26, style: "fill:none" });
hit("group", "rect", { x: GP(868, 230)[0], y: GP(868, 230)[1], width: 175, height: 225, rx: 26 });
if (DUAL) hit("brewboiler", "rect", { x: BB.x - 6, y: BB.y - 6, width: BB.w + 12, height: BB.h + 12, rx: 38 });
hit("machine", "rect", { x: 976, y: 86, width: 128, height: 31, rx: 14 });
if (P.screen) hit("smart", "rect", { x: SCR.x - 4, y: SCR.y - 4, width: SCR.w + 8, height: SCR.h + 8, rx: 14 });
else { const g = el("g", {}, CU); el("rect", { x: SCR.x, y: SCR.y, width: SCR.w, height: SCR.h, rx: 12, fill: "none", stroke: "#c9a99a", "stroke-width": 3, "stroke-dasharray": "6 6" }, g);
  el("text", { x: SCR.x + SCR.w / 2, y: SCR.y + 39, "text-anchor": "middle", class: "lab", style: "font-size:14px;fill:#a7867a" }, g).textContent = "🌿 smart features";
  hit("smart", "rect", { x: SCR.x - 4, y: SCR.y - 4, width: SCR.w + 8, height: SCR.h + 8, rx: 14 }); }
HITS.addEventListener("click", (e) => { const dev = e.target.getAttribute && e.target.getAttribute("data-dev"); if (!dev || dragging || swapping) return;
  if (MODE === "challenge") { e.target.classList.add("inspected"); inspect(dev, e.target); }
  else openSwap(dev); });
function toast(msg) { const tp = $("tip"); tp.textContent = msg; tp.style.background = "#fffbe8"; clearTimeout(toast._t);
  toast._t = setTimeout(() => { tp.textContent = MODE === "challenge" ? "🔎 Click a part to inspect it" : "🔧 Click any part of the machine to swap it"; tp.style.background = ""; }, 4000); }
if (MODE === "challenge") $("tip").textContent = "🔎 Click a part to inspect it";
if (MODE === "plain") $("tip").style.display = "none";

// action spots (above everything): lever, steam knob, hot-water tap, jug
const ACT = {};
function act(id, cx, cy, r, title) { const c = el("circle", { cx, cy, r, fill: "transparent", class: "clk", "pointer-events": "all" }, FX); const t = el("title", {}, c); t.textContent = title; ACT[id] = c; return c; }
act("lever", ...GP(1040, 200), 30, "Pull the lever to brew");
act("knob", WAND_X, WAND_TOP + 22, 26, "Open or close the steam valve");
act("tap", TAP[0] - 26, 448, 20, "Open the hot-water tap");
const ring = el("circle", { cx: 0, cy: 0, r: 34, fill: "none", stroke: "#ff7aa2", "stroke-width": 5, "stroke-dasharray": "8 6", class: "pulse", "pointer-events": "none" }, FX);
ring.style.display = "none";
const thermo = el("g", { opacity: 0, "pointer-events": "none" }, FX);
el("rect", { x: -54, y: -22, width: 108, height: 40, rx: 12, fill: "#fff", stroke: OUT, "stroke-width": 3 }, thermo);
const thermoT = el("text", { x: 0, y: 6, "text-anchor": "middle", style: "font:700 18px Fredoka,system-ui;fill:#4a2c2a" }, thermo);

// challenge mode: a reading card pops up next to the part you clicked
function inspect(dev, target) {
  let box = $("insp"); if (!box) { box = document.createElement("div"); box.id = "insp"; $("cmp").appendChild(box); }
  const items = (D.readings || {})[dev] || [], name = D.swap[dev] ? D.swap[dev].name : dev;
  box.innerHTML = `<button class="x" id="inspX" style="width:28px;height:28px;top:6px;right:6px">✕</button><b>🔎 ${D.swap[dev] ? D.swap[dev].icon : ""} ${name}</b>` +
    (items.length ? items.map(r => `<div class="ir">${items.length > 1 ? `<b>${r.title}.</b> ` : ""}${r.text}</div>`).join("") : `<div class="ir">Nothing unusual to measure here.</div>`);
  const r = target.getBoundingClientRect(), c = $("cmp").getBoundingClientRect();
  box.style.display = "block";
  const bw = box.offsetWidth, bh = box.offsetHeight;
  let x = r.right - c.left + 12; if (x + bw > c.width - 8) x = r.left - c.left - bw - 12; x = clamp(x, 8, c.width - bw - 8);
  box.style.left = x + "px"; box.style.top = clamp(r.top - c.top + r.height / 2 - bh / 2, 50, c.height - bh - 8) + "px";
  $("inspX").onclick = () => { box.style.display = "none"; };
}
