
// =====================================================================
// SWAP A PART: zoom in, compare options against the five stars, take out the old part, fit the new one
// =====================================================================
const CRIT = [["⏱️", "Heats quick"], ["🔋", "Low heat loss"], ["🎯", "Holds temp"], ["🧭", "Right pressure"], ["💰", "Cheap"]];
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

// ---------- a small picture for every option ----------
const MATC = { cu: ["#f2a46b", "#b8652f"], br: ["#f6cf63", "#a8862f"], ss: ["#e3e9ed", "#7d878e"], al: ["#f1f4f6", "#9aa3a8"] };
function optArt(key, v) {
  const o = OUT, S = (b) => `<svg viewBox="0 0 120 84" width="120" height="84">${b}</svg>`;
  const caps = (w, h, f, s, extra = "") => `<rect x="${60 - w / 2}" y="${42 - h / 2}" width="${w}" height="${h}" rx="${h / 2}" fill="${f}" stroke="${s}" stroke-width="4"/>${extra}`;
  const num = (t) => `<text x="60" y="80" text-anchor="middle" style="font:700 12px Fredoka,system-ui;fill:${o}">${t}</text>`;
  const zig = (w, col, sw) => { let d = `M${60 - w / 2} 40`; for (let x = 60 - w / 2, k = 0; x <= 60 + w / 2; x += 9, k++) d += ` L${x} ${k % 2 ? 32 : 48}`;
    return `<path d="${d}" stroke="${o}" stroke-width="${sw + 5}" fill="none" stroke-linejoin="round"/><path d="${d}" stroke="${col}" stroke-width="${sw}" fill="none" stroke-linejoin="round"/>`; };
  switch (key) {
    case "mat": return S(`<path d="M10 42 C25 10 40 74 55 42 C70 10 85 74 100 42 L112 42" stroke="${MATC[v][1]}" stroke-width="16" fill="none" stroke-linecap="round"/>
      <path d="M10 42 C25 10 40 74 55 42 C70 10 85 74 100 42 L112 42" stroke="${MATC[v][0]}" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M14 36 C25 12 35 50 50 36" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/>`);
    case "bm": return S(caps(96, 52, MATC[v][0], MATC[v][1]) + `<rect x="20" y="24" width="70" height="8" rx="4" fill="#fff" opacity=".6"/>`);
    case "bv": case "bb_v": { const w = Math.min(108, 26 + 46 * Math.sqrt(v)), h = Math.min(64, 18 + 26 * Math.sqrt(v));
      return S(caps(w, h, "#fff3e0", o, `<rect x="${60 - w / 2 + 6}" y="42" width="${w - 12}" height="${h / 2 - 6}" rx="6" fill="#9fd8ff"/>`)); }
    case "ins": { const f = { none: "none", wool: "url(#wool)", aer: "url(#aer)", vac: "#f4f8fb" }[v];
      return S((v === "none" ? "" : `<rect x="6" y="12" width="108" height="60" rx="30" fill="${f}" stroke="${o}" stroke-width="3" ${v === "vac" ? 'stroke-dasharray="4 5"' : ""}/>`) + caps(84, 40, "#ffd8c6", o)); }
    case "it": { const t = 3 + v * .9; return S(`<rect x="${14 - t / 2}" y="${24 - t / 2}" width="${92 + t}" height="${36 + t}" rx="${18 + t / 2}" fill="url(#wool)" stroke="${o}" stroke-width="3"/>` + caps(84, 32, "#ffd8c6", o)); }
    case "ts": case "tb": { const f = clamp((v - (key === "ts" ? 108 : 86)) / 22, .1, 1);
      return S(`<rect x="52" y="6" width="16" height="58" rx="8" fill="#fff" stroke="${o}" stroke-width="4"/><rect x="56" y="${60 - 50 * f}" width="8" height="${50 * f}" rx="4" fill="#ff5e6c"/><circle cx="60" cy="66" r="11" fill="#ff5e6c" stroke="${o}" stroke-width="4"/>`); }
    case "P": case "bb_P": return S(zig(84, "#ff7a45", 2 + v / 400) + `<rect x="${60 - 42}" y="12" width="84" height="60" rx="10" fill="#ff7a45" opacity="${clamp(v / 2400, .05, .35)}"/>`);
    case "geo": return S({ straight: `<path d="M10 42 H110" stroke="${o}" stroke-width="16" stroke-linecap="round"/><path d="M10 42 H110" stroke="#f2a46b" stroke-width="9" stroke-linecap="round"/>`,
      helix: `<path d="M10 42 C20 8 30 76 40 42 C50 8 60 76 70 42 C80 8 90 76 100 42 L110 42" stroke="${o}" stroke-width="13" fill="none"/><path d="M10 42 C20 8 30 76 40 42 C50 8 60 76 70 42 C80 8 90 76 100 42 L110 42" stroke="#f2a46b" stroke-width="7" fill="none"/>`,
      serp: `<path d="M10 20 H100 Q110 20 110 32 Q110 44 100 44 H20 Q10 44 10 56 Q10 66 20 66 H110" stroke="${o}" stroke-width="12" fill="none"/><path d="M10 20 H100 Q110 20 110 32 Q110 44 100 44 H20 Q10 44 10 56 Q10 66 20 66 H110" stroke="#f2a46b" stroke-width="6" fill="none"/>`,
      fin: `<path d="M10 42 H110" stroke="${o}" stroke-width="14"/><path d="M10 42 H110" stroke="#f2a46b" stroke-width="8"/>` + Array.from({ length: 11 }, (_, k) => `<line x1="${16 + k * 9}" x2="${16 + k * 9}" y1="20" y2="64" stroke="${o}" stroke-width="3"/>`).join("") }[v]);
    case "L": { const w = clamp(14 + v * 90, 16, 110); return S(`<path d="M${60 - w / 2} 42 H${60 + w / 2}" stroke="${o}" stroke-width="16" stroke-linecap="round"/><path d="M${60 - w / 2} 42 H${60 + w / 2}" stroke="#f2a46b" stroke-width="9" stroke-linecap="round"/>`); }
    case "d": { const r = 4 + v * 1.5; return S(`<circle cx="60" cy="42" r="${r + 5}" fill="#f2a46b" stroke="${o}" stroke-width="4"/><circle cx="60" cy="42" r="${r}" fill="#9fd8ff"/>`); }
    case "ctrl": return S({ th: `<circle cx="60" cy="42" r="28" fill="#dfe8ee" stroke="${o}" stroke-width="4"/><path d="M40 42 Q60 22 80 42" stroke="#c98a55" stroke-width="5" fill="none"/><rect x="50" y="62" width="20" height="14" fill="#c9a24a" stroke="${o}" stroke-width="3"/>`,
      ps: `<rect x="34" y="16" width="52" height="52" rx="26" fill="url(#metal)" stroke="${o}" stroke-width="4"/><circle cx="60" cy="42" r="10" fill="#ffd86b" stroke="${o}" stroke-width="3"/><rect x="54" y="66" width="12" height="14" fill="#dfe8ee" stroke="${o}" stroke-width="3"/>`,
      pid: `<rect x="16" y="16" width="88" height="52" rx="8" fill="#2c2f33" stroke="${o}" stroke-width="4"/><rect x="24" y="24" width="52" height="24" rx="3" fill="#120303"/><text x="50" y="42" text-anchor="middle" style="font:700 15px monospace;fill:#ff3b2f">93.5</text><circle cx="90" cy="36" r="6" fill="#ff7a45"/>` }[v]);
    case "gic": return S(`<path d="M14 64 V20 H106 V64" stroke="${o}" stroke-width="15" fill="none" stroke-linejoin="round"/><path d="M14 64 V20 H106 V64" stroke="#f2a46b" stroke-width="7" fill="none" stroke-linejoin="round"/>
      <circle cx="60" cy="20" r="11" fill="#ffd86b" stroke="${o}" stroke-width="3"/><circle cx="60" cy="20" r="${Math.max(1, v * 4)}" fill="#9fd8ff"/>` + (v === 0 ? `<path d="M50 10 L70 30 M70 10 L50 30" stroke="#e0577f" stroke-width="4"/>` : ""));
    case "gm": { const s = .55 + v * .12; return S(`<g transform="translate(60 42) scale(${s})"><rect x="-44" y="-36" width="88" height="14" rx="5" fill="#dfe8ee" stroke="${o}" stroke-width="4"/><ellipse cx="0" cy="-6" rx="46" ry="20" fill="#dfe8ee" stroke="${o}" stroke-width="4"/><rect x="-32" y="8" width="64" height="24" rx="8" fill="#dfe8ee" stroke="${o}" stroke-width="4"/></g>`); }
    case "trim": return S(`<ellipse cx="60" cy="34" rx="40" ry="18" fill="#dfe8ee" stroke="${o}" stroke-width="4"/><rect x="32" y="44" width="56" height="22" rx="8" fill="#dfe8ee" stroke="${o}" stroke-width="4"/>` + (v ? `<rect x="28" y="60" width="64" height="10" rx="5" fill="#ff7a45" stroke="${o}" stroke-width="3"/>` : ""));
    case "pump": return S(v === "vibe" ? `<rect x="14" y="24" width="92" height="38" rx="10" fill="#dfe8ee" stroke="${o}" stroke-width="4"/>${Array.from({ length: 7 }, (_, k) => `<line x1="${26 + k * 11}" x2="${26 + k * 11}" y1="30" y2="56" stroke="#f2a46b" stroke-width="5"/>`).join("")}`
      : `<rect x="12" y="20" width="60" height="44" rx="10" fill="#7d878e" stroke="${o}" stroke-width="4"/><circle cx="90" cy="42" r="20" fill="#dfe8ee" stroke="${o}" stroke-width="4"/>${[0, 60, 120].map(a => `<path d="M90 42 l0 -15" stroke="${o}" stroke-width="4" transform="rotate(${a} 90 42)"/>`).join("")}`);
    case "opv": return S(`<rect x="44" y="10" width="32" height="20" rx="4" fill="#ffd86b" stroke="${o}" stroke-width="4"/><path d="M50 32 l20 6 -20 6 20 6 -20 6 20 6" stroke="${o}" stroke-width="3" fill="none"/><rect x="40" y="64" width="40" height="10" fill="#dfe8ee" stroke="${o}" stroke-width="3"/>`);
    case "rec": return S({ none: `<path d="M10 42 H110" stroke="#7ec8ff" stroke-width="12" stroke-linecap="round"/>`,
      drain: `<rect x="34" y="18" width="52" height="48" rx="8" fill="#fff" stroke="${o}" stroke-width="4"/><path d="M42 26 l16 8 -16 8 16 8 -16 8" stroke="#f2a46b" stroke-width="4" fill="none"/><path d="M10 42 H34 M86 42 H110" stroke="#7ec8ff" stroke-width="10"/>`,
      jacket: caps(90, 44, "#ffd8c6", o) + Array.from({ length: 5 }, (_, k) => `<path d="M${30 + k * 14} 20 Q${38 + k * 14} 42 ${32 + k * 14} 64" stroke="#f2a46b" stroke-width="4" fill="none"/>`).join("") }[v]);
    case "eco": return S(`<circle cx="60" cy="42" r="28" fill="${v ? "#c9f2e4" : "#f2ebe6"}" stroke="${o}" stroke-width="4"/><text x="60" y="52" text-anchor="middle" style="font-size:28px">${v ? "🌙" : "☀️"}</text>`);
    case "clean": return S(`<circle cx="60" cy="42" r="28" fill="${v ? "#dff3ff" : "#f2ebe6"}" stroke="${o}" stroke-width="4"/><text x="60" y="52" text-anchor="middle" style="font-size:28px">${v ? "🫧" : "🚫"}</text>`);
    case "screen": return S(v ? `<rect x="18" y="18" width="84" height="48" rx="8" fill="#1d2b33" stroke="${o}" stroke-width="4"/><text x="60" y="48" text-anchor="middle" style="font:700 15px Fredoka;fill:#7fe0c8">93.5 °C</text>` : `<rect x="18" y="18" width="84" height="48" rx="8" fill="none" stroke="#c9a99a" stroke-width="4" stroke-dasharray="6 5"/>`);
    case "arch": return S({ hx: caps(96, 44, "#fff3e0", o, `<path d="M18 46 C30 30 40 62 52 46 C64 30 74 62 86 46 L102 46" stroke="#f2a46b" stroke-width="6" fill="none"/>`),
      single: caps(56, 40, "#fff3e0", o, `<rect x="38" y="44" width="44" height="14" rx="6" fill="#9fd8ff"/>`),
      dual: `<rect x="8" y="22" width="70" height="40" rx="20" fill="#fff3e0" stroke="${o}" stroke-width="4"/><rect x="86" y="14" width="26" height="56" rx="13" fill="#ffd1a8" stroke="${o}" stroke-width="4"/>` }[v]);
  }
  return S(`<circle cx="60" cy="42" r="26" fill="#fff" stroke="${o}" stroke-width="4"/>`);
}

