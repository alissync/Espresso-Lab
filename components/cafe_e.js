
// =====================================================================
// COMPARISON SLIDER (only the round handle drags it, so the rest of the window is free for the game)
// =====================================================================
let split = 0.5;
function setSplit(f, post) {
  split = clamp(f, 0, 1);
  // the clip line follows the current view, so it stays under the handle when the window is zoomed in
  const vb = $("m").viewBox.baseVal, x = vb.x + split * vb.width;
  $("realClipRect").setAttribute("x", x.toFixed(1)); $("realClipRect").setAttribute("width", Math.max(0, VW + 10 - x).toFixed(1));
  $("cuteClipRect").setAttribute("x", "-10"); $("cuteClipRect").setAttribute("width", Math.max(0, x + 10).toFixed(1));
  $("divider").style.left = (split * 100) + "%";
  const W = $("cmp").clientWidth || 1, px = split * W;
  $("handle").style.left = clamp(-26, 6 - px, W - px - 54) + "px";
  $("sideL").style.opacity = split < 0.12 ? 0 : 1; $("sideR").style.opacity = split > 0.88 ? 0 : 1;
  $("handle").setAttribute("aria-valuenow", Math.round(split * 100));
  if (post) { try { parent.postMessage({ kind: "split", v: split }, "*"); } catch (err) {} }   // remembered when the machine is rebuilt
}
window.addEventListener("message", (ev) => { const m = ev.data || {}; if (m.kind === "setSplit" && typeof m.v === "number") setSplit(m.v); });
{ const h = $("handle"), cmp = $("cmp"); let drag = false;
  const at = (e) => { const r = cmp.getBoundingClientRect(); setSplit((e.clientX - r.left) / r.width, true); };
  h.addEventListener("pointerdown", (e) => { drag = true; h.setPointerCapture(e.pointerId); e.preventDefault(); });
  h.addEventListener("pointermove", (e) => { if (drag) at(e); });
  h.addEventListener("pointerup", () => { drag = false; });
  h.setAttribute("role", "slider"); h.setAttribute("aria-valuemin", 0); h.setAttribute("aria-valuemax", 100);
  h.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") { setSplit(split - .05, true); e.preventDefault(); e.stopPropagation(); }
    if (e.key === "ArrowRight") { setSplit(split + .05, true); e.preventDefault(); e.stopPropagation(); }
    if (e.key === "Home") { setSplit(0, true); e.preventDefault(); } if (e.key === "End") { setSplit(1, true); e.preventDefault(); } });
  setSplit(0.5); }

