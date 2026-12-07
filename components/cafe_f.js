
// =====================================================================
// THE CAFÉ GAME: orders, cups, milk, steaming, latte art, feedback
// =====================================================================
const DR = D.drinks || {}, MK = D.milks || {}, ORD = D.orders || [];
const GOALS = D.goals || [];          // machine-level goal results (same five stars as the app)
const G = { state: MODE === "free" ? "intro" : "watch", k: 0, results: [], running: false, rate: 1, say: null,
  cupAt: "stack", jugAt: "home", leverDown: false, steamOn: false, hwOn: false, milk: null, milkT: 5, coffee: 0, water: 0, milkIn: 0, art: false,
  phase(t) { const st = this.state; if (st === "intro") return "off"; if (st === "warm") return "warm"; if (st === "review" || st === "replay") return "done";
    if (st === "await_cup" && this.k === 0 && !this.results.length) return "ready"; return "o" + Math.min(this.k, 3); } };
let T = MODE === "free" ? 0 : clamp(D.start || 0, 0, D.tend);
const prompt = $("prompt");
const svgPt = (x, y) => { const r = $("m").getBoundingClientRect(), c = $("cmp").getBoundingClientRect();
  return [r.left - c.left + x / VW * r.width, r.top - c.top + (y - VY) / VHH * r.height]; };
function ask(text, x, y, ringAt) {
  if (!text) { prompt.classList.add("hide"); ring.style.display = "none"; return; }
  prompt.innerHTML = text; prompt.classList.remove("hide");
  const [px, py] = svgPt(x, y); prompt.style.left = px + "px"; prompt.style.top = py + "px";
  if (ringAt) { ring.setAttribute("cx", ringAt[0]); ring.setAttribute("cy", ringAt[1]); ring.setAttribute("r", ringAt[2] || 34); ring.style.display = ""; }
  else ring.style.display = "none";
}
const orderOf = (k) => ORD[k] || { drink: "espresso", milk: null, milk_g: 0, water_g: 0, name: "Guest" };
function renderOrders() {
  const box = $("orders"); if (MODE !== "free" || !ORD.length) { box.style.display = "none"; return; }
  box.innerHTML = ORD.map((o, i) => { const d = DR[o.drink], r = G.results[i], m = o.milk ? MK[o.milk] : null;
    const cls = r ? "done" : (i === G.k && G.state !== "intro" && G.state !== "warm" && G.state !== "review" ? "now" : "");
    const st = r ? `<span style="color:#f5b700">${"★".repeat(r.stars)}</span><span style="color:#ead8cc">${"★".repeat(5 - r.stars)}</span>` : (cls ? "⏳ making it…" : "");
    return `<div class="tk ${cls}"><div class="who"><span><span class="num">${i + 1}</span>${o.name}</span><span>${d.icon}</span></div>
      <div class="dr">${d.name}</div><div class="mk">${m ? m.icon + " " + m.name : o.water_g ? "🫖 + hot water" : "no milk"}</div><div class="st">${st}</div></div>`; }).join("");
}
function substeps() {
  const box = $("nSteps"); if (MODE !== "free" || ["intro", "warm", "review", "replay"].includes(G.state)) { box.innerHTML = ""; return; }
  const o = orderOf(G.k), list = [["cup", "Cup on the tray"], ["shot", "Pull the shot"]];
  if (o.water_g) list.push(["hw", "Hot water"]);
  if (o.milk_g) list.push(["milk", "Pick the milk"], ["steam", "Steam it"], ["pour", "Pour"]);
  list.push(["serve", "Serve"]);
  const order = ["await_cup", "await_lever", "shot", "await_tap_move", "await_tap", "hw", "await_milk", "await_jug", "await_steam", "steam_wait", "steaming", "await_pour", "pouring", "await_serve", "feedback"];
  const stepOf = { await_cup: "cup", await_lever: "shot", shot: "shot", await_tap_move: "hw", await_tap: "hw", hw: "hw", await_milk: "milk", await_jug: "steam", await_steam: "steam", steam_wait: "steam", steaming: "steam", await_pour: "pour", pouring: "pour", await_serve: "serve", feedback: "serve" };
  const cur = stepOf[G.state], ci = list.findIndex(l => l[0] === cur);
  box.innerHTML = list.map((l, i) => `<em class="${i === ci ? "on" : i < ci ? "ok" : ""}">${i < ci ? "✓ " : ""}${l[1]}</em>`).join("");
}
function setState(st, say) {
  G.state = st; G.say = say || null; renderOrders(); substeps(); updatePrompt(); lastNarr = "";
  const lock = MODE === "free" && st !== "replay"; $("track").classList.toggle("lock", lock);
}
function updatePrompt() {
  const o = orderOf(G.k), cupPos = ST[G.cupAt] || ST.group;
  switch (G.state) {
    case "intro": ask("Press ▶ to switch the machine on", 560, 300); break;
    case "warm": ask(null); break;
    case "await_cup": ask(`☕ ${G.k === 0 ? "Ready! " : ""}Order ${G.k + 1}: <b>${DR[o.drink].name}</b> for ${o.name}.<br>Drag a cup onto the drip tray under the group.`, ST.group[0] - 60, 440, [ST.stack[0] + 6, ST.stack[1] - 90, 60]); break;
    case "await_lever": ask("Click the lever to brew!", GP(1046, 192)[0], GP(1046, 192)[1] - 24, [...GP(1040, 200), 32]); break;
    case "shot": ask(null); break;
    case "await_tap_move": ask("Americano: drag the cup under the hot-water tap", TAP[0], 420, [TAP[0], 560, 46]); break;
    case "await_tap": ask("Click the blue tap to add hot water", TAP[0] - 26, 426, [TAP[0] - 26, 448, 22]); break;
    case "await_milk": ask(`Click the milk jug to pick <b>${MK[o.milk].name.toLowerCase()}</b>`, ST.jugHome[0] - 200, ST.jugHome[1] - 20, [ST.jugHome[0], ST.jugHome[1] - 46, 58]); break;
    case "await_jug": ask("Drag the jug up under the steam wand", WAND_X, 440, [ST.wand[0], ST.wand[1] - 46, 56]); break;
    case "await_steam": ask("Click the steam knob to start steaming", WAND_X, WAND_TOP - 6, [WAND_X, WAND_TOP + 22, 28]); break;
    case "steam_wait": ask("Single boiler: waiting for it to heat up to steam temperature…", WAND_X, WAND_TOP - 6); break;
    case "steaming": { const m = MK[G.milk]; ask(`Stop between <b>${m.lo}–${m.hi} °C</b>! Click the steam knob to stop.`, WAND_X, WAND_TOP - 6, [WAND_X, WAND_TOP + 22, 28]); break; }
    case "await_pour": ask("Drag the jug over to the cup to pour", ST.wand[0] + 20, 470, [cupPos[0], cupPos[1] - 40, 52]); break;
    case "await_serve": ask(`Drag the drink to the 🛎️ Pick-up for ${o.name}`, 1360, 650, [ST.serve[0], ST.serve[1], 48]); break;
    default: ask(null);
  }
}