// ---------- zoom the window onto a part ----------
let swapping = null;
function setView(x, y, w, h) { $("m").setAttribute("viewBox", `${x.toFixed(1)} ${y.toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}`); }
function animView(to, ms, done) {
  const vb = $("m").getAttribute("viewBox").split(/\s+/).map(Number), t0 = performance.now();
  const step = (now) => { const f = clamp((now - t0) / ms, 0, 1), e = f < .5 ? 2 * f * f : 1 - Math.pow(-2 * f + 2, 2) / 2;
    setView(...vb.map((v, i) => v + (to[i] - v) * e)); setSplit(split); if (f < 1) requestAnimationFrame(step); else if (done) done(); };
  requestAnimationFrame(step);
}
function openSwap(dev) {
  const S = D.swap[dev]; if (!S || swapping) return;
  const hitEl = HITLIST.find(h => h.getAttribute("data-dev") === dev);
  let bb = { x: 600, y: 300, width: 200, height: 120 }; try { bb = hitEl.getBBox(); } catch (e) {}
  const w = Math.max(bb.width * 2.1, bb.height * 2.4 * VW / VHH, 560), h = w * VHH / VW;
  const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2 + h * .2;      // leave room for the tray at the bottom
  swapping = { dev, S, hitEl, bb };
  LC.style.display = LR.style.display = "none"; prompt.classList.add("hide"); ring.style.display = "none"; $("tip").style.display = "none";
  hitEl.classList.add("flash");
  animView([clamp(cx - w / 2, 0, VW - w), clamp(cy - h / 2, VY, VY + VHH - h), w, h], 500);
  const tray = document.createElement("div"); tray.id = "tray";
  tray.innerHTML = `<div class="trh"><b>${S.icon} ${S.name}</b><span>${S.desc} <b>Drag a part onto the machine to fit it.</b> Hover to see its pros and cons.</span>
      <button class="btn" id="trC" style="display:none">↺ Undo all</button><button class="btn pri" id="trX">✕ Done</button></div>` +
    S.params.map((q, pi) => `<div class="trr"><div class="trl">${q.label}</div><div class="tro">` + q.opts.map((o, oi) =>
      `<div class="oc ${o.cur ? "cur" : ""}" data-p="${pi}" data-o="${oi}">${o.cur ? '<span class="cb">fitted now</span>' : ""}${optArt(q.key, Object.values(o.ch)[0])}
        <div class="ol">${o.label}</div><div class="os">${o.ok.map((v, j) => `<span style="opacity:${v ? 1 : .25}">${CRIT[j][0]}</span>`).join("")}</div></div>`).join("") + `</div></div>`).join("");
  $("cmp").appendChild(tray);
  const tip = document.createElement("div"); tip.id = "ocTip"; $("cmp").appendChild(tip);
  $("trX").onclick = closeSwap;
  $("trC").onclick = () => { swapping.pending = {}; if (swapping.kept) { swapping.kept.remove(); swapping.kept = null; }
    $("tray").querySelector(".trh span").innerHTML = "Changes undone. Drag a part onto the machine to fit it."; refreshTray(); };
  tray.querySelectorAll(".oc").forEach(c => {
    const o = S.params[+c.dataset.p].opts[+c.dataset.o];
    c.addEventListener("mouseenter", () => showTip(c, o, S));
    c.addEventListener("mouseleave", () => { tip.style.display = "none"; });
    c.addEventListener("pointerdown", (e) => { if (!c.classList.contains("cur")) dragOpt(e, c, o, S); });
  });
  swapping.pending = {}; swapping.kept = null;
  refreshTray();
}
// which option is in the machine right now: the original part, or one the player has dropped in
const optKey = (o) => o.ch.arch !== undefined ? "arch" : Object.keys(o.ch)[0];
const isFitted = (o) => { const p = swapping.pending, k = optKey(o); return k in p ? p[k] === o.ch[k] : o.cur; };
function refreshTray() {
  const S = swapping.S, n = Object.keys(swapping.pending).length;
  $("tray").querySelectorAll(".oc").forEach(c => {
    const o = S.params[+c.dataset.p].opts[+c.dataset.o], on = isFitted(o), isNew = on && !o.cur;
    c.classList.toggle("cur", on); c.classList.toggle("new", isNew);
    let bd = c.querySelector(".cb"); if (on && !bd) { bd = document.createElement("span"); bd.className = "cb"; c.prepend(bd); }
    if (bd) { if (on) bd.textContent = isNew ? "✓ just fitted" : "fitted now"; else bd.remove(); } });
  $("trX").textContent = n ? `✅ Done: switch on with ${n} new part${n > 1 ? "s" : ""}` : "✕ Done";
  $("trC").style.display = n ? "" : "none";
}
function showTip(c, o, S) {
  const tip = $("ocTip"), cur = S.cur, cr = c.getBoundingClientRect(), sr = $("cmp").getBoundingClientRect();
  tip.innerHTML = `<b>${o.label}</b>${o.cur ? " (fitted now)" : " vs the part fitted now"}` + CRIT.map((cc, j) => {
    const d = o.score[j] - cur.score[j], tol = [0.1, 0.5, 0.05, 0.02, 0.5][j];
    const cls = o.cur || Math.abs(d) < tol ? "same" : d < 0 ? "better" : "worse", word = { same: "= same", better: "▲ better", worse: "▼ worse" }[cls];
    return `<div class="tcr"><span>${cc[0]} ${cc[1]}</span><span><b>${o.vals[j]}</b> ${o.ok[j] ? "✅" : "❌"}</span><span class="b ${cls}">${word}</span></div>`; }).join("") +
    (o.why ? `<div style="margin-top:5px;font-size:12.5px">💡 ${o.why}</div>` : "");
  tip.style.display = "block";
  const tw = tip.offsetWidth, th = tip.offsetHeight;
  tip.style.left = clamp(cr.left - sr.left + cr.width / 2 - tw / 2, 6, sr.width - tw - 6) + "px";
  tip.style.top = Math.max(6, cr.top - sr.top - th - 8) + "px";
}
function slotRect() { const r = swapping.hitEl.getBoundingClientRect(); const pad = 30; return { l: r.left - pad, r: r.right + pad, t: r.top - pad, b: r.bottom + pad }; }
function dragOpt(e, c, o, S) {
  e.preventDefault(); $("ocTip").style.display = "none";
  const ghost = c.cloneNode(true); ghost.classList.add("ghost"); document.body.appendChild(ghost);
  const inSlot = (ev) => { const s = slotRect(); return ev.clientX > s.l && ev.clientX < s.r && ev.clientY > s.t && ev.clientY < s.b; };
  const mv = (ev) => { ghost.style.left = (ev.clientX - 62) + "px"; ghost.style.top = (ev.clientY - 50) + "px"; swapping.hitEl.classList.toggle("hot", inSlot(ev)); };
  const up = (ev) => { document.removeEventListener("pointermove", mv); document.removeEventListener("pointerup", up); swapping.hitEl.classList.remove("hot");
    if (inSlot(ev)) { ghost.remove(); fit(o, S); } else { ghost.style.transition = "all .25s"; const r = c.getBoundingClientRect(); ghost.style.left = r.left + "px"; ghost.style.top = r.top + "px"; ghost.style.opacity = 0; setTimeout(() => ghost.remove(), 260); } };
  mv(e); document.addEventListener("pointermove", mv); document.addEventListener("pointerup", up);
}
function fit(o, S) {
  const { bb, dev } = swapping, cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
  const k = optKey(o), prev = S.params.flatMap(q => q.opts).find(x => optKey(x) === k && isFitted(x)) || { label: "old part" };
  const L = swapping.L || (swapping.L = el("g", {}, FX));
  if (swapping.kept) swapping.kept.remove();
  const oldI = partIcon(dev, prev.label, L), newI = partIcon(dev, o.label, L);
  newI.style.pointerEvents = "none"; oldI.style.pointerEvents = "none";
  oldI.setAttribute("transform", `translate(${cx} ${cy}) scale(.8)`); newI.setAttribute("transform", `translate(${cx} ${cy}) scale(.1)`); newI.style.opacity = 0;
  const t0 = performance.now();
  const anim = (now) => { const f = clamp((now - t0) / 900, 0, 1);
    oldI.setAttribute("transform", `translate(${cx + f * 260} ${cy - Math.sin(f * Math.PI) * 120 + f * 140}) rotate(${f * 40}) scale(${.8 - f * .4})`); oldI.style.opacity = 1 - f;
    const g2 = clamp((f - .35) / .65, 0, 1); newI.setAttribute("transform", `translate(${cx} ${cy}) scale(${.1 + g2 * .75})`); newI.style.opacity = g2;
    if (f < 1) requestAnimationFrame(anim); else oldI.remove(); };
  requestAnimationFrame(anim);
  swapping.kept = newI;
  Object.assign(swapping.pending, o.ch);
  if (o.cur) for (const kk of Object.keys(o.ch)) delete swapping.pending[kk];      // dragged the original part back in
  $("tray").querySelector(".trh span").innerHTML = `✅ <b>${o.label}</b> is in. Keep swapping, or press <b>Done</b> to switch the machine on with your new parts.`;
  refreshTray();
}
function closeSwap() {
  if (!swapping) return;
  const ch = swapping.pending || {};
  if (Object.keys(ch).length) {
    $("trX").disabled = true; $("trX").textContent = "🔌 Switching on…";
    $("tray").querySelector(".trh span").innerHTML = "Rebuilding the machine with your new parts. It starts cold, so the morning begins again…";
    send({ type: "swap", changes: ch }); return;
  }
  swapping.hitEl.classList.remove("flash"); if (swapping.L) swapping.L.remove();
  ["tray", "ocTip"].forEach(id => { const e = $(id); if (e) e.remove(); });
  animView([0, VY, VW, VHH], 450, () => { LC.style.display = LR.style.display = labelsOn ? "" : "none"; $("tip").style.display = MODE === "plain" ? "none" : ""; });
  swapping = null; if (MODE === "free") updatePrompt(); else ask(null);
}
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeSwap(); });
function swapDrop(d) { d.obj.set(...d.from); }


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
