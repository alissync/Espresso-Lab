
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
    case "await_lever": ask("Drag the lever down to brew!", GP(1046, 192)[0], GP(1046, 192)[1] - 24, [...GP(1040, 200), 32]); break;
    case "shot": ask(null); break;
    case "await_tap_move": ask("Americano: drag the cup under the hot-water tap", TAP[0], 420, [TAP[0], 560, 46]); break;
    case "await_tap": ask("Turn the blue tap: drag it to add hot water", TAP[0] - 26, 426, [TAP[0] - 26, 448, 22]); break;
    case "await_milk": ask(`Click the milk jug to pick <b>${MK[o.milk].name.toLowerCase()}</b>`, ST.jugHome[0] - 200, ST.jugHome[1] - 20, [ST.jugHome[0], ST.jugHome[1] - 46, 58]); break;
    case "await_jug": ask("Drag the jug up under the steam wand", WAND_X, 440, [ST.wand[0], ST.wand[1] - 46, 56]); break;
    case "await_steam": ask("Turn the steam knob: drag it sideways to start steaming", WAND_X, WAND_TOP - 6, [WAND_X, WAND_TOP + 22, 28]); break;
    case "steam_wait": ask("Single boiler: waiting for it to heat up to steam temperature…", WAND_X, WAND_TOP - 6); break;
    case "steaming": { const m = MK[G.milk]; ask(`Stop between <b>${m.lo}–${m.hi} °C</b>! Drag the knob back to stop.`, WAND_X, WAND_TOP - 6, [WAND_X, WAND_TOP + 22, 28]); break; }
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
  setState("await_lever", ["👍", "Cup in place", `Customers are here! It's ${fmt(a)} on the café clock. Drag the lever down to start the pump.`]);
}
function refreshCup() { cupFill(G.coffee, G.water, G.milkIn, G.art, G.coffee > .3); }

// ---------- clicks on the machine ----------
// the lever, the steam knob and the tap are worked by dragging them (a plain click does nothing)
function dragAct(elm, minMove) {
  elm.addEventListener("pointerdown", (e) => {
    e.preventDefault(); e.stopPropagation(); const s = toSvg(e); let fired = false;
    const mv = (ev) => { if (fired) return; const q = toSvg(ev); if (Math.hypot(q[0] - s[0], q[1] - s[1]) > minMove) { fired = true; elm.dispatchEvent(new Event("click")); } };
    const up = () => { document.removeEventListener("pointermove", mv); document.removeEventListener("pointerup", up); };
    document.addEventListener("pointermove", mv); document.addEventListener("pointerup", up); });
}
for (const k of ["lever", "knob", "tap"]) { dragAct(ACT[k], 22); ACT[k].addEventListener("click", (e) => { if (e.isTrusted) e.stopImmediatePropagation(); }, true); }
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
          <g id="pourC" opacity="0"></g>
          <path id="pourS" d="M118 70 Q112 90 100 130" stroke="#fffdf6" stroke-width="9" fill="none" stroke-linecap="round" opacity="0"/>
          <path d="M44 88 L146 88 L160 76 L150 100 L134 198 Q133 206 124 206 L66 206 Q57 206 56 198 Z" fill="#e7eef2" fill-opacity=".6" stroke="#4a2c2a" stroke-width="5" stroke-linejoin="round"/>
          <path d="M46 108 q-30 6 -26 40 q4 22 26 22" stroke="#4a2c2a" stroke-width="9" fill="none" stroke-linecap="round"/>
          <g clip-path="url(#jIn)"><rect id="jMilk" x="40" y="202" width="110" height="0" fill="#fffdf6"/></g>
          <text id="dzT" x="95" y="150" text-anchor="middle" style="font:700 14px Fredoka,system-ui;fill:#e0577f">drop here</text>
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
// the carton tips over the jug and the milk pours in
function pourMilk(k) {
  const m = MK[k], o = orderOf(G.k), lvl = Math.min(1, .35 + o.milk_g / 300);
  card.querySelectorAll(".carton").forEach(c => c.style.pointerEvents = "none");
  const pc = $("pourC"); pc.innerHTML = `<g transform="translate(118 34) rotate(-120) translate(-46 -65) scale(.6)">${cartonSVG(k, m).replace(/<\/?svg[^>]*>/g, "")}</g>`;
  pc.setAttribute("opacity", 1); $("dzT").textContent = ""; $("pourS").setAttribute("stroke", m.color); $("jMilk").setAttribute("fill", m.color);
  const t0 = performance.now();
  const step = (now) => { const f = clamp((now - t0) / 1600, 0, 1);
    $("pourS").setAttribute("opacity", f < .92 ? 1 : 0);
    const h = 104 * lvl * f; $("jMilk").setAttribute("y", 202 - h); $("jMilk").setAttribute("height", h);
    $("pourS").setAttribute("d", `M118 70 Q110 ${90 + 20 * f} 100 ${196 - h}`);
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
      <radialGradient id="crem"><stop offset="0" stop-color="#d79a5e"/><stop offset=".7" stop-color="#9a5a32"/><stop offset="1" stop-color="#6b3a1f"/></radialGradient></defs>
    <circle cx="200" cy="180" r="128" fill="#fff" stroke="#4a2c2a" stroke-width="8"/>
    <path d="M318 160 q50 0 46 30 q-4 22 -40 18" stroke="#4a2c2a" stroke-width="16" fill="none" stroke-linecap="round"/>
    <g clip-path="url(#cupTop)"><circle cx="200" cy="180" r="110" fill="url(#crem)"/>
      <circle id="base" cx="200" cy="190" r="0" fill="${mc}" opacity=".55"/>
      <g id="swirl"></g>
      <g id="hearts" opacity="0">
        <path d="M200 262 C110 205 118 112 178 120 C192 122 200 138 200 150 C200 138 208 122 222 120 C282 112 290 205 200 262 Z" fill="${mc}"/>
        <path d="M200 236 C138 196 146 136 184 142 C194 144 200 154 200 162 C200 154 206 144 216 142 C254 136 262 196 200 236 Z" fill="#c98a55" opacity=".55"/>
        <path d="M200 222 C152 190 158 150 188 155 C196 157 200 164 200 170 C200 164 204 157 212 155 C242 150 248 190 200 222 Z" fill="${mc}"/>
        <path d="M200 206 C168 184 172 164 192 168 C197 169 200 174 200 178 C200 174 203 169 208 168 C228 164 232 184 200 206 Z" fill="#c98a55" opacity=".45"/>
        <path d="M200 196 C178 182 182 170 195 173 C198 174 200 177 200 180 C200 177 202 174 205 173 C218 170 222 182 200 196 Z" fill="${mc}"/></g>
      <path id="line" d="M200 96 L200 96" stroke="${mc}" stroke-width="7" stroke-linecap="round"/></g>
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
      if (g > .45) { const p = (g - .45) / .55; card.querySelector("#line").setAttribute("d", `M200 96 L200 ${96 + 168 * p}`); sx = 200; sy = 96 + 168 * p; }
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