// ---------- dragging ----------
let dragging = null;
const toSvg = (e) => { const pt = $("m").createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; const p = pt.matrixTransform($("m").getScreenCTM().inverse()); return [p.x, p.y]; };
const near = (a, b, r) => Math.hypot(a[0] - b[0], a[1] - b[1]) < r;
function makeDraggable(obj, kind) {
  for (const g of [obj.c.g, obj.r.g]) { g.classList.add("drg");
    g.addEventListener("pointerdown", (e) => {
      if (!canDrag(kind)) { if (kind === "jug" && G.state === "await_milk") openMilk(); return; }
      e.preventDefault(); e.stopPropagation(); const [x, y] = toSvg(e);
      dragging = { obj, kind, dx: obj.x - x, dy: obj.y - y, from: [obj.x, obj.y] }; $("m").setPointerCapture(e.pointerId); }); }
}
function canDrag(kind) {
  if (MODE !== "free") return false;
  if (kind === "stack") return G.state === "await_cup";
  if (kind === "cup") return ["await_tap_move", "await_serve"].includes(G.state);
  if (kind === "jug") return ["await_jug", "await_pour"].includes(G.state);
  return false;
}
STACK.forEach(c => makeDraggable(c, "stack"));
makeDraggable(CUP, "cup"); makeDraggable(JUG, "jug");
$("m").addEventListener("pointermove", (e) => { if (!dragging) return; const [x, y] = toSvg(e); dragging.obj.set(x + dragging.dx, y + dragging.dy); });
$("m").addEventListener("pointerup", (e) => { if (!dragging) return; const d = dragging; dragging = null; drop(d); });
function drop(d) {
  if (d.kind.startsWith("part_")) { swapDrop(d); return; }
  const at = [d.obj.x, d.obj.y];
  if (d.kind === "stack") {
    if (near(at, ST.group, 120)) { d.obj.hide(true); d.obj.set(...ST.stack); G.stackLeft = (G.stackLeft ?? 4) - 1; placeCup(); return; }
  } else if (d.kind === "cup") {
    if (G.state === "await_tap_move" && near(at, ST.tap, 110)) { CUP.set(...ST.tap); G.cupAt = "tap"; setState("await_tap"); return; }
    if (G.state === "await_serve" && (at[0] > 1300 || near(at, ST.serve, 160))) { CUP.set(...ST.serve); serve(); return; }
  } else if (d.kind === "jug") {
    if (G.state === "await_jug" && near(at, ST.wand, 110)) { JUG.set(...ST.wand); G.jugAt = "wand"; setState("await_steam"); return; }
    const cp = ST[G.cupAt];
    if (G.state === "await_pour" && near([at[0], at[1] - 40], [cp[0], cp[1] - 40], 130)) { JUG.set(cp[0] - 70, cp[1] - 40); pour(); return; }
  }
  d.obj.set(...d.from);
}
function placeCup() {
  CUP.hide(false); CUP.set(...ST.group); G.cupAt = "group"; G.coffee = G.water = G.milkIn = 0; G.art = false; refreshCup();
  STACK.forEach((c, i) => c.hide(i >= (G.stackLeft ?? 4)));
  const a = D.at[G.k]; T = a - 1.5;
  setState("await_lever", ["👍", "Cup in place", `Customers are here! It's ${fmt(a)} on the café clock. Click the lever to start the pump.`]);
}
function refreshCup() { cupFill(G.coffee, G.water, G.milkIn, G.art, G.coffee > .3); }

