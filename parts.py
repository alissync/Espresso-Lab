"""Parts you can swap in the machine window, and real machines to compare a design with.

swap_options(p, sim) runs the model once for every alternative part and returns, for each,
the five goal results and a score per goal (lower is better) so the game can show
"better / worse / same" when the player hovers over an option.
"""
from __future__ import annotations

import hx_model as hx

FMT = {
    "bv": lambda v: f"{v:.1f} L", "bm": lambda v: hx.MAT[v]["name"], "ins": lambda v: hx.INS[v]["name"],
    "it": lambda v: f"{v:.0f} mm", "ts": lambda v: f"{v:.0f} °C", "tb": lambda v: f"{v:.0f} °C", "P": lambda v: f"{v:.0f} W",
    "geo": lambda v: {"straight": "Straight tube", "helix": "Helical coil", "serp": "Serpentine", "fin": "Finned tube"}[v],
    "mat": lambda v: hx.MAT[v]["name"], "L": lambda v: f"{v:.2f} m", "d": lambda v: f"{v:.0f} mm",
    "ctrl": lambda v: hx.CTRL[v]["name"], "gic": lambda v: "No loop" if v == 0 else f"{v:.1f} mm",
    "gm": lambda v: f"{v:.1f} kg", "trim": lambda v: "With trim stage" if v else "No trim stage",
    "pump": lambda v: hx.PUMPS[v]["name"], "opv": lambda v: f"{v:.1f} bar",
    "bb_v": lambda v: f"{v:.2f} L", "bb_P": lambda v: f"{v:.0f} W",
    "rec": lambda v: {"none": "No recovery", "drain": "Drain preheater", "jacket": "Inlet coil on boiler"}[v],
    "eco": lambda v: "Eco standby on" if v else "Eco standby off", "clean": lambda v: "Self-clean on" if v else "Self-clean off",
    "screen": lambda v: "Smart screen" if v else "No screen",
    "arch": lambda v: hx.ARCH[v],
}

WHY = {
    "bv": "More water stores more heat: steadier steam, but slower to warm up and more surface losing heat.",
    "bm": "Copper and brass spread heat well; stainless is cheaper to make thin and scales less.",
    "ins": "Insulation slows heat leaking into the room, so the heater works less while idle.",
    "it": "Thicker insulation loses less heat, with diminishing returns.",
    "ts": "A hotter boiler gives stronger steam and hotter brew water in an HX machine.",
    "tb": "The brew boiler's setpoint sets the shot temperature directly.",
    "P": "More power warms up faster and recovers faster after steaming; it doesn't change idle losses.",
    "geo": "Coils and serpentines fit more tube in the boiler; fins add surface.",
    "mat": "Copper passes heat about 25 times better than stainless steel.",
    "L": "A longer tube gives the brew water more time to heat up.",
    "d": "A wider tube holds more water at boiler temperature, so shots run hotter.",
    "ctrl": "A PID controller holds the boiler within a fraction of a degree; a thermostat swings by several.",
    "gic": "The restrictor sets how fast hot water circulates to warm the group.",
    "gm": "A heavier group holds temperature but takes longer to warm up.",
    "trim": "A trim stage at the group measures the brew water and corrects it on the fly.",
    "pump": "A rotary pump holds a set pressure whatever the coffee puck does; a vibratory pump's pressure depends on the puck.",
    "opv": "The over-pressure valve caps the pump pressure. Espresso wants about 9 bar.",
    "bb_v": "A bigger brew boiler is steadier but slower to warm and loses more heat.",
    "bb_P": "More power heats the brew boiler faster.",
    "rec": "Recovery reuses waste heat to warm the incoming cold water.",
    "eco": "Standby drops the temperature when nobody is using the machine.",
    "clean": "A rinse after each shot keeps the group clean but costs a little heat.",
    "screen": "A display shows temperature, pressure and energy as you work.",
    "arch": "The machine type decides how the brew water is heated.",
}


