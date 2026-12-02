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

CP = 4186.0
TC = 20.0          # cold water [degC]
TAMB = 22.0        # room [degC]
NSEG = 8           # HX segments
DT = 0.5           # time step [s]
TEND = 45 * 60     # session length [s]
T0 = 30 * 60       # first shot [s]
SHOT = 27          # shot length [s]
MS = 0.002         # brew flow [kg/s]

PRESET_NAMES = ["classic", "insulated", "hybrid", "budget"]
PRESET_LABELS = {
    "classic": "Classic E61 HX",
    "insulated": "Insulated HX",
    "hybrid": "Hybrid HX + trim",
    "budget": "Budget",
}


# =====================================================================
def presets(name: str) -> dict:
    """Design parameters (see hx_presets.m for field meanings)."""
    p = dict(geo="straight", L=0.20, d=20, coil=60, mat="cu",
             bv=1.8, bm="br", ins="none", it=10, P=1400, ts=123, ctrl="ps",
             gic=1.0, gm=4, trim=False, pt=250, tt=93, rec="none", eps=0.4,
             steam=True, iv=2, spd=6)
    name = name.lower()
    if name == "classic":       # E61-style HX, bare brass boiler, pressurestat
        pass
    elif name == "insulated":   # aerogel + PID + inlet coil on boiler skin
        p.update(bv=1.5, bm="ss", ins="aer", ctrl="pid", gm=3, rec="jacket")
    elif name == "hybrid":      # small insulated boiler + mixing valve and trim heater
        p.update(d=16, bv=1.0, bm="ss", ins="aer", P=1200, ts=118, ctrl="pid",
                 gic=0.7, gm=1.5, trim=True, pt=300, rec="drain")
    elif name == "budget":      # stainless, thin wool, bimetal thermostat
        p.update(d=14, mat="ss", bv=1.5, bm="ss", ins="wool", it=8, P=1200,
                 ts=121, ctrl="th", gic=1.2, gm=3)
    else:
        raise ValueError(f'Unknown preset "{name}". Use classic, insulated, hybrid or budget.')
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


def simulate(p: dict) -> Result:
    p = dict(p)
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
    C = CTRL[p["ctrl"]]
    is_pid = p["ctrl"] == "pid"
    hy, tau_s = C["hy"], C["tau"]
    ts, P = p["ts"], p["P"]
    trim, steam, rec_mode = bool(p["trim"]), bool(p["steam"]), p["rec"]
    gic = p["gic"]

    # cache UA for the two common flow states isn't possible (thermosiphon flow
    # varies), so compute per step; cheap enough.
    # ---------- state ----------
    Tb = Tg = Ts = Tm = TC
    seg = [TC] * NSEG
    on = False
    I = E = Eshot = idleE = corr = 0.0
    Tg30 = float("nan")

    nSteps = int(math.floor(TEND / DT)) + 1
    nRec = math.ceil(nSteps / 4)
    rt = np.zeros(nRec); rTb = np.zeros(nRec); rTg = np.zeros(nRec); rhx = np.zeros(nRec)
    rbrew = np.full(nRec, np.nan); rQh = np.zeros(nRec); rQt = np.zeros(nRec)
    rE = np.zeros(nRec); rseg = np.zeros((nRec, NSEG))
    shot_pts = [[] for _ in range(4)]
    r = 0
    at_l = [float(a) for a in at]

    for step in range(nSteps):
        t = step * DT
        k = 0
        st = False
        for j in range(4):
            if at_l[j] <= t < at_l[j] + SHOT:
                k = j + 1
            if steam and at_l[j] + SHOT + 10 <= t < at_l[j] + SHOT + 50:
                st = True
        ms = MS if k > 0 else 0.0

        # ----- boiler controller -----
        Ts = Ts + (Tb - Ts) * DT / tau_s                      # lagged sensor
        if is_pid:
            e = ts - Ts
            if abs(e) < 6:                                    # conditional integration
                I = max(0.0, min(P / 1.2, I + e * DT))
            Qh = max(0.0, min(P, 250 * e + 1.2 * I))
        else:
            if Ts < ts - hy / 2:
                on = True
            elif Ts > ts + hy / 2:
                on = False
            Qh = P if on else 0.0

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

        # ----- thermosiphon + HX segments (exact exponential update per segment) -----
        mts = 0.0
        if gic > 0:
            mts = 0.18e-3 * gic ** 2 * math.sqrt(max(seg[-1] - Tg, 0.0))
        m = ms + mts
        Tmix = (ms * Tin + mts * Tg) / m if m > 0 else Tg
        ua = hx_UA(p, g, m)["UA"] / NSEG
        b = m * CP
        Qhx = 0.0
        up = Tmix
        tau = Cseg / (ua + b)
        decay = math.exp(-DT / tau)
        for i in range(NSEG):
            Teq = (ua * Tb + b * up) / (ua + b)
            seg[i] = Teq + (seg[i] - Teq) * decay
            Qhx += ua * (Tb - seg[i])
            up = seg[i]
        Thx = seg[-1]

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
        else:
            corr = 0.0
            if trim:
                Qt = max(0.0, min(p["pt"], 40 * (p["tt"] - Tg)))

        # ----- energy balances -----
        Tg = Tg + (Qgw + (Qt if ms == 0 else 0.0) - UAgl * (Tg - TAMB)) * DT / Cg
        Tb = Tb + (Qh - (lossB - Qrec) - Qhx - (1200 if st else 0)) * DT / Cb
        E += (Qh + Qt) * DT
        if 25 * 60 <= t < T0:
            idleE += (lossB + UAgl * (Tg - TAMB)) * DT
        if math.isnan(Tg30) and t >= T0:
            Tg30 = Tg
        if k > 0:
            shot_pts[k - 1].append((t - at_l[k - 1], brew))
        if step % 4 == 0:
            rt[r] = t; rTb[r] = Tb; rTg[r] = Tg; rhx[r] = Thx; rbrew[r] = brew
            rQh[r] = Qh; rQt[r] = Qt; rE[r] = E; rseg[r, :] = seg
            r += 1

    rec = dict(t=rt[:r], Tb=rTb[:r], Tg=rTg[:r], hx=rhx[:r], brew=rbrew[:r],
               Qh=rQh[:r], Qt=rQt[:r], E=rE[:r], seg=rseg[:r])

    # ---------- results ----------
    gTarget = p["tt"] if trim else Tg30
    ib = np.flatnonzero(rec["Tb"] >= ts - 2)
    ig = np.flatnonzero(rec["Tg"] >= gTarget - 1)
    tb = rec["t"][ib[0]] if ib.size else TEND
    tg = rec["t"][ig[0]] if ig.size else TEND
    ready = float(max(tb, tg))
    ir_ = np.flatnonzero(rec["t"] >= ready)
    ir = ir_[0] if ir_.size else r - 1

    shots = []
    for k in range(4):
        pts = np.array(shot_pts[k])
        v = pts[:, 1]
        shots.append(Shot(start=float(v[:6].mean()), mean=float(v.mean()),
                          swing=float(v.max() - v.min()), pts=pts))
    means = [s.mean for s in shots]
    spread = max(means) - min(means)
    idleW = idleE / 300
    steamE = (1200 * 40) if steam else 0
    day = (rec["E"][ir] + idleW * (8 * 3600 - ready) + p["spd"] * (Eshot + steamE)) / 3.6e6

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
    bom = [
        (f"HX tube, {MAT[p['mat']]['name']}", tubeM * MAT[p["mat"]]["usd"] * fab[0] + fab[1]),
        (f"Boiler shell, {MAT[p['bm']]['name']}", shellM * MAT[p["bm"]]["usd"] + 25),
        (f"Group, brass {p['gm']:.1f} kg", p["gm"] * 7 + 10),
        (f"Heater, {round(p['P'])} W", 12 + 0.01 * p["P"]),
        (f"Control, {C['name']}", C["usd"]),
        (f"Insulation, {INS[p['ins']]['name']}", insCost),
    ]
    if trim:
        bom.append(("Trim heater + mixing valve", 45))
    if rec_mode == "drain":
        bom.append(("Drain-water preheater", 30))
    elif rec_mode == "jacket":
        bom.append(("Boiler-jacket inlet coil", 8))

    return Result(p=p, g=g, rec=rec, shots=shots, spread=spread, ready=ready,
                  idleW=idleW, day=day, Eshot=Eshot, ntu=ntu, UA=a["UA"], Re=a["Re"],
                  hi=a["hi"], dp=dp, at=at, Tg30=Tg30, bar=gauge_bar(ts),
                  lossBoil=UAb * (ts - TAMB), steady=ts - (ts - TC) * math.exp(-ntu),
                  bom=bom, total=float(sum(c for _, c in bom)))


