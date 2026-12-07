{
const D = /*__DATA__*/null;
const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const OUT = "#4a2c2a";
const N = D.t.length, DT = D.t[1] - D.t[0], P = D.p, MODE = D.mode || "free";
const ARCH = P.arch || "hx", HX = ARCH === "hx", DUAL = ARCH === "dual", SINGLE = ARCH === "single";
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const VW = 1480, VH = 800, VY = -60, VHH = 860;
const send = (ev) => { try { parent.postMessage({ kind: "ev", ev }, "*"); } catch (e) {} };

const TS = [20, 50, 75, 95, 125];
const RGB = [[126,200,255],[127,224,200],[255,216,107],[255,159,90],[255,94,108]];
function tc(T){ T = clamp(isFinite(T) ? T : 20, 20, 125); let i = 0; while (i < 3 && T > TS[i+1]) i++;
  const a = (T - TS[i]) / (TS[i+1] - TS[i]); return RGB[i].map((v, j) => Math.round(v + a * (RGB[i+1][j] - v))); }
const css = (c) => `rgb(${c[0]},${c[1]},${c[2]})`;
const mix = (c, d, f) => c.map((v, j) => Math.round(v + (d[j] - v) * f));
const tcol = (T) => css(tc(T));
const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
const pd = (pts) => "M" + pts.map(p => (+p[0]).toFixed(1) + " " + (+p[1]).toFixed(1)).join("L");
const psat = (T) => Math.exp(16.3872 - 3885.7 / (T + 230.17));
const gaugeBar = (T) => Math.max(0, (psat(T) - 101.325) / 100);
const fmt = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const show = (id, v) => { const e = $(id); if (e) e.style.display = v ? "" : "none"; };
const steamPow = (Tb) => 1200 * clamp(gaugeBar(Tb) / 1.2, 0, 1.5);

// ---------- defs ----------
$("defs").innerHTML = `
<pattern id="dots" width="44" height="44" patternUnits="userSpaceOnUse"><rect width="44" height="44" fill="#ffefe2"/><circle cx="11" cy="11" r="5" fill="#ffd8c6"/><circle cx="33" cy="33" r="5" fill="#ffd8c6"/></pattern>
<linearGradient id="bodyG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ce9d6"/><stop offset="1" stop-color="#6fcfb8"/></linearGradient>
<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop id="w0" offset="0" stop-color="#b9ecff"/><stop id="w1" offset="1" stop-color="#6fc3f0"/></linearGradient>
<linearGradient id="waterB" x1="0" y1="0" x2="0" y2="1"><stop id="wb0" offset="0" stop-color="#b9ecff"/><stop id="wb1" offset="1" stop-color="#6fc3f0"/></linearGradient>
<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#dfe8ee"/><stop offset="1" stop-color="#b8c7d1"/></linearGradient>
<linearGradient id="metalH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b8c7d1"/><stop offset=".35" stop-color="#ffffff"/><stop offset="1" stop-color="#c4d2db"/></linearGradient>
<linearGradient id="coffeeG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0a56a"/><stop offset=".18" stop-color="#9a5a32"/><stop offset="1" stop-color="#6b3a1f"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="flat" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="6" stdDeviation="0" flood-color="#4a2c2a" flood-opacity=".22"/></filter>
<clipPath id="boilerIn"><rect x="116" y="156" width="588" height="238" rx="119"/></clipPath>
<clipPath id="bbIn"><rect x="849" y="236" width="62" height="190" rx="31"/></clipPath>
<pattern id="wool" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#fff1c9"/><path d="M0 10 Q7 3 14 9" stroke="#f0cf7a" stroke-width="2" fill="none"/></pattern>
<pattern id="aer" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="12" height="12" fill="#d7ecff"/><circle cx="3" cy="3" r="2" fill="#fff"/><circle cx="9" cy="8" r="1.6" fill="#a9d4f5"/></pattern>
<clipPath id="realClip"><rect id="realClipRect" x="740" y="-60" width="740" height="860"/></clipPath>
<clipPath id="cuteClip"><rect id="cuteClipRect" x="0" y="-60" width="740" height="860"/></clipPath>
<pattern id="r-tiles" width="64" height="32" patternUnits="userSpaceOnUse"><rect width="64" height="32" fill="#eeeae3"/><path d="M0 .5 H64 M0 16.5 H64 M.5 0 V16 M32.5 16 V32" stroke="#d3cdc4" stroke-width="1.2"/></pattern>
<linearGradient id="r-wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5a3a"/><stop offset=".12" stop-color="#6e452b"/><stop offset="1" stop-color="#3d2416"/></linearGradient>
<linearGradient id="r-ss" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8d949a"/><stop offset=".18" stop-color="#d9dde0"/><stop offset=".5" stop-color="#b5bbc0"/><stop offset=".82" stop-color="#dfe2e4"/><stop offset="1" stop-color="#8d949a"/></linearGradient>
<pattern id="r-brush" width="6" height="3" patternUnits="userSpaceOnUse"><rect width="6" height="3" fill="none"/><path d="M0 1.5 H6" stroke="#fff" stroke-width=".6" opacity=".18"/></pattern>
<linearGradient id="r-chromeV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a5156"/><stop offset=".16" stop-color="#eef1f3"/><stop offset=".38" stop-color="#959ea4"/><stop offset=".62" stop-color="#f4f6f7"/><stop offset="1" stop-color="#596065"/></linearGradient>
<linearGradient id="r-chromeH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3d4347"/><stop offset=".14" stop-color="#a7b0b6"/><stop offset=".3" stop-color="#f6f8f9"/><stop offset=".55" stop-color="#8c959b"/><stop offset=".8" stop-color="#e9ecee"/><stop offset="1" stop-color="#4b5257"/></linearGradient>
<linearGradient id="r-shell" x1="0" y1="0" x2="0" y2="1"><stop id="rs0" offset="0"/><stop id="rs1" offset=".18"/><stop id="rs2" offset=".5"/><stop id="rs3" offset=".8"/><stop id="rs4" offset="1"/></linearGradient>
<linearGradient id="r-water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fc3dc" stop-opacity=".7"/><stop offset="1" stop-color="#1f4a63" stop-opacity=".85"/></linearGradient>
<linearGradient id="r-steam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity=".16"/></linearGradient>
<linearGradient id="r-depth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset=".2" stop-color="#000" stop-opacity="0"/><stop offset=".85" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>
<linearGradient id="r-blue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe4fb"/><stop offset=".4" stop-color="#4fa3e0"/><stop offset="1" stop-color="#1d5d96"/></linearGradient>
<linearGradient id="r-bakelite" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4442"/><stop offset=".35" stop-color="#1d1a19"/><stop offset="1" stop-color="#070606"/></linearGradient>
<linearGradient id="r-ceramic" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#bdb6ae"/><stop offset=".35" stop-color="#fffdfa"/><stop offset=".75" stop-color="#e7e1da"/><stop offset="1" stop-color="#a8a199"/></linearGradient>
<linearGradient id="r-crema" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a066"/><stop offset=".14" stop-color="#8a4c24"/><stop offset=".45" stop-color="#4a230f"/><stop offset="1" stop-color="#220f06"/></linearGradient>
<linearGradient id="r-glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#dfeef6" stop-opacity=".55"/><stop offset=".3" stop-color="#ffffff" stop-opacity=".25"/><stop offset=".7" stop-color="#cfe3ee" stop-opacity=".2"/><stop offset="1" stop-color="#b9d3e2" stop-opacity=".55"/></linearGradient>
<radialGradient id="r-face" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#ddd2bf"/></radialGradient>
<radialGradient id="r-vig" cx="50%" cy="45%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></radialGradient>
<pattern id="r-wool" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e6dfd1"/><path d="M0 7 Q5 2 10 6 M0 2 Q5 -2 10 1" stroke="#c9bfa9" stroke-width="1.2" fill="none"/></pattern>
<pattern id="r-aer" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="#9fb3c2"/><circle cx="4" cy="4" r="2.2" fill="#c7d6e1"/><circle cx="12" cy="10" r="1.6" fill="#b4c6d3"/></pattern>
<pattern id="r-slots" width="10" height="18" patternUnits="userSpaceOnUse"><rect x="3" y="4" width="4" height="10" rx="2" fill="#2a2e31"/></pattern>
<filter id="r-shadow" x="-20%" y="-20%" width="140%" height="170%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity=".5"/></filter>
<filter id="r-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<clipPath id="cupIn"><path d="M-42 -60 L42 -60 Q39 -8 15 -2 L-15 -2 Q-39 -8 -42 -60 Z"/></clipPath>
<clipPath id="jugIn"><path d="M-37 -82 L37 -82 L30 -8 Q29 -3 24 -3 L-24 -3 Q-29 -3 -30 -8 Z"/></clipPath>`;

// ---------- layout (absolute coordinates in the 1480 x 800 drawing) ----------
// The boiler is drawn in its own local frame (x 110..710, y 150..400) and moved into place.
const BT = SINGLE ? { tx: 451.8, ty: 157, s: 0.62 } : { tx: 110, ty: 30, s: 1 };
const B = (x, y) => [x * BT.s + BT.tx, y * BT.s + BT.ty];
const btf = `translate(${BT.tx} ${BT.ty}) scale(${BT.s})`;
const GX = 175, GY = 30;                       // group frame offset (old group coordinates + this)
const GP = (x, y) => [x + GX, y + GY];
const gtf = `translate(${GX} ${GY})`;
const WAND_X = 985, WAND_TOP = 222, WAND_TIP = [1002, 556];
const TAP = [950, 478];
const ST = { group: [1130, 592], tap: [950, 592], wand: [1000, 612], jugHome: [1005, 716], stack: [74, 772], serve: [1418, 676] };
const BB = { x: 845, y: 232, w: 70, h: 198 };   // brew boiler (dual)
const SCR = { x: 600, y: 500, w: 200, h: 66 };
const TANK = { x: 210, y: 470, w: 120, h: 115 }, PUMP = { x: 350, y: 520, w: 82, h: 56 };
const hyL = P.geo === "serp" ? 262 : 372;      // heater height in boiler frame
const tubeL = D.tube.map(p => p.slice());
if (tubeL.length) tubeL[0][0] = Math.max(tubeL[0][0], 100);
const T0 = tubeL.length ? B(tubeL[0][0], tubeL[0][1]) : B(140, 380), T1 = tubeL.length ? B(...tubeL[tubeL.length - 1]) : B(700, 300);
const SHELL = { cu: "#f2a46b", br: "#f6cf63", ss: "#c9d6df" };
const METAL = { cu: "#f2a46b", br: "#f6cf63", ss: "#c9d6df", al: "#e6edf1" }[P.mat];
const insW = { wool: Math.min(22, P.it * 1.2), aer: Math.min(18, P.it * 1.0), vac: 13 }[P.ins] || 0;
const LEVEL = 240;                               // water line in the boiler frame

// pipe routes (absolute)
const steamFrom = B(676, 190);
const R_STEAM = SINGLE ? [steamFrom, [steamFrom[0], WAND_TOP], [WAND_X, WAND_TOP]] : [steamFrom, [WAND_X, steamFrom[1]], [WAND_X, WAND_TOP + 6]];
const R_COLD = (() => { const p0 = [PUMP.x + 40, PUMP.y], up = 456;
  if (HX) return [p0, [p0[0], up], [204, up], [204, T0[1]], [T0[0] + 4, T0[1]]];
  if (DUAL) return [p0, [p0[0], up], [BB.x + 35, up], [BB.x + 35, BB.y + BB.h - 4]];
  const bin = B(150, 392); return [p0, [p0[0], up], [bin[0], up], [bin[0], bin[1]]]; })();
const R_FEED = (() => { const gin = GP(893, 372);
  if (HX) return [[T1[0] - 6, T1[1]], [1022, T1[1]], [1022, gin[1]], gin];
  if (DUAL) return [[BB.x + BB.w - 4, 330], [1022, 330], [1022, gin[1]], gin];
  const bo = B(706, 300); return [[bo[0] - 4, bo[1]], [1022, bo[1]], [1022, gin[1]], gin]; })();
const R_RET = (() => { const go = GP(905, 254);
  if (P.gic <= 0 || SINGLE) return null;
  if (DUAL) return [go, [go[0], 130], [BB.x + 35, 130], [BB.x + 35, BB.y + 6]];
  const bi = B(560, 160); return [go, [go[0], 130], [bi[0], 130], [bi[0], bi[1] - 4]]; })();
const R_HW = (() => { const bo = B(640, 392); return [[bo[0], bo[1] - 6], [bo[0], 462], [TAP[0], 462], [TAP[0], TAP[1]]]; })();
const R_SUPPLY = DUAL ? [[BB.x + 35, 456], [B(200, 395)[0], 456], [B(200, 395)[0], B(200, 395)[1] - 4]] : null;

// layers
const CU = $("cute"), RL = $("real"), OC = $("objC"), OR = $("objR"), LC = $("labC"), LR = $("labR"), HITS = $("hits"), FX = $("fx");
OC.setAttribute("clip-path", "url(#cuteClip)");
