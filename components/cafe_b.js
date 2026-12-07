
// =====================================================================
// CUTE MACHINE (left of the slider)
// =====================================================================
el("rect", { y: VY, width: VW, height: VHH, fill: "url(#dots)" }, CU);
{ const g = el("g", {}, CU);
  for (let i = 0; i < 25; i++) { const x = i * 60, c = i % 2 ? "#fff6ee" : "#ff8fa3";
    el("path", { d: `M${x} -64 H${x + 60} V40 A30 20 0 0 1 ${x} 40 Z`, fill: c, stroke: OUT, "stroke-width": 4, "stroke-linejoin": "round" }, g); } }
el("rect", { x: 0, y: 620, width: VW, height: 18, fill: "#f6c48f", stroke: OUT, "stroke-width": 5 }, CU);
el("rect", { x: 0, y: 638, width: VW, height: 170, fill: "#e9a86e", stroke: OUT, "stroke-width": 5 }, CU);
el("path", { d: "M0 690 H1480 M0 745 H1480", stroke: "#c98650", "stroke-width": 3 }, CU);
// machine body
el("rect", { x: 230, y: 610, width: 80, height: 18, rx: 8, fill: OUT }, CU); el("rect", { x: 1200, y: 610, width: 80, height: 18, rx: 8, fill: OUT }, CU);
const bodyRect = el("rect", { x: 180, y: 84, width: 1160, height: 530, rx: 44, fill: "url(#bodyG)", stroke: OUT, "stroke-width": 6, filter: "url(#flat)" }, CU);
el("ellipse", { cx: 330, cy: 98, rx: 120, ry: 9, fill: "#fff", opacity: .45 }, CU);
const panelRect = el("rect", { x: 196, y: 100, width: 734, height: 500, rx: 30, fill: "#fff8f0", "fill-opacity": .86, stroke: OUT, "stroke-width": 5 }, CU);
el("rect", { x: 208, y: 112, width: 710, height: 476, rx: 24, fill: "none", stroke: "#ffc2d3", "stroke-width": 3, "stroke-dasharray": "2 10", "stroke-linecap": "round" }, CU);
{ const nm = { hx: "HX machine", single: "Single boiler", dual: "Dual boiler" }[ARCH];
  el("rect", { x: 980, y: 89, width: 120, height: 25, rx: 12, fill: "#fff", stroke: OUT, "stroke-width": 3 }, CU);
  el("text", { x: 1040, y: 107, "text-anchor": "middle", class: "lab", style: "font-size:13.5px;font-weight:700" }, CU).textContent = "☕ " + nm; }

