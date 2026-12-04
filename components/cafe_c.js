
// =====================================================================
// REALISTIC MACHINE (right of the slider)
// =====================================================================
const RMAT = { cu: ["copper", "#5a2d12", "#f0b086", "#a45a2c", "#f6c39d", "#5e2d12", "#b8733f", "#6b3417", "#f3c29a"],
               br: ["brass", "#5c4716", "#f3da95", "#a8862f", "#f8e6b0", "#4f3c12", "#c9a24a", "#6e5718", "#f6e2a8"],
               ss: ["stainless steel", "#3f474d", "#e6ebee", "#8c959b", "#f5f7f8", "#373e43", "#aab2b8", "#5a6268", "#eef1f3"],
               al: ["coated aluminium", "#6c7378", "#eef1f3", "#a8b0b5", "#f7f9fa", "#5a6166", "#cfd6da", "#7d8489", "#f4f6f7"] };
RMAT[P.bm].slice(1, 6).forEach((c, i) => $("rs" + i).setAttribute("stop-color", c));
const TUBE = RMAT[P.mat];
// room: tiled café wall and wooden counter
el("rect", { y: VY, width: VW, height: VHH, fill: "url(#r-tiles)" }, RL);
el("rect", { y: 620, width: VW, height: 180, fill: "url(#r-wood)" }, RL);
el("rect", { y: 620, width: VW, height: 5, fill: "#a9764f" }, RL);
for (let k = 0; k < 8; k++) el("path", { d: `M0 ${650 + k * 18} C400 ${642 + k * 18} 900 ${660 + k * 18} 1480 ${648 + k * 18}`, stroke: "#2c1a10", "stroke-opacity": .16, fill: "none" }, RL);
// housing: brushed stainless steel with a big cutaway window
el("rect", { x: 190, y: 70, width: 1140, height: 10, rx: 4, fill: "url(#r-chromeV)" }, RL);
const rBody = el("rect", { x: 180, y: 84, width: 1160, height: 530, rx: 20, fill: "url(#r-ss)", stroke: "#3a3f43", "stroke-width": 2, filter: "url(#r-shadow)" }, RL);
el("rect", { x: 180, y: 84, width: 1160, height: 530, rx: 20, fill: "url(#r-brush)" }, RL);
[[230, 612], [1200, 612]].forEach(([x, y]) => el("rect", { x, y, width: 80, height: 12, rx: 4, fill: "#111" }, RL));
const rPanel = el("rect", { x: 196, y: 100, width: 734, height: 500, rx: 12, fill: "#121518", "fill-opacity": .92, stroke: "#cfd4d8", "stroke-width": 6 }, RL);
el("rect", { x: 980, y: 106, width: 120, height: 26, rx: 4, fill: "#1b1d1f", stroke: "url(#r-chromeV)", "stroke-width": 2 }, RL);
el("text", { x: 1040, y: 124, "text-anchor": "middle", style: "font:700 12px system-ui;fill:#e9eef1;letter-spacing:1px" }, RL).textContent = { hx: "HX · E61", single: "SINGLE BOILER", dual: "DUAL BOILER" }[ARCH];
// tank, pump and pipes
const RB = el("g", {}, RL);
tankPump(RB, true);
pipe(RB, R_COLD, "rpIn", 10, true);
if (R_SUPPLY) pipe(RB, R_SUPPLY, "rpSup", 9, true);
pipe(RB, R_FEED, "rpOut", 12, true);
if (R_RET) pipe(RB, R_RET, "rpRet", 11, true);
pipe(RB, R_HW, "rpHw", 9, true);
// boiler, cut open
const RBOIL = el("g", { transform: btf }, RL);
if (insW) { const x = 110 - insW - 4, y = 150 - insW - 4, w = 600 + 2 * insW + 8, hh = 250 + 2 * insW + 8, r = 125 + insW + 4;
  if (P.ins === "vac") { el("rect", { x, y, width: w, height: hh, rx: r, fill: "#1a1e21", "fill-opacity": .7, stroke: "url(#r-chromeV)", "stroke-width": 4 }, RBOIL);
    el("rect", { x: x + 7, y: y + 7, width: w - 14, height: hh - 14, rx: r - 7, fill: "none", stroke: "#8d969c", "stroke-width": 2 }, RBOIL); }
  else { el("rect", { x, y, width: w, height: hh, rx: r, fill: P.ins === "wool" ? "url(#r-wool)" : "url(#r-aer)", opacity: .8 }, RBOIL);
    el("rect", { x, y, width: w, height: hh, rx: r, fill: "url(#r-depth)", opacity: .6 }, RBOIL); } }