// ---------- clicks on the machine ----------
// the lever, the steam knob and the hot-water tap are clicked
ACT.lever.addEventListener("click", () => { if (G.state === "await_lever") { G.leverDown = true; T = D.at[G.k]; G.running = true; G.rate = 3;
  setState("shot", null); } });
ACT.tap.addEventListener("click", () => { if (G.state !== "await_tap") return; const e = EV[G.k]; T = e.hw[0]; G.hwOn = true; G.running = true; G.rate = 3; setState("hw"); });
ACT.knob.addEventListener("click", () => {
  if (G.state === "await_steam") { const e = EV[G.k], te = D.at[G.k] + D.shot;
    G.milkT = 5; G.running = true; G.rate = 3;
    if (SINGLE) T = Math.max(T, te + 10); else if (e.steam) T = e.steam[0];
    if (e.steam && e.steam[0] > T + 1) { setState("steam_wait", ["⏳", "Heating up to steam", `A single boiler has to switch from brew temperature (${P.tb} °C) to steam temperature. The ${P.P} W heater is working hard; the customer waits.`]); }
    else { if (e.steam) T = e.steam[0]; G.steamOn = true; G.rate = 3; setState("steaming"); }
  } else if (G.state === "steaming") { G.steamOn = false; G.running = false; const o = orderOf(G.k);
    jugFill(Math.min(1, .35 + o.milk_g / 300), .9, MK[G.milk].color, false); thermo.setAttribute("opacity", 0); setState("await_pour"); if (auto.on) auto.next(); }
});
JUG.c.g.addEventListener("click", () => { if (G.state === "await_milk") openMilk(); });
JUG.r.g.addEventListener("click", () => { if (G.state === "await_milk") openMilk(); });

