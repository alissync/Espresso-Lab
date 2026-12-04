"""Challenge mode: fix broken machines, then build an eco machine.

Each challenge runs the same physics model with a fault hidden inside it. The player watches the
machine, clicks parts in the machine window (or the buttons below it) to inspect them, reads the
measurements, names the faulty part and fixes it.
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

import hx_model as hx
import parts

V_MAINS = 120.0          # US mains voltage for the multimeter challenge

CHALLENGES = [
    ("heat", "🌡️", "Not heating properly", "Customers say the coffee is cold. Find the part that isn't doing its job."),
    ("pressure", "🧭", "Pressure problems", "One machine brews too hard, another too weak. Find out why."),
    ("element", "⚡", "Faulty heating element", "This machine takes forever to warm up. Grab the multimeter."),
    ("eco", "🌿", "Build an eco machine", "Design a machine that uses as little energy as possible and still earns every star."),
]
PART_NAMES = {"boiler": "Steam boiler", "heater": "Heating element", "controller": "Temperature controller", "hx": "Heat-exchanger tube",
              "loop": "Thermosiphon loop", "group": "Group head", "pump": "Pump", "opv": "Over-pressure valve (OPV)",
              "puck": "Coffee grind / puck", "screen": "Shower screen", "water": "Water inlet", "smart": "Smart features", "machine": "Machine body"}


def _base() -> dict:
    return dict(hx.presets("classic"), opv=9.5, name="custom")


def _case(cid: str, variant: int) -> dict:
    """The faulty machine for a challenge, the right answer and the fix."""
    b = _base()
    if cid == "heat":
        if variant % 2 == 0:
            return dict(p=dict(b, fault={"sensor": 16.0}), answer="controller",
                        story="The steam wand is weak and every shot tastes sour. The controller's display says the boiler is at 123 °C.",
                        fix=dict(b), why="The controller's temperature sensor reads 16 °C too high, so it switches the heater off early. "
                        "The boiler only reaches about 107 °C, which is barely above boiling: weak steam (low pressure) and cool brew water. "
                        "A new sensor (or recalibrating it) lets the boiler reach its real setpoint.")
        return dict(p=dict(b, fault={"loop": 0.12}), answer="loop",
                    story="The boiler gauge looks perfect and the steam is strong, but the shots come out cold, especially the first one.",
                    fix=dict(b), why="Scale has almost blocked the thermosiphon loop. Hot water can't circulate from the heat exchanger to the group, "
                    "so the heavy brass group stays cold and soaks heat out of every shot. Descaling the loop restores the natural convection.")
    if cid == "pressure":
        if variant % 2 == 0:
            return dict(p=dict(b, opv=16.0, fault={"grind": 1.35}), answer="opv",
                        story="Shots gush out harsh and bitter, and the brew gauge climbs past 11 bar on every shot.",
                        fix=dict(b, fault={"grind": 1.35}), why="The over-pressure valve is stuck shut, so nothing limits the vibratory pump. With "
                        "a fine grind the puck resists hard and the pump pushes up to 11+ bar. A working OPV, set to 9 bar, opens and sends the extra "
                        "water back to the tank.")
        return dict(p=dict(b, fault={"pump": 0.55}), answer="pump",
                    story="Shots run slow, thin and sour. The brew gauge never gets much past 7 bar, even with a fine grind.",
                    fix=dict(b), why="The vibratory pump is worn out: its piston seals leak, so it can only make about 8 bar against a blocked "
                    "basket instead of about 15. A new pump restores full pressure, and the OPV trims it back to 9 bar.")
    if cid == "element":
        return dict(p=dict(b, fault={"heater": 0.5}), answer="heater",
                    story="The machine now takes almost twice as long to warm up, and after steaming milk the boiler takes ages to recover.",
                    fix=dict(b), why="The element has two coils in parallel and one has burnt open. Its resistance doubles, so at the same mains "
                    "voltage it only makes half the power (P = V²/R). Replacing the element restores the full 1400 W.")
    return {}


def _readings(cid: str, case: dict, R: hx.Result, Rgood: hx.Result) -> dict:
    """What you'd find if you inspected each part of the faulty machine."""
    import numpy as np
    i = int(np.searchsorted(R.rec["t"], hx.T0 - 5))
    Tb, Tg = R.rec["Tb"][i], R.rec["Tg"][i]
    f = case["p"].get("fault", {})
    disp = Tb + f.get("sensor", 0)
    bars = [s.bar for s in R.shots]
    rd = {
        "boiler": f"Probe in the boiler water: <b>{Tb:.0f} °C</b>, gauge <b>{max(0, hx.gauge_bar(Tb)):.2f} bar</b> (a healthy machine sits at about 123 °C and 1.2 bar).",
        "controller": f"The controller's display reads <b>{disp:.0f} °C</b>. Your own probe in the boiler says <b>{Tb:.0f} °C</b>."
                      + (" ⚠️ They don't agree!" if abs(disp - Tb) > 3 else " They agree."),
        "heater": (f"Clamp meter on the element's cable while heating: <b>{case['p']['P'] * f.get('heater', 1) / V_MAINS:.1f} A</b> "
                   f"({case['p']['P'] * f.get('heater', 1):.0f} W at {V_MAINS:.0f} V). Rated: {case['p']['P'] / V_MAINS:.1f} A."),
        "hx": "The heat-exchanger tube is clean inside and its outlet is hot. Nothing wrong here.",
        "loop": ("Feel the thermosiphon pipes: the pipe to the group is hot and the return pipe is warm, so water is circulating."
                 if f.get("loop", 1) > 0.5 else "⚠️ The return pipe from the group is <b>cold</b>, and there's white scale at the restrictor. Almost no water is circulating."),
        "group": f"Thermometer on the group: <b>{Tg:.0f} °C</b> (a healthy group idles at about {Rgood.Tg30:.0f} °C).",
        "pump": (f"Blind-basket test (no coffee, water can't escape): the pump reaches <b>{15 * f.get('pump', 1):.0f} bar</b> before the OPV opens. "
                 "A healthy vibratory pump makes about 15 bar."),
        "opv": ("Blind-basket test: the brew gauge should stop rising when the OPV opens at its setting. "
                + (f"⚠️ It <b>never opens</b>: the gauge goes all the way to {15 * f.get('pump', 1):.0f} bar." if case["p"]["opv"] > 15
                   else f"It opens at <b>{min(case['p']['opv'], 15 * f.get('pump', 1)):.1f} bar</b>, as set.")),
        "puck": f"Shot pressures this morning: <b>{', '.join(f'{b:.1f}' for b in bars)} bar</b>. "
                + ("The grind is quite fine, which makes the puck resist more." if f.get("grind", 1) > 1.1 else "The grind looks normal."),
        "screen": "The shower screen is clean and the water spreads evenly over the puck.",
        "water": "The tank is full and the inlet filter is clean.",
        "smart": "No smart features fitted on this machine.",
        "machine": "The body, wiring and switches look fine.",
    }
    return rd