el("rect", { x: 110, y: 150, width: 600, height: 250, rx: 125, fill: "#0d1114", "fill-opacity": .75, stroke: "#15191c", "stroke-width": 16, filter: "url(#r-shadow)" }, RBOIL);
el("rect", { x: 110, y: 150, width: 600, height: 250, rx: 125, fill: "none", stroke: "url(#r-shell)", "stroke-width": 12, opacity: .9 }, RBOIL);
const RIN = el("g", { "clip-path": "url(#boilerIn)" }, RBOIL);
el("rect", { x: 110, y: 150, width: 600, height: 92, fill: "url(#r-steam)" }, RIN);
el("rect", { x: 100, y: LEVEL, width: 620, height: 170, fill: "url(#r-water)" }, RIN);
el("path", { d: "M60 241" + " q15 -4 30 0" + " t30 0".repeat(24), stroke: "#dff1fb", "stroke-opacity": .55, "stroke-width": 1.5, fill: "none", class: "wave" }, RIN);
const rH = `M114 ${hyL - 10} H662 A10 10 0 0 1 662 ${hyL + 10} H114`;
el("path", { d: rH, stroke: "#26292b", "stroke-width": 12, fill: "none", "stroke-linecap": "round" }, RIN);
el("path", { d: rH, stroke: "#9aa0a5", "stroke-width": 8.5, fill: "none", "stroke-linecap": "round" }, RIN);
el("path", { d: rH, stroke: "#e6e9eb", "stroke-width": 1.8, fill: "none", transform: "translate(0,-2)" }, RIN);
el("path", { id: "rHeat", d: rH, stroke: "#ff5a1f", "stroke-width": 8.5, fill: "none", "stroke-linecap": "round", opacity: 0 }, RIN);
if (D.fault && D.fault.heater < 1) el("path", { d: `M420 ${hyL - 10} H662`, stroke: "#3a3330", "stroke-width": 8.5 }, RIN);
{ const SH = el("g", { id: "rShim", opacity: 0 }, RIN);
  for (let k = 0; k < 9; k++) { const x = 160 + k * 58, p = el("path", { d: `M${x} ${hyL - 14} q6 -6 0 -12 t0 -12`, stroke: "#fff", "stroke-opacity": .5, "stroke-width": 2, fill: "none", class: "shim" }, SH);
    p.style.setProperty("--dl", (-k * .19) + "s"); }
  const RBb = el("g", { id: "rBub", opacity: 0 }, RIN); let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 40; k++) { const x = 140 + rnd() * 540, y = hyL - 4 + rnd() * 12;
    const c = el("circle", { cx: x, cy: y, r: 1.2 + rnd() * 2.6, fill: "#fff", "fill-opacity": .25, stroke: "#fff", "stroke-opacity": .8, "stroke-width": .9, class: "bub" }, RBb);
    c.style.setProperty("--h", (242 - y) + "px"); c.style.setProperty("--d", (1 + rnd() * 1.6) + "s"); c.style.setProperty("--dl", (-rnd() * 3) + "s"); } }