// ---------- milk choice (zoomed in on the jug) ----------
const modal = $("modal"), card = $("card");
function openModal(html) { card.innerHTML = html; modal.classList.add("on"); }
function closeModal() { modal.classList.remove("on"); card.innerHTML = ""; }
// a little gable-top milk carton
function cartonSVG(k, m, w = 92) {
  const band = { whole: "#3d9be0", skim: "#7fd8c3", oat: "#e0a800" }[k] || "#ff7aa2";
  return `<svg viewBox="0 0 92 130" width="${w}" height="${w * 130 / 92}">
    <path d="M14 36 L46 10 L78 36 Z" fill="#f4efe6" stroke="#4a2c2a" stroke-width="4" stroke-linejoin="round"/>
    <rect x="40" y="2" width="12" height="12" rx="2" fill="#f4efe6" stroke="#4a2c2a" stroke-width="3"/>
    <rect x="14" y="36" width="64" height="88" rx="6" fill="#fff" stroke="#4a2c2a" stroke-width="4"/>
    <rect x="14" y="58" width="64" height="26" fill="${band}"/>
    <text x="46" y="76" text-anchor="middle" style="font:700 12px Fredoka,system-ui;fill:#fff">${m.name.split(" ")[0].toUpperCase()}</text>
    <circle cx="30" cy="102" r="5" fill="#4a2c2a"/><circle cx="62" cy="102" r="5" fill="#4a2c2a"/><path d="M38 110 q8 6 16 0" stroke="#4a2c2a" stroke-width="3" fill="none" stroke-linecap="round"/>
    <text x="46" y="52" text-anchor="middle" style="font-size:14px">${m.icon}</text></svg>`;
}
function openMilk() {
  const o = orderOf(G.k);
  openModal(`<button class="x" id="mx">✕</button><h3>🥛 Fill the milk jug</h3><p class="sub">${o.name} ordered a <b>${DR[o.drink].name}</b> with <b>${MK[o.milk].name.toLowerCase()}</b>
    (${o.milk_g} g). Drag a carton over the jug to pour it in.</p>
    <div style="display:flex;gap:24px;align-items:flex-end;justify-content:center;flex-wrap:wrap">
      <div class="cartons" style="margin:0">${Object.entries(MK).map(([k, m]) => `<div class="carton" data-k="${k}" title="${m.note}">${cartonSVG(k, m)}<b>${m.name}</b>
        <small>${m.cp.toFixed(2)} kJ/kg·K · steam to ${m.lo}–${m.hi} °C</small></div>`).join("")}</div>
      <div class="dropz" id="dz" style="width:190px;height:220px;margin:0;position:relative;border-radius:24px">
        <svg viewBox="0 0 190 220" width="190" height="220" style="position:absolute;inset:0">
          <defs><clipPath id="jIn"><path d="M48 92 L142 92 L132 196 Q131 202 124 202 L66 202 Q59 202 58 196 Z"/></clipPath></defs>
          <path d="M44 88 L146 88 L160 76 L150 100 L134 198 Q133 206 124 206 L66 206 Q57 206 56 198 Z" fill="#e7eef2" fill-opacity=".6" stroke="#4a2c2a" stroke-width="5" stroke-linejoin="round"/>
          <path d="M46 108 q-30 6 -26 40 q4 22 26 22" stroke="#4a2c2a" stroke-width="9" fill="none" stroke-linecap="round"/>
          <g clip-path="url(#jIn)"><rect id="jMilk" x="40" y="202" width="110" height="0" fill="#fffdf6"/></g>
          <text id="dzT" x="95" y="150" text-anchor="middle" style="font:700 14px Fredoka,system-ui;fill:#e0577f">drop here</text>
          <path id="pourO" d="M0 0" stroke="#cdbba4" stroke-width="10" fill="none" stroke-linecap="round" opacity="0"/>
          <path id="pourS" d="M0 0" stroke="#fffdf6" stroke-width="7" fill="none" stroke-linecap="round" opacity="0"/>
          <g id="pourC" opacity="0"></g>
        </svg></div></div>`);
  $("mx").onclick = closeModal;
  card.querySelectorAll(".carton").forEach(c => {
    c.addEventListener("pointerdown", (e) => { e.preventDefault(); const ghost = c.cloneNode(true); ghost.classList.add("drag"); document.body.appendChild(ghost);
      const inZ = (ev) => { const r = $("dz").getBoundingClientRect(); return ev.clientX > r.left - 30 && ev.clientX < r.right + 30 && ev.clientY > r.top - 60 && ev.clientY < r.bottom; };
      const mv = (ev) => { ghost.style.left = (ev.clientX - 75) + "px"; ghost.style.top = (ev.clientY - 70) + "px"; ghost.style.transform = inZ(ev) ? "rotate(-35deg)" : "rotate(-4deg)"; $("dz").classList.toggle("hot", inZ(ev)); };
      const up = (ev) => { document.removeEventListener("pointermove", mv); document.removeEventListener("pointerup", up); ghost.remove(); $("dz").classList.remove("hot");
        if (inZ(ev)) pourMilk(c.dataset.k); };
      mv(e); document.addEventListener("pointermove", mv); document.addEventListener("pointerup", up); }); });
}
// the carton tips over the jug and the milk pours out of its spout
function pourMilk(k) {
  const m = MK[k], o = orderOf(G.k), lvl = Math.min(1, .35 + o.milk_g / 300);
  card.querySelectorAll(".carton").forEach(c => c.style.pointerEvents = "none");
  const SP = [104, 70];                 // where the spout ends up, just above the jug's mouth
  const pc = $("pourC"); pc.innerHTML = `<g id="ctn">${cartonSVG(k, m).replace(/<\/?svg[^>]*>/g, "")}</g>`;
  // the carton turns about its spout (the cap at the top, local point 46,6)
  const tilt = (deg) => $("ctn").setAttribute("transform", `translate(${SP[0]} ${SP[1]}) rotate(${deg}) scale(.6) translate(-46 -6)`);
  pc.setAttribute("opacity", 1); $("dzT").textContent = ""; $("pourS").setAttribute("stroke", m.color); $("jMilk").setAttribute("fill", m.color);
  $("pourS").setAttribute("stroke-width", 7);
  const t0 = performance.now();
  const step = (now) => { const f = clamp((now - t0) / 2000, 0, 1);
    const tip = clamp(f / .22, 0, 1), back = clamp((f - .9) / .1, 0, 1);
    tilt(-60 - 75 * tip + 30 * back);                    // tips over, pours, then rights itself a little
    const pouring = f > .2 && f < .92, g = clamp((f - .2) / .72, 0, 1);
    const h = 104 * lvl * g; $("jMilk").setAttribute("y", 202 - h); $("jMilk").setAttribute("height", h);
    // the stream leaves the spout moving sideways, then falls in a curve into the jug
    const sd = `M${SP[0] - 2} ${SP[1] + 2} Q${SP[0] - 10} ${SP[1] + 26} ${SP[0] - 12} ${200 - h}`;
    for (const id of ["pourS", "pourO"]) { $(id).setAttribute("opacity", pouring ? 1 : 0); $(id).setAttribute("d", sd); }
    if (f < 1) requestAnimationFrame(step); else setTimeout(() => pickMilk(k), 350); };
  requestAnimationFrame(step);
}
function pickMilk(k) {
  const o = orderOf(G.k); G.milk = k; closeModal(); jugFill(Math.min(1, .35 + o.milk_g / 300), 0, MK[k].color, false);
  const wrong = k !== o.milk;
  setState("await_jug", wrong ? ["🤔", "Hmm, wrong milk?", `${o.name} asked for ${MK[o.milk].name.toLowerCase()}, but this is ${MK[k].name.toLowerCase()}. You can carry on, but they'll notice.`] : null);
}

