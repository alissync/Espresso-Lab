"""The 🌿 Smart Eco study screen: how the eco machine was designed and what it saves."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import hx_model as hx

HERE = Path(__file__).parent
INK, MUTE, LINE = "#4a2c2a", "#8c6a5e", "#4a2c2a"
PINK, SUN, GREEN, COPPER, BLUE = "#ff7aa2", "#ffd86b", "#3fae8c", "#f2a46b", "#3d9be0"
ENERGY_COLS = {"Warm-up": "#ffd86b", "Heat lost while idle": "#ff9fb8", "Coffee (brew water)": "#9a5a32",
               "Milk steaming": "#bfe9ff", "Self-clean flushes": "#7fd8c3"}

CSS = f"""<style>
.ecohero{{background:#eafaf4;border:4px solid {LINE};border-radius:26px;box-shadow:0 6px 0 {LINE};padding:18px 24px;margin-bottom:16px}}
.ecohero h1{{font-size:2.4rem;margin:0 0 .3rem;color:{INK}}} .ecohero p{{color:{MUTE};margin:0;max-width:78ch;font-size:1.03rem}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin:8px 0 6px}}
.kpi{{background:#fff;border:3px solid {LINE};border-radius:18px;box-shadow:0 5px 0 {LINE};padding:10px 14px}}
.kpi .l{{color:{MUTE};font-size:.86rem;font-weight:600}} .kpi .v{{font-size:1.7rem;font-weight:700;margin:2px 0}}
.kpi .s{{font-size:.85rem;color:{MUTE}}} .kpi .v .was{{font-size:1rem;color:{MUTE};font-weight:500;text-decoration:line-through;margin-right:6px}}
.feat{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
.fcard{{background:#fff;border:3px solid {LINE};border-radius:18px;padding:10px 14px}}
.fcard b{{display:block;font-size:1.02rem;margin-bottom:2px}} .fcard span{{font-size:.9rem;color:{INK};line-height:1.4}}
.find{{background:#fff;border:3px solid {LINE};border-radius:18px;box-shadow:0 4px 0 {LINE};padding:12px 16px;margin:10px 0}}
.find .n{{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:{GREEN};color:#fff;
  border:3px solid {LINE};font-weight:700;margin-right:8px}}
.find b.t{{font-size:1.08rem}} .find p{{margin:6px 0 0;line-height:1.5}}
</style>"""


@st.cache_data(show_spinner=False)
def load_study():
    df = pd.read_csv(HERE / "study_results.csv")
    best = json.load(open(HERE / "study_best.json"))
    return df, best


@st.cache_data(show_spinner=False, max_entries=32)
def energy_table(spd: int) -> pd.DataFrame:
    rows = []
    for n in hx.PRESET_NAMES:
        R = hx.simulate(dict(hx.presets(n), spd=spd))
        rows.append({"Design": hx.PRESET_LABELS[n], "key": n, **{k: float(v) for k, v in R.energy.items()}, "Total": R.day,
                     "Saved by standby": R.saved})
    return pd.DataFrame(rows)


def render(sim, load_preset, goto, embedded=False):
    st.markdown(CSS, unsafe_allow_html=True)
    if not embedded:
        nav = st.columns([1.3, 1, 1.4, 2.6])
        nav[0].button("← Back to game", type="primary", width="stretch", on_click=goto, args=("game",), key="eco_back")
        nav[1].button("🏠 Menu", width="stretch", on_click=goto, args=("menu",), key="eco_menu")
        nav[2].button("🌿 Build Smart Eco", width="stretch", key="eco_try",
                      on_click=lambda: (load_preset("eco"), goto("game")), help="Load the Smart Eco design in the game.")

    df, best = load_study()
    eco, classic = sim(hx.presets("eco")), sim(hx.presets("classic"))
    feas = df[df["feasible"]]
    n_tried, n_ok = len(df), len(feas.drop_duplicates(subset=list(best["design"].keys())))

    st.markdown(f"""<div class="ecohero"><h1>🌿 The Smart Eco machine</h1>
<p>The new café asked for a machine that <b>saves energy, controls heat precisely and makes the perfect cup</b>, with
smart temperature control, copper tubes, insulation, an energy-saving mode, a smart screen and self-cleaning. Instead of
guessing, we let the simulation search through <b>{n_tried:,} designs</b> and kept the one that uses the least energy while
meeting every requirement. Here's what we found.</p></div>""", unsafe_allow_html=True)

    # ---------- headline numbers ----------
    st.markdown("#### 📊 Smart Eco vs the Classic machine")
    cafe = energy_table(60).set_index("key")
    c_day, e_day = cafe.loc["classic", "Total"], cafe.loc["eco", "Total"]
    a1, a2, a3 = st.columns(3)
    price = a1.number_input("Electricity price ($ per kWh)", 0.05, 0.60, 0.18, 0.01,
                            help="An assumption: change it to your local price.")
    co2 = a2.number_input("Grid emissions (kg CO₂ per kWh)", 0.0, 1.0, 0.37, 0.01,
                          help="An assumption: depends on how your electricity is generated.")
    days = a3.number_input("Days open per year", 100, 365, 360, 5)
    saved_kwh = (c_day - e_day) * days
    kpis = [
        ("⏱️ Ready to brew", f"<span class='was'>{classic.ready / 60:.1f}</span>{eco.ready / 60:.1f} min", "from a cold start"),
        ("🔋 Heat lost while idle", f"<span class='was'>{classic.idleW:.0f}</span>{eco.idleW:.0f} W", "a bare brass boiler leaks 6× more"),
        ("⚡ Energy per café day", f"<span class='was'>{c_day:.2f}</span>{e_day:.2f} kWh", f"60 shots a day · {100 * (1 - e_day / c_day):.0f}% less"),
        ("💵 Saved per year", f"${saved_kwh * price:,.0f}", f"{saved_kwh:,.0f} kWh at ${price:.2f}/kWh"),
        ("🌍 CO₂ avoided per year", f"{saved_kwh * co2:,.0f} kg", f"at {co2:.2f} kg CO₂ per kWh"),
        ("☕ Every shot", f"{eco.shots[0].mean:.1f} °C", f"swing {eco.shots[0].swing:.1f} K · drift {eco.spread:.1f} K"),
    ]
    st.markdown('<div class="kpis">' + "".join(
        f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div><div class="s">{s}</div></div>' for l, v, s in kpis)
        + "</div>", unsafe_allow_html=True)
    st.caption("Price and emissions are assumptions you can change; the energy numbers come from the simulation.")

    # ---------- features ----------
    st.markdown("#### ✅ The brief, and how Smart Eco meets it")
    d = best["design"]
    feats = [
        ("🎛️ Smart temperature control", f"A PID controller holds the boiler at {d['ts']} °C, and a {d['pt']} W trim stage at the group "
                                         f"steers every shot to {d['tt']} °C within half a second."),
        ("🟠 Copper heating tube", f"An {d['d']} mm copper heat-exchanger tube. Copper conducts heat 25× better than stainless steel."),
        ("🧣 Thermal insulation", f"{d['it']} mm of aerogel blanket around a small {d['bv']} L boiler: it loses only {eco.idleW:.0f} W while idle."),
        ("🌙 Energy-saving mode", f"Standby drops the boiler by {d['eco_drop']} °C when the café is quiet, and a smart wake reheats "
                                  f"{d['wake']} minutes before the morning rush."),
        ("📟 Interactive screen", "Shows temperature, pressure and energy use (the readouts above the machine in the game)."),
        ("🫧 Self-cleaning", "A 4-second hot rinse through the group after every shot keeps coffee oils from building up."),
    ]
    st.markdown('<div class="feat">' + "".join(f'<div class="fcard"><b>{t}</b><span>{x}</span></div>' for t, x in feats)
                + "</div>", unsafe_allow_html=True)

    # ---------- method ----------
    st.markdown("#### 🔍 How we searched")
    st.markdown(f"""
1. **Fixed the brief's must-haves:** copper tube, PID control, energy-saving standby, self-cleaning and a smart screen.
2. **Set the requirements.** All four game goals (ready within 15 min, idle loss 40 W or less, steady shots, parts $200 or less),
   plus a **perfect cup**: every one of the four shots must average 92–95 °C. The boiler must also stay at or above 110 °C
   while steaming milk, so the steam wand still works.
3. **Random search:** {int((df['stage'] == 'random').sum()):,} designs, each choosing tube shape, length and diameter, boiler size
   and material, insulation, heater power, setpoint, thermosiphon, group mass, trim stage, heat recovery and standby settings at random.
4. **Refinement:** starting from the best designs (and the closest near-misses), change one setting at a time and keep any
   change that lowers daily energy while still meeting every requirement. Repeat until nothing helps.
5. **Score:** energy per day for a café making **60 shots**, in rushes of four.

**{n_ok} different designs** met every requirement. Smart Eco is the one that uses the least energy. To re-run the study,
use `python eco_study.py`.
""")

    plot = df[~df["stage"].str.startswith("preset")]
    f = go.Figure()
    bad, good = plot[~plot["feasible"]], plot[plot["feasible"]]
    f.add_trace(go.Scattergl(x=bad["cost"], y=bad["kwh_day"], mode="markers", name="Misses a requirement",
                             marker=dict(size=4, color="rgba(140,106,94,.22)"), hoverinfo="skip"))
    f.add_trace(go.Scattergl(x=good["cost"], y=good["kwh_day"], mode="markers", name="Meets every requirement",
                             marker=dict(size=6, color="rgba(63,174,140,.7)"),
                             hovertemplate="$%{x:.0f} · %{y:.2f} kWh/day<extra></extra>"))
    pres = df[df["stage"].str.startswith("preset") & (df["stage"] != "preset:eco")]
    f.add_trace(go.Scatter(x=pres["cost"], y=pres["kwh_day"], mode="markers+text", name="Starter machines",
                           text=[hx.PRESET_LABELS[s.split(":")[1]] for s in pres["stage"]], textposition="top center",
                           marker=dict(size=13, color=SUN, line=dict(color=LINE, width=2.5))))
    r = best["result"]
    f.add_trace(go.Scatter(x=[r["cost"]], y=[r["kwh_day"]], mode="markers+text", name="Smart Eco", text=["Smart Eco"],
                           textposition="bottom center", marker=dict(size=22, symbol="star", color=PINK, line=dict(color=LINE, width=2.5))))
    f.add_vline(x=200, line=dict(color=LINE, dash="dash", width=1.5), annotation_text="$200 budget", annotation_position="top")
    f.update_layout(title="Every design we tried: cost vs energy per café day", height=440,
                    xaxis_title="Parts estimate ($)", yaxis_title="Energy per day (kWh, 60 shots)",
                    legend=dict(orientation="h", y=-0.2), margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(f, width="stretch")
    st.caption("Lower is better. Green dots meet every requirement; Smart Eco is the lowest green dot inside the budget.")

    # ---------- where the energy goes ----------
    st.markdown("#### ⚡ Where does the energy go?")
    st.markdown("Energy is conserved: every kilowatt-hour the heater puts in ends up somewhere. It goes into the coffee, into "
                "the milk, or out through the machine's skin into the room. Move the slider to see how it changes with how busy the café is.")
    spd = st.select_slider("Shots per day", [6, 20, 40, 60, 100, 150], value=60, key="eco_spd")
    et = energy_table(spd)
    f2 = go.Figure()
    for col, colr in ENERGY_COLS.items():
        f2.add_trace(go.Bar(y=et["Design"], x=et[col], name=col, orientation="h", marker=dict(color=colr, line=dict(color=LINE, width=2)),
                            hovertemplate="%{x:.2f} kWh<extra>" + col + "</extra>"))
    f2.update_layout(barmode="stack", height=360, xaxis_title="kWh per day", margin=dict(t=20, b=10, l=10, r=10),
                     legend=dict(orientation="h", y=-0.25), yaxis=dict(autorange="reversed"))
    st.plotly_chart(f2, width="stretch")
    row = et.set_index("key").loc["eco"]
    st.caption(f"At {spd} shots a day, Smart Eco uses {row['Total']:.2f} kWh: {row['Milk steaming']:.2f} kWh steaming milk, "
               f"{row['Coffee (brew water)']:.2f} kWh in the coffee itself and only {row['Heat lost while idle']:.2f} kWh lost while idle. "
               f"Standby saved {row['Saved by standby']:.3f} kWh of that.")

    # ---------- findings ----------
    st.markdown("#### 💡 What we learned")
    finds = [
        ("Swap heavy brass for smart control",
         "Classic machines stay steady by using about 4 kg of brass as a heat battery. It works, but the brass takes nearly half an hour "
         "to heat and leaks heat all day. Smart Eco uses a 1 kg group and lets the fast trim stage hold every shot at "
         f"{d['tt']} °C instead. Warm-up drops from {classic.ready / 60:.0f} to {eco.ready / 60:.0f} minutes, and the shots are steadier too."),
        ("Small, hot, and wrapped up",
         f"A {d['bv']} L boiler has far less skin to lose heat through, and {d['it']} mm of aerogel slows what's left. Idle loss falls from "
         f"{classic.idleW:.0f} W to {eco.idleW:.0f} W. That's the biggest single saving for most cafés."),
        ("In a busy café, milk is the big energy user",
         "Once heat loss is fixed, steaming milk dominates: about 0.8 kWh a day at 60 shots, more than everything else combined. "
         "The next improvement would be a smarter steam wand that stops automatically when the milk is hot enough. Our model treats "
         "steaming as a fixed 40 seconds, so testing that is future work."),
        ("Standby only helps when there's time to cool",
         "Newton's law of cooling says a well-insulated boiler cools slowly. In a busy café the gaps between rushes are too short for "
         "standby to save much; at home, or in a quiet café, the long gaps make it worthwhile. Smart Eco keeps it because on a PID "
         "machine it's free."),
        ("The tube doesn't have to do the hard work",
         "With a trim stage doing the fine control, a short 8 mm copper tube is enough. A bigger tube would just store more hot water, "
         "and stored hot water means more heat to lose."),
    ]
    for i, (t, x) in enumerate(finds, 1):
        st.markdown(f'<div class="find"><span class="n">{i}</span><b class="t">{t}</b><p>{x}</p></div>', unsafe_allow_html=True)

    # ---------- spec + limitations ----------
    st.markdown("#### 📋 Smart Eco specification")
    spec = [("HX tube", f"Straight copper, {d['d']} mm inside, {eco.g['L']:.2f} m (fills the boiler)"),
            ("Boiler", f"{d['bv']} L stainless steel, {d['it']} mm aerogel, {d['P']} W heater, {d['ts']} °C ({hx.gauge_bar(d['ts']):.1f} bar)"),
            ("Control", "PID + SSR on the boiler; trim heater + mixing valve at the group"),
            ("Group", f"{d['gm']} kg brass, {d['gic']} mm thermosiphon restrictor, brew target {d['tt']} °C, trim {d['pt']} W"),
            ("Eco features", f"Standby −{d['eco_drop']} °C, smart wake {d['wake']} min, self-cleaning flush, smart screen"),
            ("Parts estimate", f"${eco.total:.0f}")]
    st.dataframe(pd.DataFrame(spec, columns=["Part", "Choice"]), hide_index=True, width="stretch")
    with st.expander("⚠️ Limits of this study"):
        st.markdown("""
- The model is **lumped**: each part (boiler, group, tube segment) has one temperature. Real boilers have hot and cool layers.
- **Steaming** is modelled as a fixed 1.2 kW draw for 40 s. Our check only makes sure the boiler stays at or above 110 °C,
  not how good the milk foam is.
- The **trim stage** is modelled as a perfect actuator with a 0.6 s response. A real one has sensor noise and a mixing-valve limit.
- **Standby energy** uses Newton's law of cooling with a single time constant, and assumes the smart wake gets the timing right.
- **Prices** are rough estimates for comparing designs, not quotes.
""")
    st.write("")
    st.button("← Back to game", key="eco_back2", type="primary", on_click=goto, args=("game",))
