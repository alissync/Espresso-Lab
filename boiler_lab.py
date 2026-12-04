"""Boiler lab: single boiler vs heat exchanger vs dual boiler, side by side, plus a small study."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import hx_model as hx

ARCHS = [("single", "🫖", "Single boiler", "#7ec8ff"), ("hx", "☕", "Heat exchanger", "#f2a46b"), ("dual", "👯", "Dual boiler", "#b48ead")]
CARDS = {
    "single": ("One small boiler does everything.",
               "It sits at brew temperature (about 96 °C) for coffee. For milk you flip a switch, wait while it heats past 115 °C to make "
               "steam, then flush water through the group to cool it back down for the next shot.",
               ["Cheap and simple", "Warms up fast", "Small, so little heat to lose"],
               ["Can't brew and steam at once", "Waiting for steam on every milk drink", "Shots after steaming drift hot"]),
    "hx": ("One big steam boiler, plus a tube of fresh water running through it.",
           "The boiler stays at steam temperature all the time. Brew water flows through the heat-exchanger tube, picks up heat, and a "
           "thermosiphon loop keeps the group hot.",
           ["Brew and steam at the same time", "Strong steam", "One boiler, one heater"],
           ["Brew temperature depends on the tube and the loop", "Slow to warm the heavy group", "Shots drift unless it's tuned"]),
    "dual": ("Two boilers: one for steam, one just for brew water.",
             "A small brew boiler has its own PID controller and holds the brew water steady. A separate steam boiler makes steam, "
             "so steaming never disturbs the coffee.",
             ["Rock-steady brew temperature", "Brew and steam at the same time", "Each boiler tuned for its job"],
             ["Most expensive", "Two hot boilers lose more heat", "Two heaters to warm up"]),
}


def _orders(n_milk: int, kind: str = "latte", milk: str = "whole") -> list[dict]:
    out = []
    for k in range(4):
        d = kind if k < n_milk else "espresso"
        o = dict(drink=d, milk=milk if d != "espresso" else None, name=["Ana", "Ben", "Cy", "Di"][k])
        o.update(milk_g=hx.DRINKS[d]["milk_g"], water_g=hx.DRINKS[d]["water_g"])
        out.append(o)
    return out


@st.cache_data(show_spinner=False, max_entries=256)
def _run(arch: str, knobs: tuple, n_milk: int, iv: float, kind: str = "latte", milk: str = "whole") -> dict:
    base = hx.presets({"single": "single", "hx": "classic", "dual": "dual"}[arch])
    if arch == "hx":     # a well-tuned heat exchanger, so the comparison is fair
        base.update(ctrl="pid", ins="wool", it=10, geo="helix", L=0.6, gm=2.5, opv=9.5)
    p = dict(base, **dict(knobs), iv=iv, name="custom")
    R = hx.simulate(dict(p, orders=_orders(n_milk, kind, milk)))
    Rstd = hx.simulate(p)
    inband = sum(92 <= s.mean <= 95 for s in R.shots)
    waits = [e["wait"] for e in R.events if e["order"]["milk_g"]]
    steam_t = [e["steam"][1] - e["steam"][0] for e in R.events if e["steam"]]
    return dict(R=R, p=p, inband=inband, wait=float(np.mean(waits)) if waits else 0.0, steam=float(np.mean(steam_t)) if steam_t else 0.0,
                ready=Rstd.ready / 60, idle=Rstd.idleW, day=Rstd.day, cost=Rstd.total, goals=hx.goals(Rstd),
                means=[s.mean for s in R.shots], swings=[s.swing for s in R.shots], steamTmin=R.steamTmin)


def render(ctx: dict):
    ss = st.session_state
    goto = ctx["goto"]
    nav = st.columns([1, 1.3, 4])
    nav[0].button("🏠 Menu", width="stretch", on_click=goto, args=("menu",))
    nav[1].button("▶ Free play", width="stretch", on_click=goto, args=("game",))
    st.markdown("""<div class="hero"><h1>⚖️ Boiler lab</h1>
