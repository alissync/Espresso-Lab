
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
    case "await_lever": ask("Pull the lever to brew!", GP(1046, 192)[0], GP(1046, 192)[1] - 24, [...GP(1040, 200), 32]); break;
    case "shot": ask(null); break;
    case "await_tap_move": ask("Americano: drag the cup under the hot-water tap", TAP[0], 420, [TAP[0], 560, 46]); break;
    case "await_tap": ask("Turn the blue tap to add hot water", TAP[0] - 26, 426, [TAP[0] - 26, 448, 22]); break;
    case "await_milk": ask(`Click the milk jug to pick <b>${MK[o.milk].name.toLowerCase()}</b>`, ST.jugHome[0] - 200, ST.jugHome[1] - 20, [ST.jugHome[0], ST.jugHome[1] - 46, 58]); break;
    case "await_jug": ask("Drag the jug up under the steam wand", WAND_X, 440, [ST.wand[0], ST.wand[1] - 46, 56]); break;
    case "await_steam": ask("Turn the steam knob to start steaming", WAND_X, WAND_TOP - 6, [WAND_X, WAND_TOP + 22, 28]); break;
    case "steam_wait": ask("Single boiler: waiting for it to heat up to steam temperature…", WAND_X, WAND_TOP - 6); break;
    case "steaming": { const m = MK[G.milk]; ask(`Stop between <b>${m.lo}–${m.hi} °C</b>! Click the knob to stop.`, WAND_X, WAND_TOP - 6, [WAND_X, WAND_TOP + 22, 28]); break; }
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
  setState("await_lever", ["👍", "Cup in place", `Customers are here! It's ${fmt(a)} on the café clock. Pull the lever to start the pump.`]);
}
function refreshCup() { cupFill(G.coffee, G.water, G.milkIn, G.art, G.coffee > .3); }

// ---------- clicks on the machine ----------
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
function openMilk() {
  const o = orderOf(G.k);
  openModal(`<button class="x" id="mx">✕</button><h3>🥛 Fill the milk jug</h3><p class="sub">${o.name} ordered a <b>${DR[o.drink].name}</b> with <b>${MK[o.milk].name.toLowerCase()}</b>
    (${o.milk_g} g). Drag a carton into the jug, or click it.</p>
    <div class="cartons">${Object.entries(MK).map(([k, m]) => `<div class="carton" data-k="${k}"><div class="pic">${m.icon}</div><b>${m.name}</b>
      <small>Specific heat ${m.cp.toFixed(2)} kJ/kg·K · steam to ${m.lo}–${m.hi} °C</small><small style="margin-top:4px">${m.note}</small></div>`).join("")}</div>
    <div class="dropz" id="dz">🫗 Drop the milk in the jug</div>`);
  $("mx").onclick = closeModal;
  card.querySelectorAll(".carton").forEach(c => {
    c.addEventListener("click", () => pickMilk(c.dataset.k));
    c.addEventListener("pointerdown", (e) => { e.preventDefault(); const ghost = c.cloneNode(true); ghost.classList.add("drag"); document.body.appendChild(ghost);
      const mv = (ev) => { ghost.style.left = (ev.clientX - 75) + "px"; ghost.style.top = (ev.clientY - 50) + "px";
        const r = $("dz").getBoundingClientRect(); $("dz").classList.toggle("hot", ev.clientX > r.left && ev.clientX < r.right && ev.clientY > r.top && ev.clientY < r.bottom); };
      const up = (ev) => { document.removeEventListener("pointermove", mv); document.removeEventListener("pointerup", up); ghost.remove();
        const r = $("dz").getBoundingClientRect(); if (ev.clientX > r.left && ev.clientX < r.right && ev.clientY > r.top && ev.clientY < r.bottom) pickMilk(c.dataset.k); };
      mv(e); document.addEventListener("pointermove", mv); document.addEventListener("pointerup", up); }); });
}
function pickMilk(k) {
  const o = orderOf(G.k); G.milk = k; closeModal(); jugFill(Math.min(1, .35 + o.milk_g / 300), 0, MK[k].color, false);
  const wrong = k !== o.milk;
  setState("await_jug", wrong ? ["🤔", "Hmm, wrong milk?", `${o.name} asked for ${MK[o.milk].name.toLowerCase()}, but this is ${MK[k].name.toLowerCase()}. You can carry on, but they'll notice.`] : null);
}