// =====================================================================
// THE PHYSICS AT TIME t (from the Python simulation)
// =====================================================================
const EV = D.events || [];
const inWin = (t, w) => w && t >= w[0] && t < w[1];
const standbyAt = (t) => P.eco && D.standby.some(w => inWin(t, w));
const flushAt = (t) => P.clean && D.flush.some(w => inWin(t, w));
const shotAt = (t) => D.at.findIndex(a => t >= a && t < a + D.shot);
const steamAt = (t) => EV.findIndex(e => e.steam && inWin(t, e.steam));
const hwAt = (t) => EV.findIndex(e => e.hw && inWin(t, e.hw));
function sample(t) {
  const f = clamp(t / DT, 0, N - 1), i = Math.floor(f), j = Math.min(N - 1, i + 1), a = f - i;
  const L = (k) => D[k][i] + (D[k][j] - D[k][i]) * a, bi = D.brew[i], bj = D.brew[j];
  return { i, Tb: L("Tb"), Tg: L("Tg"), hx: L("hx"), Tbb: L("Tbb"), Qh: a < .5 ? D.Qh[i] : D.Qh[j], Qhb: a < .5 ? D.Qhb[i] : D.Qhb[j], Qt: L("Qt"),
           Pb: L("Pb"), Pst: a < .5 ? D.Pst[i] : D.Pst[j],
           brew: bi >= 0 && bj >= 0 ? bi + (bj - bi) * a : (bi >= 0 ? bi : bj),
           seg: D.seg[i].map((v, k) => v + (D.seg[j][k] - v) * a) };
}
const CTRLW = { th: "a bimetal thermostat", ps: "a pressurestat", pid: "a PID controller" }[P.ctrl];
const W_ = (x) => Math.round(x) + " W";
function narrate(t, s, k, steam, hw, stby, flush) {
  const bar = gaugeBar(s.Tb), i = s.i, loss = D.Ploss[i];
  if (k >= 0) {
    const src = HX ? `Cold water is pushed by the pump through the ${RMAT[P.mat][0]} tube inside the ${s.Tb.toFixed(0)} °C boiler. Heat flows through the tube wall into the water: Q = U·A·ΔT, about ${W_(D.Qhx[i])} right now.`
      : DUAL ? `Water comes from the brew boiler, held at ${P.tb} °C by its own PID controller, so it doesn't depend on the steam boiler at all.`
      : `Water comes straight from the single boiler at ${s.Tb.toFixed(0)} °C, and cold water refills it.`;
    return ["☕", `Pulling shot ${k + 1}`, `${src} It passes through the hot brass group and soaks the coffee puck at ${s.Pb.toFixed(1)} bar, coming out at ${s.brew.toFixed(1)} °C.${P.trim ? ` The trim stage nudges it towards ${P.tt} °C.` : ""}`];
  }
  if (hw >= 0) return ["🫖", "Hot water for the Americano", `Hot water leaves the ${SINGLE ? "" : "steam "}boiler at ${s.Tb.toFixed(0)} °C and the pump refills it with cold water: about ${W_(D.Phw[i])} of heat leaves, so the boiler cools.`];
  if (flush) return ["🫧", "Self-cleaning rinse", "A short burst of hot water rinses coffee oils out of the group into the drip tray. It carries a little heat away, which the heater replaces."];
  if (steam >= 0) return ["☁️", "Steaming milk", `Steam at ${bar.toFixed(2)} bar condenses in the cold milk and gives up its latent heat: about ${W_(s.Pst)} going into the milk. The heater can't keep up, so the boiler cools to ${s.Tb.toFixed(0)} °C. The stored heat in the water covers the difference.`];
  if (stby) return ["🌙", "Standby: saving energy", `Nobody's using the machine, so the setpoint drops by ${P.eco_drop} °C. The boiler (${s.Tb.toFixed(0)} °C) cools slowly. The cooler it is, the slower heat leaks out (Newton's law of cooling): ${W_(loss)} right now.`];
  if (t < 4 && s.Tb < 22) return ["🔌", "Switched on", `The machine starts at room temperature. The ${P.P} W heater starts turning electrical energy into heat in the boiler water.`];
  const hot = SINGLE ? P.tb : P.ts;
  if (s.Tb < hot - 2 && t < D.ready) return ["🔥", "Heating the boiler", `The ${P.P} W element heats the water. Water needs 4.19 kJ for every kilogram and °C, so this takes a while. The boiler is now ${s.Tb.toFixed(0)} °C.${SINGLE ? "" : ` It's sealed, so above 100 °C the water can't boil away: the pressure rises instead (${bar.toFixed(2)} bar).`}`];
  if (t < D.ready) return ["♨️", "Warming the group", `The boiler is hot, but the heavy brass group (${s.Tg.toFixed(0)} °C) is still warming.${P.gic > 0 && !SINGLE ? " Hot water rises from the heat source to the group and cooler water sinks back: that's the thermosiphon, natural convection with no pump." : ""}`];
  return ["✨", "Ready and idling", `The machine is hot and waiting. Using ${CTRLW}, the heater only clicks on to replace heat leaking into the room: ${W_(loss)} right now.`];
}