<p>Three ways to build an espresso machine. Same café, same customers, same physics. Which one should the new café buy?
Tune each machine, watch them make the same orders, then read the study.</p></div>""", unsafe_allow_html=True)

    # ---------- the three designs ----------
    st.markdown('<div class="step"><span class="n">1</span>Meet the three machines</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for c, (a, icon, name, col) in zip(cols, ARCHS):
        head, body, pros, cons = CARDS[a]
        c.markdown(f"""<div class="starter" style="min-height:300px"><div class="e">{icon}</div><div class="nm">{name}</div>
<div class="d"><b>{head}</b> {body}</div><div class="d" style="margin-top:6px">{"".join(f"✅ {x}<br>" for x in pros)}{"".join(f"⚠️ {x}<br>" for x in cons)}</div></div>""",
                   unsafe_allow_html=True)

    # ---------- interactive comparison ----------
    st.markdown('<div class="step"><span class="n">2</span>Tune them and run the same morning</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    n_milk = a.slider("Milk drinks out of 4 orders", 0, 4, 2, key="lab_milk")
    iv = b.slider("Minutes between orders", 1.0, 4.0, 2.0, 0.5, key="lab_iv")
    milk = c.selectbox("Milk", list(hx.MILKS), format_func=lambda k: hx.MILKS[k]["name"], key="lab_milkkind")
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown("**🫖 Single boiler**")
        s_tb = st.slider("Brew temperature (°C)", 90, 102, 96, key="lab_s_tb")
        s_bv = st.slider("Boiler size (L)", 0.15, 0.6, 0.3, 0.05, key="lab_s_bv")
        s_P = st.slider("Heater (W)", 800, 1600, 1100, 50, key="lab_s_P")
    with k2:
        st.markdown("**☕ Heat exchanger**")
        h_ts = st.slider("Boiler setpoint (°C)", 115, 128, 118, key="lab_h_ts")
        h_d = st.slider("Tube diameter (mm)", 6, 20, 8, key="lab_h_d")
        h_gic = st.slider("Thermosiphon restrictor (mm)", 0.4, 1.8, 0.6, 0.1, key="lab_h_gic")
    with k3:
        st.markdown("**👯 Dual boiler**")
        d_tb = st.slider("Brew boiler (°C)", 94, 106, 100, key="lab_d_tb")
        d_bbv = st.slider("Brew boiler size (L)", 0.2, 1.2, 0.75, 0.05, key="lab_d_bbv")
        d_P = st.slider("Steam heater (W)", 800, 1800, 1400, 50, key="lab_d_P")
    knobs = {"single": (("tb", float(s_tb)), ("bv", float(s_bv)), ("P", float(s_P))),
             "hx": (("ts", float(h_ts)), ("d", float(h_d)), ("gic", float(h_gic)), ("opv", 9.5)),
             "dual": (("tb", float(d_tb)), ("bb_v", float(d_bbv)), ("P", float(d_P)))}
    res = {a: _run(a, knobs[a], n_milk, iv, "latte", milk) for a, *_ in ARCHS}

    show = st.segmented_control("Watch this machine make the orders", [x[0] for x in ARCHS], default="single",
                                format_func=lambda a: next(f"{i} {n}" for k, i, n, _ in ARCHS if k == a), key="lab_show")
    show = show or "single"
    ctx["render"](res[show]["R"], key=f"lab_win_{show}", mode="plain", start_t=float(res[show]["R"].at[0] - 20), hide_charts=False)

    # shot temperatures per order
    f = go.Figure()
    f.add_hrect(y0=92, y1=95, fillcolor="#3fae8c", opacity=.13, line_width=0)
    for a_, icon, name, col in ARCHS:
        r = res[a_]
        f.add_trace(go.Bar(x=[f"Order {k + 1}" + (" 🥛" if k < n_milk else " ☕") for k in range(4)], y=r["means"], name=name,
                           marker_color=col, marker_line=dict(color="#4a2c2a", width=2),
                           error_y=dict(type="data", array=r["swings"], visible=True, color="#4a2c2a"),
                           hovertemplate="%{y:.1f} °C<extra>" + name + "</extra>"))
    f.update_layout(barmode="group", height=360, title="Shot temperature for each order (bar = average, whisker = swing during the shot)",
                    yaxis=dict(range=[80, 102], title="°C"), margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(f, width="stretch")
    rows = []
    for a_, icon, name, col in ARCHS:
        r = res[a_]
        rows.append({"Machine": f"{icon} {name}", "Shots in 92–95 °C": f"{r['inband']} of 4", "Wait for steam (s)": round(r["wait"], 1),
                     "Steaming time (s)": round(r["steam"], 1), "Lowest boiler while steaming (°C)": round(r["steamTmin"], 0) if r["steamTmin"] == r["steamTmin"] else "–",
                     "Warm-up (min)": round(r["ready"], 1), "Idle (W)": round(r["idle"]), "kWh/day": round(r["day"], 2),
                     "Parts ($)": round(r["cost"]), "Stars": f"{sum(g['ok'] for g in r['goals'])} / 5"})
    st.dataframe(pd.DataFrame(rows).set_index("Machine"), width="stretch")
    best_t = max(ARCHS, key=lambda x: (res[x[0]]["inband"], -np.std(res[x[0]]["means"])))
    st.caption(f"With these settings, the {best_t[2].lower()} makes the steadiest shots. Change the sliders and watch the table update.")

    # ---------- study ----------
    st.markdown('<div class="step"><span class="n">3</span>The study: which machine for which café?</div>', unsafe_allow_html=True)
    st.markdown("""We ran all three machines (with the settings above) through **25 different café mornings**: from no milk drinks to all