// ---------- pouring and latte art (zoomed in on the cup) ----------
function pour() {
  const o = orderOf(G.k), m = MK[G.milk], ok = G.milkT >= m.lo - 2 && G.milkT <= m.hi + 2, right = G.milk === o.milk;
  const heart = ok && right, foamy = o.drink === "cappuccino", mc = m.color;
  setState("pouring");
  openModal(`<h3>🎨 Pouring the ${DR[o.drink].name.toLowerCase()}</h3><p class="sub">Milk at ${G.milkT.toFixed(0)} °C · ${m.name}</p>
   <svg viewBox="0 0 400 320" style="max-width:440px;display:block;margin:0 auto">
    <defs><clipPath id="cupTop"><circle cx="200" cy="180" r="110"/></clipPath>
      <radialGradient id="crem" cx="50%" cy="48%" r="52%"><stop offset="0" stop-color="#c9884e"/><stop offset=".55" stop-color="#9b5a2e"/>
        <stop offset=".86" stop-color="#6e3818"/><stop offset=".95" stop-color="#8a4c24"/><stop offset="1" stop-color="#3e1d0b"/></radialGradient>
      <radialGradient id="foam" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#fffdf8"/><stop offset=".75" stop-color="${mc}"/><stop offset="1" stop-color="#efe0c8"/></radialGradient>
      <filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.3"/></filter>
      <filter id="softer" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3.5"/></filter>
      <filter id="crTex"><feTurbulence type="fractalNoise" baseFrequency=".055" numOctaves="3" seed="4"/>
        <feColorMatrix values="0 0 0 0 .35  0 0 0 0 .17  0 0 0 0 .06  0 0 0 .9 -.25"/><feComposite in2="SourceGraphic" operator="in"/></filter></defs>
    <circle cx="200" cy="180" r="128" fill="#fff" stroke="#4a2c2a" stroke-width="8"/>
    <path d="M318 160 q50 0 46 30 q-4 22 -40 18" stroke="#4a2c2a" stroke-width="16" fill="none" stroke-linecap="round"/>
    <g clip-path="url(#cupTop)"><circle cx="200" cy="180" r="110" fill="url(#crem)"/>
      <circle cx="200" cy="180" r="110" fill="#000" filter="url(#crTex)" opacity=".55"/>
      <circle id="base" cx="200" cy="190" r="0" fill="#c99a6c" opacity=".5" filter="url(#softer)"/>
      <g id="swirl" filter="url(#soft)"></g>
      <g id="hearts" opacity="0" transform="rotate(-4 200 190)">
        <path d="M200 266 C150 236 112 200 116 160 C120 126 160 112 186 132 C194 138 199 146 200 152 C201 146 206 138 214 132 C240 112 280 126 284 160 C288 200 250 236 200 266 Z" fill="#b57d50" opacity=".55" filter="url(#softer)"/>
        <path d="M200 262 C152 233 118 199 122 162 C126 131 162 118 186 136 C194 142 199 149 200 155 C201 149 206 142 214 136 C238 118 274 131 278 162 C282 199 248 233 200 262 Z" fill="url(#foam)" filter="url(#soft)"/>
        <path d="M200 240 C164 218 140 192 144 166 C147 145 170 137 188 150 C194 154 198 160 200 166 C202 160 206 154 212 150 C230 137 253 145 256 166 C260 192 236 218 200 240 Z" fill="#c08a5e" opacity=".7" filter="url(#soft)"/>
        <path d="M200 233 C168 214 148 191 151 168 C154 150 173 144 189 155 C194 158 198 164 200 169 C202 164 206 158 211 155 C227 144 246 150 249 168 C252 191 232 214 200 233 Z" fill="url(#foam)" filter="url(#soft)"/>
        <path d="M200 214 C176 199 162 184 165 170 C167 159 180 155 191 162 C195 165 198 169 200 173 C202 169 205 165 209 162 C220 155 233 159 235 170 C238 184 224 199 200 214 Z" fill="#c4906a" opacity=".6" filter="url(#soft)"/>
        <path d="M200 207 C180 195 170 184 172 173 C174 165 184 162 192 167 C196 170 198 173 200 177 C202 173 204 170 208 167 C216 162 226 165 228 173 C230 184 220 195 200 207 Z" fill="url(#foam)" filter="url(#soft)"/>
        <ellipse cx="172" cy="150" rx="20" ry="9" fill="#fff" opacity=".35" transform="rotate(-25 172 150)" filter="url(#softer)"/></g>
      <path id="line" d="M200 120 L200 120" stroke="${mc}" stroke-width="3" stroke-linecap="round" opacity=".9" filter="url(#soft)"/></g>
    <g id="jugT"><path d="M150 -20 L250 -20 L262 -30 L256 -8 L246 40 L154 40 Z" fill="#dfe8ee" stroke="#4a2c2a" stroke-width="5" stroke-linejoin="round"/></g>
    <path id="stream" d="M200 30 L200 180" stroke="${mc}" stroke-width="10" stroke-linecap="round"/>
   </svg><p id="artTxt" style="text-align:center;font-weight:700;font-size:18px;margin:4px 0 0">${heart ? "Wiggle, wiggle… then pull through!" : "Pouring…"}</p>`);
  const sw = card.querySelector("#swirl"), t0 = performance.now(), T_ALL = 4200;
  let lastX = 200;
  const anim = (now) => {
    const f = clamp((now - t0) / T_ALL, 0, 1), base = card.querySelector("#base"); if (!base) return;
    let sx = 200, sy = 180;
    if (f < .3) {                                   // 1. pour high: the milk dives under the crema and lightens it
      base.setAttribute("r", 100 * f / .3);
    } else if (f < .72 || !heart) {                 // 2. drop the jug low and wiggle it back and forth
      const g = (f - .3) / .42;
      sx = 200 + Math.sin(g * 26) * (heart ? 38 * (1 - g * .4) : 18); sy = 205 - g * 70;
      const r = 5 + 10 * Math.abs(Math.cos(g * 26));
      el("ellipse", { cx: sx, cy: sy, rx: r * 1.4, ry: r * .7, fill: mc, opacity: heart ? .85 : .6 }, sw);
      el("path", { d: `M${lastX} ${sy + 6} Q${(lastX + sx) / 2} ${sy - 10} ${sx} ${sy + 6}`, stroke: mc, "stroke-width": 4, fill: "none", opacity: .7 }, sw);
      lastX = sx;
    } else {                                        // 3. the swirls settle into a heart, then pull through the middle
      const g = (f - .72) / .28;
      card.querySelector("#hearts").setAttribute("opacity", Math.min(1, g * 1.6));
      sw.setAttribute("opacity", Math.max(0, 1 - g * 1.8));
      if (g > .45) { const p = (g - .45) / .55; card.querySelector("#line").setAttribute("d", `M200 118 L200 ${118 + 150 * p}`); card.querySelector("#line").setAttribute("stroke-width", 4 - 2 * p); sx = 200; sy = 118 + 150 * p; }
    }
    card.querySelector("#stream").setAttribute("d", `M200 30 Q${(200 + sx) / 2} ${(30 + sy) / 2 - 10} ${sx} ${sy}`);
    card.querySelector("#jugT").setAttribute("transform", `translate(${sx - 200} ${f > .3 ? 24 : 0})`);
    card.querySelector("#stream").setAttribute("opacity", f < .97 ? .95 : 0);
    if (f < 1) requestAnimationFrame(anim);
    else { card.querySelector("#artTxt").textContent = heart ? "💗 A lovely heart!" : !right ? "Hmm, that's not the milk they asked for." : G.milkT > m.hi ? "😬 Too hot: the foam went big and bubbly." : "🫤 Too cool: the milk is thin and won't hold a pattern.";
      setTimeout(() => { closeModal(); G.milkIn = Math.min(1, o.milk_g / 200); G.art = heart && !foamy; refreshCup(); JUG.set(...ST.jugHome); G.jugAt = "home"; jugFill(0, 0, null, false);
        setState("await_serve"); if (auto.on) auto.next(); }, 1000); } };
  requestAnimationFrame(anim);
}