let thermal = true, glass = false, flowPhase = 0, lastMood = "", lastNarr = "";
const FLOWIDS = ["tubeFlow", "pOutF", "pRetF", "pInF", "pSupF", "pHwF", "pStF", "rTubeFlow", "rpOutF", "rpRetF", "rpInF", "rpSupF", "rpHwF", "rpStF", "gBrewF", "rgBrewF", "gRetF", "rgRetF"];
function draw(t, dtReal) {
  const s = sample(t), k = shotAt(t), shot = k >= 0, sk = steamAt(t), steam = sk >= 0 && (MODE !== "free" || G.steamOn), hk = hwAt(t);
  const hw = hk >= 0 && (MODE !== "free" || G.hwOn);
  const heat = clamp(s.Qh / P.P, 0, 1), cb = tc(s.Tb);
  if (thermal) { $("w0").setAttribute("stop-color", css(mix(cb, [255,255,255], .3))); $("w1").setAttribute("stop-color", css(mix(cb, [74,44,42], .12)));
    $("steamTint").setAttribute("fill", css(mix(cb, [255,255,255], .7))); $("steamTint").setAttribute("opacity", SINGLE ? 0 : .6);
    if (DUAL) { const c2 = tc(s.Tbb); $("wb0").setAttribute("stop-color", css(mix(c2, [255,255,255], .3))); $("wb1").setAttribute("stop-color", css(mix(c2, [74,44,42], .12))); } }
  else { $("w0").setAttribute("stop-color", "#b9ecff"); $("w1").setAttribute("stop-color", "#6fc3f0"); $("steamTint").setAttribute("opacity", 0);
    $("wb0").setAttribute("stop-color", "#b9ecff"); $("wb1").setAttribute("stop-color", "#6fc3f0"); }
  const boil = clamp((s.Tb - 98) / 18, 0, 1);
  $("bubbles").setAttribute("opacity", (boil * (.4 + .6 * heat)).toFixed(2));
  $("heatOn").setAttribute("opacity", heat.toFixed(2)); $("sparks").setAttribute("opacity", heat > 0 ? 1 : 0);
  if (HX) s.seg.forEach((T, i) => { const c = thermal ? tcol(T) : "#9fd3ee"; $("sg" + i).setAttribute("stroke", c); $("rsg" + i).setAttribute("stroke", c); });
  const loop = R_RET && (HX ? s.seg[s.seg.length - 1] : (DUAL ? s.Tbb : s.Tb)) > s.Tg + .2;
  const pumping = shot || hw || flushAt(t), speed = pumping ? 80 : (loop ? 16 : 0);
  flowPhase += speed * dtReal;
  for (const id of FLOWIDS) { const e = $(id); if (!e) continue;
    const b = id[0] === "r" ? id.slice(1).replace(/^T/, "t") : id;
    const on = (b === "pRetF" || b === "gRetF") ? loop || shot : (b === "pInF" || b === "pSupF") ? pumping : b === "pHwF" ? hw : b === "pStF" ? steam : (b === "tubeFlow" || b === "pOutF" || b === "gBrewF") ? speed > 0 && !hw : speed > 0;
    e.style.strokeDashoffset = -flowPhase; e.setAttribute("stroke-opacity", on ? .95 : 0); }
  const Tin = pumping ? D.tin : 20;
  const core = (id, T) => { const e = $(id); if (e) e.setAttribute("stroke", thermal ? tcol(T) : "#9fd3ee"); };
  const src = HX ? s.hx : DUAL ? s.Tbb : s.Tb;
  for (const pre of ["", "r"]) {
    core(pre + "pOut", src); core(pre + "pRet", s.Tg); core(pre + "pIn", Tin); core(pre + "pSup", Tin); core(pre + "pHw", hw ? s.Tb : Math.min(s.Tb, 60));
    core(pre + "pSt", steam ? s.Tb : 60);
    const gw = shot && s.brew > 0 ? s.brew : (src + s.Tg) / 2;
    core(pre + "gBrew", gw); core(pre + "gRet", s.Tg);
    $(pre + "gSoak").setAttribute("opacity", shot ? .85 : 0);
    const dr = $(pre + "gDrip"); dr.setAttribute("opacity", shot ? 1 : 0); dr.style.strokeDashoffset = -flowPhase * 1.2;
    $(pre + "streams").setAttribute("opacity", shot && (t - D.at[k]) > 4 ? 1 : 0);
    document.querySelectorAll("." + pre + "smd").forEach(e => e.style.strokeDashoffset = -flowPhase * 1.4);
    $(pre + "rinse").setAttribute("opacity", flushAt(t) ? 1 : 0);
    document.querySelectorAll("." + pre + "rnd").forEach(e => e.style.strokeDashoffset = -flowPhase * 1.4);
    const stc = thermal ? css(mix(tc(s.Tb), [255, 255, 255], .35)) : "#f4f7fa";
    $(pre + "wCore").setAttribute("stroke", steam ? stc : "#eef3f6");
    const wf = $(pre + "wF"); wf.setAttribute("stroke-opacity", steam ? .95 : 0); wf.style.strokeDashoffset = -performance.now() / 12;
    $(pre + "plume").setAttribute("opacity", steam && !(MODE === "free" && G.jugAt === "wand") ? 1 : 0);
    $(pre + "hwStream").setAttribute("opacity", hw ? 1 : 0); $(pre + "hwStream").style.strokeDashoffset = -flowPhase;
    const sk_ = $(pre + "suck"); if (sk_) { sk_.style.strokeDashoffset = -flowPhase; sk_.setAttribute("opacity", pumping ? 1 : .25); }
    const pis = $(pre + "piston"); if (pis) pis.setAttribute("x", PUMP.x + 4 + (pumping ? (Math.sin(performance.now() / 8) + 1) * 26 : 0));
    const rot = $(pre + "rotor"); if (rot && pumping) rot.setAttribute("transform", `rotate(${(performance.now() / 3) % 360} ${PUMP.x + 41} ${PUMP.y + 28})`);
    if (DUAL) { $(pre + "bbHeat").setAttribute("opacity", clamp(s.Qhb / P.bb_P, 0, 1).toFixed(2)); }
  }
  $("gtint").setAttribute("fill", tcol(s.Tg)); $("gtint").setAttribute("opacity", thermal ? .35 : 0);
  const ga = (-135 + clamp((s.Tg - 20) / 110, 0, 1) * 270) * Math.PI / 180;
  $("gneedle").setAttribute("x2", 955 + 14 * Math.sin(ga)); $("gneedle").setAttribute("y2", 206 - 14 * Math.cos(ga));
  $("rGneedle").setAttribute("x2", 955 + 13 * Math.sin(ga)); $("rGneedle").setAttribute("y2", 208 - 13 * Math.cos(ga));
  if (P.trim) { $("trimGlow").setAttribute("opacity", clamp(s.Qt / P.pt, 0, 1).toFixed(2)); if ($("rTrim")) $("rTrim").setAttribute("opacity", clamp(s.Qt / P.pt, 0, 1).toFixed(2)); }
  const bar = gaugeBar(s.Tb);
  for (const id of ["pneedle", "rNeedle"]) $(id).setAttribute("transform", `rotate(${-135 + clamp(bar / 2.5, 0, 1.04) * 270} ${GA[0]} ${GA[1]})`);
  for (const id of ["bneedle", "rBneedle"]) $(id).setAttribute("transform", `rotate(${-135 + clamp(s.Pb / 15, 0, 1.02) * 270} ${GB[0]} ${GB[1]})`);
  $("led").setAttribute("fill", heat > 0 ? "#ff7a45" : "#e8d9d2"); $("led").setAttribute("filter", heat > 0 ? "url(#glow)" : "");
  $("rLed").setAttribute("fill", heat > 0 ? "#ff3b2f" : "#3a1a14");
  if ($("pidTxt")) $("pidTxt").textContent = s.Tb.toFixed(1); if ($("rPid")) $("rPid").textContent = s.Tb.toFixed(1);
  const lev = shot ? 1 : (MODE === "free" && G.leverDown ? 1 : 0);
  for (const [id, pre] of [["leverArm", ""], ["leverArm2", ""], ["rleverArm", "r"]]) { const e = $(id); if (e) e.setAttribute("d", lev ? "M984 262 L1052 268" : "M984 262 L1046 192"); }
  for (const id of ["leverBall", "rleverBall"]) { const e = $(id); e.setAttribute("cx", lev ? 1058 : 1050); e.setAttribute("cy", lev ? 268 : (id[0] === "r" ? 188 : 186)); }
  $("rHeat").setAttribute("opacity", (heat * .35).toFixed(2)); $("rShim").setAttribute("opacity", heat > 0 ? 1 : 0);
  $("rBub").setAttribute("opacity", (boil * (.4 + .6 * heat)).toFixed(2));
  const stby = standbyAt(t), flush = flushAt(t);
  const mood = (s.Tb < 60 || stby) ? "sleepy" : shot ? "shot" : steam ? "steam" : t < D.ready ? "warm" : "happy";
  if (mood !== lastMood) { lastMood = mood;
    show("eOpen", mood === "warm" || mood === "happy"); show("eClosed", mood === "sleepy"); show("eHappy", mood === "shot"); show("eSquint", mood === "steam");
    show("mSmile", mood === "happy"); show("mBig", mood === "shot"); show("mO", mood === "warm"); show("mFlat", mood === "sleepy"); show("mWavy", mood === "steam");
    show("zzz", mood === "sleepy"); show("sweat", mood === "steam"); }
  if (P.screen) { const tx1 = `${s.Tb.toFixed(1)} °C · ${s.Pb > .1 ? s.Pb.toFixed(1) + " bar brew" : bar.toFixed(2) + " bar"}`;
    const tx2 = `⚡ ${D.E[s.i].toFixed(2)} kWh · ${stby ? "🌙 STANDBY" : P.eco ? "🌿 ECO" : (s.Qh > 0 ? "heating" : "ready")}`;
    $("scr1").textContent = tx1; $("scr2").textContent = tx2; $("rScr1").textContent = tx1; $("rScr2").textContent = tx2; }
  // cup and jug when the player isn't driving them (watch-only modes and replays)
  if (MODE !== "free" || G.state === "replay") autoProps(t, k, sk);
  // narration and HUD
  const nr = (MODE === "free" && G.say) ? G.say : narrate(t, s, k, steam ? sk : -1, hw ? hk : -1, stby, flush), nkey = nr.join("|");
  if (nkey !== lastNarr) { lastNarr = nkey; $("nIcon").textContent = nr[0]; $("nTitle").textContent = nr[1]; $("nText").textContent = nr[2].replace(/\s+/g, " "); }
  $("clock").textContent = fmt(t);
  const R = (v, c, T, txt) => { $(v).textContent = txt; $(c).style.setProperty("--c", T === null ? "#e8d9d2" : tcol(T)); };
  R("rB", "cB", s.Tb, s.Tb.toFixed(1) + "°"); $("rBar").textContent = SINGLE && s.Tb < 100 ? "" : bar.toFixed(2) + " bar";
  R("rX", "cX", src, src.toFixed(1) + "°"); R("rG", "cG", s.Tg, s.Tg.toFixed(1) + "°");
  R("rW", "cW", shot ? s.brew : null, shot ? s.brew.toFixed(1) + "°" : "–");
  $("rP").textContent = s.Pb > .05 ? s.Pb.toFixed(1) + " bar" : "–"; $("cP").style.setProperty("--c", s.Pb > 8.5 && s.Pb < 9.5 ? "#3fae8c" : s.Pb > .05 ? "#ffb347" : "#e8d9d2");
  $("rH").textContent = (s.Qh + s.Qhb) > 0 ? Math.round(s.Qh + s.Qhb) + " W" : "off"; $("cH").style.setProperty("--c", s.Qh + s.Qhb > 0 ? "#ff7a45" : "#e8d9d2");
  statusBar(t, s);
  drawCursor(t);
  const now = performance.now(); if (!draw._c || now - draw._c > 33 || dtReal === 0) { draw._c = now; drawCharts(t); }
}
$("lbB").textContent = SINGLE ? "Boiler" : "Steam boiler";
$("lbX").textContent = HX ? "HX out" : DUAL ? "Brew boiler" : "To group";

