"""Espresso Lab — interactive simulation of a heat-exchanger espresso machine.

Run locally:   streamlit run app.py
"""
from __future__ import annotations

import math
import random
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

import hx_model as hx
import design_guide as guide
import eco_page
import machine_view
import menu_scene
import parts
import challenges
import boiler_lab

st.set_page_config(page_title="Espresso Lab", page_icon="☕", layout="wide")

# ----------------------------------------------------------------------------
# Look and feel: cute café theme
# ----------------------------------------------------------------------------
INK, MUTE, CARD, LINE = "#4a2c2a", "#8c6a5e", "#ffffff", "#4a2c2a"
COPPER, BLUE, RED, GREEN, SUN, PINK = "#f2a46b", "#3d9be0", "#ff5e6c", "#3fae8c", "#ffd86b", "#ff7aa2"
DEG = "°C"

st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
html, body, .stApp, .stMarkdown, button, input, select, textarea, label, p, li, td, th, h1, h2, h3, h4 {{
  font-family: Fredoka, "Baloo 2", "Trebuchet MS", system-ui, sans-serif !important;}}
[data-testid="stIconMaterial"], .material-symbols-rounded {{font-family: "Material Symbols Rounded" !important;}}
.stApp {{background-image: radial-gradient(#ffd8c6 2.5px, transparent 2.6px); background-size: 34px 34px;}}
.block-container {{padding-top: 3.2rem; padding-bottom: 3rem; max-width: 1280px;}}
.hero {{background:#fff; border:4px solid {LINE}; border-radius:26px; box-shadow:0 6px 0 {LINE};
        padding:18px 24px 16px; margin-bottom:16px; position:relative; overflow:hidden}}
.hero:before {{content:""; position:absolute; inset:0 0 auto 0; height:16px;
        background: repeating-linear-gradient(90deg, #ff8fa3 0 40px, #fff6ee 40px 80px); border-bottom:3px solid {LINE}}}
.hero h1 {{font-size: 2.5rem; line-height: 1.05; margin: 14px 0 .3rem; color:{INK}; font-weight:700}}
.hero p {{color: {MUTE}; margin: 0; max-width: 74ch; font-size:1.02rem}}
.stButton button, .stDownloadButton button {{border:3px solid {LINE} !important; border-radius:999px !important;
        box-shadow:0 4px 0 {LINE}; font-weight:600 !important; color:{INK}; background:#fff; transition:transform .06s, box-shadow .06s}}
.stButton button:hover, .stDownloadButton button:hover {{border-color:{LINE} !important; color:{INK}; background:#fff7fb}}
.stButton button:active {{transform:translateY(3px); box-shadow:0 1px 0 {LINE}}}
.stButton button[kind="primary"] {{background:{PINK} !important; color:#fff !important}}
.ticket {{background:{CARD}; border:3px solid {LINE}; border-radius:18px; box-shadow:0 5px 0 {LINE};
        padding:12px 16px 14px; height:100%; position:relative}}
.ticket {{min-height:150px}}
.ticket .t {{display:flex; justify-content:space-between; align-items:center; gap:6px; font-weight:600; font-size:.95rem; white-space:nowrap}}
.ticket .pill {{white-space:nowrap; font-size:.75rem; font-weight:700; padding:2px 10px; border-radius:999px; border:2.5px solid {LINE}; background:var(--bg)}}
.ticket .v {{font-size:2rem; font-weight:700; margin: 2px 0 0; font-variant-numeric: tabular-nums}}
.ticket .s {{color:{MUTE}; font-size:.86rem; line-height:1.35}}
.ticket .was {{font-size:.84rem; margin-top:5px; background:#fff4ea; border-radius:10px; padding:2px 8px; display:inline-block}}
.ticket .ic {{font-size:1.3rem; margin-right:6px}}
.rating {{display:flex; align-items:center; gap:12px; background:#fff; border:3px solid {LINE}; border-radius:999px;
        box-shadow:0 4px 0 {LINE}; padding:6px 18px; width:fit-content; margin:16px 0 6px; font-weight:600}}
.rating .stars {{font-size:1.6rem; letter-spacing:2px}} .rating .on {{color:#f5b700}} .rating .off {{color:#ead8cc}}
.sec {{color:{PINK}; font-weight:700; font-size:1.05rem; margin:.9rem 0 .1rem}}
div[data-testid="stSidebar"] {{border-right:4px solid {LINE}}}
div[data-testid="stTabs"] button p {{font-size:1.02rem; font-weight:600}}
div[data-testid="stPlotlyChart"] {{background:#fff; border:3px solid {LINE}; border-radius:18px;
        box-shadow:0 5px 0 {LINE}; padding:6px; overflow:hidden}}
div[data-testid="stDataFrame"] {{border:3px solid {LINE}; border-radius:14px; box-shadow:0 5px 0 {LINE}; overflow:hidden}}
.st-key-menu_btns button {{min-height:66px}}
.st-key-menu_btns button p {{font-size:1.35rem !important; font-weight:700 !important}}
.st-key-btn_play button p {{font-size:1.6rem !important}}
.st-key-btn_play button {{background:{PINK} !important; color:#fff !important}}
.st-key-btn_guide button {{background:{SUN} !important}}
.st-key-btn_help button {{background:#bfe9ff !important}}
.st-key-btn_chal button {{background:#c9f2e4 !important}}
.st-key-btn_lab button {{background:#e3d9ff !important}}
.hint {{background:#fffbe8; border:3px solid {LINE}; border-radius:18px; box-shadow:0 4px 0 {LINE}; padding:10px 16px; margin:10px 0 4px}}
.win {{background:#c9f2e4; border:3px solid {LINE}; border-radius:18px; box-shadow:0 4px 0 {LINE}; padding:12px 18px; font-size:1.15rem; font-weight:600; margin:10px 0}}
.step {{font-weight:700; font-size:1.25rem; margin:1.3rem 0 .4rem; display:flex; align-items:center; gap:10px}}
.step .n {{display:inline-grid; place-items:center; width:34px; height:34px; border-radius:50%; background:{PINK}; color:#fff;
        border:3px solid {LINE}; box-shadow:0 3px 0 {LINE}; font-size:1.05rem}}
.starter {{background:#fff; border:3px solid {LINE}; border-radius:18px; box-shadow:0 5px 0 {LINE}; padding:12px 14px; min-height:178px}}
.starter.on {{background:#fff0f5; border-color:{PINK}; box-shadow:0 5px 0 {PINK}}}
.starter .e {{font-size:1.9rem; line-height:1}} .starter .nm {{font-weight:700; font-size:1.1rem; margin:4px 0 2px}}
.starter .d {{color:{MUTE}; font-size:.88rem; line-height:1.3}}
.st-key-howto_box {{background:#fff; border:3px solid {LINE}; border-radius:20px; box-shadow:0 5px 0 {LINE}; padding:14px 20px; margin-top:14px}}
.step .sub {{font-weight:500; font-size:.95rem; color:{MUTE}; margin-left:4px}}
.coffee {{background:#fff; border:3px solid {LINE}; border-radius:22px; box-shadow:0 6px 0 {LINE}; padding:16px 20px; height:100%}}
.coffee .cl {{font-weight:600; color:{MUTE}}}
.coffee .cv {{font-size:4rem; font-weight:700; line-height:1; margin:6px 0 8px}} .coffee .cv span {{font-size:1.6rem; margin-left:4px}}
.cpill {{display:inline-block; font-weight:700; padding:4px 14px; border-radius:999px; border:3px solid {LINE}; font-size:1.05rem}}
.coffee .ctaste {{margin:10px 0 6px; font-size:1rem}}
.coffee .cwhy {{background:#fff4ea; border-radius:14px; padding:10px 12px; font-size:.93rem; line-height:1.4}}
.steady {{background:#ffe9ee; border-radius:12px; padding:8px 12px; font-size:.9rem; line-height:1.4; margin:0 0 8px}}
.steady.ok {{background:#e3f7ef}}
.change {{background:#fffbe8; border:3px solid {LINE}; border-radius:16px; padding:8px 14px; margin:2px 0 8px; font-size:.95rem; line-height:1.5}}
.shots {{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px}}
@media (max-width:800px) {{.shots {{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
.shotc {{background:#fff; border:3px solid {LINE}; border-radius:18px; box-shadow:0 5px 0 {LINE}; padding:10px 14px}}
.shotc .sn {{font-weight:600; color:{MUTE}}} .shotc .sv {{font-size:1.9rem; font-weight:700; margin:2px 0 6px}}
.shotc .cpill {{font-size:.85rem; padding:2px 10px; border-width:2.5px}} .shotc .sd {{font-size:.85rem; color:{MUTE}; margin-top:6px; line-height:1.35}}
.cnote {{color:{MUTE}; font-size:.9rem; margin:10px 2px 0; line-height:1.45}}
.chain {{display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin:6px 0 10px}}
.chain .link {{background:#fff; border:3px solid {LINE}; border-radius:16px; box-shadow:0 4px 0 {LINE}; padding:8px 12px; text-align:center; min-width:118px}}
.chain .link .e {{font-size:1.5rem}} .chain .link b {{display:block}} .chain .link span {{font-size:.82rem; color:{MUTE}}}
.chain .arr {{font-size:1.4rem; font-weight:700; color:{PINK}}}
.st-key-howto_box ol {{padding-left:1.6rem}} .st-key-howto_box li {{margin:.3rem 0}}
</style>
""", unsafe_allow_html=True)

pio.templates["hx"] = go.layout.Template(layout=dict(
    paper_bgcolor="#ffffff", plot_bgcolor="#fffaf5",
    font=dict(color=INK, family="Fredoka, Trebuchet MS, sans-serif", size=13),
    title=dict(font=dict(size=16), x=0.01, xanchor="left"),
    xaxis=dict(gridcolor="#f6e3d8", zerolinecolor="#f6e3d8", linecolor=LINE, linewidth=2),
    yaxis=dict(gridcolor="#f6e3d8", zerolinecolor="#f6e3d8", linecolor=LINE, linewidth=2),
    legend=dict(bgcolor="rgba(0,0,0,0)"), hoverlabel=dict(bgcolor="#fff", bordercolor=LINE, font_color=INK),
    colorway=[RED, COPPER, BLUE, SUN, "#b48ead", GREEN]))
pio.templates.default = "plotly_white+hx"
THERMAL = [[0, "#7ec8ff"], [30 / 105, "#7fe0c8"], [55 / 105, "#ffd86b"], [75 / 105, "#ff9f5a"], [1, "#ff5e6c"]]

# ----------------------------------------------------------------------------
# Design controls
# ----------------------------------------------------------------------------
def sec(label): return dict(kind="sec", label=label)
def dd(i, label, items, data, show=None, help=None): return dict(kind="dd", id=i, label=label, items=items, data=data, show=show, help=help)
def sl(i, label, lo, hi, step, unit, fmt, show=None, help=None): return dict(kind="sl", id=i, label=label, lo=lo, hi=hi, step=step, unit=unit, fmt=fmt, show=show, help=help)
def chk(i, label, show=None, help=None): return dict(kind="chk", id=i, label=label, show=show, help=help)

IS_HX = lambda p: p.get("arch", "hx") == "hx"
SPEC = [
    sec("Machine type"),
    dd("arch", "Machine type", ["Heat exchanger (one boiler)", "Single boiler", "Dual boiler"], ["hx", "single", "dual"]),
    sl("tb", "Brew temperature", 88, 106, 1, DEG, "%.0f", lambda p: not IS_HX(p)),
    sl("bb_v", "Brew boiler size", 0.2, 1.5, 0.05, "L", "%.2f", lambda p: p.get("arch") == "dual"),
    sl("bb_P", "Brew boiler heater", 400, 1600, 50, "W", "%.0f", lambda p: p.get("arch") == "dual"),
    sec("Heat-exchanger tube"),
    dd("geo", "Geometry", ["Straight tube", "Helical coil", "Long low serpentine", "Finned straight tube"], ["straight", "helix", "serp", "fin"], IS_HX),
    sl("L", "Tube length", 0.1, 3.0, 0.05, "m", "%.2f", IS_HX, help="Shortened automatically if it does not fit in the boiler."),
    sl("d", "Inner diameter", 4, 25, 1, "mm", "%.0f", IS_HX),
    sl("coil", "Coil diameter", 30, 100, 5, "mm", "%.0f", lambda p: IS_HX(p) and p["geo"] == "helix"),
    dd("mat", "Tube material", ["Copper", "Brass", "Stainless 316", "Aluminium, coated"], ["cu", "br", "ss", "al"], IS_HX),
    sec("Steam boiler"),
    sl("bv", "Boiler volume", 0.1, 3.0, 0.05, "L", "%.2f"),
    dd("bm", "Boiler material", ["Copper", "Brass", "Stainless 316"], ["cu", "br", "ss"]),
    dd("ins", "Insulation", ["None", "Ceramic wool", "Aerogel blanket", "Vacuum jacket"], ["none", "wool", "aer", "vac"]),
    sl("it", "Insulation thickness", 3, 25, 1, "mm", "%.0f", lambda p: p["ins"] in ("wool", "aer")),
    sl("P", "Heater power", 800, 2000, 50, "W", "%.0f"),
    sl("ts", "Boiler setpoint (steam)", 110, 130, 1, DEG, "%.0f"),
    sec("Group and control"),
    dd("ctrl", "Boiler control", ["Bimetal thermostat", "Pressurestat", "PID + SSR"], ["th", "ps", "pid"]),
    sl("gic", "Thermosiphon restrictor", 0, 2, 0.1, "mm", "%.1f", help="0 = no thermosiphon loop."),
    sl("gm", "Group mass", 0.8, 4.5, 0.1, "kg", "%.1f"),
    chk("trim", "Hybrid brew trim (mixing valve + trim heater)"),
    sl("pt", "Trim heater power", 50, 500, 25, "W", "%.0f", lambda p: p["trim"]),
    sl("tt", "Brew target", 88, 97, 0.5, DEG, "%.1f", lambda p: p["trim"]),
    sec("Pump and pressure"),
    dd("pump", "Pump", ["Vibratory pump", "Rotary pump (+$95)"], ["vibe", "rotary"]),
    sl("opv", "Over-pressure valve (OPV)", 8.0, 15.0, 0.5, "bar", "%.1f"),
    sec("Heat recovery"),
    dd("rec", "Recovery", ["None", "Drain-water preheater", "Inlet coil on boiler skin"], ["none", "drain", "jacket"]),
    sl("eps", "Preheater effectiveness", 0.1, 0.7, 0.05, "", "%.2f", lambda p: p["rec"] == "drain"),
    sec("Smart & eco features"),
    chk("eco", "Energy-saving standby"),
    sl("eco_drop", "Standby temperature drop", 5, 60, 5, DEG, "%.0f", lambda p: p["eco"]),
    sl("wake", "Smart wake before the first shot", 2, 15, 1, "min", "%.0f", lambda p: p["eco"]),
    chk("clean", "Self-cleaning flush after each shot"),
    chk("screen", "Smart screen (temperature, pressure, energy)"),
    sec("How it is used"),
    chk("steam", "Steam milk after each shot"),
    sl("iv", "Time between shots", 1, 5, 0.5, "min", "%.1f"),
    sl("spd", "Shots per day", 1, 150, 1, "", "%.0f"),
]
PARAM_IDS = [s["id"] for s in SPEC if s["kind"] != "sec"]
_key = lambda pid: f"p_{pid}"


def apply_params(p: dict):
    for s in SPEC:
        if s["kind"] == "sec":
            continue
        v = p[s["id"]]
        if s["kind"] == "sl":
            v = float(min(max(v, s["lo"]), s["hi"]))
        elif s["kind"] == "chk":
            v = bool(v)
        st.session_state[_key(s["id"])] = v
    st.session_state.design_name = p.get("name", "custom")


def current_params() -> dict:
    p = {pid: st.session_state[_key(pid)] for pid in PARAM_IDS}
    p["name"] = st.session_state.design_name
    return p


def load_preset(name):
    apply_params(hx.presets(name))
    st.session_state.base_preset = name


def reset_design():
    load_preset(st.session_state.get("base_preset", "classic"))


def mark_custom():
    st.session_state.design_name = "custom"


if "design_name" not in st.session_state:
    apply_params(hx.presets("classic"))
    st.session_state.baseline = None


@st.cache_data(show_spinner=False, max_entries=256)
def _sim(items: tuple) -> hx.Result:
    return hx.simulate(dict(items))


def sim(p: dict) -> hx.Result:
    return _sim(tuple(sorted(p.items())))



# ----------------------------------------------------------------------------
# Screens: menu -> game <-> design guide
# ----------------------------------------------------------------------------
if "screen" not in st.session_state:
    st.session_state.screen = "menu"
# Streamlit forgets a widget's value when the widget is not drawn; re-saving the
# values each run keeps the design while the menu or guide screen is showing.
st.session_state.setdefault("explain", True)
for _k in [_key(_pid) for _pid in PARAM_IDS] + ["explain"]:
    st.session_state[_k] = st.session_state[_k]


def goto(screen):
    st.session_state.screen = screen


HOW_TO_PLAY = """
The numbered steps below match the numbered sections on the page.

1. **🏪 Pick a starter machine.** Seven ready-made designs: five heat-exchanger machines, a single boiler and a dual boiler.
2. **☕ Run the café.** Press ▶ to switch the machine on and watch it warm up. When the status bar says *Ready*, make the four orders:
   - drag a cup from the stack onto the drip tray, then click the lever to brew;
   - for an **Americano**, drag the cup under the hot-water tap and click the blue tap;
   - for a **milk drink**, click the milk jug and drag in the right milk, drag the jug under the steam wand, click the steam knob to start,
     and click it again to stop when the thermometer is in range; then drag the jug to the cup to pour;
   - drag the finished drink to 🛎️ **Pick-up**. The customer rates it out of 5 stars. After four orders you get the café review.

   Want to just watch? Press **⏩ Auto-serve**.

   **🔧 Swap parts** right in the machine: click any part and the window zooms in on it, with every option laid out as a picture
   in the tray below. Hover over one to see how it would change each star, then drag it onto the part to fit it. Change as many
   settings as you like, and press **✅ Done** to switch the machine back on with your new parts.
   You can also change everything in the sidebar on the left.
3. **🎯 Check your coffee.** See how hot your espresso comes out and why, and turn the quick dials to see what changes it.
4. **⭐ Earn all 5 stars.** Heats quick, low heat loss, holds temperature, right pressure and cheap. Stuck? Follow the 💡 hint or open the Design guide.
5. **🔬 Dig deeper.** Compare designs, sweep tube sizes, read the report and learn the thermodynamics behind it.
6. **🏷️ Is a new machine worth building?** See which real machine yours is most like, and whether yours does better.

Also on the main menu: **🧩 Challenges** (fix broken machines, build an eco machine) and **⚖️ Boiler lab** (single vs heat exchanger vs dual boiler).
"""

BUTTONS_HELP = """
| Button | What it does |
|---|---|
| **Start from this** | Loads a starter machine. Your sidebar settings change to match it. |
| **↺ Reset** (sidebar) | Undoes all your changes and goes back to the starter you picked. |
| **▶ / ❚❚** | Switches the machine on, then pauses or carries on while it warms up, brews or steams. |
| **Quick dials** | The settings that move coffee temperature most directly (boiler temperature, tube length and diameter on a heat-exchanger machine). |
| **📌 Pin as baseline** | Remembers this design, so the goal cards show "Baseline: …" while you try changes. |
| **Drag and drop** | Cups from the stack, milk cartons into the jug, the jug to the steam wand and back to the cup, and the finished drink to 🛎️ Pick-up. |
| **Click a part** | Zooms in on it and lays out every option as a picture. Hover to compare the five stars, drag an option onto the part to fit it, and press ✅ Done when you've finished. ↺ Undo all puts the original parts back. |
| **Speed** | How fast the warm-up plays. |
| **Timeline bar** | Shows where the morning is. After the café review, press 📼 Replay to drag along it freely. |
| **🎲 New orders** | Four new customers with different drinks. |
| **Click** | The lever (brew), the steam knob (start and stop steaming) and the blue hot-water tap. |
| **⏩ Auto-serve** | The barista makes every order for you, so you can just watch the machine. |
| **🏷️ Labels** | Shows or hides the part labels. |
| **↔ Cute / Real slider** | Drag the round handle across the machine: the cute version on the left, the real parts and materials on the right. |
| **Thermal / Natural / Glass** | Colours on the cute side: by temperature, natural colours, or a see-through view of every part. |
| **📖 Design guide** | What every setting does and which changes would help your machine right now. |
| **🌿 Eco study** | How the Smart Eco machine was designed, with the energy results. |
| **🧩 Challenges** | Fix broken machines: find the faulty part, the pressure problem and the dead heating element, then build an eco machine. |
| **⚖️ Boiler lab** | Single boiler vs heat exchanger vs dual boiler, side by side, with a study. |
"""

STARTERS = {
    "classic": ("☕", "Classic", "The traditional café workhorse: bare brass boiler and a pressurestat. Hot shots, but slow and leaky."),
    "insulated": ("🧣", "Insulated", "Wrapped in aerogel with a PID controller. Saves lots of energy, but the shots run hot."),
    "hybrid": ("⚡", "Hybrid", "Small insulated boiler plus a trim stage at the group that steers every shot. The expert design."),
    "budget": ("🪙", "Budget", "Stainless parts, thin wool and a simple thermostat. Cheap to build, hard to tame."),
    "eco": ("🌿", "Smart Eco", "Our design study's winner: a tiny insulated boiler with electronic brew control, standby and self-cleaning."),
    "single": ("🫖", "Single boiler", "One small brass boiler for brewing and steaming. Cheap and quick to warm, but milk drinks mean waiting."),
    "dual": ("👯", "Dual boiler", "A PID brew boiler plus a steam boiler and a rotary pump. Rock-steady shots, at a price."),
}

def start_game():
    st.session_state.screen = "game" if st.session_state.get("opened") else "opening"


if st.session_state.screen == "opening":
    st.iframe(menu_scene.scene_html("opening"), height="content")
    st.markdown("<div style='text-align:center;font-size:1.4rem;font-weight:700;margin-top:10px'>☕ Opening the café…</div>",
                unsafe_allow_html=True)
    time.sleep(2.3)
    st.session_state.opened = True
    st.session_state.screen = "game"
    st.rerun()

if st.session_state.screen == "menu":
    st.iframe(menu_scene.scene_html("open" if st.session_state.get("opened") else "closed"), height="content")
    st.write("")
    with st.container(key="menu_btns"):
        c = st.columns([0.3, 1.4, 1.3, 1.3, 0.3])
        with c[1]:
            st.button("▶  Play", key="btn_play", width="stretch", on_click=start_game)
        with c[2]:
            st.button("🧩  Challenges", key="btn_chal", width="stretch", on_click=goto, args=("challenge",))
        with c[3]:
            st.button("⚖️  Boiler lab", key="btn_lab", width="stretch", on_click=goto, args=("boilers",))
        c = st.columns([0.3, 1.4, 1.3, 1.3, 0.3])
        with c[1]:
            st.button("📖  Design guide", key="btn_guide", width="stretch", on_click=goto, args=("guide",))
        with c[2]:
            st.button("🌿  Eco study", key="btn_eco", width="stretch", on_click=goto, args=("study",))
        with c[3]:
            st.button("❓  How to play", key="btn_help", width="stretch",
                      on_click=lambda: st.session_state.update(show_help=not st.session_state.get("show_help", False)))
    if st.session_state.get("show_help"):
        with st.container(key="howto_box"):
            st.markdown("**How to play**")
            st.markdown(HOW_TO_PLAY)
            st.markdown("**What the buttons do**")
            st.markdown(BUTTONS_HELP)
    st.stop()

SECTIONS = []
for _s in SPEC:
    if _s["kind"] == "sec":
        SECTIONS.append((_s["label"], []))
    else:
        SECTIONS[-1][1].append(_s)
SEC_ICONS = {"Machine type": "☕", "Pump and pressure": "🧭", "Heat-exchanger tube": "🌀", "Steam boiler": "🔥", "Group and control": "🎛️", "Heat recovery": "♻️",
             "Smart & eco features": "🌿", "How it is used": "☕"}

with st.sidebar:
    st.markdown("### 🛠️ Build your machine")
    _base = STARTERS[st.session_state.get("base_preset", "classic")][1]
    _custom = st.session_state.design_name == "custom"
    st.caption(f"Based on: **{_base}**{' (with your changes)' if _custom else ''}.")
    st.button(f"↺ Reset to {_base}", width="stretch", on_click=reset_design, disabled=not _custom,
              help="Undo all your changes and go back to the starter machine you picked.")
    st.toggle("Show explanations", key="explain", help="Show a short explanation under every setting.")
    p_now = current_params()
    for i, (label, items) in enumerate(SECTIONS):
        if label == "Heat-exchanger tube" and not IS_HX(p_now):
            continue
        with st.expander(f"{SEC_ICONS[label]}  {label}", expanded=i < 2):
            for s in items:
                off = s["show"] is not None and not s["show"](p_now)
                k = _key(s["id"])
                tip = guide.TIPS.get(s["id"])
                if s["kind"] == "dd":
                    names = dict(zip(s["data"], s["items"]))
                    st.selectbox(s["label"], s["data"], key=k, format_func=names.get, disabled=off, on_change=mark_custom, help=tip)
                elif s["kind"] == "chk":
                    st.checkbox(s["label"], key=k, disabled=off, on_change=mark_custom, help=tip)
                else:
                    unit = f" ({s['unit']})" if s["unit"] else ""
                    st.slider(s["label"] + unit, float(s["lo"]), float(s["hi"]), step=float(s["step"]), key=k,
                              format=s["fmt"], disabled=off, on_change=mark_custom, help=tip)
                if st.session_state.explain and tip and not off:
                    st.caption(tip)

p = current_params()
R = sim(p)
base: hx.Result | None = st.session_state.baseline
design_label = hx.PRESET_LABELS.get(st.session_state.design_name, "Custom design")


@st.cache_data(show_spinner=False, max_entries=64)
def _what_if(items):
    return guide.what_if(dict(items), sim)


if st.session_state.screen == "guide":
    nav = st.columns([1.3, 1, 4])
    nav[0].button("← Back to game", type="primary", width="stretch", on_click=goto, args=("game",))
    nav[1].button("🏠 Menu", width="stretch", on_click=goto, args=("menu",))
    st.markdown("""<div class="hero"><h1>📖 Design guide</h1>
<p>Everything you need to know about building the perfect espresso machine: what every part does, how to hit each
goal, and cards that try out changes on the machine you're building right now. You can keep changing your
design in the sidebar while you read.</p></div>""", unsafe_allow_html=True)
    st.markdown(guide.GUIDE_CSS, unsafe_allow_html=True)
    st.markdown("#### 🏆 The five goals")
    st.markdown(guide.goal_cards_html(), unsafe_allow_html=True)

    st.markdown("#### 🔧 Try a change")
    st.markdown("Each card changes **one setting** on the machine you're building and shows what would happen. "
                "Green chips are better, pink chips are worse, and a ⭐ means you'd meet another goal.")
    with st.spinner("Trying every change…"):
        wi, wbase = _what_if(tuple(sorted(p.items())))
    f1, f2 = st.columns([3, 1.3], vertical_alignment="bottom")
    area = f1.segmented_control("Area", ["All"] + list(dict.fromkeys(wi["Area"])), default="All", key="wi_area")
    only = f2.toggle("⭐ Only goal-winners", key="wi_only")
    view = wi if area in (None, "All") else wi[wi["Area"] == area]
    if only:
        view = view[view["Goals"] > 0]
    html, quiet = guide.change_cards_html(view, wbase)
    if view.empty or html == '<div class="cgrid"></div>':
        st.info("No single change wins a goal from here. Try combining changes, or turn on brew trim.")
    else:
        st.markdown(html, unsafe_allow_html=True)
    if quiet and not only:
        st.markdown(f'<div class="quiet">😴 No noticeable effect right now: {", ".join(quiet)}.</div>', unsafe_allow_html=True)
    st.caption(f"Your machine now: warm-up {wbase['Warm-up (min)']:.1f} min · idle {wbase['Idle (W)']:.0f} W · "
               f"shot 1 starts {wbase['Shot 1 start (°C)']:.1f} °C · swing {wbase['Swing (K)']:.1f} K · "
               f"shot-to-shot {wbase['Shot-to-shot (K)']:.1f} K · ${wbase['Parts ($)']:.0f} · {wbase['Goals']} of 5 goals")

    st.markdown("#### 📚 What every setting does")
    for sec, items in guide.GUIDE:
        st.markdown(f"<div class='sec'>{sec}</div>", unsafe_allow_html=True)
        for name, what, effect in items:
            with st.expander(name):
                st.markdown(f"**What it is.** {what}\n\n**Effect on the results.** {effect}")

    st.write("")
    st.button("← Back to game", key="back2", type="primary", on_click=goto, args=("game",))
    st.stop()

if st.session_state.screen == "study":
    eco_page.render(sim, load_preset, goto)
    st.stop()


# ---------------------------------------------------------------------------
# Game helpers shared by the café, the challenges and the boiler lab
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False, max_entries=64)
def _sim_orders(items: tuple, seed: int) -> hx.Result:
    return hx.simulate(dict(dict(items), orders=hx.make_orders(seed)))


@st.cache_data(show_spinner="Trying every part…", max_entries=32)
def _swap(items: tuple) -> dict:
    return parts.swap_options(dict(items), sim)


@st.cache_data(show_spinner=False, max_entries=64)
def _match(items: tuple) -> dict:
    return parts.match(dict(items), sim)


def _coerce(k, v):
    x = SPEC_BY_ID[k]
    if x["kind"] == "sl":
        return float(min(max(float(v), x["lo"]), x["hi"]))
    if x["kind"] == "chk":
        return bool(v)
    return v


def on_game_event(ev):
    kind = (ev or {}).get("type")
    if kind == "swap":
        ch = {k: v for k, v in (ev.get("changes") or {}).items() if k in SPEC_BY_ID}
        for k, v in ch.items():
            st.session_state[_key(k)] = _coerce(k, v)
        if ch:
            mark_custom()
            st.session_state.last_swap = ch
    elif kind == "new_orders":
        st.session_state.order_seed = st.session_state.get("order_seed", 1) + 1
    elif kind == "review":
        st.session_state.last_review = ev
    elif kind == "inspect":
        st.session_state.setdefault("inspected", [])
        if ev.get("dev") not in st.session_state.inspected:
            st.session_state.inspected.append(ev.get("dev"))


SPEC_BY_ID = {x["id"]: x for x in SPEC if x["kind"] != "sec"}


def describe(k, v):
    x = SPEC_BY_ID[k]
    if x["kind"] == "dd":
        return dict(zip(x["data"], x["items"]))[v]
    if x["kind"] == "chk":
        return "on" if v else "off"
    return (x["fmt"] % v) + (f" {x['unit']}" if x["unit"] else "")


CTX = dict(sim=sim, goto=goto, load_preset=load_preset, current_params=current_params, sim_orders=_sim_orders,
           swap=_swap, match=_match, on_event=on_game_event, render=machine_view.render, apply_params=apply_params,
           mark_custom=mark_custom, key=_key)

if st.session_state.screen == "challenge":
    challenges.render(CTX)
    st.stop()

if st.session_state.screen == "boilers":
    boiler_lab.render(CTX)
    st.stop()

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
nav = st.columns([1, 1.3, 1.2, 1.3, 1.2, 1])
nav[0].button("🏠 Menu", width="stretch", on_click=goto, args=("menu",))
nav[1].button("📖 Design guide", width="stretch", on_click=goto, args=("guide",))
nav[2].button("🌿 Eco study", width="stretch", on_click=goto, args=("study",))
nav[3].button("🧩 Challenges", width="stretch", on_click=goto, args=("challenge",))
nav[4].button("⚖️ Boiler lab", width="stretch", on_click=goto, args=("boilers",))
st.markdown("""<div class="hero"><h1>☕ Espresso Lab</h1>
<p>Build a machine that warms up fast, wastes little energy, pulls every shot at the perfect temperature and stays
on budget. Earn all five stars and the café can open its doors!</p></div>""", unsafe_allow_html=True)
with st.expander("❓ How to play", expanded=not st.session_state.get("seen_help", False)):
    st.markdown(HOW_TO_PLAY)
    st.caption("The simulation acts out one morning: the machine is switched on cold and warms up, the first customer arrives "
               "30 minutes in, and the four orders come a couple of minutes apart.")
    st.markdown("**What the buttons do**")
    st.markdown(BUTTONS_HELP)
st.session_state.seen_help = True


def step(n, text, sub=""):
    sub = f'<span class="sub">{sub}</span>' if sub else ""
    st.markdown(f'<div class="step"><span class="n">{n}</span>{text}{sub}</div>', unsafe_allow_html=True)


# ---------- 1. starter machines ----------
step(1, "Pick a starter machine")
_ALL = hx.PRESET_NAMES + hx.EXTRA_PRESETS
for c, name in zip(list(st.columns(4)) + list(st.columns(4)), _ALL):
    e, nm, d = STARTERS[name]
    on = st.session_state.design_name == name
    c.markdown(f'<div class="starter{" on" if on else ""}"><div class="e">{e}</div><div class="nm">{nm}</div>'
               f'<div class="d">{d}</div></div>', unsafe_allow_html=True)
    c.button("✓ Building this" if on else "Start from this", key=f"start_{name}", on_click=load_preset, args=(name,),
             width="stretch", type="primary" if on else "secondary")
if st.session_state.design_name == "custom":
    st.caption("✏️ You've changed the design, so it's now your own custom machine. Use **↺ Reset** in the sidebar to undo your changes.")


# ---------- 2. run the café ----------
st.session_state.setdefault("order_seed", random.randint(1, 10 ** 6))
step(2, "Run the café", "press ▶, then make each order and send it out")
st.caption("Drag a cup onto the drip tray, click the lever, pick the milk, steam it, pour, and drag the drink to 🛎️ Pick-up. "
           "Click any part of the machine to swap it. Prefer to watch? Press ⏩ Auto-serve.")
if st.session_state.get("last_swap"):
    _sw = st.session_state.pop("last_swap")
    st.success("🔧 New part fitted: " + ", ".join(f"{SPEC_BY_ID[k]['label']} → {describe(k, v)}" for k, v in _sw.items() if k in SPEC_BY_ID)
               + ". The machine starts cold again, so press ▶ to run the morning with it.", icon="✅")
_items = tuple(sorted(p.items()))
R_game = _sim_orders(_items, st.session_state.order_seed)
machine_view.render(R_game, key="game", mode="free", on_event=on_game_event, swap=_swap(_items), match=_match(_items))
gc = st.columns([1, 1, 3])
gc[0].button("🎲 New orders", width="stretch", on_click=lambda: st.session_state.update(order_seed=st.session_state.order_seed + 1))

# ---------- 3. your coffee: big result, verdict, quick dials, cause and effect ----------
def verdict(T):
    if T > 95:
        return "🔥 Too hot", "#ffd1dc", "Water this hot pulls bitter, burnt-tasting compounds out of the coffee (over-extraction)."
    if T < 92:
        return "🧊 Too cool", "#d7ecff", "Water this cool can't dissolve enough of the coffee, so it tastes sour and thin (under-extraction)."
    return "✨ Just right", "#c9f2e4", "92–95 °C dissolves the sweet, balanced flavours. This is where baristas aim."


def why(R, p):
    T = R.shots[0].mean
    if p["trim"]:
        base = f"Your trim stage measures the brew water and nudges it towards {p['tt']:.1f} °C, so the boiler and group matter less. "
        if T < 92:
            return base + f"Its {p['pt']:.0f} W heater can't lift the water far enough: give it more power or get hotter water to the group."
        if T > 95:
            return base + "The water reaching it is already too hot, and it can only cool so much: lower the boiler temperature."
        return base + "It's doing its job."
    if p["gic"] == 0:
        return "There's no thermosiphon loop, so hot water never circulates to the group. The cold brass soaks the heat out of the brew water."
    base = (f"Brew water picks up heat inside the HX tube from the {p['ts']:.0f} °C boiler, then flows through the group, "
            f"which sat at {R.Tg30:.0f} °C before the shot. ")
    if T > 95:
        return base + "Together they're hotter than the coffee needs. Lower the boiler temperature, narrow the thermosiphon restrictor or use a narrower tube."
    if T < 92:
        return base + "Not enough heat reaches the brew water. Raise the boiler temperature, widen the thermosiphon restrictor or use a wider tube."
    return base + "They're nicely balanced."


DIALS = ([("ts", "🌡️ Boiler temperature", 110, 130, 1, "%.0f °C"),
          ("L", "📏 Tube length", 0.1, 3.0, 0.05, "%.2f m"),
          ("d", "⭕ Tube diameter", 4, 25, 1, "%.0f mm")] if IS_HX(p) else
         [("tb", "🌡️ Brew temperature", 88, 106, 1, "%.0f °C"),
          ("gm", "🧲 Group mass", 0.8, 4.5, 0.1, "%.1f kg"),
          ("gic", "🔁 Thermosiphon", 0, 2, 0.1, "%.1f mm")])
for _k, *_ in DIALS:
    st.session_state[f"q_{_k}"] = float(st.session_state[_key(_k)])


def dial_changed(k):
    st.session_state[_key(k)] = st.session_state[f"q_{k}"]
    mark_custom()


@st.cache_data(show_spinner=False, max_entries=128)
def response(items, key, values):
    base = dict(items)
    return [sim(dict(base, **{key: v})).shots[0].mean for v in values]


coffee = R.shots[0].mean
key_now = tuple(sorted(p.items()))
prev = st.session_state.get("prev_state")
if prev and prev[0] != key_now:
    oldp = dict(prev[0])
    diffs = [k for k in PARAM_IDS if oldp.get(k) != p.get(k)]
    st.session_state.last_change = dict(diffs=diffs, old=oldp, coffee=prev[1], ready=prev[2], idle=prev[3], cost=prev[4],
                                        preset=p["name"] if p["name"] in hx.PRESET_NAMES else None)
st.session_state.prev_state = (key_now, coffee, R.ready / 60, R.idleW, R.total)

step(3, "Your coffee", "how hot your espresso comes out, and why")
vt, vbg, vtxt = verdict(coffee)
s1_ = R.shots[0]
if s1_.swing > 3 or R.spread > 1.5:
    steady = (f'<div class="steady">⚠️ <b>But it isn\'t steady:</b> the temperature swings {s1_.swing:.1f} K during the shot and drifts '
              f'{R.spread:.1f} K from shot to shot, so the <b>Holds temperature</b> goal isn\'t met yet (needs 3 K or less and 1.5 K or less).</div>')
else:
    steady = f'<div class="steady ok">✅ <b>Steady too:</b> swings {s1_.swing:.1f} K during the shot and drifts {R.spread:.1f} K between shots.</div>'

cc = st.columns([1.15, 1.6], gap="medium")
with cc[0]:
    st.markdown(f"""<div class="coffee"><div class="cl">☕ Shot 1 average brew temperature</div>
<div class="cv">{coffee:.1f}<span>°C</span></div>
<div class="cpill" style="background:{vbg}">{vt}</div>
<div class="ctaste">{vtxt}</div>{steady}
<div class="cwhy"><b>Why?</b> {why(R, p)}</div></div>""", unsafe_allow_html=True)
with cc[1]:
    st.markdown("**Quick dials** · the three settings that change coffee temperature most directly")
    dc = st.columns(3)
    for col, (k, lab, lo, hi, stp, fmt) in zip(dc, DIALS):
        col.slider(lab, float(lo), float(hi), step=float(stp), format=fmt, key=f"q_{k}", on_change=dial_changed, args=(k,))
    ch = st.session_state.get("last_change")
    if ch:
        d_c = coffee - ch["coffee"]
        arrow = "▲" if d_c > 0.05 else "▼" if d_c < -0.05 else "■"
        if ch["preset"] and len(ch["diffs"]) > 1:
            what = f"Switched to <b>{STARTERS[ch['preset']][1]}</b>"
        elif len(ch["diffs"]) == 1:
            k = ch["diffs"][0]
            what = f"<b>{SPEC_BY_ID[k]['label']}</b> {describe(k, ch['old'][k])} → {describe(k, p[k])}"
        else:
            what = f"<b>{len(ch['diffs'])} settings</b> changed"
        bits = [f"☕ coffee {ch['coffee']:.1f} → {coffee:.1f} °C <b>{arrow} {abs(d_c):.1f}</b>"]
        if abs(R.ready / 60 - ch["ready"]) >= 0.1:
            bits.append(f"⏱️ warm-up {ch['ready']:.1f} → {R.ready / 60:.1f} min")
        if abs(R.idleW - ch["idle"]) >= 0.5:
            bits.append(f"🔋 idle {ch['idle']:.0f} → {R.idleW:.0f} W")
        if abs(R.total - ch["cost"]) >= 0.5:
            bits.append(f"💰 ${ch['cost']:.0f} → ${R.total:.0f}")
        st.markdown(f'<div class="change">🔁 <b>Last change:</b> {what}<br>' + " · ".join(bits) + "</div>", unsafe_allow_html=True)
    else:
        st.markdown('<div class="change">🔁 Change a dial or any setting and you\'ll see here exactly what it did to your coffee.</div>',
                    unsafe_allow_html=True)
    resp_vals = {"ts": tuple(range(110, 131, 2)), "L": (0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0),
                 "d": (4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 25), "tb": tuple(range(88, 107, 2)),
                 "gm": (0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5), "gic": (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)}
    rc_ = st.columns(3)
    for col, (k, lab, *_r) in zip(rc_, DIALS):
        items = tuple(sorted((kk, vv) for kk, vv in p.items() if kk != k))
        ys = response(items, k, resp_vals[k])
        f = go.Figure()
        f.add_hrect(y0=92, y1=95, fillcolor=GREEN, opacity=.18, line_width=0)
        f.add_trace(go.Scatter(x=resp_vals[k], y=ys, mode="lines", line=dict(color=COPPER, width=3), hoverinfo="skip"))
        f.add_trace(go.Scatter(x=[p[k]], y=[coffee], mode="markers", marker=dict(size=13, color=PINK, line=dict(color=LINE, width=2.5)),
                               hovertemplate="you are here: %{y:.1f} °C<extra></extra>"))
        lo_y, hi_y = min(min(ys), coffee, 90) - 1, max(max(ys), coffee, 97) + 1
        f.update_layout(height=190, margin=dict(t=30, b=10, l=10, r=10), showlegend=False,
                        title=dict(text=lab.split(" ", 1)[1], font=dict(size=13)),
                        yaxis=dict(range=[lo_y, hi_y], title=None, ticksuffix="°"), xaxis=dict(title=None))
        col.plotly_chart(f, width="stretch", config={"displayModeBar": False})
    flat_note = "" if not IS_HX(p) else (f" The tube-length line goes flat because a {'straight' if p['geo'] == 'straight' else 'finned'} tube can't be longer than "
                 f"the boiler ({R.g['Lmax']:.2f} m here): pick a coil or serpentine to fit more." if p["geo"] in ("straight", "fin") else "")
    st.caption("Each mini-chart shows how shot 1's temperature would change if you moved only that dial. "
               "The pink dot is your machine; the green band is the 92–95 °C sweet spot." + flat_note)

# ---------- 3. goals ----------
step(4, "Check your goals", "earn all five stars")
G = hx.goals(R)
B = hx.goals(base) if base is not None and len(hx.goals(base)) == 5 else None
ICONS = hx.GOAL_ICONS
SHORT = hx.GOAL_SHORT
for i, (c, g) in enumerate(zip(st.columns(5), G)):
    bg = "#c9f2e4" if g["ok"] else "#ffd1dc"
    was = f"<div class='was'>Baseline: <b>{B[i]['value']}</b></div>" if B is not None else ""
    c.markdown(f"""<div class="ticket">
      <div class="t"><span><span class="ic">{ICONS[i]}</span>{SHORT[i]}</span><span class="pill" style="--bg:{bg}">{'Pass ✓' if g['ok'] else 'Miss ✗'}</span></div>
      <div class="v">{g['value']}</div><div class="s">{g['sub']}</div>{was}</div>""", unsafe_allow_html=True)
n_ok = sum(g["ok"] for g in G)
msg_r = ["Back to the drawing board!", "A good start!", "Getting there!", "Nearly there!", "So close!", "Perfect machine!"][n_ok]
st.write("")
rc = st.columns([2.4, 1, 1], vertical_alignment="center")
with rc[0]:
    st.markdown(f"""<div class="rating">Machine rating <span class="stars"><span class="on">{"★" * n_ok}</span><span class="off">{"★" * (5 - n_ok)}</span></span>
      <span>{n_ok} of 5 goals · {msg_r}</span></div>""", unsafe_allow_html=True)
rc[1].button("📌 Pin as baseline", width="stretch", help="Remember this design so the goal cards show how your changes compare.",
             on_click=lambda: st.session_state.update(baseline=sim(current_params())))
rc[2].button("Clear baseline", width="stretch", disabled=base is None, on_click=lambda: st.session_state.update(baseline=None))


def next_move(wi: pd.DataFrame, wbase: dict, G: list) -> str | None:
    """Suggest the single change that helps most."""
    if all(g["ok"] for g in G):
        return None
    gain = wi[wi["Goals"] > 0]
    if not gain.empty:
        best = gain.sort_values(["Goals", "Parts ($)"], ascending=[False, True]).iloc[0]
        n = int(best["Goals"])
        return f"<b>Try: {best['Change']}.</b> That alone would meet {n} more goal{'s' if n > 1 else ''}."
    safe = wi[wi["Goals"] >= 0].copy()
    miss = next(i for i, g in enumerate(G) if not g["ok"])
    if miss == 2:
        def gap(start, swing, spread):  # how far from passing "holds temperature"
            return ((abs(start - 93.5) - 2.5).clip(lower=0) + (swing - 3).clip(lower=0) + (spread - 1.5).clip(lower=0))
        one = pd.Series([1.0])
        g0 = float(gap(one * wbase["Shot 1 start (°C)"], one * wbase["Swing (K)"], one * wbase["Shot-to-shot (K)"]).iloc[0])
        safe["gain"] = g0 - gap(safe["Shot 1 start (°C)"], wbase["Swing (K)"] + safe["Swing (K)"],
                                wbase["Shot-to-shot (K)"] + safe["Shot-to-shot (K)"])
        unit = "closer to a steady 93.5 °C shot"
    else:
        col = {0: "Warm-up (min)", 1: "Idle (W)", 3: "Pressure gap (bar)", 4: "Parts ($)"}[miss]
        safe["gain"] = -safe[col]
        unit = {0: "faster warm-up", 1: "less heat lost", 3: "closer to 9 bar", 4: "cheaper"}[miss]
    if safe.empty or safe["gain"].max() <= 0.05:
        return "No single change helps from here. Try combining changes, or open the <b>📖 Design guide</b> for ideas."
    best = safe.sort_values("gain", ascending=False).iloc[0]
    return f"<b>Closest step for \"{SHORT[miss]}\": {best['Change']}</b> ({unit}). Keep going!"


wi, wbase = _what_if(tuple(sorted(p.items())))
tip = next_move(wi, wbase, G)
if tip:
    st.markdown(f'<div class="hint">💡 <b>Next best move</b> · {tip}</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="win">🎉 The café can open! Your machine meets all five goals. Try making it even cheaper or more efficient.</div>',
                unsafe_allow_html=True)
    if st.session_state.get("celebrated") != key_now:
        st.balloons()
        st.session_state.celebrated = key_now

for msg in hx.notes(R):
    st.warning(msg, icon="⚠️")


TASTE = {"🔥 Too hot": "bitter, burnt edge", "🧊 Too cool": "sour and thin", "✨ Just right": "sweet and balanced"}
cards = []
for k_, s_ in enumerate(R.shots):
    vt_, vbg_, _ = verdict(s_.mean)
    cards.append(f"""<div class="shotc"><div class="sn">Shot {k_ + 1}</div><div class="sv">{s_.mean:.1f} °C</div>
<div class="cpill" style="background:{vbg_}">{vt_}</div><div class="sd">Tastes {TASTE[vt_]}<br>
starts {s_.start:.1f} °C · swings {s_.swing:.1f} K</div></div>""")
drift = R.spread
st.markdown('<div class="step" style="font-size:1.1rem;margin-top:1rem">🧾 Coffee report card</div>'
            '<div class="shots">' + "".join(cards) + "</div>"
            f'<div class="cnote">The <b>average</b> is what you taste; the <b>swing</b> is how much the temperature moves during '
            f'one 27-second shot; the <b>shot-to-shot drift</b> ({drift:.1f} K here) shows whether the machine keeps up when shots '
            f'come {p["iv"]:.0f} minutes apart. A steady machine has a small swing and a small drift.</div>', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Charts
# ----------------------------------------------------------------------------
step(5, "Dig deeper", "compare designs, sweep tube sizes, read the report")
tab_c, tab_w, tab_r, tab_m = st.tabs(["⚖️ Compare designs", "🧭 Geometry sweep", "📄 Report & parts", "🔬 The science"])

with tab_c:
    designs = [(hx.PRESET_LABELS[n], sim(hx.presets(n))) for n in hx.PRESET_NAMES + hx.EXTRA_PRESETS]
    designs.append((f"Current ({design_label})", R))
    if base is not None:
        designs.append(("Pinned baseline", base))
    rows = []
    for label, Ri in designs:
        s1, gi = Ri.shots[0], hx.goals(Ri)
        rows.append({"Design": label, "Ready (min)": Ri.ready / 60, "Idle (W)": Ri.idleW, "kWh/day": Ri.day,
                     f"Shot 1 start ({DEG})": s1.start, "Swing (K)": s1.swing, "Shot-to-shot (K)": Ri.spread,
                     "Parts ($)": Ri.total, "Goals met": f"{sum(g['ok'] for g in gi)} / 5"})
    st.dataframe(pd.DataFrame(rows).set_index("Design").style.format(
        {"Ready (min)": "{:.1f}", "Idle (W)": "{:.0f}", "kWh/day": "{:.2f}", f"Shot 1 start ({DEG})": "{:.1f}",
         "Swing (K)": "{:.1f}", "Shot-to-shot (K)": "{:.1f}", "Parts ($)": "${:.0f}"}), width="stretch")
    a, b = st.columns([1, 1])
    k = a.radio("Shot to compare", [1, 2, 3, 4], horizontal=True)
    f = go.Figure()
    f.add_hrect(y0=92, y1=95, fillcolor=GREEN, opacity=.12, line_width=0)
    for (label, Ri), colr in zip(designs, [RED, COPPER, BLUE, "#e0a800", GREEN, "#7ec8ff", "#ff9fb8", INK, "#b48ead"]):
        s = Ri.shots[k - 1]
        f.add_trace(go.Scatter(x=s.pts[:, 0], y=s.pts[:, 1], name=label, line=dict(color=colr, width=2.6)))
    f.update_layout(title=f"Shot {k} brew temperature", height=420, xaxis_title="Time into shot (s)",
                    yaxis_title=f"Brew temperature ({DEG})", margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(f, width="stretch")
    metric = b.selectbox("Bar chart", ["Ready (min)", "Idle (W)", "kWh/day", "Swing (K)", "Parts ($)"])
    fb = go.Figure(go.Bar(x=[r["Design"] for r in rows], y=[r[metric] for r in rows], marker_color=[PINK, "#7fd8c3", SUN, "#7ec8ff", "#9be7d4", "#ffd1dc", "#e3d9ff", COPPER, "#b48ead"][:len(rows)], marker_line=dict(color=LINE, width=2.5)))
    fb.update_layout(title=metric, height=320, margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(fb, width="stretch")

with tab_w:
    st.markdown("Sweep tube length against inner diameter for one geometry. The maps show which sizes put shot 1 "
                "in the 92–95 °C band without a trim stage.")
    c1, c2, c3 = st.columns(3)
    with c1:
        base_opts = ["Current design"] + [hx.PRESET_LABELS[n] for n in hx.PRESET_NAMES]
        bsel = st.selectbox("Base design", base_opts, index=2)
        geo = st.selectbox("Geometry", ["straight", "helix", "serp", "fin"], index=1,
                           format_func={"straight": "Straight tube", "helix": "Helical coil", "serp": "Long low serpentine", "fin": "Finned straight tube"}.get)
    with c2:
        Lr = st.slider("Tube lengths (m)", 0.1, 3.0, (0.1, 1.0), step=0.05)
        nL = st.slider("Number of lengths", 4, 30, 12)
    with c3:
        dr = st.slider("Inner diameters (mm)", 4, 25, (6, 20))
        dstep = st.slider("Diameter step (mm)", 1, 5, 2)
    Ls = tuple(float(x) for x in np.round(np.linspace(Lr[0], Lr[1], nL), 4))
    ds = tuple(range(dr[0], dr[1] + 1, dstep))
    pb = p if bsel == "Current design" else hx.presets(hx.PRESET_NAMES[base_opts.index(bsel) - 1])

    @st.cache_data(show_spinner=False, max_entries=32)
    def run_sweep(items, geo, Ls, ds):
        return hx.sweep(dict(items), geo, Ls, ds)

    if st.button(f"Run sweep ({len(Ls) * len(ds)} simulations)", type="primary"):
        with st.spinner("Running sweep…"):
            st.session_state.sweep = (run_sweep(tuple(sorted(pb.items())), geo, Ls, ds), geo, bsel)
    if "sweep" in st.session_state:
        out, sgeo, sbase = st.session_state.sweep
        st.caption(f"Results for **{sbase}** with a **{sgeo}** tube.")

        def contour(z, title, unit, lines, scale):
            f = go.Figure(go.Contour(x=out["Ls"], y=out["ds"], z=z, ncontours=16, colorscale=scale, colorbar=dict(title=unit, thickness=12),
                                     line=dict(width=.6, color="rgba(74,44,42,.25)"),
                                     hovertemplate="L = %{x:.2f} m<br>d = %{y} mm<br>%{z:.1f}<extra></extra>"))
            for v in lines:
                f.add_trace(go.Contour(x=out["Ls"], y=out["ds"], z=z, showscale=False, hoverinfo="skip",
                                       contours=dict(coloring="lines", start=v, end=v, size=1, showlabels=True,
                                                     labelfont=dict(color=LINE, size=12)),
                                       line=dict(color=LINE, width=3), colorscale=[[0, LINE], [1, LINE]]))
            f.update_layout(title=title, height=400, xaxis_title="Tube length (m)", yaxis_title="Inner diameter (mm)",
                            margin=dict(t=50, b=10, l=10, r=10))
            return f

        a, b = st.columns(2)
        a.plotly_chart(contour(out["mean"], "Shot-1 mean brew temperature · lines at 92 and 95 °C", DEG, [92, 95], THERMAL), width="stretch")
        b.plotly_chart(contour(out["swing"], "Shot-1 swing · line at 3 K", "K", [3], "Tealgrn"), width="stretch")
        a, b = st.columns(2)
        a.plotly_chart(contour(out["ready"], "Warm-up time · line at 15 min", "min", [15], "Burg"), width="stretch")
        b.plotly_chart(contour(out["idleW"], "Idle power · line at 40 W", "W", [40], "Sunsetdark"), width="stretch")
        if out["clamped"]:
            st.info("Some lengths were too long for the boiler and were shortened to fit; the x-axis shows the length requested.")

with tab_r:
    txt = hx.report(R, base)
    a, b = st.columns([1.4, 1])
    a.code(txt, language=None)
    bom = pd.DataFrame(R.bom, columns=["Part", "Cost (USD)"])
    bom.loc[len(bom)] = ["Total", R.total]
    b.markdown("**Parts estimate**")
    b.dataframe(bom.style.format({"Cost (USD)": "${:.0f}"}), width="stretch", hide_index=True)
    fb = go.Figure(go.Pie(labels=[n for n, _ in R.bom], values=[c for _, c in R.bom], hole=.55, sort=False,
                          marker=dict(colors=[COPPER, SUN, PINK, "#7ec8ff", "#b48ead", "#7fd8c3", "#ffb38a", "#c7b8a8"], line=dict(color=LINE, width=2.5))))
    fb.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=10), showlegend=False,
                     annotations=[dict(text=f"${R.total:.0f}", showarrow=False, font=dict(size=22, color=INK))])
    b.plotly_chart(fb, width="stretch")
    ts = pd.DataFrame({"t_s": R.rec["t"], "boiler_C": R.rec["Tb"], "hx_out_C": R.rec["hx"], "group_C": R.rec["Tg"],
                       "brew_C": R.rec["brew"], "heater_W": R.rec["Qh"], "trim_W": R.rec["Qt"], "energy_J": R.rec["E"]})
    for i in range(hx.NSEG):
        ts[f"seg{i + 1}_C"] = R.rec["seg"][:, i]
    d1, d2, _ = st.columns([1, 1, 2])
    d1.download_button("⬇ Report (.txt)", txt, file_name="hx_report.txt", width="stretch")
    d2.download_button("⬇ Time series (.csv)", ts.to_csv(index=False), file_name="hx_timeseries.csv", mime="text/csv", width="stretch")

with tab_m:
    T0s = hx.T0
    g_ = R.g
    Rs = hx.hx_resistances(p, g_, hx.MS)
    Rtot = sum(Rs.values())
    Cw = 0.7 * p["bv"] * hx.CP
    warm_est = Cw * (p["ts"] - hx.TC) / p["P"] / 60
    st.markdown("#### 🔥 Thermodynamics in your espresso machine")
    st.markdown("Every number on this page comes from **the machine you're building right now**. Change a setting and watch them change.")

    st.markdown("##### 1 · Heat always flows from hot to cold")
    st.markdown(f"""
Heat is energy on the move, and it always flows from something hotter to something colder. Your machine uses all three ways heat travels:
- **Conduction:** through solid metal. Heat soaks through the {hx.MAT[p['mat']]['name'].lower()} wall of the heat-exchanger tube.
- **Convection:** carried by moving fluid. Boiling water swirls heat onto the tube, and the **thermosiphon** carries hot water up to the group,
  because hot water is less dense and rises while cool water sinks back. No pump needed.
- **Radiation:** glowing heat. It's a small part of what the warm boiler loses to the room, so the model folds it into the skin-loss coefficient.
""")
    chain = [("⚡", "Heater", "electricity → heat"), ("🔥", "Boiler water", f"{p['ts']:.0f} °C, boiling"),
             ("🟠", "Tube wall", "conduction"), ("💧", "Water in tube", "forced convection"),
             ("🧱", "Brass group", "thermosiphon"), ("☕", "Your coffee", f"{R.shots[0].mean:.1f} °C")]
    st.markdown('<div class="chain">' + '<span class="arr">→</span>'.join(
        f'<div class="link"><div class="e">{e}</div><b>{t}</b><span>{x}</span></div>' for e, t, x in chain) + "</div>", unsafe_allow_html=True)

    st.markdown("##### 2 · How fast does heat flow? Q = U·A·ΔT")
    st.markdown(f"""
The heat flow **Q** (in watts) depends on how good the path is at carrying heat (**U·A**) and how big the temperature difference **ΔT** is.
Your HX tube has **U·A = {R.UA:.1f} W/K** at brew flow. So with the boiler at {p['ts']:.0f} °C and cold water at 20 °C (ΔT ≈ {p['ts'] - 20:.0f} K),
the tube could pass about **{R.UA * (p['ts'] - 20):.0f} W** into the water, but only while the water is still cold. As the water warms up
along the tube, ΔT shrinks and so does the flow of heat.

Heat has to cross **three barriers in a row**, just like resistors in series: R<sub>total</sub> = R<sub>inside</sub> + R<sub>wall</sub> + R<sub>outside</sub>.
""", unsafe_allow_html=True)
    fr = go.Figure(go.Bar(x=[v / Rtot * 100 for v in Rs.values()], y=list(Rs.keys()), orientation="h",
                          marker=dict(color=[BLUE, COPPER, RED], line=dict(color=LINE, width=2.5)),
                          text=[f"{v / Rtot * 100:.0f}%" for v in Rs.values()], textposition="outside"))
    fr.update_layout(height=230, margin=dict(t=10, b=10, l=10, r=40), xaxis=dict(title="share of the total resistance (%)", range=[0, 110]))
    st.plotly_chart(fr, width="stretch", config={"displayModeBar": False})
    st.caption(f"The biggest barrier is the one that controls the heat flow. The metal wall is only "
               f"{list(Rs.values())[1] / Rtot * 100:.1f}% of the total, which is why switching from copper to stainless steel barely changes "
               f"your coffee. To heat the water faster, you need more surface area (a longer tube) or better mixing inside it (a coil).")

    st.markdown("##### 3 · Energy is conserved (the first law)")
    Ein, Eloss, Ecof, Est = R.rec["E"][-1] / 1e3, R.rec["Eloss"][-1] / 1e3, R.rec["Ecof"][-1] / 1e3, R.rec["Est"][-1] / 1e3
    Estore = Ein - Eloss - Ecof - Est
    st.markdown(f"""
Energy can't be created or destroyed, only moved or changed from one form to another. Over your machine's 45-minute morning:
""")
    st.latex(r"\underbrace{%.0f\,\text{kJ}}_{\text{electricity in}} = \underbrace{%.0f\,\text{kJ}}_{\text{stored as heat}} + "
             r"\underbrace{%.0f\,\text{kJ}}_{\text{lost to the room}} + \underbrace{%.0f\,\text{kJ}}_{\text{coffee}} + "
             r"\underbrace{%.0f\,\text{kJ}}_{\text{milk}}" % (Ein, Estore, Eloss, Ecof, Est))
    st.markdown("Watch this happen live in the **🔥 Where the heat is going** panel under the machine.")

    st.markdown("##### 4 · Heat capacity: why warm-up takes time")
    st.markdown(f"""
Heating something takes energy **Q = m·c·ΔT**. Water has a big specific heat capacity, **c = 4.19 kJ/(kg·K)**. Your boiler holds
{0.7 * p['bv']:.2f} kg of water, so heating it from 20 °C to {p['ts']:.0f} °C takes about **{Cw * (p['ts'] - 20) / 1e3:.0f} kJ**. With a {p['P']:.0f} W
heater, that's at least **{warm_est:.1f} minutes**, and longer in practice because heat also leaks out while it warms. The brass group is
slower still: it only warms through the thermosiphon. That's why your machine is ready after **{R.ready / 60:.1f} minutes**.
""")

    st.markdown("##### 5 · Newton's law of cooling and insulation")
    st.markdown(f"""
A hot object loses heat in proportion to how much hotter it is than the room: **Q<sub>loss</sub> = U·A·(T − T<sub>room</sub>)**. Your bare boiler
skin would lose heat with U ≈ 12 W/(m²·K). Insulation adds a big extra resistance, so U drops. Your boiler's U is
**{hx.u_boil(p):.2f} W/(m²·K)** over {g_['Ab'] * 1e4:.0f} cm², which comes to **{R.lossBoil:.0f} W** at full temperature. Add the group, and your
machine loses **{R.idleW:.0f} W** while idling.

Because the loss shrinks as the machine cools, an insulated boiler cools *slowly*. That's great for saving energy, but it means
eco standby needs long quiet gaps to make a difference.
""", unsafe_allow_html=True)

    st.markdown("##### 6 · Why a hot boiler has pressure")
    Ts_ = np.arange(95, 131)
    fp = go.Figure()
    fp.add_trace(go.Scatter(x=Ts_, y=[max(0, hx.gauge_bar(T)) for T in Ts_], line=dict(color=RED, width=3), hoverinfo="skip"))
    fp.add_trace(go.Scatter(x=[p["ts"]], y=[R.bar], mode="markers", marker=dict(size=14, color=PINK, line=dict(color=LINE, width=2.5)),
                            hovertemplate="your boiler: %{x} °C → %{y:.2f} bar<extra></extra>"))
    fp.update_layout(height=260, margin=dict(t=10, b=10, l=10, r=10), showlegend=False,
                     xaxis_title="Boiler temperature (°C)", yaxis_title="Pressure (bar above air)")
    c1, c2 = st.columns([1.2, 1])
    c1.plotly_chart(fp, width="stretch", config={"displayModeBar": False})
    c2.markdown(f"""
Water boils at 100 °C only at normal air pressure. In a **sealed** boiler, the steam has nowhere to go, so the pressure climbs as the
temperature rises. The two are locked together on the **saturation curve**. Your boiler at {p['ts']:.0f} °C sits at
**{R.bar:.2f} bar**. That pressure is what pushes steam out of the milk wand, and it's what a **pressurestat** measures to control the heater.
""")

    with st.expander("📐 The model's equations (for the report)"):
        st.markdown("""
#### What is being modelled
In a heat-exchanger (HX) machine one boiler is held above 100 °C for steam. Brew water never sits in that
boiler: fresh cold water is pushed through a copper tube that runs *through* the boiler, picks up heat on the
way, and arrives at the group. A thermosiphon loop between the HX and the E61 group keeps the group hot while
idle. The model follows every part of that path in 0.5 s steps.

**Steam boiler** – one lumped temperature for the water and shell:
""")
        st.latex(r"C_b\,\frac{dT_b}{dt} = Q_{heater} - UA_{skin}\,(T_b - T_{room}) - Q_{HX} - Q_{steam}")
        st.markdown("""
The heater is switched by a bimetal thermostat (6 K hysteresis, 25 s sensor lag), a pressurestat (3 K, 4 s) or a
PID controller with an SSR (2 s lag, conditional integration). Insulation adds a conduction resistance to the
skin loss coefficient (12 W/m²K bare).

**HX tube** – 8 plug-flow segments. Each segment relaxes exactly towards its equilibrium temperature:
""")
        st.latex(r"T_{eq} = \frac{ua\,T_b + \dot m c_p\,T_{up}}{ua + \dot m c_p},\qquad T_i^{\,n+1} = T_{eq} + (T_i^{\,n} - T_{eq})\,e^{-\Delta t (ua + \dot m c_p)/C_{seg}}")
        st.markdown("The overall conductance combines three resistances in series — inside convection, tube wall, and boiling on the outside:")
        st.latex(r"\frac{1}{UA} = \frac{1}{h_i \pi d_i L} + \frac{\ln(d_o/d_i)}{2\pi k L} + \frac{1}{h_o \pi d_o L}")
        st.markdown("""
Inside, Nu = 4.36 for laminar flow and the Gnielinski correlation above Re = 2300 (blended to 4000). A helical coil
gets a Dean-number enhancement, a serpentine gets 15 % for its bends, and fins multiply the outside coefficient
by 2.125 (area × 2.5 at 85 % fin efficiency).

**Thermosiphon loop** – buoyancy-driven flow between the HX outlet and the group:
""")
        st.latex(r"\dot m_{ts} = 1.8\times10^{-4}\; d_r^{\,2}\,\sqrt{\max(T_{HX,out} - T_g,\;0)}")
        st.markdown("""
**Group** – a brass lump plus a well-mixed water chamber. The hybrid option adds a cold mixing valve and a trim heater
with a 0.6 s response that pull brew water towards the target.

**Heat recovery** – a drain-water preheater warms the inlet by ε·½·(85 − 20) K; an inlet coil on the boiler skin
captures 60 % of the skin loss during a shot.

#### Goals used for Pass / Miss
| Goal | Test |
|---|---|
| Heats quick | brew-ready within 15 min |
| Low heat loss | idle power ≤ 40 W (averaged 25–30 min) |
| Holds temperature | shot-1 start within 93.5 ± 2.5 °C, swing ≤ 3 K, shot-to-shot spread ≤ 1.5 K |
| Right pressure | every shot 8.5–9.5 bar at the puck |
| Cheap | parts estimate ≤ $200 |

#### Limitations
Lumped temperatures (no stratification), a fixed 2 g/s shot for the heat calculation, steam power scaled from 1.2 kW at 1.2 bar,
a simple pump curve (vibratory) or set pressure (rotary) against a puck whose resistance varies from shot to shot, and rough parts prices.
The results are best used for comparing designs rather than as absolute predictions.
""")
        st.markdown("""
**Energy-saving standby** – after 2 min idle the setpoint drops by ΔT<sub>eco</sub>; a smart wake restores it before the rush.
For the daily energy, shots come in rushes of four. Over each quiet gap of length *t<sub>gap</sub>* the machine starts and ends hot, so
the heater must replace exactly the heat lost (first law). While switched off, the machine cools by Newton's law of cooling:
""", unsafe_allow_html=True)
        st.latex(r"T(t) - T_{room} = (T_s - T_{room})\,e^{-t/\tau},\qquad \tau = \frac{C_{boiler} + C_{group}}{UA_{idle}}")
        st.markdown("""
so the heat lost in a standby period is the stored heat released, *C·[T<sub>s</sub> − T(t)]*, plus the holding loss once it reaches
the standby temperature.

**Self-cleaning flush** – 4 s at 2 g/s through the group after each shot; its heat leaves with the water.

**Energy bookkeeping** – every step the model adds up heater energy in, heat lost to the room, heat carried out in the coffee
and heat carried out as steam. What's left is stored in the hot water and metal, which checks the first law.
""", unsafe_allow_html=True)


# ---------- 6. real machines ----------
step(6, "Is a new machine worth building?", "how your design compares with machines you can buy")
_m = _match(_items)
st.markdown(f"**Your machine is most like the {_m['name']}** ({_m['kind']}, {_m['price']}). {_m['spec']}")
_rows = "".join(f"<tr><td>{r['goal']}</td><td>{'✅' if r['yours_ok'] else '❌'} {r['yours']}</td><td>{'✅' if r['theirs_ok'] else '❌'} {r['theirs']}</td>"
                f"<td>{ {'yours': '🏆 yours', 'theirs': '🏆 theirs', 'same': '='}[r['better']] }</td></tr>" for r in _m["rows"])
st.markdown(f"""<div class="coffee"><table style="width:100%;border-collapse:collapse;font-size:.98rem">
<tr style="text-align:left"><th>Goal</th><th>Your design</th><th>{_m['name']} (simulated)</th><th>Better</th></tr>{_rows}</table>
<div class="cwhy" style="margin-top:10px"><b>Verdict.</b> {_m['need']}</div></div>""", unsafe_allow_html=True)
st.caption(f"We ran the {_m['name']} through the same model using its published specs (we estimated its {_m['est']}). "
           "The 💰 row compares our parts estimate for each design, not shop prices. Specs: " + _m["url"])
with st.expander("📋 All the real machines we compared"):
    _rt = parts.real_table(sim)
    st.dataframe(pd.DataFrame([{"Machine": r["name"], "Type": r["kind"], "Shop price": r["price"], "Stars (model)": r["stars"],
                                "Warm-up": r["vals"][0], "Idle loss": r["vals"][1], "Shot 1": r["vals"][2], "Pressure": r["vals"][3],
                                "Spec": r["spec"]} for r in _rt]), hide_index=True, width="stretch")
    st.caption("Specs from retailer and manufacturer pages; any values we had to assume are listed for each machine in parts.py.")