// ---------- serving and feedback ----------
const SHOTS = D.shotStats || [];
function serve() {
  const k = G.k, o = orderOf(k), sh = SHOTS[k], gl = GOALS;
  const temp = sh.mean >= 92 && sh.mean <= 95 && sh.swing <= 3, pres = sh.bar >= 8.5 && sh.bar <= 9.5;
  const crit = [
    ["⏱️", "Heats quick", gl[0].ok, gl[0].value],
    ["🔋", "Low heat loss", gl[1].ok, gl[1].value],
    ["🎯", "Brew temperature", temp, `${sh.mean.toFixed(1)} °C, swings ${sh.swing.toFixed(1)} K`],
    ["🧭", "Brew pressure", pres, `${sh.bar.toFixed(1)} bar`],
    ["💰", "Cheap", gl[4].ok, gl[4].value]];
  const stars = crit.filter(c => c[2]).length;
  let milkLine = null, milkOk = true;
  if (o.milk_g) { const m = MK[G.milk]; const right = G.milk === o.milk, ok = G.milkT >= m.lo - 2 && G.milkT <= m.hi + 2; milkOk = right && ok;
    milkLine = `${right ? "✓" : "✗"} ${m.name}, steamed to ${G.milkT.toFixed(0)} °C ${ok ? "(just right)" : G.milkT > m.hi ? "(too hot)" : "(too cool)"}${G.wait > 0.5 ? ` · waited ${G.wait.toFixed(0)} s for steam` : ""}`; }
  const taste = (sh.mean > 95 ? "a bit bitter and burnt" : sh.mean < 92 ? "a bit sour and thin" : "sweet and balanced") + (sh.swing > 3 && sh.mean >= 92 && sh.mean <= 95 ? ", though the flavour changed as the temperature drifted during the shot" : "");
  const pt = sh.bar > 9.5 ? " It ran a little fast and harsh." : sh.bar < 8.5 ? " It ran slow and weak." : "";
  const mq = !o.milk_g ? "" : !milkOk ? (G.milk !== o.milk ? ` And I asked for ${MK[o.milk].name.toLowerCase()}!` : G.milkT > MK[G.milk].hi ? " The milk was scalding." : " The milk was lukewarm.") : " Lovely silky milk!";
  const quote = `"${stars >= 4 && milkOk ? "Delicious!" : stars >= 3 ? "Pretty good." : "Hmm."} The coffee tastes ${taste}.${pt}${mq}"`;
  G.results[k] = { stars, crit: crit.map(c => c[2]), milkOk, milkT: o.milk_g ? G.milkT : null, quote, drink: o.drink, name: o.name };
  CUP.hide(true);
  setState("feedback");
  openModal(`<h3>🛎️ ${o.name}'s ${DR[o.drink].name}</h3><p class="sub">Order ${k + 1} of 4 · how your machine did on this cup</p>
    <div class="fbk"><div>${crit.map(c => `<div class="line"><span>${c[0]} ${c[1]}</span><b>${c[2] ? "✅" : "❌"} ${c[3]}</b></div>`).join("")}
      ${milkLine ? `<div class="line"><span>🥛 Milk (barista)</span><b>${milkLine}</b></div>` : ""}</div>
      <div style="text-align:center"><div class="stars"><span class="on">${"★".repeat(stars)}</span><span class="off">${"★".repeat(5 - stars)}</span></div>
      <div>${stars} of 5 stars</div><div class="quote">${quote}</div></div></div>
    <div class="row" style="justify-content:flex-end;margin-top:12px"><button class="btn pri" id="nextB">${k < 3 ? "Next order ▶" : "See the café review ⭐"}</button></div>`);
  $("nextB").onclick = () => { closeModal(); if (k < 3) { G.k = k + 1; resetCup(); setState("await_cup"); if (auto.on) auto.next(); } else review(); };
  if (auto.on) setTimeout(() => { const b = $("nextB"); if (b) b.click(); }, 1400);
}
function resetCup() { G.coffee = G.water = G.milkIn = 0; G.art = false; G.milk = null; G.milkT = 5; G.wait = 0; G.leverDown = false; G.cupAt = "stack"; refreshCup(); }
function review() {
  const rs = G.results, avg = rs.reduce((a, r) => a + r.stars, 0) / 4, milkAll = rs.every(r => r.milkOk);
  const half = Math.round(avg * 2) / 2, full = Math.floor(half);
  const crits = ["Heats quick", "Low heat loss", "Brew temperature", "Brew pressure", "Cheap"];
  const per = crits.map((c, i) => [c, rs.filter(r => r.crit[i]).length]);
  const head = avg >= 4.5 ? "The best espresso in town!" : avg >= 3.5 ? "A lovely new café." : avg >= 2.5 ? "Good coffee, some rough edges." : "Needs work: the machine lets the baristas down.";
  const M = D.match;
  setState("review");
  send({ type: "review", stars: avg, results: rs.map(r => ({ stars: r.stars, crit: r.crit, milkOk: r.milkOk, drink: r.drink })) });
  openModal(`<h3>⭐ Today's café review</h3><p class="sub">${head}</p>
    <div class="fbk"><div><div class="stars"><span class="on">${"★".repeat(Math.round(avg))}</span><span class="off">${"★".repeat(5 - Math.round(avg))}</span></div>
      <div style="margin-bottom:8px"><b>${avg.toFixed(1)} / 5</b> average over four orders${milkAll ? " · every milk drink spot on 🥛" : ""}</div>
      ${per.map(([c, n]) => `<div class="line"><span>${c}</span><b>${n === 4 ? "✅" : n === 0 ? "❌" : "🟡"} ${n} of 4 cups</b></div>`).join("")}</div>
      <div>${rs.map(r => `<div class="quote" style="margin:0 0 6px"><b>${r.name}</b> (${DR[r.drink].name}) ${"★".repeat(r.stars)}<br>${r.quote}</div>`).join("")}</div></div>
    ${M ? `<div class="quote" style="background:#e9f5ff;margin-top:10px"><b>🔍 Your machine is most like the ${M.name}</b> (${M.kind}, about ${M.price}).<br>${M.summary}</div>` : ""}
    <div class="row" style="justify-content:flex-end;margin-top:12px"><button class="btn" id="replayB">📼 Replay the morning</button><button class="btn pri" id="againB">🎲 New orders</button></div>`);
  $("replayB").onclick = () => { closeModal(); setState("replay"); T = 0; G.running = false; };
  $("againB").onclick = () => { send({ type: "new_orders" }); $("againB").disabled = true; $("againB").textContent = "Brewing new orders…"; };
}

