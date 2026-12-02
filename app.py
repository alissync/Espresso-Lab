"""Espresso Lab — interactive simulation of a heat-exchanger espresso machine.

Run locally:   streamlit run app.py
"""
from __future__ import annotations

import math
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

import hx_model as hx
import design_guide as guide
import machine_view
import menu_scene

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
.hint {{background:#fffbe8; border:3px solid {LINE}; border-radius:18px; box-shadow:0 4px 0 {LINE}; padding:10px 16px; margin:10px 0 4px}}
.win {{background:#c9f2e4; border:3px solid {LINE}; border-radius:18px; box-shadow:0 4px 0 {LINE}; padding:12px 18px; font-size:1.15rem; font-weight:600; margin:10px 0}}
.step {{font-weight:700; font-size:1.25rem; margin:1.3rem 0 .4rem; display:flex; align-items:center; gap:10px}}
.step .n {{display:inline-grid; place-items:center; width:34px; height:34px; border-radius:50%; background:{PINK}; color:#fff;
        border:3px solid {LINE}; box-shadow:0 3px 0 {LINE}; font-size:1.05rem}}
.starter {{background:#fff; border:3px solid {LINE}; border-radius:18px; box-shadow:0 5px 0 {LINE}; padding:12px 14px; min-height:142px}}
.starter.on {{background:#fff0f5; border-color:{PINK}; box-shadow:0 5px 0 {PINK}}}
.starter .e {{font-size:1.9rem; line-height:1}} .starter .nm {{font-weight:700; font-size:1.1rem; margin:4px 0 2px}}
.starter .d {{color:{MUTE}; font-size:.88rem; line-height:1.3}}
.st-key-howto_box {{background:#fff; border:3px solid {LINE}; border-radius:20px; box-shadow:0 5px 0 {LINE}; padding:14px 20px; margin-top:14px}}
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

SPEC = [
    sec("Heat-exchanger tube"),
    dd("geo", "Geometry", ["Straight tube", "Helical coil", "Long low serpentine", "Finned straight tube"], ["straight", "helix", "serp", "fin"]),
    sl("L", "Tube length", 0.1, 3.0, 0.05, "m", "%.2f", help="Shortened automatically if it does not fit in the boiler."),
    sl("d", "Inner diameter", 4, 25, 1, "mm", "%.0f"),
    sl("coil", "Coil diameter", 30, 100, 5, "mm", "%.0f", lambda p: p["geo"] == "helix"),
    dd("mat", "Tube material", ["Copper", "Brass", "Stainless 316", "Aluminium, coated"], ["cu", "br", "ss", "al"]),
    sec("Steam boiler"),
    sl("bv", "Boiler volume", 0.5, 3.0, 0.1, "L", "%.1f"),
    dd("bm", "Boiler material", ["Copper", "Brass", "Stainless 316"], ["cu", "br", "ss"]),
    dd("ins", "Insulation", ["None", "Ceramic wool", "Aerogel blanket", "Vacuum jacket"], ["none", "wool", "aer", "vac"]),
    sl("it", "Insulation thickness", 3, 25, 1, "mm", "%.0f", lambda p: p["ins"] in ("wool", "aer")),
    sl("P", "Heater power", 800, 2000, 50, "W", "%.0f"),
    sl("ts", "Boiler setpoint", 110, 130, 1, DEG, "%.0f"),
    sec("Group and control"),
    dd("ctrl", "Boiler control", ["Bimetal thermostat", "Pressurestat", "PID + SSR"], ["th", "ps", "pid"]),
    sl("gic", "Thermosiphon restrictor", 0, 2, 0.1, "mm", "%.1f", help="0 = no thermosiphon loop."),
    sl("gm", "Group mass", 0.8, 4.5, 0.1, "kg", "%.1f"),
    chk("trim", "Hybrid brew trim (mixing valve + trim heater)"),
    sl("pt", "Trim heater power", 50, 500, 25, "W", "%.0f", lambda p: p["trim"]),
    sl("tt", "Brew target", 88, 97, 0.5, DEG, "%.1f", lambda p: p["trim"]),
    sec("Heat recovery"),
    dd("rec", "Recovery", ["None", "Drain-water preheater", "Inlet coil on boiler skin"], ["none", "drain", "jacket"]),
    sl("eps", "Preheater effectiveness", 0.1, 0.7, 0.05, "", "%.2f", lambda p: p["rec"] == "drain"),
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
for _pid in PARAM_IDS:
    st.session_state[_key(_pid)] = st.session_state[_key(_pid)]


def goto(screen):
    st.session_state.screen = screen


HOW_TO_PLAY = """
1. **🏪 Pick a starter machine.** Four ready-made designs to begin from.
2. **🛠️ Tweak it in the sidebar.** Change the tube, boiler, insulation and controls. Hover the ⓘ next to any setting for a tip.
3. **▶ Watch it run.** Press Play under the machine to watch a morning at the café: warm-up, four shots and milk steaming.
4. **⭐ Earn all 4 stars.** Heats quick, low heat loss, holds temperature and cheap. Stuck? Follow the 💡 hint or open the Design guide.
"""

STARTERS = {
    "classic": ("☕", "Classic", "The traditional café workhorse: bare brass boiler and a pressurestat. Hot shots, but slow and leaky."),
    "insulated": ("🧣", "Insulated", "Wrapped in aerogel with a PID controller. Saves lots of energy, but the shots run hot."),
    "hybrid": ("⚡", "Hybrid", "Small insulated boiler plus a trim stage at the group that steers every shot. The expert design."),
    "budget": ("🪙", "Budget", "Stainless parts, thin wool and a simple thermostat. Cheap to build, hard to tame."),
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
        c = st.columns([0.6, 1.4, 1.2, 1.2, 0.6])
        with c[1]:
            st.button("▶  Play", key="btn_play", width="stretch", on_click=start_game)
        with c[2]:
            st.button("📖  Design guide", key="btn_guide", width="stretch", on_click=goto, args=("guide",))
        with c[3]:
            st.button("❓  How to play", key="btn_help", width="stretch",
                      on_click=lambda: st.session_state.update(show_help=not st.session_state.get("show_help", False)))
    if st.session_state.get("show_help"):
        with st.container(key="howto_box"):
            st.markdown("**How to play**")
            st.markdown(HOW_TO_PLAY)
    st.stop()

SECTIONS = []
for _s in SPEC:
    if _s["kind"] == "sec":
        SECTIONS.append((_s["label"], []))
    else:
        SECTIONS[-1][1].append(_s)
SEC_ICONS = {"Heat-exchanger tube": "🌀", "Steam boiler": "🔥", "Group and control": "🎛️", "Heat recovery": "♻️", "How it is used": "☕"}

with st.sidebar:
    st.markdown("### 🛠️ Build your machine")
    _start = STARTERS.get(st.session_state.design_name)
    st.caption(f"Based on: **{_start[1] if _start else 'your own design'}**. Hover ⓘ on any setting for a tip.")
    p_now = current_params()
    for i, (label, items) in enumerate(SECTIONS):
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
    st.markdown("#### 🏆 The four goals")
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
               f"shot-to-shot {wbase['Shot-to-shot (K)']:.1f} K · ${wbase['Parts ($)']:.0f} · {wbase['Goals']} of 4 goals")

    st.markdown("#### 📚 What every setting does")
    for sec, items in guide.GUIDE:
        st.markdown(f"<div class='sec'>{sec}</div>", unsafe_allow_html=True)
        for name, what, effect in items:
            with st.expander(name):
                st.markdown(f"**What it is.** {what}\n\n**Effect on the results.** {effect}")

    st.write("")
    st.button("← Back to game", key="back2", type="primary", on_click=goto, args=("game",))
    st.stop()

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
nav = st.columns([1, 1.3, 4])
nav[0].button("🏠 Menu", width="stretch", on_click=goto, args=("menu",))
nav[1].button("📖 Design guide", width="stretch", on_click=goto, args=("guide",))
st.markdown("""<div class="hero"><h1>☕ Espresso Lab</h1>
<p>Build a machine that warms up fast, wastes little energy, pulls every shot at the perfect temperature and stays
on budget. Earn all four stars and the café can open its doors!</p></div>""", unsafe_allow_html=True)
with st.expander("❓ How to play", expanded=not st.session_state.get("seen_help", False)):
    st.markdown(HOW_TO_PLAY)
    st.caption("The simulation acts out one morning: the machine is switched on cold, heats for 30 minutes, "
               "then makes four shots a couple of minutes apart and runs to 45 minutes.")
st.session_state.seen_help = True


def step(n, text):
    st.markdown(f'<div class="step"><span class="n">{n}</span>{text}</div>', unsafe_allow_html=True)


step(1, "Pick a starter machine")
for c, name in zip(st.columns(4), hx.PRESET_NAMES):
    e, nm, d = STARTERS[name]
    on = st.session_state.design_name == name
    c.markdown(f'<div class="starter{" on" if on else ""}"><div class="e">{e}</div><div class="nm">{nm}</div>'
               f'<div class="d">{d}</div></div>', unsafe_allow_html=True)
    c.button("✓ Building this" if on else "Start from this", key=f"start_{name}", on_click=load_preset, args=(name,),
             width="stretch", type="primary" if on else "secondary")
if st.session_state.design_name == "custom":
    st.caption("✏️ You've changed the design, so it's now your own custom machine. Pick a starter again to reset.")

# ----------------------------------------------------------------------------
# Goal cards
# ----------------------------------------------------------------------------
step(2, "Check your goals")
G = hx.goals(R)
B = hx.goals(base) if base is not None else None
ICONS = ["⏱️", "🔋", "🎯", "💰"]
SHORT = ["Heats quick", "Low heat loss", "Holds temp", "Cheap"]
for i, (c, g) in enumerate(zip(st.columns(4), G)):
    bg = "#c9f2e4" if g["ok"] else "#ffd1dc"
    was = f"<div class='was'>Baseline: <b>{B[i]['value']}</b></div>" if B is not None else ""
    c.markdown(f"""<div class="ticket">
      <div class="t"><span><span class="ic">{ICONS[i]}</span>{SHORT[i]}</span><span class="pill" style="--bg:{bg}">{'Pass ✓' if g['ok'] else 'Miss ✗'}</span></div>
      <div class="v">{g['value']}</div><div class="s">{g['sub']}</div>{was}</div>""", unsafe_allow_html=True)
n_ok = sum(g["ok"] for g in G)
msg_r = ["Back to the drawing board!", "A good start!", "Getting there!", "So close!", "Perfect machine!"][n_ok]
st.write("")
rc = st.columns([2.4, 1, 1], vertical_alignment="center")
with rc[0]:
    st.markdown(f"""<div class="rating">Machine rating <span class="stars"><span class="on">{"★" * n_ok}</span><span class="off">{"★" * (4 - n_ok)}</span></span>
      <span>{n_ok} of 4 goals · {msg_r}</span></div>""", unsafe_allow_html=True)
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
        col = {0: "Warm-up (min)", 1: "Idle (W)", 3: "Parts ($)"}[miss]
        safe["gain"] = -safe[col]
        unit = {0: "faster warm-up", 1: "less heat lost", 3: "cheaper"}[miss]
    if safe.empty or safe["gain"].max() <= 0.05:
        return "No single change helps from here. Try combining changes, or open the <b>📖 Design guide</b> for ideas."
    best = safe.sort_values("gain", ascending=False).iloc[0]
    return f"<b>Closest step for \"{SHORT[miss]}\": {best['Change']}</b> ({unit}). Keep going!"


wi, wbase = _what_if(tuple(sorted(p.items())))
tip = next_move(wi, wbase, G)
if tip:
    st.markdown(f'<div class="hint">💡 <b>Next best move</b> · {tip}</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="win">🎉 The café can open! Your machine meets all four goals. Try making it even cheaper or more efficient.</div>',
                unsafe_allow_html=True)
    key_now = tuple(sorted(p.items()))
    if st.session_state.get("celebrated") != key_now:
        st.balloons()
        st.session_state.celebrated = key_now

for msg in hx.notes(R):
    st.warning(msg, icon="⚠️")

step(3, "Watch it run")
st.caption("Press ▶ to play the morning, drag along the timeline, or jump straight to a shot with the buttons underneath.")
machine_view.render(R)

# ----------------------------------------------------------------------------
# Charts
# ----------------------------------------------------------------------------
def shade_events(f, R, steam=True):
    for a in R.at:
        f.add_vrect(x0=a / 60, x1=(a + hx.SHOT) / 60, fillcolor=BLUE, opacity=.16, line_width=0, layer="below")
        if steam and R.p["steam"]:
            f.add_vrect(x0=(a + hx.SHOT + 10) / 60, x1=(a + hx.SHOT + 50) / 60, fillcolor=PINK, opacity=.10, line_width=0, layer="below")


def fig_timeline(R):
    rec, tm = R.rec, R.rec["t"] / 60
    f = go.Figure()
    shade_events(f, R)
    f.add_trace(go.Scatter(x=tm, y=np.where(rec["Qh"] > 0, 14.0, np.nan), mode="lines", name="Heater on",
                           line=dict(color="#ff6a1f", width=7), hoverinfo="skip"))
    f.add_trace(go.Scatter(x=tm, y=rec["Tb"], name="Steam boiler", line=dict(color=RED, width=2.2)))
    f.add_trace(go.Scatter(x=tm, y=rec["hx"], name="HX outlet", line=dict(color="#e0a800", width=1.6, dash="dot")))
    f.add_trace(go.Scatter(x=tm, y=rec["Tg"], name="Group", line=dict(color=COPPER, width=2.6)))
    f.add_trace(go.Scatter(x=tm, y=rec["brew"], name="Brew water", mode="markers", marker=dict(color=BLUE, size=5)))
    if R.ready < hx.TEND:
        f.add_vline(x=R.ready / 60, line=dict(color=GREEN, dash="dash", width=1.5),
                    annotation_text=f"ready {R.ready / 60:.1f} min", annotation_font_color=GREEN, annotation_position="top left")
    f.update_layout(title="Temperatures over the session", height=430, hovermode="x unified",
                    xaxis=dict(title="Time (min)", range=[0, 45]), yaxis=dict(title=f"Temperature ({DEG})", range=[10, 135]),
                    legend=dict(orientation="h", y=1.02, yanchor="bottom", x=1, xanchor="right"), margin=dict(t=70, b=10, l=10, r=10))
    return f


SHOT_COLS = [BLUE, "#e0a800", COPPER, "#b48ead"]


def fig_shots(R, title="Brew temperature through each shot"):
    f = go.Figure()
    f.add_hrect(y0=92, y1=95, fillcolor=GREEN, opacity=.12, line_width=0, annotation_text="92–95 °C target",
                annotation_position="top left", annotation_font_color=GREEN)
    vals = []
    for k, s in enumerate(R.shots):
        f.add_trace(go.Scatter(x=s.pts[:, 0], y=s.pts[:, 1], name=f"Shot {k + 1} · {s.mean:.1f} °C",
                               line=dict(color=SHOT_COLS[k], width=3.4 if k == 0 else 2.2)))
        vals.extend(s.pts[:, 1])
    f.update_layout(title=title, height=430, xaxis=dict(title="Time into shot (s)", range=[0, 27]),
                    yaxis=dict(title=f"Brew temperature ({DEG})", range=[math.floor(min([88] + vals)) - 1, math.ceil(max([97] + vals)) + 1]),
                    legend=dict(orientation="h", y=-0.22, yanchor="top", x=0), margin=dict(t=50, b=10, l=10, r=10))
    return f


def fig_seg(R):
    rec = R.rec
    f = go.Figure(go.Heatmap(x=rec["t"] / 60, y=[f"{i + 1}" for i in range(hx.NSEG)], z=rec["seg"].T, colorscale=THERMAL,
                             zmin=20, zmax=125, colorbar=dict(title=DEG, thickness=12),
                             hovertemplate="t = %{x:.1f} min<br>segment %{y}<br>%{z:.1f} °C<extra></extra>"))
    f.update_layout(title="Water temperature along the HX tube (inlet at the bottom)", height=330,
                    xaxis_title="Time (min)", yaxis_title="Segment", margin=dict(t=50, b=10, l=10, r=10))
    return f


def fig_power(R):
    rec, tm = R.rec, R.rec["t"] / 60
    f = go.Figure()
    shade_events(f, R, steam=False)
    f.add_trace(go.Scatter(x=tm, y=rec["Qh"], name="Boiler heater (W)", line=dict(color="#ff6a1f", width=1.4, shape="hv"),
                           fill="tozeroy", fillcolor="rgba(255,106,31,.15)"))
    if R.p["trim"]:
        f.add_trace(go.Scatter(x=tm, y=rec["Qt"], name="Trim heater (W)", line=dict(color="#e9c46a", width=1.4)))
    f.add_trace(go.Scatter(x=tm, y=rec["E"] / 3.6e6, name="Energy used (kWh)", yaxis="y2", line=dict(color="#b48ead", width=2.6)))
    f.update_layout(title="Heater power and energy use", height=330, xaxis=dict(title="Time (min)", range=[0, 45]),
                    yaxis=dict(title="Power (W)", rangemode="tozero"), yaxis2=dict(title="kWh", overlaying="y", side="right", showgrid=False, rangemode="tozero"),
                    legend=dict(orientation="h", y=1.02, yanchor="bottom", x=1, xanchor="right"), margin=dict(t=70, b=10, l=10, r=10))
    return f


step(4, "Dig into the results")
tab_s, tab_c, tab_w, tab_r, tab_m = st.tabs(["📈 Charts", "⚖️ Compare designs", "🧭 Geometry sweep", "📄 Report & parts", "🔬 The science"])

with tab_s:
    a, b = st.columns([1.35, 1])
    a.plotly_chart(fig_timeline(R), width="stretch")
    b.plotly_chart(fig_shots(R), width="stretch")
    a, b = st.columns(2)
    a.plotly_chart(fig_seg(R), width="stretch")
    b.plotly_chart(fig_power(R), width="stretch")
    df = pd.DataFrame([{"Shot": k + 1, f"Start ({DEG})": s.start, f"Mean ({DEG})": s.mean, "Swing (K)": s.swing}
                       for k, s in enumerate(R.shots)]).set_index("Shot")
    st.dataframe(df.style.format("{:.1f}"), width="stretch")

with tab_c:
    designs = [(hx.PRESET_LABELS[n], sim(hx.presets(n))) for n in hx.PRESET_NAMES]
    designs.append((f"Current ({design_label})", R))
    if base is not None:
        designs.append(("Pinned baseline", base))
    rows = []
    for label, Ri in designs:
        s1, gi = Ri.shots[0], hx.goals(Ri)
        rows.append({"Design": label, "Ready (min)": Ri.ready / 60, "Idle (W)": Ri.idleW, "kWh/day": Ri.day,
                     f"Shot 1 start ({DEG})": s1.start, "Swing (K)": s1.swing, "Shot-to-shot (K)": Ri.spread,
                     "Parts ($)": Ri.total, "Goals met": f"{sum(g['ok'] for g in gi)} / 4"})
    st.dataframe(pd.DataFrame(rows).set_index("Design").style.format(
        {"Ready (min)": "{:.1f}", "Idle (W)": "{:.0f}", "kWh/day": "{:.2f}", f"Shot 1 start ({DEG})": "{:.1f}",
         "Swing (K)": "{:.1f}", "Shot-to-shot (K)": "{:.1f}", "Parts ($)": "${:.0f}"}), width="stretch")
    a, b = st.columns([1, 1])
    k = a.radio("Shot to compare", [1, 2, 3, 4], horizontal=True)
    f = go.Figure()
    f.add_hrect(y0=92, y1=95, fillcolor=GREEN, opacity=.12, line_width=0)
    for (label, Ri), colr in zip(designs, [RED, COPPER, BLUE, "#e0a800", INK, "#b48ead"]):
        s = Ri.shots[k - 1]
        f.add_trace(go.Scatter(x=s.pts[:, 0], y=s.pts[:, 1], name=label, line=dict(color=colr, width=2.6)))
    f.update_layout(title=f"Shot {k} brew temperature", height=420, xaxis_title="Time into shot (s)",
                    yaxis_title=f"Brew temperature ({DEG})", margin=dict(t=50, b=10, l=10, r=10))
    st.plotly_chart(f, width="stretch")
    metric = b.selectbox("Bar chart", ["Ready (min)", "Idle (W)", "kWh/day", "Swing (K)", "Parts ($)"])
    fb = go.Figure(go.Bar(x=[r["Design"] for r in rows], y=[r[metric] for r in rows], marker_color=[PINK, "#7fd8c3", SUN, "#7ec8ff", COPPER, "#b48ead"][:len(rows)], marker_line=dict(color=LINE, width=2.5)))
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
| Cheap | parts estimate ≤ $200 |

#### Limitations
Lumped temperatures (no stratification), a fixed 2 g/s shot, steam modelled as a 1.2 kW draw, and rough parts prices.
The results are best used for comparing designs rather than as absolute predictions.
""")