milk drinks, and from a quiet café (an order every 4 minutes) to a rush (one every minute). For each morning we counted how many
of the four shots averaged in the 92–95 °C sweet spot, and how long each milk drink waited for steam.""")
    milks = [0, 1, 2, 3, 4]
    ivs = [1.0, 1.5, 2.0, 3.0, 4.0]
    with st.spinner("Running 75 café mornings…"):
        grid = {a_: [[_run(a_, knobs[a_], m, v, "latte", milk) for v in ivs] for m in milks] for a_, *_ in ARCHS}
    tabs = st.tabs(["🎯 Good shots", "⏳ Waiting for steam", "⚡ Energy and cost"])
    with tabs[0]:
        cc = st.columns(3)
        for c, (a_, icon, name, col) in zip(cc, ARCHS):
            z = [[grid[a_][i][j]["inband"] for j in range(len(ivs))] for i in range(len(milks))]
            fh = go.Figure(go.Heatmap(z=z, x=[f"{v:g} min" for v in ivs], y=[f"{m} milk" for m in milks], zmin=0, zmax=4,
                                      colorscale=[[0, "#ffd1dc"], [.5, "#ffd86b"], [1, "#7fd8c3"]], text=z, texttemplate="%{text}/4",
                                      showscale=False, hovertemplate="%{y}, every %{x}: %{z} of 4 good shots<extra></extra>"))
            fh.update_layout(title=f"{icon} {name}", height=300, margin=dict(t=40, b=10, l=10, r=10), xaxis_title="time between orders")
            c.plotly_chart(fh, width="stretch")
    with tabs[1]:
        fw = go.Figure()
        for a_, icon, name, col in ARCHS:
            fw.add_trace(go.Scatter(x=milks[1:], y=[np.mean([grid[a_][i][j]["wait"] for j in range(len(ivs))]) for i in range(1, len(milks))],
                                    name=name, mode="lines+markers", line=dict(color=col, width=4), marker=dict(size=10, line=dict(color="#4a2c2a", width=2))))
        fw.update_layout(height=320, title="Average wait before steam is ready, per milk drink", xaxis_title="milk drinks out of 4",
                         yaxis_title="seconds", margin=dict(t=50, b=10, l=10, r=10))
        st.plotly_chart(fw, width="stretch")
    with tabs[2]:
        fe = go.Figure()
        for a_, icon, name, col in ARCHS:
            r = res[a_]
            fe.add_trace(go.Bar(x=["kWh per day", "Idle loss (×10 W)", "Parts (×$100)"], y=[r["day"], r["idle"] / 10, r["cost"] / 100], name=name,
                                marker_color=col, marker_line=dict(color="#4a2c2a", width=2)))
        fe.update_layout(barmode="group", height=320, margin=dict(t=30, b=10, l=10, r=10))
        st.plotly_chart(fe, width="stretch")

    # findings, worked out from the numbers above
    good = {a_: np.mean([[grid[a_][i][j]["inband"] for j in range(len(ivs))] for i in range(len(milks))]) for a_, *_ in ARCHS}
    good_milk = {a_: np.mean([grid[a_][4][j]["inband"] for j in range(len(ivs))]) for a_, *_ in ARCHS}
    good_none = {a_: np.mean([grid[a_][0][j]["inband"] for j in range(len(ivs))]) for a_, *_ in ARCHS}
    wait_s = np.mean([grid["single"][4][j]["wait"] for j in range(len(ivs))])
    nm = {a_: n for a_, _, n, _ in ARCHS}
    best = max(good, key=good.get)
    st.markdown("#### 🔍 Findings")
    st.markdown(f"""