const rt = Math.max(7, tw * .85);
if (HX) { const full = pd(tubeL);
  el("path", { d: full, stroke: "#000", "stroke-opacity": .4, "stroke-width": rt + 6, fill: "none", "stroke-linejoin": "round", filter: "url(#r-blur)", transform: "translate(0,5)" }, RIN);
  el("path", { d: full, stroke: TUBE[7], "stroke-width": rt + 3, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, RIN);
  el("path", { d: full, stroke: "url(#r-glass)", "stroke-width": rt, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, RIN);
  el("path", { d: full, stroke: TUBE[6], "stroke-opacity": .28, "stroke-width": rt, fill: "none", "stroke-linejoin": "round", "stroke-linecap": "round" }, RIN);
  D.segs.forEach((sg, i) => el("path", { id: "rsg" + i, d: pd(sg), "stroke-width": Math.max(3, rt * .58), fill: "none", "stroke-linejoin": "round" }, RIN));
  el("path", { id: "rTubeFlow", d: full, stroke: "#fff", "stroke-opacity": 0, "stroke-width": Math.max(2, rt * .3), fill: "none", "stroke-dasharray": "2 14", "stroke-linecap": "round", "stroke-linejoin": "round" }, RIN);
  el("path", { d: full, stroke: TUBE[8], "stroke-opacity": .9, "stroke-width": Math.max(1.5, rt * .18), fill: "none", "stroke-linejoin": "round", transform: `translate(0,${-rt * .3})` }, RIN);
  D.fins.forEach(f => el("line", { x1: f[0], x2: f[0], y1: f[1] - rt / 2 - 9, y2: f[1] + rt / 2 + 9, stroke: TUBE[6], "stroke-width": 2, opacity: .9 }, RIN));
  if (P.rec === "jacket") for (let k = 0; k < 6; k++) { const x = 130 + k * 14; el("path", { d: `M${x} 152 Q${x + 16} 275 ${x + 4} 398`, stroke: "#b8733f", "stroke-width": 4, fill: "none" }, RBOIL); } }
el("rect", { x: 110, y: 150, width: 600, height: 250, fill: "url(#r-depth)", opacity: .7 }, RIN);
el("rect", { x: 135, y: 160, width: 550, height: 22, rx: 11, fill: "#fff", opacity: .07 }, RBOIL);
el("rect", { x: 100, y: hyL - 22, width: 16, height: 44, rx: 3, fill: "url(#r-chromeH)", stroke: "#222", "stroke-width": 1 }, RBOIL);
brewBoiler(RL, true);
controller(RL, true);
tap(RL, true);
wand(RL, true);
// E61 group in chrome-plated brass (see-through), lever, thermometer, portafilter
{ const RG = el("g", { transform: gtf }, RL);
  const sub = el("g", { opacity: .62 }, RG);
  el("rect", { x: 872, y: 236, width: 166, height: 16, rx: 3, fill: "url(#r-chromeV)" }, sub);
  el("rect", { x: 895, y: 252, width: 120, height: 22, rx: 8, fill: "url(#r-chromeH)" }, sub);
  el("ellipse", { cx: 955, cy: 300, rx: 76, ry: 34, fill: "url(#r-chromeH)" }, sub);
  el("rect", { x: 905, y: 300, width: 100, height: 72, rx: 10, fill: "url(#r-chromeH)" }, sub);
  el("rect", { x: 897, y: 330, width: 116, height: 14, rx: 6, fill: "url(#r-chromeV)" }, sub);
  el("rect", { x: 893, y: 370, width: 124, height: 36, rx: 10, fill: "url(#r-chromeH)" }, sub);
  if (P.trim) { el("rect", { x: 893, y: 394, width: 124, height: 10, rx: 4, fill: "#3a2a22" }, RG);
    el("rect", { id: "rTrim", x: 893, y: 394, width: 124, height: 10, rx: 4, fill: "#ff6a1f", opacity: 0 }, RG); }
  const lv = el("g", { id: "rlever", class: "clk" }, RG);
  el("circle", { cx: 984, cy: 262, r: 9, fill: "url(#r-chromeV)" }, lv);
  el("path", { id: "rleverArm", d: "M984 262 L1046 192", stroke: "url(#r-chromeH)", "stroke-width": 7, "stroke-linecap": "round" }, lv);
  el("circle", { id: "rleverBall", cx: 1050, cy: 188, r: 12, fill: "url(#r-bakelite)" }, lv);
  el("rect", { x: 951, y: 228, width: 8, height: 10, fill: "#8d969c" }, RG);
  el("circle", { cx: 955, cy: 208, r: 21, fill: "url(#r-chromeV)" }, RG);
  el("circle", { cx: 955, cy: 208, r: 17, fill: "url(#r-face)" }, RG);
  for (let k = 0; k <= 10; k++) { const a = (-135 + k * 27) * Math.PI / 180;
    el("line", { x1: 955 + 12 * Math.sin(a), y1: 208 - 12 * Math.cos(a), x2: 955 + 16 * Math.sin(a), y2: 208 - 16 * Math.cos(a), stroke: "#2d2621", "stroke-width": k % 5 ? .8 : 1.6 }, RG); }
  el("line", { id: "rGneedle", x1: 955, y1: 208, x2: 955, y2: 195, stroke: "#b3261f", "stroke-width": 2, "stroke-linecap": "round" }, RG);
  const pf = el("g", { opacity: .7 }, RG);
  el("path", { d: "M903 406 L1007 406 L997 436 Q955 446 913 436 Z", fill: "url(#r-chromeH)" }, pf);
  el("rect", { x: 938, y: 438, width: 34, height: 10, rx: 3, fill: "url(#r-chromeH)" }, pf);
  el("rect", { x: 941, y: 446, width: 8, height: 16, rx: 2, fill: "url(#r-chromeH)" }, pf);
  el("rect", { x: 961, y: 446, width: 8, height: 16, rx: 2, fill: "url(#r-chromeH)" }, pf);
  el("path", { d: "M1003 414 Q1070 404 1140 398 Q1152 404 1148 416 Q1070 426 1001 432 Z", fill: "url(#r-bakelite)" }, RG); }
innards(RL, "r", true);
// drip tray
el("rect", { x: 1030, y: 596, width: 210, height: 18, rx: 4, fill: "url(#r-chromeV)" }, RL);
el("rect", { x: 1036, y: 598, width: 198, height: 14, fill: "url(#r-slots)", opacity: .7 }, RL);
gauge(RL, GA[0], GA[1], 40, 2.5, [0.9, 1.4], [2.0, 2.5], "rNeedle", "BOILER bar", true);
gauge(RL, GB[0], GB[1], 40, 15, [8.5, 9.5], [11, 15], "rBneedle", "BREW bar", true);
if (P.screen) { el("rect", { x: SCR.x, y: SCR.y, width: SCR.w, height: SCR.h, rx: 6, fill: "#0e1114", stroke: "url(#r-chromeV)", "stroke-width": 3 }, RL);
  el("text", { id: "rScr1", x: SCR.x + SCR.w / 2, y: SCR.y + 28, "text-anchor": "middle", style: "font:600 15px system-ui,sans-serif;fill:#e9f4ff" }, RL);
  el("text", { id: "rScr2", x: SCR.x + SCR.w / 2, y: SCR.y + 50, "text-anchor": "middle", style: "font:500 12.5px system-ui,sans-serif;fill:#9fd8ff" }, RL); }
{ el("rect", { x: 1360, y: 690, width: 116, height: 16, rx: 3, fill: "#d9d4cc", stroke: "#2b2f32", "stroke-width": 1.5 }, RL);
  el("text", { x: 1418, y: 734, "text-anchor": "middle", style: "font:700 15px system-ui;fill:#f4efe6" }, RL).textContent = "PICK-UP"; }
el("rect", { y: VY, width: VW, height: VHH, fill: "url(#r-vig)", "pointer-events": "none" }, RL);