// ---------- the game clock ----------
function gameStep(dt) {
  if (!G.running) return;
  const st = G.state;
  if (st === "warm") { const target = Math.min(D.ready, D.at[0] - 5);
    T += G.rate * dt;
    if (T >= target) { T = target; G.running = false; setPlayBtn();
      setState("await_cup", D.ready >= D.at[0] - 5 ? ["⚠️", "Not quite warm", "Customers are arriving, but the machine still isn't fully warmed up. The first shots may come out cool."] : null); if (auto.on) auto.next(); }
  } else if (st === "shot") { T += G.rate * dt; const a = D.at[G.k];
    G.coffee = clamp((T - a - 4) / (D.shot - 4), 0, 1); refreshCup();
    if (T >= a + D.shot) { T = a + D.shot; G.running = false; G.leverDown = false; const o = orderOf(G.k);
      setState(o.water_g ? "await_tap_move" : o.milk_g ? "await_milk" : "await_serve"); if (auto.on) auto.next(); }
  } else if (st === "hw") { T += G.rate * dt; const e = EV[G.k]; G.water = clamp((T - e.hw[0]) / (e.hw[1] - e.hw[0]), 0, 1); refreshCup();
    if (T >= e.hw[1]) { G.hwOn = false; G.running = false; setState("await_serve"); if (auto.on) auto.next(); }
  } else if (st === "steam_wait") { T += G.rate * dt; const e = EV[G.k];
    if (!e.steam || T >= e.steam[0]) { if (e.steam) T = e.steam[0]; G.wait = e.wait || 0; G.steamOn = true; G.rate = 3; setState("steaming"); }
  } else if (st === "steaming") { const dts = G.rate * dt; T += dts; const o = orderOf(G.k), m = MK[G.milk], e = EV[G.k], s = sample(T);
    const pw = e.steam && T < e.steam[1] ? Math.max(s.Pst, 1) : steamPow(s.Tb);
    G.milkT += pw * dts / (o.milk_g / 1000 * m.cp * 1000);
    jugFill(Math.min(1, .35 + o.milk_g / 300), clamp((G.milkT - 20) / 40, 0, 1), m.color, true);
    thermo.setAttribute("opacity", 1); thermo.setAttribute("transform", `translate(${ST.wand[0] + 92} ${ST.wand[1] - 70})`);
    thermoT.textContent = `🌡️ ${G.milkT.toFixed(0)} °C`; thermoT.style.fill = G.milkT > m.hi ? "#e0577f" : G.milkT >= m.lo ? "#3fae8c" : OUT;
    if (auto.on && G.milkT >= (m.lo + m.hi) / 2) ACT.knob.dispatchEvent(new Event("click"));
    else if (G.milkT >= 85) { ACT.knob.dispatchEvent(new Event("click")); }
  } else if (st === "replay") { T += G.rate * dt; if (T >= D.tend) { T = D.tend; G.running = false; setPlayBtn(); } }
}