def devices(p: dict) -> dict:
    """The parts the player can click on, and the settings each one holds."""
    arch = p.get("arch", "hx")
    single, dual, hxm = arch == "single", arch == "dual", arch == "hx"
    D = {}
    boiler = [("bv", [0.3, 0.5, 0.8, 1.2, 1.8, 2.5]), ("bm", ["cu", "br", "ss"]), ("ins", ["none", "wool", "aer", "vac"])]
    if p["ins"] in ("wool", "aer"):
        boiler.append(("it", [5, 10, 15, 25]))
    boiler.append(("ts", [115, 118, 121, 123, 126]))
    if single:
        boiler.append(("tb", [94, 95, 96, 97, 98]))
    D["boiler"] = dict(name="Steam boiler" if not single else "Boiler", icon="🔥",
                       desc="The tank of hot water at the heart of the machine. Pick its size, metal, insulation and temperature.", params=boiler)
    D["heater"] = dict(name="Heating element", icon="⚡", desc="The electric element inside the boiler.",
                       params=[("P", [800, 1000, 1200, 1400, 1700, 2000])])
    D["controller"] = dict(name="Temperature controller", icon="🎛️", desc="Switches the heater on and off to hold the boiler temperature.",
                           params=[("ctrl", ["th", "ps", "pid"])])
    if hxm:
        D["hx"] = dict(name="Heat-exchanger tube", icon="🌀", desc="The tube that heats fresh brew water as it passes through the boiler.",
                       params=[("mat", ["cu", "br", "ss", "al"]), ("geo", ["straight", "helix", "serp", "fin"]),
                               ("L", [0.1, 0.15, 0.2, 0.3, 0.5, 1.0]), ("d", [6, 8, 10, 12, 16, 20])])
    if not single:
        D["loop"] = dict(name="Thermosiphon loop", icon="🔁", desc="Pipes that let hot water circulate to the group by natural convection.",
                         params=[("gic", [0.0, 0.4, 0.7, 1.0, 1.4, 1.8])])
    D["group"] = dict(name="Group head", icon="🧲", desc="The heavy brass block the water passes through before the coffee.",
                      params=[("gm", [1.0, 1.6, 2.5, 3.0, 4.0]), ("trim", [False, True])])
    D["pump"] = dict(name="Pump and pressure valve", icon="🧭", desc="Pushes water through the coffee. The over-pressure valve (OPV) caps the pressure.",
                     params=[("pump", ["vibe", "rotary"]), ("opv", [9.0, 9.5, 10.0, 11.0, 12.0, 13.0])])
    if dual:
        D["brewboiler"] = dict(name="Brew boiler", icon="🫖", desc="A second small boiler that only makes brew water, with its own PID.",
                               params=[("bb_v", [0.3, 0.5, 0.75, 1.0]), ("bb_P", [600, 800, 1000, 1200]), ("tb", [96, 98, 100, 102, 104])])
    D["water"] = dict(name="Water inlet and heat recovery", icon="♻️", desc="Where the cold water comes in, and whether waste heat warms it first.",
                      params=[("rec", ["none", "drain", "jacket"])])
    D["smart"] = dict(name="Smart and eco features", icon="🌿", desc="Software and gadgets that save energy and help the barista.",
                      params=[("eco", [False, True]), ("clean", [False, True]), ("screen", [False, True])])
    D["machine"] = dict(name="Machine type", icon="☕", desc="Heat exchanger, single boiler or dual boiler: three ways to make brew water and steam.",
                        params=[("arch", ["hx", "single", "dual"])])
    return D


LABELS = {"bv": "Size", "bm": "Metal", "ins": "Insulation", "it": "Thickness", "ts": "Steam temp", "tb": "Brew temp", "P": "Power",
          "ctrl": "Type", "mat": "Material", "geo": "Shape", "L": "Length", "d": "Diameter", "gic": "Restrictor", "gm": "Mass",
          "trim": "Trim stage", "pump": "Pump", "opv": "OPV setting", "bb_v": "Size", "bb_P": "Power", "rec": "Recovery",
          "eco": "Standby", "clean": "Self-clean", "screen": "Screen", "arch": "Type"}


def arch_change(p: dict, arch: str) -> dict:
    """Changing machine type also changes the settings that only make sense for that type."""
    src = hx.presets({"hx": "classic", "single": "single", "dual": "dual"}[arch])
    keys = ["arch", "bv", "ts", "tb", "gic", "gm", "bb_v", "bb_P"]
    return {k: src[k] for k in keys}


def score(R: hx.Result) -> tuple[list, list, list]:
    """Five goal results, display values and scores (lower = better) for a simulated design."""
    G = hx.goals(R)
    s1 = R.shots[0]
    mean = sum(s.mean for s in R.shots) / 4
    tgap = max(0, abs(s1.start - 93.5) - 2.5) + max(0, s1.swing - 3) + max(0, R.spread - 1.5) + 0.05 * abs(mean - 93.5)
    bars = [s.bar for s in R.shots]
    pgap = sum(max(0, hx.P_LO - b) + max(0, b - hx.P_HI) for b in bars) + 0.02 * abs(sum(bars) / 4 - 9)
    ok = [g["ok"] for g in G]
    vals = [G[0]["value"], G[1]["value"], f"{s1.start:.1f} °C, ±{max(s1.swing, R.spread):.1f}", G[3]["value"], G[4]["value"]]
    sc = [R.ready / 60, R.idleW, tgap, pgap, R.total]
    return ok, vals, sc