// translucent pipe with a water core and moving flow marks
function pipe(par, pts, id, w = 14, real = false) {
  const d = pd(pts);
  if (real) {
    el("path", { d, stroke: "#000", "stroke-opacity": .3, "stroke-width": w + 4, fill: "none", "stroke-linejoin": "round", filter: "url(#r-blur)", transform: "translate(0,4)" }, par);
    el("path", { d, stroke: "#5e2d12", "stroke-width": w + 2, fill: "none", "stroke-linejoin": "round" }, par);
    el("path", { d, stroke: "url(#r-glass)", "stroke-width": w - 1, fill: "none", "stroke-linejoin": "round" }, par);
    el("path", { d, stroke: "#dff1fb", "stroke-opacity": .5, "stroke-width": w - 1, fill: "none", "stroke-linejoin": "round" }, par);
  } else {
    el("path", { d, stroke: OUT, "stroke-width": w + 8, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, par);
    el("path", { d, stroke: "#eef6fa", "stroke-width": w, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, par);
  }
  el("path", { id, d, stroke: "#9fd3ee", "stroke-width": w * .58, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, par);
  el("path", { id: id + "F", d, stroke: "#fff", "stroke-opacity": 0, "stroke-width": Math.max(2, w * .3), fill: "none", "stroke-dasharray": "2 14", "stroke-linecap": "round", "stroke-linejoin": "round" }, par);
  if (real) { el("path", { d, stroke: "#f6c39d", "stroke-opacity": .7, "stroke-width": Math.max(1.4, w * .16), fill: "none", "stroke-linejoin": "round", transform: `translate(${-w * .12},${-w * .22})` }, par);
    pts.slice(1, -1).forEach(p => el("rect", { x: p[0] - w * .75, y: p[1] - w * .75, width: w * 1.5, height: w * 1.5, rx: 3, fill: "url(#r-chromeV)", stroke: "#2b2f32", "stroke-width": 1, opacity: .85 }, par)); }
}

// water tank and pump (both see-through)
function tankPump(par, real) {
  const g = el("g", {}, par), o = real ? "#2b2f32" : OUT;
  el("rect", { x: TANK.x, y: TANK.y, width: TANK.w, height: TANK.h, rx: real ? 6 : 14, fill: real ? "url(#r-glass)" : "#e9f7ff", "fill-opacity": real ? 1 : .55, stroke: o, "stroke-width": real ? 2 : 4 }, g);
  el("rect", { id: (real ? "r" : "") + "tankW", x: TANK.x + 4, y: TANK.y + 30, width: TANK.w - 8, height: TANK.h - 34, rx: real ? 3 : 10, fill: real ? "#7fb6d3" : "#9fd8ff", opacity: real ? .55 : .75 }, g);
  if (!real) el("path", { d: `M${TANK.x + 8} ${TANK.y + 30} q10 -5 20 0 t20 0 t20 0 t20 0 t20 0`, stroke: OUT, "stroke-width": 2.5, fill: "none" }, g);
  el("rect", { x: TANK.x + 40, y: TANK.y - 10, width: 40, height: 12, rx: 4, fill: real ? "#1c1f21" : "#ff7aa2", stroke: o, "stroke-width": real ? 1 : 3 }, g);
  el("path", { d: `M${TANK.x + TANK.w} ${PUMP.y + 30} H${PUMP.x}`, stroke: o, "stroke-width": real ? 7 : 10, "stroke-linecap": "round" }, g);
  el("path", { id: (real ? "r" : "") + "suck", d: `M${TANK.x + TANK.w} ${PUMP.y + 30} H${PUMP.x}`, stroke: "#9fd3ee", "stroke-width": real ? 4 : 5, "stroke-dasharray": "2 8", "stroke-linecap": "round" }, g);
  // pump body: vibratory = coil + piston, rotary = motor + vanes
  if (P.pump === "rotary") {
    el("rect", { x: PUMP.x, y: PUMP.y, width: PUMP.w, height: PUMP.h, rx: real ? 6 : 12, fill: real ? "#20252a" : "#cfe0ea", "fill-opacity": .75, stroke: o, "stroke-width": real ? 2 : 4 }, g);
    const rot = el("g", { id: (real ? "r" : "") + "rotor", transform: `rotate(0 ${PUMP.x + 41} ${PUMP.y + 28})` }, g);
    for (let k = 0; k < 6; k++) el("path", { d: `M${PUMP.x + 41} ${PUMP.y + 28} l0 -20`, stroke: real ? "#c9d2d8" : OUT, "stroke-width": 4, "stroke-linecap": "round", transform: `rotate(${k * 60} ${PUMP.x + 41} ${PUMP.y + 28})` }, rot);
    el("circle", { cx: PUMP.x + 41, cy: PUMP.y + 28, r: 6, fill: real ? "#8d949a" : "#ffd86b", stroke: o, "stroke-width": 2 }, g);
  } else {
    el("rect", { x: PUMP.x, y: PUMP.y + 8, width: PUMP.w, height: PUMP.h - 16, rx: real ? 5 : 10, fill: real ? "#1d2125" : "#dfe8ee", "fill-opacity": .8, stroke: o, "stroke-width": real ? 2 : 4 }, g);
    for (let k = 0; k < 6; k++) el("line", { x1: PUMP.x + 12 + k * 11, x2: PUMP.x + 12 + k * 11, y1: PUMP.y + 14, y2: PUMP.y + PUMP.h - 14, stroke: real ? "#b8733f" : "#f2a46b", "stroke-width": 4 }, g);
    el("rect", { id: (real ? "r" : "") + "piston", x: PUMP.x + 4, y: PUMP.y + 22, width: 14, height: 12, rx: 3, fill: real ? "#c9d2d8" : "#fff", stroke: o, "stroke-width": 2 }, g);
  }
  // over-pressure valve (OPV) on the pump outlet
  el("circle", { cx: PUMP.x + 40, cy: PUMP.y - 8, r: 9, fill: real ? "url(#r-chromeV)" : "#ffd86b", stroke: o, "stroke-width": real ? 1.5 : 3 }, g);
  el("text", { x: PUMP.x + 54, y: PUMP.y - 4, style: `font:700 12px ${real ? "system-ui" : "Fredoka"},sans-serif;fill:${real ? "#e8ecef" : OUT}` }, g).textContent = "OPV";
  if (P.rec === "drain") { el("rect", { x: 190, y: 436, width: 30, height: 40, rx: 6, fill: real ? "url(#r-ss)" : "#fff", stroke: o, "stroke-width": real ? 1.5 : 3 }, g);
    el("path", { d: "M195 442 l8 6 -8 6 8 6 -8 6", stroke: real ? "#b8733f" : "#f2a46b", "stroke-width": 3, fill: "none" }, g); }
}

// controller box
function controller(par, real) {
  const g = el("g", {}, par), pid = P.ctrl === "pid";
  if (real) {
    el("rect", { x: 212, y: 112, width: 150, height: 40, rx: 4, fill: pid ? "#1b1d1f" : P.ctrl === "ps" ? "url(#r-chromeH)" : "#c9a24a", stroke: "#0c0d0e", "stroke-width": 2 }, g);
    if (pid) { el("rect", { x: 222, y: 119, width: 84, height: 26, rx: 2, fill: "#120303" }, g);
      el("text", { id: "rPid", x: 264, y: 139, "text-anchor": "middle", style: "font:700 19px 'Courier New',monospace;fill:#ff3b2f" }, g).textContent = "--.-"; }
    else { el("circle", { cx: 242, cy: 132, r: 9, fill: "#8d949a", stroke: "#333" }, g);
      el("text", { x: 300, y: 137, "text-anchor": "middle", style: "font:600 11px system-ui;fill:#1d1d1d" }, g).textContent = P.ctrl === "ps" ? "pressurestat" : "thermostat"; }
    el("circle", { id: "rLed", cx: 350, cy: 132, r: 4.5, fill: "#3a1a14" }, g);
    el("path", { d: `M220 152 C200 200 ${B(130, 300)[0]} ${B(130, 300)[1]} ${B(128, 330)[0]} ${B(128, 330)[1]}`, stroke: "#b3261f", "stroke-width": 2.2, fill: "none" }, g);
  } else {
    el("path", { d: `M282 150 L${B(282, 160)[0]} ${B(282, 160)[1] - 4}`, stroke: OUT, "stroke-width": 5 }, g);
    el("rect", { x: 212, y: 112, width: 150, height: 40, rx: 14, fill: "#fff", "fill-opacity": .85, stroke: OUT, "stroke-width": 4 }, g);
    el("text", { x: 226, y: 138, class: "lab", style: "font-size:13.5px" }, g).textContent = { th: "Thermostat", ps: "Pressurestat", pid: "PID" }[P.ctrl];
    if (pid) { el("rect", { x: 266, y: 120, width: 64, height: 24, rx: 6, fill: OUT }, g);
      el("text", { id: "pidTxt", x: 298, y: 138, "text-anchor": "middle", style: "font:700 14px Fredoka,monospace;fill:#ffd86b" }, g).textContent = "--.-"; }
    el("circle", { id: "led", cx: 346, cy: 132, r: 8, fill: "#e8d9d2", stroke: OUT, "stroke-width": 3 }, g);
  }
}

const back = el("g", {}, CU);
tankPump(back, false);
pipe(back, R_COLD, "pIn", 12);
if (R_SUPPLY) pipe(back, R_SUPPLY, "pSup", 10);
pipe(back, R_FEED, "pOut", 14);
if (R_RET) pipe(back, R_RET, "pRet", 12);
pipe(back, R_HW, "pHw", 10);

// boiler (in its own frame)
const BOIL = el("g", { transform: btf }, CU);
if (insW) { const x = 110 - insW - 4, y = 150 - insW - 4, w = 600 + 2 * insW + 8, h = 250 + 2 * insW + 8, r = 125 + insW + 4;
  if (P.ins === "vac") { el("rect", { x, y, width: w, height: h, rx: r, fill: "#f4f8fb", "fill-opacity": .7, stroke: OUT, "stroke-width": 4 }, BOIL);
    el("rect", { x: x + 6, y: y + 6, width: w - 12, height: h - 12, rx: r - 6, fill: "none", stroke: "#9fb4c3", "stroke-width": 3, "stroke-dasharray": "3 8", "stroke-linecap": "round" }, BOIL); }
  else el("rect", { x, y, width: w, height: h, rx: r, fill: P.ins === "wool" ? "url(#wool)" : "url(#aer)", "fill-opacity": .75, stroke: OUT, "stroke-width": 4 }, BOIL); }
el("rect", { x: 110, y: 150, width: 600, height: 250, rx: 125, fill: "#fffaf3", "fill-opacity": .6, stroke: OUT, "stroke-width": 15 }, BOIL);
el("rect", { x: 110, y: 150, width: 600, height: 250, rx: 125, fill: "none", stroke: SHELL[P.bm], "stroke-width": 7, opacity: .9 }, BOIL);
const BIN = el("g", { "clip-path": "url(#boilerIn)" }, BOIL);
el("rect", { id: "steamTint", x: 110, y: 150, width: 600, height: 92, fill: "#fff", opacity: 0 }, BIN);
el("rect", { id: "waterBody", x: 100, y: LEVEL, width: 620, height: 170, fill: "url(#water)", opacity: .9 }, BIN);
el("path", { class: "wave", d: "M60 241" + " q10 -9 20 0 t20 0".repeat(1) + " t20 0".repeat(36) + " V250 H60 Z", fill: "#fff", opacity: .55 }, BIN);
el("path", { class: "wave", d: "M60 241 q10 -9 20 0" + " t20 0".repeat(36), stroke: OUT, "stroke-width": 3, fill: "none" }, BIN);
// heater
{ const pts = []; for (let x = 150, k = 0; x <= 670; x += 16, k++) pts.push([x, hyL + (k % 2 ? 7 : -7)]);
  const d = pd(pts), g = el("g", {}, BIN);
  el("path", { d, stroke: OUT, "stroke-width": 10, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
  el("path", { d, stroke: "#ffc9b8", "stroke-width": 4.5, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
  el("path", { id: "heatOn", d, stroke: "#ff7a45", "stroke-width": 4.5, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round", filter: "url(#glow)", opacity: 0 }, g);
  if (D.fault && D.fault.heater < 1) el("path", { d: pd(pts.slice(Math.floor(pts.length * 0.55))), stroke: "#6b5a55", "stroke-width": 4.5, fill: "none", "stroke-dasharray": "3 5" }, g);
  const s = el("g", { id: "sparks", opacity: 0 }, BIN);
  for (let i = 0; i < 7; i++) { const x = 180 + i * 72, y = hyL - 22 - (i % 2) * 6;
    const p = el("path", { d: `M${x} ${y - 8} l2.5 5.5 5.5 2.5 -5.5 2.5 -2.5 5.5 -2.5 -5.5 -5.5 -2.5 5.5 -2.5z`, fill: "#ffd86b", stroke: OUT, "stroke-width": 1.5, class: "tw" }, s);
    p.style.animationDelay = (-i * .3) + "s"; } }
{ const g = el("g", { id: "bubbles", opacity: 0 }, BIN); let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 34; i++) { const x = 150 + rnd() * 520, y = hyL - 4 + rnd() * 12, r = 3 + rnd() * 4.5;
    const c = el("circle", { cx: x, cy: y, r, fill: "#fff", "fill-opacity": .9, stroke: OUT, "stroke-width": 2, class: "bub" }, g);
    c.style.setProperty("--h", (244 - y) + "px"); c.style.setProperty("--d", (1.3 + rnd() * 1.8) + "s"); c.style.setProperty("--dl", (-rnd() * 3) + "s"); } }
const tw = clamp(P.d * 0.85, 8, 20);
if (HX) { const full = pd(tubeL), g = el("g", {}, BIN);
  el("path", { d: full, stroke: OUT, "stroke-width": tw + 8, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
  el("path", { d: full, stroke: METAL, "stroke-width": tw, "stroke-opacity": .55, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
  D.segs.forEach((s, i) => el("path", { id: "sg" + i, d: pd(s), "stroke-width": tw * .7, fill: "none", "stroke-linejoin": "round" }, g));
  el("path", { id: "tubeFlow", d: full, stroke: "#fff", "stroke-opacity": .85, "stroke-width": Math.max(3, tw * .36), fill: "none", "stroke-dasharray": "2 18", "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
  D.fins.forEach((f, i) => el("line", { x1: f[0], x2: f[0], y1: f[1] - tw / 2 - 11, y2: f[1] + tw / 2 + 11, stroke: OUT, "stroke-width": 4.5, "stroke-linecap": "round" }, g));
  if (P.rec === "jacket") for (let i = 0; i < 6; i++) { const x = 130 + i * 14; el("path", { d: `M${x} 152 Q${x + 16} 275 ${x + 4} 398`, stroke: "#f2a46b", "stroke-width": 3.5, fill: "none" }, BOIL); } }
// boiler face
{ const f = el("g", { id: "face", class: "bob" }, BIN);
  f.innerHTML = `<ellipse cx="333" cy="216" rx="15" ry="8" fill="#ff9fb8" opacity=".75"/><ellipse cx="487" cy="216" rx="15" ry="8" fill="#ff9fb8" opacity=".75"/>
  <g id="eOpen"><circle cx="362" cy="196" r="9" fill="#4a2c2a"/><circle cx="458" cy="196" r="9" fill="#4a2c2a"/><circle cx="365" cy="192" r="3" fill="#fff"/><circle cx="461" cy="192" r="3" fill="#fff"/></g>
  <g id="eClosed" fill="none" stroke="#4a2c2a" stroke-width="4" stroke-linecap="round"><path d="M351 197 q11 8 22 0"/><path d="M447 197 q11 8 22 0"/></g>
  <g id="eHappy" fill="none" stroke="#4a2c2a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M351 200 l11 -10 11 10"/><path d="M447 200 l11 -10 11 10"/></g>
  <g id="eSquint" fill="none" stroke="#4a2c2a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M353 190 l14 7 -14 7"/><path d="M467 190 l-14 7 14 7"/></g>
  <path id="mSmile" d="M398 212 q12 12 24 0" fill="none" stroke="#4a2c2a" stroke-width="4" stroke-linecap="round"/>
  <path id="mBig" d="M394 210 q16 22 32 0 z" fill="#c2484f" stroke="#4a2c2a" stroke-width="3.5" stroke-linejoin="round"/>
  <ellipse id="mO" cx="410" cy="214" rx="6" ry="7" fill="#c2484f" stroke="#4a2c2a" stroke-width="3"/>
  <path id="mFlat" d="M402 215 h16" stroke="#4a2c2a" stroke-width="4" stroke-linecap="round"/>
  <path id="mWavy" d="M396 215 q5 -6 10 0 t10 0 t10 0" fill="none" stroke="#4a2c2a" stroke-width="3.5" stroke-linecap="round"/>
  <g id="zzz"><text x="490" y="182" class="lab zz" style="font-size:18px">z</text><text x="506" y="168" class="lab zz" style="font-size:14px;animation-delay:-.8s">z</text></g>
  <path id="sweat" d="M500 178 q8 12 0 16 q-8 -4 0 -16z" fill="#9fd8ff" stroke="#4a2c2a" stroke-width="2.5"/>`; }

// brew boiler of a dual-boiler machine
function brewBoiler(par, real) {
  if (!DUAL) return;
  const g = el("g", {}, par), o = real ? "#15191c" : OUT;
  el("rect", { x: BB.x, y: BB.y, width: BB.w, height: BB.h, rx: 35, fill: real ? "#0d1114" : "#fffaf3", "fill-opacity": real ? .85 : .6, stroke: o, "stroke-width": real ? 8 : 10 }, g);
  const ins = el("g", { "clip-path": "url(#bbIn)" }, g);
  el("rect", { id: (real ? "r" : "") + "bbW", x: BB.x, y: BB.y + 22, width: BB.w, height: BB.h, fill: real ? "url(#r-water)" : "url(#waterB)" }, ins);
  el("path", { d: `M${BB.x + 18} ${BB.y + 40} V${BB.y + BB.h - 24} M${BB.x + 52} ${BB.y + 40} V${BB.y + BB.h - 24}`, stroke: real ? "#9aa0a5" : "#ffc9b8", "stroke-width": real ? 5 : 5, "stroke-linecap": "round" }, ins);
  el("path", { id: (real ? "r" : "") + "bbHeat", d: `M${BB.x + 18} ${BB.y + 40} V${BB.y + BB.h - 24} M${BB.x + 52} ${BB.y + 40} V${BB.y + BB.h - 24}`, stroke: real ? "#ff5a1f" : "#ff7a45", "stroke-width": 5, "stroke-linecap": "round", opacity: 0, filter: real ? "" : "url(#glow)" }, ins);
  if (!real) { el("circle", { cx: BB.x + 26, cy: BB.y + 70, r: 4, fill: OUT }, g); el("circle", { cx: BB.x + 46, cy: BB.y + 70, r: 4, fill: OUT }, g);
    el("path", { d: `M${BB.x + 28} ${BB.y + 82} q8 7 14 0`, stroke: OUT, "stroke-width": 3, fill: "none", "stroke-linecap": "round" }, g); }
}
brewBoiler(CU, false);
controller(CU, false);

// hot-water tap
function tap(par, real) {
  const g = el("g", {}, par);
  el("rect", { x: TAP[0] - 11, y: 440, width: 22, height: 14, rx: 4, fill: real ? "url(#r-chromeH)" : "#dfe8ee", stroke: real ? "#2b2f32" : OUT, "stroke-width": real ? 1 : 3 }, g);
  el("circle", { class: "clk", id: (real ? "r" : "") + "tapKnob", cx: TAP[0] - 26, cy: 448, r: 11, fill: real ? "url(#r-blue)" : "#7ec8ff", stroke: real ? "#0c2d4d" : OUT, "stroke-width": real ? 1.6 : 3.5 }, g);
  el("path", { d: `M${TAP[0]} 454 V${TAP[1] + 14}`, stroke: real ? "#2b2f32" : OUT, "stroke-width": real ? 11 : 14, "stroke-linecap": "round" }, g);
  el("path", { d: `M${TAP[0]} 454 V${TAP[1] + 14}`, stroke: real ? "url(#r-chromeH)" : "#eef6fa", "stroke-width": real ? 8 : 7, "stroke-linecap": "round", opacity: .85 }, g);
  el("path", { id: (real ? "r" : "") + "hwStream", d: `M${TAP[0]} ${TAP[1] + 16} V585`, stroke: "#9fd8ff", "stroke-width": 5, "stroke-dasharray": "6 5", opacity: 0, "stroke-linecap": "round" }, g);
}
tap(CU, false);

// steam valve and wand (see-through)
const wandD = `M${WAND_X} ${WAND_TOP + 30} V500 Q${WAND_X} 530 ${WAND_TIP[0]} ${WAND_TIP[1]}`;
function wand(par, real) {
  const g = el("g", {}, par);
  pipe(g, R_STEAM, (real ? "r" : "") + "pSt", 10, real);
  if (real) {
    el("rect", { x: WAND_X - 13, y: WAND_TOP + 4, width: 26, height: 30, rx: 4, fill: "url(#r-chromeH)", stroke: "#222", "stroke-width": 1 }, g);
    el("path", { class: "clk", id: "rKnob", d: `M${WAND_X - 30} ${WAND_TOP + 14} h60 a8 8 0 0 1 0 16 h-60 a8 8 0 0 1 0 -16z`, fill: "url(#r-bakelite)" }, g);
    el("path", { d: wandD, stroke: "#000", "stroke-opacity": .35, "stroke-width": 22, fill: "none", "stroke-linecap": "round", filter: "url(#r-blur)", transform: "translate(5 5)" }, g);
    el("path", { d: wandD, stroke: "#15181a", "stroke-width": 20, fill: "none", "stroke-linecap": "round" }, g);
    el("path", { d: wandD, stroke: "url(#r-chromeH)", "stroke-width": 16, fill: "none", "stroke-linecap": "round", opacity: .55 }, g);
    el("path", { d: wandD, stroke: "#dfeef6", "stroke-opacity": .25, "stroke-width": 16, fill: "none", "stroke-linecap": "round" }, g);
    el("path", { d: wandD, stroke: "#fff", "stroke-opacity": .9, "stroke-width": 2.5, fill: "none", transform: "translate(-5 0)" }, g);
    // ball joint, cool-touch sleeve and the multi-hole steam tip
    el("circle", { cx: WAND_X, cy: WAND_TOP + 56, r: 13, fill: "url(#r-chromeV)", stroke: "#111", "stroke-width": 1.5 }, g);
    el("rect", { x: WAND_X - 12, y: 300, width: 24, height: 120, rx: 10, fill: "#202427", opacity: .55, stroke: "#000", "stroke-width": 1 }, g);
    el("text", { x: WAND_X, y: 368, "text-anchor": "middle", transform: `rotate(-90 ${WAND_X} 364)`, style: "font:700 10px system-ui;fill:#cfd6da;letter-spacing:2px" }, g).textContent = "STEAM";
    el("path", { d: `M${WAND_TIP[0] - 10} ${WAND_TIP[1] - 6} l14 14 l6 -6 l-14 -14 z`, fill: "url(#r-chromeV)", stroke: "#111", "stroke-width": 1.2 }, g);
    for (let k = 0; k < 3; k++) el("circle", { cx: WAND_TIP[0] + 6 + k * 2, cy: WAND_TIP[1] + 6 - k * 2, r: 1.2, fill: "#111" }, g);
  } else {
    el("circle", { class: "clk", id: "knob", cx: WAND_X, cy: WAND_TOP + 22, r: 19, fill: "#ff7aa2", stroke: OUT, "stroke-width": 5 }, g);
    el("circle", { cx: WAND_X - 6, cy: WAND_TOP + 15, r: 5, fill: "#fff", opacity: .7 }, g);
    el("path", { d: wandD, stroke: OUT, "stroke-width": 16, fill: "none", "stroke-linecap": "round" }, g);
    el("path", { d: wandD, stroke: "#eef6fa", "stroke-width": 8, fill: "none", "stroke-linecap": "round", opacity: .7 }, g);
    el("circle", { cx: WAND_TIP[0], cy: WAND_TIP[1], r: 8, fill: "#dfe8ee", stroke: OUT, "stroke-width": 4 }, g);
  }
  // steam inside the wand: white dashes run down it while steaming
  el("path", { id: (real ? "r" : "") + "wCore", d: wandD, stroke: "#eef3f6", "stroke-width": real ? 6 : 4, fill: "none", "stroke-linecap": "round", opacity: real ? .8 : 1 }, g);
  el("path", { id: (real ? "r" : "") + "wF", d: wandD, stroke: "#fff", "stroke-opacity": 0, "stroke-width": 3, fill: "none", "stroke-dasharray": "3 8", "stroke-linecap": "round" }, g);
  const pl = el("g", { id: (real ? "r" : "") + "plume", opacity: 0, filter: real ? "url(#r-blur)" : "" }, g);
  for (let i = 0; i < 8; i++) { const c = el("circle", { cx: WAND_TIP[0], cy: WAND_TIP[1] - 40, r: 9 + (i % 3) * 4, fill: real ? "#f4f1ec" : "#fff", stroke: real ? "none" : OUT, "stroke-width": 3, class: "puff" }, pl);
    c.style.setProperty("--dl", (-i * .21) + "s"); c.style.setProperty("--dx", ((i % 4) - 1.5) * 16 + "px"); }
}
wand(CU, false);

// group, portafilter and the water/coffee inside them
function innards(par, pre, real) {
  const g = el("g", { "pointer-events": "none", transform: gtf }, par), ow = real ? "#1d2226" : OUT;
  const chan = (d, id, w) => {
    el("path", { d, stroke: ow, "stroke-opacity": real ? .6 : 1, "stroke-width": w + (real ? 3 : 6), fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
    el("path", { id, d, stroke: "#9fd3ee", "stroke-width": w, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
    el("path", { id: id + "F", d, stroke: "#fff", "stroke-opacity": 0, "stroke-width": Math.max(2, w * .4), fill: "none", "stroke-dasharray": "2 10", "stroke-linecap": "round", "stroke-linejoin": "round" }, g); };
  chan("M893 372 H955 V398", pre + "gBrew", 8);
  if (R_RET) chan("M938 372 V304 Q938 262 905 258", pre + "gRet", 6);
  el("rect", { x: 921, y: 398, width: 68, height: 7, rx: 3, fill: real ? "#cfd5d9" : "#fff", stroke: ow, "stroke-width": 2 }, g);
  for (let k = 0; k < 7; k++) el("circle", { cx: 927 + k * 9.5, cy: 401.5, r: 1.5, fill: ow }, g);
  el("path", { d: "M917 411 L993 411 L988 429 Q955 435 922 429 Z", fill: real ? "#3b1f10" : "#7a4426", stroke: ow, "stroke-width": real ? 1 : 3, "stroke-linejoin": "round", opacity: .95 }, g);
  for (let k = 0; k < 9; k++) el("circle", { cx: 924 + k * 8, cy: 419 + (k % 3) * 3, r: 1.2, fill: real ? "#6b3a1f" : "#a8683f" }, g);
  el("path", { id: pre + "gSoak", d: "M917 411 L993 411 L991 418 L919 418 Z", fill: "#9fd3ee", opacity: 0 }, g);
  el("path", { id: pre + "gDrip", d: "M930 406 V430 M945 406 V430 M960 406 V430 M975 406 V430 M945 434 V462 M965 434 V462",
    stroke: real ? "#b8743f" : "#c98a55", "stroke-width": 2.6, "stroke-dasharray": "3 5", "stroke-linecap": "round", opacity: 0 }, g);
  const sm = el("g", { id: pre + "streams", opacity: 0 }, g);
  for (const x of [945, 965]) { el("path", { d: `M${x} 464 L${x} 530`, stroke: real ? "#4a230f" : "#7a4426", "stroke-width": real ? 3.5 : 6, "stroke-linecap": "round" }, sm);
    el("path", { class: pre + "smd", d: `M${x} 464 L${x} 530`, stroke: real ? "#c08050" : "#c98a55", "stroke-width": 2.2, "stroke-dasharray": "4 8", "stroke-linecap": "round" }, sm); }
  const rn = el("g", { id: pre + "rinse", opacity: 0 }, g);
  for (const x of [945, 965]) el("path", { class: pre + "rnd", d: `M${x} 464 L${x} 560`, stroke: "#7ec8ff", "stroke-width": 5, "stroke-dasharray": "6 6", "stroke-linecap": "round" }, rn);
}
{ const g = el("g", { id: "group", transform: gtf }, CU);
  g.innerHTML = `<rect x="872" y="234" width="166" height="20" rx="8" fill="url(#metal)" stroke="#4a2c2a" stroke-width="5"/>
  <g stroke="#4a2c2a" stroke-width="5" stroke-linejoin="round" fill-opacity=".42">
    <rect x="895" y="252" width="120" height="26" rx="10" fill="url(#metal)"/><ellipse cx="955" cy="302" rx="78" ry="36" fill="url(#metal)"/>
    <rect x="905" y="300" width="100" height="74" rx="14" fill="url(#metal)"/><rect x="895" y="330" width="120" height="16" rx="8" fill="#ffd86b"/>
    <rect x="891" y="370" width="128" height="38" rx="14" fill="url(#metal)"/></g>
  <g id="gtint" opacity="0" pointer-events="none"><rect x="895" y="252" width="120" height="26" rx="10"/><ellipse cx="955" cy="302" rx="78" ry="36"/>
    <rect x="905" y="300" width="100" height="74" rx="14"/><rect x="891" y="370" width="128" height="38" rx="14"/></g>
  <ellipse cx="925" cy="296" rx="22" ry="7" fill="#fff" opacity=".7"/>
  <g id="trim" style="display:${P.trim ? "" : "none"}"><rect x="891" y="394" width="128" height="12" rx="6" fill="#ffd1dc" stroke="#4a2c2a" stroke-width="3"/>
    <rect id="trimGlow" x="891" y="394" width="128" height="12" rx="6" fill="#ff7a45" filter="url(#glow)" opacity="0"/></g>
  <g id="lever" class="clk"><circle cx="984" cy="262" r="10" fill="#dfe8ee" stroke="#4a2c2a" stroke-width="4"/>
    <path id="leverArm" d="M984 262 L1046 192" stroke="#4a2c2a" stroke-width="13" stroke-linecap="round"/>
    <path id="leverArm2" d="M984 262 L1046 192" stroke="#dfe8ee" stroke-width="6" stroke-linecap="round"/>
    <circle id="leverBall" cx="1050" cy="186" r="15" fill="#ff7aa2" stroke="#4a2c2a" stroke-width="5"/></g>
  <rect x="950" y="226" width="10" height="12" fill="#dfe8ee" stroke="#4a2c2a" stroke-width="3"/>
  <circle cx="955" cy="206" r="22" fill="#fff" stroke="#4a2c2a" stroke-width="5"/>
  <line id="gneedle" x1="955" y1="206" x2="955" y2="192" stroke="#ff5e6c" stroke-width="3.5" stroke-linecap="round"/><circle cx="955" cy="206" r="3.5" fill="#4a2c2a"/>
  <path d="M901 406 L1009 406 L999 438 Q955 450 911 438 Z" fill="url(#metalH)" fill-opacity=".42" stroke="#4a2c2a" stroke-width="5" stroke-linejoin="round"/>
  <path d="M1003 414 Q1070 404 1138 398 Q1156 404 1150 420 Q1070 428 1001 434 Z" fill="#6b4a42" stroke="#4a2c2a" stroke-width="5" stroke-linejoin="round"/>
  <rect x="936" y="440" width="38" height="12" rx="4" fill="#dfe8ee" fill-opacity=".6" stroke="#4a2c2a" stroke-width="4"/>
  <rect x="940" y="450" width="10" height="14" rx="3" fill="#dfe8ee" stroke="#4a2c2a" stroke-width="3.5"/><rect x="960" y="450" width="10" height="14" rx="3" fill="#dfe8ee" stroke="#4a2c2a" stroke-width="3.5"/>`;
  { const gt = el("g", {}, g); for (let k = 0; k <= 4; k++) { const a = (-135 + k * 67.5) * Math.PI / 180;
    el("line", { x1: 955 + 12 * Math.sin(a), y1: 206 - 12 * Math.cos(a), x2: 955 + 16 * Math.sin(a), y2: 206 - 16 * Math.cos(a), stroke: OUT, "stroke-width": 2.5, "stroke-linecap": "round" }, gt); } } }
innards(CU, "", false);
// drip tray
el("rect", { x: 1030, y: 596, width: 210, height: 18, rx: 8, fill: "url(#metal)", stroke: OUT, "stroke-width": 5 }, CU);

// gauges: steam boiler pressure and brew pressure
function gauge(par, cx, cy, r, max, green, red, id, label, real) {
  const g = el("g", {}, par), ang = (b) => (-135 + b / max * 270) * Math.PI / 180;
  if (real) { el("circle", { cx, cy, r: r + 7, fill: "url(#r-chromeV)", filter: "url(#r-shadow)" }, g); el("circle", { cx, cy, r, fill: "url(#r-face)" }, g); }
  else { el("circle", { cx, cy, r: r + 9, fill: "#ffd1dc", stroke: OUT, "stroke-width": 6 }, g); el("circle", { cx, cy, r, fill: "#fff", stroke: OUT, "stroke-width": 3 }, g); }
  const arc = (b0, b1, col) => { const a0 = ang(b0), a1 = ang(b1), rr = r - 7;
    el("path", { d: `M${cx + rr * Math.sin(a0)} ${cy - rr * Math.cos(a0)} A${rr} ${rr} 0 0 1 ${cx + rr * Math.sin(a1)} ${cy - rr * Math.cos(a1)}`, stroke: col, "stroke-width": real ? 4 : 7, fill: "none", "stroke-linecap": "round", opacity: real ? .8 : 1 }, g); };
  arc(green[0], green[1], real ? "#2e8b57" : "#7fe0c8"); if (red) arc(red[0], red[1], real ? "#b3261f" : "#ff9fb8");
  const step = max > 5 ? 3 : 0.5;
  for (let b = 0; b <= max + 1e-6; b += step) { const a = ang(b);
    el("line", { x1: cx + (r - 14) * Math.sin(a), y1: cy - (r - 14) * Math.cos(a), x2: cx + (r - 3) * Math.sin(a), y2: cy - (r - 3) * Math.cos(a), stroke: real ? "#2d2621" : OUT, "stroke-width": real ? 1.6 : 3, "stroke-linecap": "round" }, g);
    if (real) el("text", { x: cx + (r - 22) * Math.sin(a), y: cy - (r - 22) * Math.cos(a) + 3.5, "text-anchor": "middle", style: "font:600 9px system-ui;fill:#2d2621" }, g).textContent = +b.toFixed(1); }
  el("text", { id: id + "T", x: cx, y: cy + r * .62, "text-anchor": "middle", style: real ? "font:600 10px system-ui;fill:#2d2621" : "font:600 11px Fredoka;fill:#4a2c2a" }, g).textContent = label;
  el("path", { id, d: `M${cx} ${cy} L${cx - 3.5} ${cy + 4} L${cx} ${cy - r + 8} L${cx + 3.5} ${cy + 4} Z`, fill: real ? "#b3261f" : "#ff5e6c", stroke: real ? "none" : OUT, "stroke-width": 2, "stroke-linejoin": "round" }, g);
  el("circle", { cx, cy, r: real ? 4 : 6, fill: real ? "#2a2522" : OUT }, g);
}
const GA = [1182, 150], GB = [1284, 150];
gauge(CU, GA[0], GA[1], 40, 2.5, [0.9, 1.4], [2.0, 2.5], "pneedle", "boiler bar", false);
gauge(CU, GB[0], GB[1], 40, 15, [8.5, 9.5], [11, 15], "bneedle", "brew bar", false);

// smart screen
if (P.screen) { const g = el("g", {}, CU);
  el("rect", { x: SCR.x, y: SCR.y, width: SCR.w, height: SCR.h, rx: 12, fill: "#1d2b33", stroke: OUT, "stroke-width": 4 }, g);
  el("text", { id: "scr1", x: SCR.x + SCR.w / 2, y: SCR.y + 28, "text-anchor": "middle", style: "font:600 15px Fredoka,system-ui,sans-serif;fill:#7fe0c8" }, g);
  el("text", { id: "scr2", x: SCR.x + SCR.w / 2, y: SCR.y + 50, "text-anchor": "middle", style: "font:600 13px Fredoka,system-ui,sans-serif;fill:#ffd86b" }, g); }
// pick-up counter for finished drinks
{ const g = el("g", {}, CU);
  el("rect", { x: 1360, y: 690, width: 116, height: 20, rx: 8, fill: "#fff", stroke: OUT, "stroke-width": 4 }, g);
  el("text", { x: 1418, y: 740, "text-anchor": "middle", class: "lab", style: "font-size:16px;font-weight:700" }, g).textContent = "🛎️ Pick-up"; }