def _parts_for(cid: str) -> list[str]:
    if cid == "pressure":
        return ["pump", "opv", "puck", "screen", "boiler", "group"]
    return ["boiler", "heater", "controller", "hx", "loop", "group", "pump"]


def _window_to_part(dev: str, cid: str) -> list[str]:
    """Clicking a part in the machine window inspects these items."""
    if dev == "pump":
        return ["pump", "opv"] if cid == "pressure" else ["pump"]
    if dev == "group":
        return ["group", "puck", "screen"] if cid == "pressure" else ["group"]
    return [dev]


def _compare_chart(R: hx.Result, Rf: hx.Result, cid: str) -> go.Figure:
    f = go.Figure()
    if cid == "pressure":
        x = [f"Shot {k + 1}" for k in range(4)]
        f.add_trace(go.Bar(x=x, y=[s.bar for s in R.shots], name="Broken", marker_color="#ff9fb8", marker_line=dict(color="#4a2c2a", width=2)))
        f.add_trace(go.Bar(x=x, y=[s.bar for s in Rf.shots], name="Fixed", marker_color="#7fd8c3", marker_line=dict(color="#4a2c2a", width=2)))
        f.add_hrect(y0=hx.P_LO, y1=hx.P_HI, fillcolor="#3fae8c", opacity=.15, line_width=0)
        f.update_layout(barmode="group", yaxis_title="Brew pressure (bar)", title="Brew pressure at the puck")
    else:
        t = R.rec["t"] / 60
        f.add_trace(go.Scatter(x=t, y=R.rec["Tb"], name="Boiler, broken", line=dict(color="#ff9fb8", width=3, dash="dash")))
        f.add_trace(go.Scatter(x=Rf.rec["t"] / 60, y=Rf.rec["Tb"], name="Boiler, fixed", line=dict(color="#ff5e6c", width=3)))
        f.add_trace(go.Scatter(x=t, y=R.rec["Tg"], name="Group, broken", line=dict(color="#ffc9a0", width=3, dash="dash")))
        f.add_trace(go.Scatter(x=Rf.rec["t"] / 60, y=Rf.rec["Tg"], name="Group, fixed", line=dict(color="#f2a46b", width=3)))
        f.update_layout(xaxis_title="Time (min)", yaxis_title="°C", title="Before and after the repair")
    f.update_layout(height=360, margin=dict(t=50, b=10, l=10, r=10))
    return f