// ---------- auto-serve: the barista does everything ----------
const auto = { on: false, next() { if (!this.on) return; clearTimeout(this._t); this._t = setTimeout(() => this.step(), 650); },
  step() { const st = G.state, o = orderOf(G.k);
    if (st === "intro") { $("play").click(); }
    else if (st === "await_cup") { const top = STACK[(G.stackLeft ?? 4) - 1]; top.hide(true); G.stackLeft = (G.stackLeft ?? 4) - 1; placeCup(); this.next(); }
    else if (st === "await_lever") { ACT.lever.dispatchEvent(new Event("click")); }
    else if (st === "await_tap_move") { CUP.set(...ST.tap); G.cupAt = "tap"; setState("await_tap"); this.next(); }
    else if (st === "await_tap") { ACT.tap.dispatchEvent(new Event("click")); }
    else if (st === "await_milk") { pickMilk(o.milk); this.next(); }
    else if (st === "await_jug") { JUG.set(...ST.wand); G.jugAt = "wand"; setState("await_steam"); this.next(); }
    else if (st === "await_steam") { ACT.knob.dispatchEvent(new Event("click")); }
    else if (st === "await_pour") { const cp = ST[G.cupAt]; JUG.set(cp[0] - 70, cp[1] - 40); pour(); }
    else if (st === "await_serve") { CUP.set(...ST.serve); serve(); }
  } };
$("auto").onclick = () => { auto.on = !auto.on; $("auto").classList.toggle("on", auto.on); $("auto").textContent = auto.on ? "⏸ Stop auto" : "⏩ Auto-serve";
  if (auto.on) { if (G.state === "intro") { G.running = true; setState("warm"); setPlayBtn(); } auto.next(); } };
if (MODE !== "free") $("auto").style.display = "none";