// cups and jug in watch-only modes: a cup under the group during shots, the jug under the wand while steaming
function autoProps(t, k, sk) {
  let j = -1; for (let i = 0; i < D.at.length; i++) if (t >= D.at[i] - 3) j = i;
  STACK.forEach((c, i) => c.hide(i >= 4 - (j + 1)));
  if (j < 0) { CUP.hide(true); } else {
    CUP.hide(false); CUP.set(...ST.group);
    const e = EV[j] || {}, te = D.at[j] + D.shot, fill = clamp((t - D.at[j] - 4) / (D.shot - 4), 0, 1);
    const water = e.hw ? clamp((t - e.hw[0]) / (e.hw[1] - e.hw[0]), 0, 1) : 0;
    const milk = e.steam && e.order && e.order.milk_g ? clamp((t - e.steam[1] - 3) / 4, 0, 1) * Math.min(1, e.order.milk_g / 200) : 0;
    cupFill(fill, water, milk, milk > .9, fill > .3);
  }
  const se = sk >= 0 ? EV[sk] : null;
  if (se) { JUG.set(...ST.wand); jugFill(.8, clamp((t - se.steam[0]) / 30, 0, 1), "#fffdf6", true); }
  else { JUG.set(...ST.jugHome); jugFill(0, 0, null, false); }
}

