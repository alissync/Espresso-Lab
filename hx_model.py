"""Transient lumped model of a heat-exchanger (HX) espresso machine.

Python port of hx_presets.m, hx_simulate.m, hx_sweep.m and hx_report.m.

simulate(p) warms the machine from 20 degC, idles it to 30 min, pulls four
27 s shots at 2 g/s (p["iv"] minutes apart), optionally steams milk after
each, and runs to 45 min.

Model
-----
* Steam boiler: one lumped temperature (water + shell), heater under
  thermostat / pressurestat / PID control with a lagged sensor.
* HX tube: N plug-flow segments, each exchanging heat with the boiler
  (inside convection + wall conduction + boiling-side convection).
* Thermosiphon loop: flow ~ restrictor^2 * sqrt(dT) between HX and group.
* Group: brass lump plus a well-mixed water chamber.
* Optional hybrid trim: cold mixing valve + trim heater with 0.6 s lag.
* Optional heat recovery: drain-water preheater or inlet coil on boiler skin.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# ---------- material and component data ----------
MAT = {
    "cu": dict(name="Copper", k=390, rho=8960, c=385, usd=10),
    "br": dict(name="Brass", k=110, rho=8500, c=380, usd=7),
    "ss": dict(name="Stainless 316", k=16, rho=8000, c=500, usd=5),
    "al": dict(name="Aluminium (coated)", k=200, rho=2700, c=900, usd=3),
}
INS = {
    "none": dict(name="None", k=0, usd=0),
    "wool": dict(name="Ceramic wool", k=0.04, usd=12),
    "aer": dict(name="Aerogel blanket", k=0.015, usd=90),
    "vac": dict(name="Vacuum jacket", k=0, usd=0),
}
CTRL = {
    "th": dict(name="Bimetal thermostat", hy=6, tau=25, usd=6),
    "ps": dict(name="Pressurestat", hy=3, tau=4, usd=25),
    "pid": dict(name="PID + SSR", hy=0, tau=2, usd=35),
}

PUMPS = {
    "vibe": dict(name="Vibratory pump", usd=0),      # the standard part, already in the base price
    "rotary": dict(name="Rotary pump", usd=95),      # upgrade cost over a vibratory pump
}
ARCH = {
    "hx": "Heat exchanger (one boiler)",
    "single": "Single boiler",
    "dual": "Dual boiler",
}
# Puck resistance for the four shots [bar per g/s]: a barista never grinds and tamps exactly the same twice.
R_PUCK = 4.5
PUCK = (1.0, 1.2, 0.88, 1.08)
VIBE_PMAX, VIBE_QMAX = 15.0, 5.0   # vibratory pump curve: Q = Qmax (1 - P / Pmax) [bar, g/s]
P_LO, P_HI = 8.5, 9.5              # brew-pressure goal at the puck [bar]

MILKS = {   # specific heat [kJ/kg K] and the steaming window baristas aim for [degC]
    "whole": dict(name="Whole milk", cp=3.93, lo=60, hi=65, icon="🥛", color="#fffdf6",
                  note="Fat makes a creamy, glossy foam. Best at 60-65 °C."),
    "skim": dict(name="Skim milk", cp=3.98, lo=60, hi=65, icon="🍶", color="#f4f8ff",
                 note="More water and less fat: it takes a little more heat per degree and makes stiff, dry foam."),
    "oat": dict(name="Oat milk", cp=3.85, lo=55, hi=60, icon="🌾", color="#fbf3e4",
                note="Plant proteins break down above about 60 °C and the foam goes thin, so stop earlier."),
}
DRINKS = {  # milk [g] steamed per drink, hot water [g] added after the shot
    "espresso": dict(name="Espresso", icon="☕", milk_g=0, water_g=0, desc="a straight shot"),
    "americano": dict(name="Americano", icon="🫖", milk_g=0, water_g=150, desc="a shot topped up with hot water from the boiler"),
    "latte": dict(name="Latte", icon="🥛", milk_g=200, water_g=0, desc="a shot with lots of silky steamed milk"),
    "cappuccino": dict(name="Cappuccino", icon="☁️", milk_g=150, water_g=0, desc="a shot with steamed milk and thick foam"),
    "flat_white": dict(name="Flat white", icon="🤍", milk_g=120, water_g=0, desc="a shot with a little velvety milk"),
    "cortado": dict(name="Cortado", icon="🥃", milk_g=60, water_g=0, desc="a shot cut with a splash of warm milk"),
}
NAMES = ["Mia", "Leo", "Ava", "Kai", "Zoe", "Sam", "Noor", "Eli", "Ivy", "Max", "Rosa", "Theo", "Luna", "Omar", "June", "Finn"]


def make_orders(seed: int) -> list[dict]:
    """Four random café orders: at least one without milk and at least two milk drinks with different milks."""
    import random
    rnd = random.Random(seed)
    milk_drinks = ["latte", "cappuccino", "flat_white", "cortado"]
    plain = rnd.choice(["espresso", "americano"])
    m1, m2 = rnd.sample(milk_drinks, 2)
    k1, k2 = rnd.sample(list(MILKS), 2)
    fourth = rnd.choice(list(DRINKS))
    k4 = rnd.choice(list(MILKS)) if DRINKS[fourth]["milk_g"] else None
    orders = [dict(drink=plain, milk=None), dict(drink=m1, milk=k1), dict(drink=m2, milk=k2), dict(drink=fourth, milk=k4)]
    rnd.shuffle(orders)
    names = rnd.sample(NAMES, 4)
    for o, n in zip(orders, names):
        d = DRINKS[o["drink"]]
        o.update(name=n, milk_g=d["milk_g"], water_g=d["water_g"])
    return orders


def steam_power(Tb: float) -> float:
    """Heat the steam wand delivers into the milk [W]; scales with boiler gauge pressure (1200 W at 1.2 bar)."""
    g = (math.exp(16.3872 - 3885.7 / (Tb + 230.17)) - 101.325) / 100
    return 1200.0 * max(0.0, min(1.5, g / 1.2))


def shot_pressures(p: dict) -> list[float]:
    """Brew pressure at the puck for each of the four shots [bar]."""
    f = p.get("fault") or {}
    out = []
    for k in range(4):
        R = R_PUCK * PUCK[k] * f.get("grind", 1.0)
        Rc = f.get("clog", 0.0)                         # blocked shower screen: extra resistance before the puck
        Rt = R + Rc
        if p.get("pump", "vibe") == "rotary":
            Pp = min(p.get("opv", 9.0), 12.0 * f.get("pump", 1.0))
        else:
            Pmax = VIBE_PMAX * f.get("pump", 1.0)       # a worn pump makes less pressure
            Pp = Rt * VIBE_QMAX / (1 + Rt * VIBE_QMAX / Pmax)
            Pp = min(Pp, p.get("opv", 12.0))
        Pp = min(Pp, f.get("opv_leak", 99.0))           # an over-pressure valve stuck open
        out.append(Pp * R / Rt)
    return out


CP = 4186.0
TC = 20.0          # cold water [degC]
TAMB = 22.0        # room [degC]
NSEG = 8           # HX segments
DT = 0.5           # time step [s]
TEND = 45 * 60     # session length [s]
T0 = 30 * 60       # first shot [s]
SHOT = 27          # shot length [s]
MS = 0.002         # brew flow [kg/s]

PRESET_NAMES = ["classic", "insulated", "hybrid", "budget", "eco"]
EXTRA_PRESETS = ["single", "dual"]
PRESET_LABELS = {
    "classic": "Classic E61 HX",
    "insulated": "Insulated HX",
    "hybrid": "Hybrid HX + trim",
    "budget": "Budget",
    "eco": "Smart Eco",
    "single": "Single boiler",
    "dual": "Dual boiler",
}


# =====================================================================
def presets(name: str) -> dict:
    """Design parameters (see hx_presets.m for field meanings)."""
    p = dict(geo="straight", L=0.20, d=20, coil=60, mat="cu",
             bv=1.8, bm="br", ins="none", it=10, P=1400, ts=123, ctrl="ps",
             gic=1.0, gm=4, trim=False, pt=250, tt=93, rec="none", eps=0.4,
             steam=True, iv=2, spd=6,
             eco=False, eco_drop=20, wake=10, clean=False, screen=False,
             arch="hx", tb=95.0, bb_v=0.75, bb_P=1000, pump="vibe", opv=12.0)
    name = name.lower()
    if name == "classic":       # E61-style HX, bare brass boiler, pressurestat
        pass
    elif name == "insulated":   # aerogel + PID + inlet coil on boiler skin
        p.update(bv=1.5, bm="ss", ins="aer", ctrl="pid", gm=3, rec="jacket", opv=9.5)
    elif name == "hybrid":      # small insulated boiler + mixing valve and trim heater
        p.update(d=16, bv=1.0, bm="ss", ins="aer", P=1200, ts=118, ctrl="pid",
                 gic=0.7, gm=1.5, trim=True, pt=300, rec="drain", opv=9.5)
    elif name == "budget":      # stainless, thin wool, bimetal thermostat
        p.update(d=14, mat="ss", bv=1.5, bm="ss", ins="wool", it=8, P=1200,
                 ts=121, ctrl="th", gic=1.2, gm=3, opv=13.0)
    elif name == "eco":         # result of eco_study.py: least energy that still meets every goal
        p.update(L=0.15, d=8, mat="cu", bv=0.6, bm="ss", ins="aer", it=25, P=800, ts=122, ctrl="pid",
                 gic=0.4, gm=1.0, trim=True, pt=250, tt=93.0, rec="none",
                 eco=True, eco_drop=30, wake=6, clean=True, screen=True, opv=9.5)
    elif name == "single":      # one small brass boiler: brews at ~95 degC, heats up to steam
        p.update(arch="single", bv=0.3, bm="br", ins="none", P=1100, ts=125, tb=96.0, ctrl="pid",
                 gic=0.0, gm=1.6, opv=9.5)
    elif name == "dual":        # separate PID brew boiler + steam boiler, rotary pump
        p.update(arch="dual", bv=2.0, bm="ss", ins="wool", it=10, P=1400, ts=123, ctrl="pid",
                 tb=100.0, bb_v=0.75, bb_P=1000, gic=1.4, gm=4, pump="rotary", opv=9.0)
    else:
        raise ValueError(f'Unknown preset "{name}". Use classic, insulated, hybrid, budget, eco, single or dual.')
    p["name"] = name
    return p


# =====================================================================
def geom(p: dict) -> dict:
    """Horizontal cylindrical boiler (length 2.2 x diameter) and HX tube fit."""
    V = p["bv"] / 1000
    D = (4 * V / (2.2 * math.pi)) ** (1 / 3)
    Lb = 2.2 * D
    Ab = math.pi * D * Lb + math.pi * D ** 2 / 2
    di = p["d"] / 1000
    dO = di + 0.002
    coil = min(p["coil"] / 1000, 0.8 * D)
    if p["geo"] == "helix":
        Lmax = (0.85 * Lb / (1.5 * dO)) * math.pi * coil
    elif p["geo"] == "serp":
        Lmax = max(1, math.floor(0.45 * D / (1.5 * dO))) * 0.88 * Lb
    else:
        Lmax = 0.9 * Lb
    L = min(p["L"], Lmax)
    return dict(D=D, Lb=Lb, Ab=Ab, di=di, dO=dO, coil=coil, L=L, Lmax=Lmax,
                clamped=p["L"] > Lmax + 1e-6, Vhx=math.pi * di ** 2 / 4 * L)


def hx_UA(p: dict, g: dict, m: float) -> dict:
    """Overall HX conductance [W/K] at tube mass flow m [kg/s]."""
    mu, kw, Pr = 4e-4, 0.66, 2.6
    Re = 4 * m / (math.pi * g["di"] * mu) if m > 0 else 0.0
    Nu = 4.36                                   # laminar, fully developed
    if Re >= 2300:                              # Gnielinski, blended 2300-4000
        f = (0.79 * math.log(Re) - 1.64) ** -2
        Ng = (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f / 8) * (Pr ** (2 / 3) - 1))
        Nu = 4.36 + (Ng - 4.36) * (Re - 2300) / 1700 if Re < 4000 else Ng
    fac = 1.0
    if p["geo"] == "helix":                     # Dean-number enhancement
        if Re < 2300:
            fac = min(4.0, 1 + 0.1 * math.sqrt(Re * math.sqrt(g["di"] / g["coil"])))
        else:
            fac = 1 + 3.5 * g["di"] / g["coil"]
    elif p["geo"] == "serp":                    # bends
        fac = 1.15
    hi = max(Nu * kw / g["di"] * fac, 350.0)    # natural-convection floor
    ho = 2500.0 * (2.125 if p["geo"] == "fin" else 1.0)   # fins: area x2.5, eff 0.85
    k = MAT[p["mat"]]["k"]
    L = g["L"]
    Rt = (1 / (hi * math.pi * g["di"] * L)
          + math.log(g["dO"] / g["di"]) / (2 * math.pi * k * L)
          + 1 / (ho * math.pi * g["dO"] * L))
    return dict(UA=1 / Rt, Re=Re, hi=hi, fac=fac)


def hx_resistances(p: dict, g: dict, m: float) -> dict:
    """The three thermal resistances in series between boiler water and brew water [K/W]."""
    a = hx_UA(p, g, m)
    ho = 2500.0 * (2.125 if p["geo"] == "fin" else 1.0)
    L = g["L"]
    return {"Inside the tube (water convection)": 1 / (a["hi"] * math.pi * g["di"] * L),
            "Through the tube wall (conduction)": math.log(g["dO"] / g["di"]) / (2 * math.pi * MAT[p["mat"]]["k"] * L),
            "Outside the tube (boiling water)": 1 / (ho * math.pi * g["dO"] * L)}


def u_boil(p: dict) -> float:
    """Boiler skin heat-loss coefficient [W/m^2K]."""
    h = 12.0                                    # natural convection + radiation
    if p["ins"] == "none":
        return h
    if p["ins"] == "vac":
        return 1 / (1 / h + 1 / 0.4)
    return 1 / (1 / h + (p["it"] / 1000) / INS[p["ins"]]["k"])


def psat(T: float) -> float:
    """Saturation pressure of water [kPa] (Antoine fit)."""
    return math.exp(16.3872 - 3885.7 / (T + 230.17))


def gauge_bar(T: float) -> float:
    return (psat(T) - 101.325) / 100


# =====================================================================
@dataclass
class Shot:
    start: float
    mean: float
    swing: float
    pts: np.ndarray           # (n, 2): time into shot [s], brew temp [degC]
    bar: float = 9.0          # brew pressure at the puck [bar]


@dataclass
class Result:
    p: dict
    g: dict
    rec: dict                 # recorded time series (every 4th step = 2 s)
    shots: list
    spread: float
    ready: float
    idleW: float
    day: float
    Eshot: float
    ntu: float
    UA: float
    Re: float
    hi: float
    dp: float
    at: np.ndarray
    Tg30: float
    bar: float
    lossBoil: float
    steady: float
    bom: list = field(default_factory=list)
    total: float = 0.0
    ecoW: float = 0.0          # standby power with eco mode (= idleW when eco is off) [W]
    Eflush: float = 0.0        # energy used by self-clean flushes in the session [J]
    energy: dict = field(default_factory=dict)   # kWh/day by where it goes
    saved: float = 0.0         # kWh/day saved by eco standby
    steamTmin: float = float("nan")   # lowest boiler temperature while steaming milk [degC]
    standby: tuple = ()        # (start, end) of the eco standby window in the session [s]
    events: list = field(default_factory=list)   # per shot: hot water / steam windows, milk result, wait
    orders: list = field(default_factory=list)


def _boiler(vol: float, mat: str, p: dict) -> tuple[float, float, float]:
    """Heat capacity [J/K], skin loss [W/K] and shell mass [kg] of a horizontal boiler of `vol` litres."""
    V = vol / 1000
    D = (4 * V / (2.2 * math.pi)) ** (1 / 3)
    Ab = math.pi * D * 2.2 * D + math.pi * D ** 2 / 2
    shellM = Ab * (0.0012 if mat == "ss" else 0.0015) * MAT[mat]["rho"]
    return 0.7 * vol * CP + shellM * MAT[mat]["c"], u_boil(p) * Ab, shellM


def simulate(p: dict) -> Result:
    p = dict(p)
    for k_, v_ in dict(arch="hx", tb=95.0, bb_v=0.75, bb_P=1000, pump="vibe", opv=12.0).items():
        p.setdefault(k_, v_)
    arch = p["arch"]
    fault = p.get("fault") or {}
    orders = p.get("orders") or []
    at = T0 + np.arange(4) * p["iv"] * 60                      # shot start times
    g = geom(p)

    # ---------- capacities and conductances ----------
    Mw = 0.7 * p["bv"]                                        # boiler water [kg], 70% fill
    shellT = 0.0012 if p["bm"] == "ss" else 0.0015
    shellM = g["Ab"] * shellT * MAT[p["bm"]]["rho"]           # boiler shell mass [kg]
    Cb = Mw * CP + shellM * MAT[p["bm"]]["c"]                 # boiler heat capacity [J/K]
    Cg = p["gm"] * 380                                        # group (brass) [J/K]
    UAgl = 0.5 * (p["gm"] / 4) ** (2 / 3) + 0.1               # group loss to room [W/K]
    UAgw = 18.0                                               # group metal <-> chamber water
    Cm = 975 * (10 * p["gm"] + 5) * 1e-6 * CP                 # group water chamber [J/K]
    Cseg = 975 * g["Vhx"] / NSEG * CP                         # one HX segment [J/K]
    UAb = u_boil(p) * g["Ab"]                                 # boiler skin loss [W/K]
    if fault.get("no_ins"):                                   # insulation fell off / was never fitted
        UAb = 12.0 * g["Ab"]
    C = CTRL[p["ctrl"]]
    is_pid = p["ctrl"] == "pid"
    hy, tau_s = C["hy"], C["tau"]
    ts, P = p["ts"], p["P"] * fault.get("heater", 1.0)        # a burnt-out element section gives less power
    sens = fault.get("sensor", 0.0)                           # sensor reads this many degrees too high
    trim, steam, rec_mode = bool(p["trim"]), bool(p["steam"]), p["rec"]
    gic = p["gic"] * fault.get("loop", 1.0)                   # scale can choke the thermosiphon loop
    eco, clean = bool(p.get("eco", False)), bool(p.get("clean", False))
    eco_drop, wake_t = float(p.get("eco_drop", 20)), T0 - float(p.get("wake", 10)) * 60
    after_t = float(at[-1]) + SHOT + 50 + 120                # standby again 2 min after the last steam
    t_boil = None                                            # first time the boiler reaches setpoint
    stby = [None, None]
    # second (brew) boiler of a dual-boiler machine
    dual, single = arch == "dual", arch == "single"
    Cbb, UAbb, shellMbb = _boiler(p["bb_v"], "ss", p) if dual else (1.0, 0.0, 0.0)
    Pbb, tb = float(p["bb_P"]), float(p["tb"])
    UAbg = 5.0                                                # single boiler: group bolted to the boiler [W/K]
    bars = shot_pressures(p)

    # ---------- what happens after each shot (orders) ----------
    legacy = not orders
    ev = []
    for j in range(4):
        te = float(at[j]) + SHOT
        if legacy:
            o = dict(drink="latte" if steam else "espresso", milk="whole" if steam else None,
                     milk_g=200 if steam else 0, water_g=0, name="")
        else:
            o = orders[j]
        ev.append(dict(order=o, hw=(te + 5, te + 5 + o["water_g"] / 15) if o["water_g"] else None,
                       steam=None, wait=0.0, milkT=None, t_ready=None))
    Tmilk = [5.0] * 4

    # ---------- state ----------
    Tb = Tg = Ts = Tm = TC
    Tbb = Tsb = TC
    seg = [TC] * NSEG
    on = False
    I = Ib = E = Eshot = idleE = corr = Eflush = 0.0
    Tg30 = float("nan")
    mode_steam = [False] * 4        # single boiler: switched to steam temperature after shot j
    steam_on = [False] * 4
    surf = False                    # single boiler: barista flushing to cool back to brew temperature

    nSteps = int(math.floor(TEND / DT)) + 1
    nRec = math.ceil(nSteps / 4)
    rt = np.zeros(nRec); rTb = np.zeros(nRec); rTg = np.zeros(nRec); rhx = np.zeros(nRec)
    rbrew = np.full(nRec, np.nan); rQh = np.zeros(nRec); rQt = np.zeros(nRec)
    rE = np.zeros(nRec); rseg = np.zeros((nRec, NSEG))
    rPloss = np.zeros(nRec); rPcof = np.zeros(nRec); rPst = np.zeros(nRec); rQhx = np.zeros(nRec)
    rEloss = np.zeros(nRec); rEcof = np.zeros(nRec); rEst = np.zeros(nRec)
    rTbb = np.zeros(nRec); rQhb = np.zeros(nRec); rPb = np.zeros(nRec); rPhw = np.zeros(nRec)
    Eloss = Ecof = Est = 0.0
    shot_pts = [[] for _ in range(4)]
    r = 0
    at_l = [float(a) for a in at]

    for step in range(nSteps):
        t = step * DT
        k = 0
        for j in range(4):
            if at_l[j] <= t < at_l[j] + SHOT:
                k = j + 1
        flush = clean and any(a + SHOT + 2 <= t < a + SHOT + 6 for a in at_l)   # self-clean rinse
        ms = MS if (k > 0 or flush) else 0.0

        # ----- after-shot events: hot water and milk steaming -----
        hw = 0.0
        st_pow = 0.0
        for j, e in enumerate(ev):
            if e["hw"] and e["hw"][0] <= t < e["hw"][1]:
                hw = 0.015                                   # 15 g/s from the hot-water tap
            o = e["order"]
            if not o["milk_g"]:
                continue
            te = at_l[j] + SHOT
            if legacy and not single:                         # the original fixed 40 s of steam at 1200 W
                if te + 10 <= t < te + 50:
                    st_pow = 1200.0
                    if e["steam"] is None:
                        e["steam"] = [te + 10, te + 50]
                continue
            if t < te + 10 or Tmilk[j] >= 0:
                pass
            if single and t >= te and not mode_steam[j] and e["steam"] is None:
                mode_steam[j] = True                          # flip the switch to steam temperature
            if e["steam"] is None and t >= te + 10 and t < te + 200:
                src_T = Tb
                if (not single) or src_T >= 115:
                    e["steam"] = [t, None]
                    e["wait"] = t - (te + 10)
                    steam_on[j] = True
            if steam_on[j]:
                pw = steam_power(Tb)
                if legacy:
                    target = 1e9
                    if t >= e["steam"][0] + 40:
                        steam_on[j] = False
                else:
                    m_ = MILKS[o["milk"]]
                    target = (m_["lo"] + m_["hi"]) / 2
                    Tmilk[j] += pw * DT / (o["milk_g"] / 1000 * m_["cp"] * 1000)
                    if Tmilk[j] >= target or t - e["steam"][0] > 150:
                        steam_on[j] = False
                if steam_on[j]:
                    st_pow = pw
                else:
                    e["steam"][1] = t
                    e["milkT"] = Tmilk[j] if not legacy else None
                    if single:
                        mode_steam[j] = False
                        surf = True
        st = st_pow > 0

        # ----- eco standby: lower the setpoint while nobody is using the machine -----
        standby = False
        if eco and t_boil is not None:
            standby = (t_boil + 120 <= t < wake_t) or t >= after_t
            if standby and t < T0:
                stby[0] = t if stby[0] is None else stby[0]
                stby[1] = t
        ts_main = p["ts"]
        if single:
            ts_main = p["ts"] if any(mode_steam) else tb
        ts = ts_main - eco_drop if standby else ts_main

        # ----- boiler controller -----
        Ts = Ts + (Tb + sens - Ts) * DT / tau_s               # lagged sensor
        if is_pid:
            e_ = ts - Ts
            if abs(e_) < 6:                                   # conditional integration
                I = max(0.0, min(P / 1.2, I + e_ * DT))
            Qh = max(0.0, min(P, 250 * e_ + 1.2 * I))
        else:
            if Ts < ts - hy / 2:
                on = True
            elif Ts > ts + hy / 2:
                on = False
            Qh = P if on else 0.0
        if fault.get("dead"):
            Qh = 0.0

        # ----- inlet water and heat recovery -----
        lossB = UAb * (Tb - TAMB)
        Tin = TC
        Qrec = 0.0
        if ms > 0:
            if rec_mode == "drain":
                Tin = TC + p["eps"] * 0.5 * (85 - TC)
            elif rec_mode == "jacket":
                Qrec = 0.6 * max(lossB, 0.0)
                Tin = TC + Qrec / (ms * CP)

        # ----- where the brew water is heated -----
        mts = 0.0
        Qhx = 0.0
        Qhb = 0.0
        if arch == "hx":
            if gic > 0:
                mts = 0.18e-3 * gic ** 2 * math.sqrt(max(seg[-1] - Tg, 0.0))
            m = ms + mts
            Tmix = (ms * Tin + mts * Tg) / m if m > 0 else Tg
            ua = hx_UA(p, g, m)["UA"] / NSEG
            b = m * CP
            up = Tmix
            tau = Cseg / (ua + b)
            decay = math.exp(-DT / tau)
            for i in range(NSEG):
                Teq = (ua * Tb + b * up) / (ua + b)
                seg[i] = Teq + (seg[i] - Teq) * decay
                Qhx += ua * (Tb - seg[i])
                up = seg[i]
            Thx = seg[-1]
        else:
            src = Tbb if dual else Tb
            if gic > 0:
                mts = 0.18e-3 * gic ** 2 * math.sqrt(max(src - Tg, 0.0))
            m = ms + mts
            Thx = src
            # heat taken out of the brew boiler: thermosiphon return + cold refill for the shot
            Qhx = mts * CP * (src - Tg) + ms * CP * (src - Tin)
            seg = [src] * NSEG
            if dual:
                Tsb = Tsb + (Tbb - Tsb) * DT / 2.0
                eb = (tb - eco_drop if standby else tb) - Tsb
                if abs(eb) < 6:
                    Ib = max(0.0, min(Pbb / 1.2, Ib + eb * DT))
                Qhb = max(0.0, min(Pbb, 250 * eb + 1.2 * Ib)) * fault.get("heater_bb", 1.0)

        # ----- group chamber, brew water, hybrid trim -----
        brew = float("nan")
        Qt = 0.0
        Qgw = UAgw * (Tm - Tg)
        Tm = Tm + (m * CP * (Thx - Tm) - Qgw) * DT / Cm
        if ms > 0:
            pre = Tm
            brew = pre
            if trim:
                want = max(-0.5 * (pre - Tin), min(p["pt"] / (ms * CP), p["tt"] - pre))
                corr = corr + (want - corr) * min(1.0, DT / 0.6)
                brew = pre + corr
                if corr > 0:
                    Qt = corr * ms * CP
            if k == 1:
                Eshot += ms * CP * (brew - Tin) * DT
            pcof = ms * CP * (brew - Tin)            # heat carried out in the water leaving the group
            if flush:
                Eflush += ms * CP * (brew - Tin) * DT
                brew = float("nan")
        else:
            pcof = 0.0
            corr = 0.0
            if trim:
                Qt = max(0.0, min(p["pt"], 40 * (p["tt"] - Tg)))

        # single boiler: the group is bolted on and warms by conduction
        Qcond = UAbg * (Tb - Tg) if single else 0.0
        # single boiler: after steaming the barista flushes water to bring the boiler back to brew temperature
        Qsurf = 0.0
        if single and surf:
            if Tb > tb + 1 and not any(mode_steam):
                Qsurf = 0.010 * CP * (Tb - TC)               # 10 g/s through the group into the drip tray
            else:
                surf = False

        # ----- energy balances -----
        Tg = Tg + (Qgw + Qcond + (Qt if ms == 0 else 0.0) - UAgl * (Tg - TAMB)) * DT / Cg
        Phw = hw * CP * (Tb - TC) if hw else 0.0             # hot water out, cold refill in
        if dual:
            lossBB = UAbb * (Tbb - TAMB)
            Tbb = Tbb + (Qhb - lossBB - Qhx) * DT / Cbb
            Tb = Tb + (Qh - (lossB - Qrec) - st_pow - Phw) * DT / Cb
        elif single:
            lossBB = 0.0
            Tb = Tb + (Qh - (lossB - Qrec) - Qhx - Qcond - st_pow - Phw - Qsurf) * DT / Cb
        else:
            lossBB = 0.0
            Tb = Tb + (Qh - (lossB - Qrec) - Qhx - st_pow - Phw) * DT / Cb
        E += (Qh + Qt + Qhb) * DT
        ploss = (lossB - Qrec) + UAgl * (Tg - TAMB) + lossBB + Qsurf
        pst = st_pow
        Eloss += ploss * DT; Ecof += (pcof + Phw) * DT; Est += pst * DT
        if t_boil is None and Tb >= (tb if single else p["ts"]) - 2:
            t_boil = t
        if 25 * 60 <= t < T0:
            idleE += (lossB + UAgl * (Tg - TAMB) + lossBB) * DT
        if math.isnan(Tg30) and t >= T0:
            Tg30 = Tg
        # brew pressure at the puck: pre-infusion ramp, then the puck slowly erodes
        pb = 0.0
        if k > 0:
            x = t - at_l[k - 1]
            pb = bars[k - 1] * (min(1.0, x / 4.0)) * (1 - 0.06 * max(0.0, x - 4) / (SHOT - 4))
            shot_pts[k - 1].append((t - at_l[k - 1], brew))
        if step % 4 == 0:
            rt[r] = t; rTb[r] = Tb; rTg[r] = Tg; rhx[r] = Thx; rbrew[r] = brew
            rQh[r] = Qh; rQt[r] = Qt; rE[r] = E; rseg[r, :] = seg
            rPloss[r] = ploss; rPcof[r] = pcof + Phw; rPst[r] = pst; rQhx[r] = Qhx
            rEloss[r] = Eloss; rEcof[r] = Ecof; rEst[r] = Est
            rTbb[r] = Tbb if dual else Tb; rQhb[r] = Qhb; rPb[r] = pb; rPhw[r] = Phw
            r += 1

    ts = p["ts"]                                             # results use the normal setpoint
    for e in ev:                                             # steaming still running at the end of the session
        if e["steam"] is not None and e["steam"][1] is None:
            e["steam"][1] = TEND
    steamTmin = float("nan")
    win = np.zeros(r, bool)
    for e in ev:
        if e["steam"]:
            win |= (rt[:r] >= e["steam"][0]) & (rt[:r] < e["steam"][1])
    if win.any():
        steamTmin = float(rTb[:r][win].min())
    rec = dict(t=rt[:r], Tb=rTb[:r], Tg=rTg[:r], hx=rhx[:r], brew=rbrew[:r],
               Qh=rQh[:r], Qt=rQt[:r], E=rE[:r], seg=rseg[:r],
               Ploss=rPloss[:r], Pcof=rPcof[:r], Pst=rPst[:r], Qhx=rQhx[:r],
               Eloss=rEloss[:r], Ecof=rEcof[:r], Est=rEst[:r],
               Tbb=rTbb[:r], Qhb=rQhb[:r], Pb=rPb[:r], Phw=rPhw[:r])

    # ---------- results ----------
    gTarget = p["tt"] if trim else Tg30
    ib = np.flatnonzero(rec["Tb"] >= (tb if single else ts) - 2)
    ig = np.flatnonzero(rec["Tg"] >= gTarget - 1)
    tb_ = rec["t"][ib[0]] if ib.size else TEND
    tg = rec["t"][ig[0]] if ig.size else TEND
    ready = float(max(tb_, tg))
    if dual:
        ibb = np.flatnonzero(rec["Tbb"] >= tb - 1)
        ready = float(max(ready, rec["t"][ibb[0]] if ibb.size else TEND))
    ir_ = np.flatnonzero(rec["t"] >= ready)
    ir = ir_[0] if ir_.size else r - 1

    shots = []
    for k in range(4):
        pts = np.array(shot_pts[k])
        v = pts[:, 1]
        shots.append(Shot(start=float(v[:6].mean()), mean=float(v.mean()),
                          swing=float(v.max() - v.min()), pts=pts, bar=float(bars[k])))
    means = [s.mean for s in shots]
    spread = max(means) - min(means)
    idleW = idleE / 300
    # ---------- daily energy (8-hour opening day) ----------
    # Shots come in rushes of four, like the simulated session, with quiet gaps between rushes.
    # Over a gap the machine starts and ends at full temperature, so by the first law the heater must
    # replace exactly the heat lost during the gap. Without eco mode that is idleW x gap. With eco mode
    # the machine waits 2 min, then switches off and cools (Newton's law of cooling, time constant
    # tau = C / UA) towards the standby temperature, holds it, and wakes `wake` minutes before the rush.
    Ctot = Cb + Cg + Cm + (Cbb if dual else 0.0)
    Thot = tb if single else ts
    UAtot = idleW / max(Thot - TAMB, 1e-6)
    tau = Ctot / max(UAtot, 1e-9)
    open_s = max(0.0, 8 * 3600 - ready)
    rushes = max(1.0, p["spd"] / 4)
    rush_s = 4 * p["iv"] * 60 + 120
    gap = max(0.0, open_s / rushes - rush_s)
    ecoW = idleW * max(0.0, Thot - eco_drop - TAMB) / (Thot - TAMB) if eco else idleW
    sleep = gap - 120 - p.get("wake", 10) * 60 if eco else 0.0
    if sleep > 0:
        dT0, dT1 = Thot - TAMB, max(1e-6, Thot - eco_drop - TAMB)
        t_cool = tau * math.log(dT0 / dT1) if dT1 < dT0 else 0.0
        if sleep < t_cool:      # still cooling when it wakes: lost heat = stored heat released
            lost = Ctot * dT0 * (1 - math.exp(-sleep / tau))
        else:                   # cooled to standby temperature, then held there
            lost = Ctot * (dT0 - dT1) + ecoW * (sleep - t_cool)
        gapE = idleW * (gap - sleep) + lost
    else:
        gapE = idleW * gap
    steamE = (1200 * 40) if steam else 0
    if not legacy:              # milk actually steamed this morning, per shot
        steamE = float(rec["Est"][-1]) / 4
    energy = {  # kWh/day by where it goes
        "Warm-up": rec["E"][ir] / 3.6e6,
        "Heat lost while idle": (idleW * rush_s * rushes + gapE * rushes) / 3.6e6,
        "Coffee (brew water)": p["spd"] * Eshot / 3.6e6,
        "Milk steaming": p["spd"] * steamE / 3.6e6,
        "Self-clean flushes": p["spd"] * Eflush / 4 / 3.6e6,
    }
    if rushes * rush_s > open_s:   # very busy day: no quiet gaps at all
        energy["Heat lost while idle"] = idleW * open_s / 3.6e6
    day = float(sum(energy.values()))
    standby_saving = (idleW * gap - gapE) * rushes / 3.6e6

    a = hx_UA(p, g, MS)
    ntu = a["UA"] / (MS * CP)
    vel = MS / (975 * math.pi * g["di"] ** 2 / 4)
    f = 64 / a["Re"] if a["Re"] < 2300 else 0.316 / a["Re"] ** 0.25
    dp = f * math.sqrt(a["fac"]) * (g["L"] / g["di"]) * 975 * vel ** 2 / 2 / 100   # mbar

    # ---------- parts estimate (rough, USD) ----------
    tubeM = MAT[p["mat"]]["rho"] * math.pi / 4 * (g["dO"] ** 2 - g["di"] ** 2) * g["L"]
    if p["geo"] == "fin":
        tubeM *= 1.8
    fab = dict(straight=(1, 8), helix=(1.3, 15), serp=(1.4, 18), fin=(1.6, 25))[p["geo"]]
    insCost = 120 if p["ins"] == "vac" else INS[p["ins"]]["usd"] * g["Ab"]
    bom = []
    if arch == "hx":
        bom.append((f"HX tube, {MAT[p['mat']]['name']}", tubeM * MAT[p["mat"]]["usd"] * fab[0] + fab[1]))
    bom += [
        (f"{'Boiler' if single else 'Steam boiler' if dual else 'Boiler shell'}, {MAT[p['bm']]['name']}", shellM * MAT[p["bm"]]["usd"] + 25),
        (f"Group, brass {p['gm']:.1f} kg", p["gm"] * 7 + 10),
        (f"Heater, {round(p['P'])} W", 12 + 0.01 * p["P"]),
        (f"Control, {C['name']}", C["usd"]),
        (f"Insulation, {INS[p['ins']]['name']}", insCost),
    ]
    if dual:
        bom.append((f"Brew boiler {p['bb_v']:.2f} L + {Pbb:.0f} W heater + PID", shellMbb * MAT["ss"]["usd"] + 25 + 12 + 0.01 * Pbb + 35))
    if p["pump"] == "rotary":
        bom.append(("Rotary pump upgrade", PUMPS["rotary"]["usd"]))
    if trim:
        bom.append(("Trim heater + mixing valve", 45))
    if rec_mode == "drain":
        bom.append(("Drain-water preheater", 30))
    elif rec_mode == "jacket":
        bom.append(("Boiler-jacket inlet coil", 8))
    if eco:
        bom.append(("Eco standby + smart wake", 0 if is_pid else 15))   # software on a PID board
    if clean:
        bom.append(("Self-clean flush valve", 25))
    if p.get("screen"):
        bom.append(("Smart screen (temp, pressure, energy)", 18))

    for e in ev:
        o = e["order"]
        if o["milk_g"] and not legacy and e["milkT"] is None and e["steam"]:
            e["milkT"] = Tmilk[ev.index(e)]
    return Result(p=p, g=g, rec=rec, shots=shots, spread=spread, ready=ready,
                  idleW=idleW, day=day, Eshot=Eshot, ntu=ntu, UA=a["UA"], Re=a["Re"],
                  hi=a["hi"], dp=dp, at=at, Tg30=Tg30, bar=gauge_bar(tb if single else ts),
                  lossBoil=UAb * (ts - TAMB), steady=ts - (ts - TC) * math.exp(-ntu),
                  bom=bom, total=float(sum(c for _, c in bom)), ecoW=ecoW, Eflush=Eflush, energy=energy, saved=standby_saving, steamTmin=steamTmin,
                  standby=tuple(stby) if stby[0] is not None else (), events=ev, orders=orders)


# =====================================================================
def goals(R: Result) -> list[dict]:
    """The five goal checks used by the app and the report."""
    s1 = R.shots[0]
    return [
        dict(title="Heats quick",
             value="> 45 min" if R.ready >= TEND else f"{R.ready / 60:.1f} min",
             num=R.ready / 60, sub="to brew-ready, goal ≤ 15 min", ok=R.ready <= 15 * 60),
        dict(title="Low heat loss", value=f"{R.idleW:.0f} W", num=R.idleW,
             sub=f"idle draw, {R.day:.2f} kWh/day, goal ≤ 40 W", ok=R.idleW <= 40),
        dict(title="Holds temperature", value=f"{s1.start:.1f} °C", num=s1.start,
             sub=f"shot 1 start, swing {s1.swing:.1f} K, shot-to-shot {R.spread:.1f} K",
             ok=abs(s1.start - 93.5) <= 2.5 and s1.swing <= 3 and R.spread <= 1.5),
        pressure_goal(R),
        dict(title="Cheap", value=f"${R.total:.0f}", num=R.total,
             sub="parts estimate, goal ≤ $200", ok=R.total <= 200),
    ]


def pressure_goal(R: Result) -> dict:
    bars = [s.bar for s in R.shots]
    lo, hi = min(bars), max(bars)
    return dict(title="Right pressure", value=f"{lo:.1f}–{hi:.1f} bar" if hi - lo >= 0.05 else f"{lo:.1f} bar",
                num=sum(bars) / 4, sub=f"brew pressure at the puck, every shot {P_LO:.1f}–{P_HI:.1f} bar",
                ok=all(P_LO <= b <= P_HI for b in bars))


GOAL_KEYS = ["quick", "loss", "temp", "pressure", "cheap"]
GOAL_SHORT = ["Heats quick", "Low heat loss", "Holds temp", "Right pressure", "Cheap"]
GOAL_ICONS = ["⏱️", "🔋", "🎯", "🧭", "💰"]


def notes(R: Result) -> list[str]:
    p, msg = R.p, []
    if R.g["L"] < p["L"] - 0.02:
        msg.append(f"Tube shortened to {R.g['L']:.2f} m to fit the {p['bv']:.1f} L boiler.")
    if p["geo"] == "helix" and p["coil"] / 1000 > 0.8 * R.g["D"]:
        msg.append(f"Coil limited to {R.g['coil'] * 1000:.0f} mm to fit inside the boiler.")
    if p["mat"] == "al":
        msg.append("Aluminium corrodes in hot water and needs a food-safe coating.")
    if R.shots[0].start > 96:
        msg.append("Shot 1 starts hot: a real machine would need a cooling flush.")
    if p.get("steam") and R.steamTmin == R.steamTmin and R.steamTmin < 110:
        msg.append(f"The boiler drops to {R.steamTmin:.0f} °C while steaming milk, so steam pressure would be weak "
                   f"(about {max(0, gauge_bar(R.steamTmin)):.1f} bar). Try a bigger boiler, more heater power or a higher setpoint.")
    bars = [s.bar for s in R.shots]
    if max(bars) > P_HI:
        msg.append(f"Brew pressure reaches {max(bars):.1f} bar on a tight puck. A vibratory pump pushes harder the more the puck "
                   "resists: set the over-pressure valve (OPV) to 9-9.5 bar, or fit a rotary pump that holds a set pressure.")
    if min(bars) < P_LO:
        msg.append(f"Brew pressure drops to {min(bars):.1f} bar on a loose puck: a vibratory pump can't hold pressure when the "
                   "coffee resists less. A rotary pump holds 9 bar whatever the puck does.")
    return msg


def report(R: Result, base: Result | None = None) -> str:
    """Text report (port of hx_report.m)."""
    s1 = R.shots[0]
    G = goals(R)
    lbl = lambda ok: "Pass" if ok else "Miss"
    if base is not None:
        b1 = base.shots[0]
        bv = [base.ready / 60, base.idleW, b1.start, base.total, sum(s.bar for s in base.shots) / 4]
        was = lambda i: f"   (was {bv[i]:.1f})"
    else:
        was = lambda i: ""
    out = [f"=== {PRESET_LABELS.get(R.p.get('name'), 'Custom design').upper()} ===",
           f"Machine type: {ARCH[R.p.get('arch', 'hx')]} · {PUMPS[R.p.get('pump', 'vibe')]['name']}, OPV {R.p.get('opv', 12):.1f} bar"]
    out.append(f"Heats quick       {lbl(G[0]['ok']):<4}  {R.ready / 60:6.1f} min to brew-ready (goal <= 15){was(0)}")
    out.append(f"Low heat loss     {lbl(G[1]['ok']):<4}  {R.idleW:6.0f} W idle, {R.day:.2f} kWh/day (goal <= 40 W){was(1)}")
    out.append(f"Holds temperature {lbl(G[2]['ok']):<4}  {s1.start:6.1f} degC shot-1 start, swing {s1.swing:.1f} K, "
               f"shot-to-shot {R.spread:.1f} K{was(2)}")
    out.append(f"Right pressure    {lbl(G[3]['ok']):<4}  {G[3]['value']} at the puck (goal {P_LO}-{P_HI} bar each shot){was(4)}")
    out.append(f"Cheap             {lbl(G[4]['ok']):<4}  ${R.total:5.0f} parts estimate (goal <= $200){was(3)}")
    out.append("")
    out.append("Shots (start / mean / swing degC, pressure bar):")
    for k, s in enumerate(R.shots, 1):
        out.append(f"  Shot {k}: {s.start:5.1f} / {s.mean:5.1f} / {s.swing:4.1f}   {s.bar:4.1f} bar")
    g = R.g
    out += ["", "Engineering numbers",
            f"  Tube length used           {g['L']:.2f} m of {g['Lmax']:.2f} m that fits",
            f"  HX water volume            {g['Vhx'] * 1e6:.0f} ml",
            f"  HX UA at brew flow         {R.UA:.1f} W/K",
            f"  NTU at 2 g/s               {R.ntu:.2f}",
            f"  Steady HX outlet (cold in) {R.steady:.1f} degC",
            f"  Reynolds number            {R.Re:.0f}",
            f"  Inside coefficient         {R.hi:.0f} W/m^2K",
            f"  Tube pressure drop         {R.dp:.3f} mbar",
            f"  Boiler size                {g['D'] * 1000:.0f} x {g['Lb'] * 1000:.0f} mm",
            f"  Boiler pressure            {R.bar:.2f} bar (gauge)",
            f"  Boiler skin loss           {R.lossBoil:.0f} W",
            f"  Group idle temperature     {R.Tg30:.1f} degC",
            f"  Energy per shot            {R.Eshot / 1000:.1f} kJ",
            "", "Parts estimate (rough, USD)"]
    for name, cost in R.bom:
        out.append(f"  {name:<34} ${cost:5.0f}")
    out.append(f"  {'Total':<34} ${R.total:5.0f}")
    if g["L"] < R.p["L"] - 0.02:
        out += ["", f"Note: tube shortened to {g['L']:.2f} m to fit the {R.p['bv']:.1f} L boiler."]
    if s1.start > 96:
        out.append("Note: shot 1 starts hot; a real machine would need a cooling flush.")
    return "\n".join(out)


def sweep(p: dict, geo: str, Ls, ds, progress=None) -> dict:
    """Sweep HX tube length and inner diameter for one geometry.

    Returns matrices (rows = diameters, cols = lengths) of shot-1 mean,
    shot-1 swing, warm-up time [min], idle draw [W] and tube length used.
    """
    p = dict(p, geo=geo)
    Ls, ds = list(Ls), list(ds)
    n, m = len(ds), len(Ls)
    out = {key: np.zeros((n, m)) for key in ("mean", "swing", "ready", "idleW", "Lused")}
    total, done = n * m, 0
    for i, d in enumerate(ds):
        for j, L in enumerate(Ls):
            R = simulate(dict(p, d=d, L=L))
            out["mean"][i, j] = R.shots[0].mean
            out["swing"][i, j] = R.shots[0].swing
            out["ready"][i, j] = R.ready / 60
            out["idleW"][i, j] = R.idleW
            out["Lused"][i, j] = R.g["L"]
            done += 1
            if progress:
                progress(done / total)
    out["Ls"], out["ds"] = np.array(Ls), np.array(ds)
    out["clamped"] = bool(np.any(out["Lused"] < np.array(Ls)[None, :] - 1e-6))
    return out