// ---------- pouring and latte art (zoomed in on the cup) ----------
function pour() {
  const o = orderOf(G.k), m = MK[G.milk], ok = G.milkT >= m.lo - 2 && G.milkT <= m.hi + 2, right = G.milk === o.milk;
  const heart = ok && right, foamy = o.drink === "cappuccino";
  setState("pouring");
  openModal(`<h3>🎨 Pouring the ${DR[o.drink].name.toLowerCase()}</h3><p class="sub">Milk at ${G.milkT.toFixed(0)} °C · ${m.name}</p>
   <svg viewBox="0 0 400 300" style="max-width:420px;margin:0 auto">
    <defs><clipPath id="cupTop"><circle cx="200" cy="170" r="110"/></clipPath></defs>
    <circle cx="200" cy="170" r="128" fill="#fff" stroke="#4a2c2a" stroke-width="8"/>
    <path d="M318 150 q50 0 46 30 q-4 22 -40 18" stroke="#4a2c2a" stroke-width="16" fill="none" stroke-linecap="round"/>
    <g clip-path="url(#cupTop)"><circle cx="200" cy="170" r="110" fill="#9a5a32"/><circle cx="200" cy="170" r="110" fill="url(#crem)"/>
     <circle id="blob" cx="200" cy="175" r="0" fill="${m.color}"/>
     <path id="heart" d="M200 230 C130 180 140 110 185 125 C195 128 200 140 200 148 C200 140 205 128 215 125 C260 110 270 180 200 230 Z" fill="${m.color}" opacity="0"/>
     <path id="line" d="M200 95 L200 235" stroke="#9a5a32" stroke-width="5" opacity="0"/></g>
    <radialGradient id="crem"><stop offset="0" stop-color="#c98a55"/><stop offset="1" stop-color="#6b3a1f"/></radialGradient>
    <path id="stream" d="M200 0 L200 170" stroke="${m.color}" stroke-width="12" stroke-linecap="round" opacity=".95"/>
   </svg><p id="artTxt" style="text-align:center;font-weight:700;font-size:18px;margin:4px 0 0"></p>`);
  const t0 = performance.now();
  const anim = (now) => { const f = clamp((now - t0) / 2600, 0, 1);
    const b = card.querySelector("#blob"); if (!b) return;
    b.setAttribute("r", (heart ? 70 : 95) * Math.min(1, f * 1.4));
    if (f > .55 && heart) { b.setAttribute("opacity", Math.max(0, 1 - (f - .55) * 3)); card.querySelector("#heart").setAttribute("opacity", Math.min(1, (f - .55) * 3));
      card.querySelector("#line").setAttribute("opacity", f > .85 ? .8 : 0); }
    card.querySelector("#stream").setAttribute("opacity", f < .9 ? .95 : 0);
    if (f < 1) requestAnimationFrame(anim);
    else { card.querySelector("#artTxt").textContent = heart ? "💗 A lovely heart!" : !right ? "Hmm, that's not the milk they asked for." : G.milkT > m.hi ? "😬 Too hot: the foam went big and bubbly." : "🫤 Too cool: the milk is thin and won't hold a pattern.";
      setTimeout(() => { closeModal(); G.milkIn = Math.min(1, o.milk_g / 200); G.art = heart && !foamy; refreshCup(); JUG.set(...ST.jugHome); G.jugAt = "home"; jugFill(0, 0, null, false);
        setState("await_serve"); if (auto.on) auto.next(); }, 900); } };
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