// status bar along the top of the window
function statusBar(t, s) {
  const st = $("status"); let html = "";
  const hot = SINGLE ? P.tb : P.ts, warm = clamp((s.Tb - 20) / (hot - 20), 0, 1);
  const phase = MODE === "free" ? G.phase(t) : (t < D.ready ? "warm" : shotAt(t) >= 0 ? "o" + shotAt(t) : t > D.at[3] + D.shot + 60 ? "done" : "ready");
  const chip = (key, txt, on, ok) => `<span class="${on ? "on" : ok ? "ok" : ""}">${txt}</span>`;
  html += chip("warm", phase === "off" ? "🔌 Off" : `🔥 Warming up <span class="bar"><i style="width:${(warm * 100).toFixed(0)}%"></i></span>`, phase === "warm" || phase === "off", t >= D.ready);
  html += chip("ready", "✅ Ready", phase === "ready", t >= D.ready);
  for (let i = 0; i < 4; i++) { const o = (D.orders || [])[i];
    html += chip("o" + i, `${o ? DR[o.drink].icon : "☕"} ${o ? (i + 1) : "Shot " + (i + 1)}`, phase === "o" + i, MODE === "free" ? G.results[i] : t > D.at[i] + D.shot); }
  html += chip("done", MODE === "free" ? "⭐ Review" : "🏁 Done", phase === "done", false);
  if (st._h !== html) { st.innerHTML = html; st._h = html; }
}