def render(ctx: dict):
    sim, goto = ctx["sim"], ctx["goto"]
    ss = st.session_state
    ss.setdefault("ch_sel", "heat")
    ss.setdefault("ch_done", [])
    ss.setdefault("ch_variant", {"heat": 0, "pressure": 0})
    nav = st.columns([1, 1.3, 4])
    nav[0].button("🏠 Menu", width="stretch", on_click=goto, args=("menu",))
    nav[1].button("▶ Free play", width="stretch", on_click=goto, args=("game",))
    st.markdown("""<div class="hero"><h1>🧩 Challenge mode</h1>
<p>The café's machines keep breaking. Work through each challenge: watch the broken machine, click its parts to inspect them,
name the faulty part, then fix it and see the difference. Finish by building the most energy-efficient machine you can.</p></div>""",
                unsafe_allow_html=True)
    cols = st.columns(4)
    for c, (cid, icon, name, desc) in zip(cols, CHALLENGES):
        done = cid in ss.ch_done
        on = ss.ch_sel == cid
        c.markdown(f'<div class="starter{" on" if on else ""}"><div class="e">{icon}{" ✅" if done else ""}</div>'
                   f'<div class="nm">{name}</div><div class="d">{desc}</div></div>', unsafe_allow_html=True)
        c.button("▶ Playing" if on else "Play this", key=f"chs_{cid}", width="stretch", type="primary" if on else "secondary",
                 on_click=lambda cid=cid: ss.update(ch_sel=cid, inspected=[], ch_answer=None, ch_fixed=False, ch_meas=[]))
    st.progress(len(ss.ch_done) / 4, text=f"{len(ss.ch_done)} of 4 challenges done")
    cid = ss.ch_sel
    if cid == "eco":
        _eco(ctx)
        return
    var = ss.ch_variant.get(cid, 0)
    case = _case(cid, var)
    R = sim(case["p"])
    Rf = sim(case["fix"])
    rd = _readings(cid, case, R, Rf)
    ss.setdefault("inspected", [])
    title = {"heat": "🌡️ Not heating properly", "pressure": "🧭 " + ("Too much pressure!" if var % 2 == 0 else "Not enough pressure!"),
             "element": "⚡ Faulty heating element"}[cid]
    st.markdown(f'<div class="step"><span class="n">1</span>{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hint">☎️ <b>The café owner says:</b> "{case["story"]}"</div>', unsafe_allow_html=True)
    st.caption("Press ▶ to watch the broken machine's morning. Click parts in the window to inspect them.")
    swapinfo = {k: dict(name=v["name"], icon=v["icon"], desc=v["desc"], params=[], cur={}) for k, v in parts.devices(case["p"]).items()}
    ctx["render"](R, key=f"chwin_{cid}_{var}", mode="challenge", on_event=ctx["on_event"], swap=swapinfo, hide_charts=True)

    st.markdown('<div class="step"><span class="n">2</span>Inspect the parts</div>', unsafe_allow_html=True)
    seen = []
    for dev in ss.inspected:
        for item in _window_to_part(dev, cid):
            if item in rd and item not in seen:
                seen.append(item)
    st.caption("Click parts in the machine window, or use these buttons:")
    items_ = _parts_for(cid)
    bcols = list(st.columns(4)) + list(st.columns(4))
    for c, item in zip(bcols, items_):
        c.button(f"🔎 {PART_NAMES[item]}", key=f"insp_{cid}_{item}", width="stretch",
                 on_click=lambda item=item: ss.inspected.append(item) if item not in ss.inspected else None)
    if not seen:
        st.info("No readings yet. Inspect a few parts to gather clues.")
    for item in seen:
        st.markdown(f"<div class='change'>🔎 <b>{PART_NAMES[item]}.</b> {rd[item]}</div>", unsafe_allow_html=True)

    if cid == "element":
        _multimeter(case)

    st.markdown('<div class="step"><span class="n">3</span>Your diagnosis</div>', unsafe_allow_html=True)
    opts = _parts_for(cid)
    pick = st.radio("Which part is faulty?", opts, format_func=PART_NAMES.get, horizontal=True, key=f"dx_{cid}_{var}", index=None)
    if st.button("✅ Check my answer", type="primary", disabled=pick is None, key=f"chk_{cid}_{var}"):
        ss.ch_answer = pick
    if ss.get("ch_answer") and ss.get("ch_answer") in opts:
        if ss.ch_answer == case["answer"]:
            st.markdown(f'<div class="win">🎉 Correct: it\'s the {PART_NAMES[case["answer"]].lower()}! {case["why"]}</div>', unsafe_allow_html=True)
            if st.button("🔧 Fix it and compare", type="primary", key=f"fix_{cid}_{var}"):
                ss.ch_fixed = True
            if ss.get("ch_fixed"):
                st.plotly_chart(_compare_chart(R, Rf, cid), width="stretch")
                g0, g1 = hx.goals(R), hx.goals(Rf)
                st.markdown(" · ".join(f"{hx.GOAL_ICONS[i]} {hx.GOAL_SHORT[i]}: {'✅' if g0[i]['ok'] else '❌'} {g0[i]['value']} → "
                                       f"{'✅' if g1[i]['ok'] else '❌'} {g1[i]['value']}" for i in range(5)))
                if cid not in ss.ch_done:
                    ss.ch_done.append(cid)
                if cid in ("heat", "pressure"):
                    st.button("🔁 Try the other broken machine", key=f"next_{cid}",
                              on_click=lambda: (ss.ch_variant.__setitem__(cid, var + 1), ss.update(inspected=[], ch_answer=None, ch_fixed=False)))
        else:
            st.markdown(f'<div class="hint">🤔 Not quite: the {PART_NAMES[ss.ch_answer].lower()} looks fine. Inspect a few more parts and compare the readings with a healthy machine.</div>',
                        unsafe_allow_html=True)