# =====================================================================
def goals(R: Result) -> list[dict]:
    """The four goal checks used by the app and the report."""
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
        dict(title="Cheap", value=f"${R.total:.0f}", num=R.total,
             sub="parts estimate, goal ≤ $200", ok=R.total <= 200),
    ]


def notes(R: Result) -> list[str]:
    p, msg = R.p, []
    if R.g["clamped"]:
        msg.append(f"Tube shortened to {R.g['L']:.2f} m to fit the {p['bv']:.1f} L boiler.")
    if p["geo"] == "helix" and p["coil"] / 1000 > 0.8 * R.g["D"]:
        msg.append(f"Coil limited to {R.g['coil'] * 1000:.0f} mm to fit inside the boiler.")
    if p["mat"] == "al":
        msg.append("Aluminium corrodes in hot water and needs a food-safe coating.")
    if R.shots[0].start > 96:
        msg.append("Shot 1 starts hot: a real machine would need a cooling flush.")
    return msg


def report(R: Result, base: Result | None = None) -> str:
    """Text report (port of hx_report.m)."""
    s1 = R.shots[0]
    G = goals(R)
    lbl = lambda ok: "Pass" if ok else "Miss"
    if base is not None:
        b1 = base.shots[0]
        bv = [base.ready / 60, base.idleW, b1.start, base.total]
        was = lambda i: f"   (was {bv[i]:.1f})"
    else:
        was = lambda i: ""
    out = [f"=== {str(R.p.get('name', 'custom')).upper()} ==="]
    out.append(f"Heats quick       {lbl(G[0]['ok']):<4}  {R.ready / 60:6.1f} min to brew-ready (goal <= 15){was(0)}")
    out.append(f"Low heat loss     {lbl(G[1]['ok']):<4}  {R.idleW:6.0f} W idle, {R.day:.2f} kWh/day (goal <= 40 W){was(1)}")
    out.append(f"Holds temperature {lbl(G[2]['ok']):<4}  {s1.start:6.1f} degC shot-1 start, swing {s1.swing:.1f} K, "
               f"shot-to-shot {R.spread:.1f} K{was(2)}")
    out.append(f"Cheap             {lbl(G[3]['ok']):<4}  ${R.total:5.0f} parts estimate (goal <= $200){was(3)}")
    out.append("")
    out.append("Shots (start / mean / swing, degC):")
    for k, s in enumerate(R.shots, 1):
        out.append(f"  Shot {k}: {s.start:5.1f} / {s.mean:5.1f} / {s.swing:4.1f}")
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
    if g["clamped"]:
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