- **Overall, the {nm[best].lower()} made the most good shots**: {good[best]:.1f} of 4 on average across all 25 mornings
  (single {good['single']:.1f}, heat exchanger {good['hx']:.1f}, dual {good['dual']:.1f}).
- **With no milk drinks**, the single boiler averages {good_none['single']:.1f} of 4 good shots; **with only milk drinks** it drops to
  {good_milk['single']:.1f}. Every steam cycle heats it far past brew temperature, and the flush only partly cools it back down.
- **The single boiler makes each milk drink wait** about {wait_s:.0f} s for steam. The heat exchanger and dual boiler steam straight away.
- **The dual boiler** holds its shots steadiest whatever the milk ({good_milk['dual']:.1f} of 4 with all milk drinks), but it uses
  {res['dual']['day']:.2f} kWh/day against {res['single']['day']:.2f} for the single boiler, and its parts cost
  ${res['dual']['cost']:.0f} against ${res['single']['cost']:.0f}.
- **The heat exchanger** steams instantly and, once tuned, its average shot temperature barely changes with milk. But the temperature
  still swings about {np.mean(res['hx']['swings']):.0f} K during each shot (the whiskers on the chart), against
  {np.mean(res['dual']['swings']):.1f} K for the dual boiler, so the flavour changes as the shot runs.
""")
    st.markdown(f"""<div class="win">☕ <b>For the new café</b>: if most drinks have milk and orders come quickly, the dual boiler is worth the extra cost.
A quiet café that mostly sells espresso can do well with a well-tuned single boiler or heat exchanger, and save energy and money.</div>""",
                unsafe_allow_html=True)
    with st.expander("📐 How the three machines are modelled"):
        st.markdown("""
- **Single boiler:** one lumped boiler. Brew water comes straight from it; cold water refills it. The group is bolted to the boiler and
  warms by conduction (5 W/K). For milk the setpoint switches to the steam temperature; steaming starts once the boiler passes 115 °C.
  Afterwards the barista flushes 10 g/s through the group until the boiler is within 1 °C of the brew temperature.
- **Heat exchanger:** the same model as the main game: an 8-segment tube inside the steam boiler and a thermosiphon loop to the group.
  The lab uses a tuned version (PID, wool insulation, a 0.6 m helical coil, a 2.5 kg group) so the comparison is fair.
- **Dual boiler:** a second boiler with its own PID controller feeds the group through a thermosiphon loop. The steam boiler only makes steam.
- **Steam power** scales with boiler pressure (1200 W at 1.2 bar). Milk heats at P / (m·c), using each milk's specific heat, until it
  reaches the middle of its steaming range.
- **Limits:** lumped temperatures, no heater power sharing between boilers, and the same 2 g/s shot flow for every machine.
""")