def _multimeter(case: dict):
    ss = st.session_state
    st.markdown('<div class="step" style="font-size:1.1rem">🧰 Multimeter</div>', unsafe_allow_html=True)
    st.caption("Machine unplugged! Put the probes on two points and measure the resistance.")
    P = case["p"]["P"]
    R_ok = V_MAINS ** 2 / P
    R_now = R_ok / case["p"]["fault"].get("heater", 1)
    probes = {"Element terminal A ↔ terminal B": f"{R_now:.1f} Ω",
              "Element terminal A ↔ metal case": "OL (over 20 MΩ): no short to the case",
              "Thermal fuse": "0.1 Ω: the fuse is intact",
              "Pressurestat contacts (cold)": "0.2 Ω: closed, as it should be when cold"}
    ss.setdefault("ch_meas", [])
    a, b = st.columns([2, 1])
    where = a.selectbox("Probes on", list(probes), key="mm_where")
    if b.button("📏 Measure", width="stretch"):
        if where not in ss.ch_meas:
            ss.ch_meas.append(where)
    for w in ss.ch_meas:
        st.markdown(f"<div class='change'>📏 <b>{w}:</b> {probes[w]}</div>", unsafe_allow_html=True)
    if "Element terminal A ↔ terminal B" in ss.ch_meas:
        st.markdown(f"A healthy {P:.0f} W element on {V_MAINS:.0f} V mains should measure R = V²/P = {V_MAINS:.0f}² / {P:.0f} = **{R_ok:.1f} Ω**. "
                    f"What power does the element you measured actually give?")
        guess = st.number_input("Power from your reading (W)", 0, 3000, 0, 50, key="mm_guess")
        if guess:
            real = V_MAINS ** 2 / R_now
            if abs(guess - real) <= 60:
                st.success(f"Right: P = V²/R = {V_MAINS:.0f}² / {R_now:.1f} = {real:.0f} W, only half the power it should give.")
            else:
                st.warning(f"Not quite. Use P = V² / R with V = {V_MAINS:.0f} V and the resistance you measured.")