def swap_options(p: dict, sim) -> dict:
    """For every clickable part: each alternative, with its five-star results compared to now."""
    base = sim(p)
    ok0, vals0, sc0 = score(base)
    out = {}
    for dev, info in devices(p).items():
        params = []
        for key, values in info["params"]:
            opts = []
            for v in values:
                ch = arch_change(p, v) if key == "arch" else {key: v}
                cur = p.get(key) == v if key != "arch" else p.get("arch", "hx") == v
                R = base if cur else sim(dict(p, **ch))
                ok, vals, sc = score(R)
                opts.append(dict(label=FMT[key](v), ch=ch, cur=bool(cur), ok=ok, vals=vals, score=[round(x, 3) for x in sc], why=WHY[key]))
            params.append(dict(key=key, label=LABELS[key], opts=opts))
        out[dev] = dict(name=info["name"], icon=info["icon"], desc=info["desc"], params=params,
                        cur=dict(ok=ok0, vals=vals0, score=[round(x, 3) for x in sc0]))
    return out


# ---------------------------------------------------------------------------
# Real machines on sale today, described in the model's terms so they can be simulated too.
# Specs from retailer and manufacturer pages (2026). "est." marks values we had to assume.
# ---------------------------------------------------------------------------
REAL = [
    dict(name="Gaggia Classic Evo Pro", kind="single boiler", price="$499", usd=499,
         spec="Single small boiler, vibratory pump with a 9-bar OPV, no PID, 1425 W.",
         p=dict(arch="single", bv=0.15, bm="br", ins="none", P=1425, ts=125, tb=100.0, ctrl="th", gic=0.0, gm=1.2, pump="vibe", opv=9.0),
         est="boiler size and group mass", url="https://www.wholelattelove.com/products/gaggia-classic-pro"),
    dict(name="Rancilio Silvia", kind="single boiler", price="$995", usd=995,
         spec="Single 0.3 L brass boiler, vibratory pump, no PID on the base model.",
         p=dict(arch="single", bv=0.3, bm="br", ins="none", P=1100, ts=125, tb=98.0, ctrl="th", gic=0.0, gm=1.6, pump="vibe", opv=11.0),
         est="heater power and OPV setting", url="https://baristalife.co/blogs/blog/rancilio-silvia-vs-silvia-pro-x"),
    dict(name="Lelit Mara X V2", kind="heat exchanger", price="$1,700", usd=1700,
         spec="1.8 L insulated stainless HX boiler, PID with two probes, E61 group, vibratory pump, 1400 W.",
         p=dict(arch="hx", bv=1.8, bm="ss", ins="wool", it=10, P=1400, ts=121, ctrl="pid", gic=1.0, gm=4.0, pump="vibe", opv=10.0),
         est="insulation thickness and OPV setting", url="https://wholelattelove.com/products/lelit-marax-heat-exchanger-espresso-machine"),
    dict(name="Rocket Appartamento", kind="heat exchanger", price="$1,950–2,150", usd=2000,
         spec="1.8 L copper HX boiler, 1200 W element, E61 group, vibratory pump, pressurestat (no PID).",
         p=dict(arch="hx", bv=1.8, bm="cu", ins="none", P=1200, ts=123, ctrl="ps", gic=1.0, gm=4.0, pump="vibe", opv=12.0),
         est="OPV setting", url="https://www.wholelattelove.com/products/rocket-espresso-appartamento-with-aquamarine-panels"),
    dict(name="Rancilio Silvia Pro X", kind="dual boiler", price="$2,195", usd=2195,
         spec="0.3 L brass brew boiler + 1 L steam boiler, two PIDs, vibratory pump.",
         p=dict(arch="dual", bv=1.0, bm="ss", ins="none", P=1000, ts=123, tb=100.0, bb_v=0.3, bb_P=1000, ctrl="pid", gic=1.4, gm=2.5, pump="vibe", opv=9.5),
         est="steam heater power and insulation", url="https://clivecoffee.com/products/rancilio-silvia-pro-x-espresso-machine"),
    dict(name="Profitec Pro 700 / Drive", kind="dual boiler", price="$2,900–3,500", usd=3200,
         spec="0.75 L brew + 2 L steam boiler, both insulated stainless, PID, E61, rotary pump; 1200 W brew, 1400 W steam.",
         p=dict(arch="dual", bv=2.0, bm="ss", ins="wool", it=10, P=1400, ts=123, tb=100.0, bb_v=0.75, bb_P=1200, ctrl="pid", gic=1.4, gm=4.0, pump="rotary", opv=9.0),
         est="insulation thickness", url="https://clivecoffee.com/product/profitec-pro-700-dual-boiler-espresso-machine/"),
    dict(name="La Marzocco Linea Micra", kind="dual boiler", price="from $4,500", usd=4500,
         spec="0.25 L coffee boiler built into the group + 1.6 L steam boiler, PID, rotary pump, 1600 W, ready in about 5 minutes.",
         p=dict(arch="dual", bv=1.6, bm="ss", ins="wool", it=15, P=1100, ts=124, tb=96.0, bb_v=0.25, bb_P=800, ctrl="pid", gic=1.8, gm=1.0, pump="rotary", opv=9.0),
         est="heater split and group coupling", url="https://lamarzoccousa.com/?p=765"),
]