def _eco(ctx: dict):
    ss = st.session_state
    sim = ctx["sim"]
    p = ctx["current_params"]()
    R = sim(p)
    G = hx.goals(R)
    target = 0.35
    st.markdown('<div class="step"><span class="n">1</span>Build an eco machine</div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="hint">🌿 <b>The brief:</b> the café wants a machine that uses <b>{target:.2f} kWh a day or less</b> on a
{p['spd']:.0f}-shot day <i>and</i> earns all five stars. Swap parts in the machine window (click a part) or use the sidebar.
Ideas: insulation, a smaller boiler, a PID controller, energy-saving standby, a lighter group with a trim stage.</div>""", unsafe_allow_html=True)
    c = st.columns([1, 1, 1])
    c[0].button("Start from Classic", width="stretch", on_click=ctx["load_preset"], args=("classic",))
    c[1].button("Start from Budget", width="stretch", on_click=ctx["load_preset"], args=("budget",))
    c[2].button("Peek at our Smart Eco design", width="stretch", on_click=ctx["load_preset"], args=("eco",))
    ok_all = all(g["ok"] for g in G)
    met = R.day <= target
    pct = min(1.0, target / max(R.day, 1e-6))
    st.progress(pct, text=f"⚡ {R.day:.2f} kWh/day (target {target:.2f}) · {sum(g['ok'] for g in G)} of 5 stars")
    st.markdown(" · ".join(f"{hx.GOAL_ICONS[i]} {hx.GOAL_SHORT[i]} {'✅' if g['ok'] else '❌'} {g['value']}" for i, g in enumerate(G)))
    items = tuple(sorted(p.items()))
    seed = ss.setdefault("order_seed", 1)
    ctx["render"](ctx["sim_orders"](items, seed), key="eco_game", mode="free", on_event=ctx["on_event"], swap=ctx["swap"](items))
    e = R.energy
    fig = go.Figure(go.Bar(x=list(e.values()), y=list(e.keys()), orientation="h", marker=dict(color=["#ffd86b", "#ff9fb8", "#9a5a32", "#7ec8ff", "#b48ead"],
                                                                                                   line=dict(color="#4a2c2a", width=2))))
    fig.add_vline(x=target, line_dash="dash", line_color="#3fae8c")
    fig.update_layout(height=260, title="Where your machine's daily energy goes (kWh/day)", margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(fig, width="stretch")
    if met and ok_all:
        st.markdown(f'<div class="win">🏅 Eco challenge complete! {R.day:.2f} kWh a day with all five stars.</div>', unsafe_allow_html=True)
        if "eco" not in ss.ch_done:
            ss.ch_done.append("eco")
    elif met:
        st.info("Energy target met. Now earn the missing stars without losing it.")
    st.markdown('<div class="step"><span class="n">2</span>Compare with our design study</div>', unsafe_allow_html=True)
    st.caption("We searched 6,000 random designs for the lowest-energy machine that still meets every goal. See how yours stacks up.")
    with st.expander("🌿 Open the Smart Eco design study", expanded=False):
        import eco_page
        eco_page.render(sim, ctx["load_preset"], ctx["goto"], embedded=True)