def _twin(m: dict) -> dict:
    return dict(hx.presets("classic"), **m["p"], name="custom")


def match(p: dict, sim) -> dict:
    """Which real machine is the design most like, and how the two compare on the five stars."""
    arch = p.get("arch", "hx")

    def dist(m):
        q = m["p"]
        d = 0.0 if q["arch"] == arch else 6.0
        d += abs(q["bv"] - p["bv"]) / 0.6 + abs(q["P"] - p["P"]) / 400
        d += 0 if (q["ctrl"] == "pid") == (p["ctrl"] == "pid") else 1.0
        d += 0 if q["pump"] == p.get("pump", "vibe") else 1.0
        d += 0 if (q["ins"] == "none") == (p["ins"] == "none") else 0.8
        d += abs(q["gm"] - p["gm"]) / 2
        return d

    best = min(REAL, key=dist)
    Ru, Rr = sim(p), sim(_twin(best))
    oku, valu, scu = score(Ru)
    okr, valr, scr = score(Rr)
    names = ["Heats quick", "Low heat loss", "Holds temperature", "Right pressure", "Cheap to build"]
    tol = [0.3, 2, 0.1, 0.05, 5]
    rows, better, worse = [], [], []
    for i, n in enumerate(names):
        d = scu[i] - scr[i]
        verdict = "same" if abs(d) < tol[i] else ("yours" if d < 0 else "theirs")
        rows.append(dict(goal=n, yours=valu[i], yours_ok=oku[i], theirs=valr[i], theirs_ok=okr[i], better=verdict))
        (better if verdict == "yours" else worse if verdict == "theirs" else []).append(n.lower())
    nu, nr = sum(oku), sum(okr)
    if nu > nr:
        need = (f"Your design earns {nu} stars to the {best['name']}'s {nr} in our model, and it's better at {', '.join(better)}. "
                "That's a real improvement over something already on sale, so building it could be worth it.")
    elif nu == nr and better:
        need = (f"It's a tie on stars ({nu} each). Yours is better at {', '.join(better)}"
                f"{', but the real machine is better at ' + ', '.join(worse) if worse else ''}. A new machine only makes sense if those wins matter to the café.")
    else:
        need = (f"The {best['name']} already does as well or better ({nr} stars to your {nu}). Unless your design is much cheaper to build, "
                "the café could simply buy one instead of building a new machine.")
    summary = (f"Like yours, it's a {best['kind']}: {best['spec']} In our model it would earn {nr} of 5 stars; yours earns {nu}. "
               + (f"Yours is better at {', '.join(better)}. " if better else "")
               + (f"It's better at {', '.join(worse)}." if worse else ""))
    return dict(name=best["name"], kind=best["kind"], price=best["price"], spec=best["spec"], est=best["est"], url=best["url"],
                rows=rows, need=need, summary=summary, stars_yours=nu, stars_theirs=nr)


def real_table(sim) -> list[dict]:
    """Every real machine run through the model, for the comparison page."""
    out = []
    for m in REAL:
        R = sim(_twin(m))
        ok, vals, _ = score(R)
        out.append(dict(name=m["name"], kind=m["kind"], price=m["price"], spec=m["spec"], ok=ok, vals=vals, stars=sum(ok), url=m["url"], est=m["est"]))
    return out
