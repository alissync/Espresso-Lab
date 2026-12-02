"""Explanations of every design setting, plus a live "what would change?" table.

The text is written from what this model actually does: each claim was checked by
changing one setting at a time on the Classic and Insulated presets.
"""
from __future__ import annotations

import pandas as pd

import hx_model as hx

# Short tips shown on the ⓘ icon next to each sidebar setting.
TIPS = {
    "geo": "How the tube is shaped inside the boiler. Coils and serpentines fit more tube in; fins add surface on the outside. Only matters once the tube is long enough.",
    "L": "Longer tube = more heat picked up and more hot water stored. A straight or finned tube can't be longer than the boiler, so extra length only helps with a coil or serpentine.",
    "d": "Big lever on brew temperature. A wider tube holds more water at boiler temperature, so shots come out hotter and steadier. A narrow tube gives cooler shots that sag.",
    "coil": "Tighter coils mix the water better inside the tube (a small heat-transfer boost). Limited to what fits inside the boiler.",
    "mat": "Barely changes temperatures here, because the water side limits heat transfer, not the tube wall. Mostly a cost and corrosion choice.",
    "bv": "Bigger boiler = more steam reserve but more surface losing heat. A smaller boiler cuts idle power on an uninsulated machine.",
    "bm": "Mostly cost. The shell is thin, so the material hardly changes heat-up or losses.",
    "ins": "The biggest lever on idle power. Wool or aerogel cuts boiler heat loss by more than half; vacuum is best but expensive.",
    "it": "Thicker insulation loses less heat, with diminishing returns after about 10 mm.",
    "P": "Heats the boiler faster, but warm-up is limited by the slow brass group, so it changes ready time very little.",
    "ts": "Hotter boiler = hotter shots (about 0.7 °C of brew per 1 °C of setpoint), higher pressure, and more idle loss.",
    "ctrl": "Thermostat is cheapest but swings the boiler ±3 °C; pressurestat ±1.5 °C; PID holds it almost flat for a few dollars more.",
    "gic": "Key setting. Sets how much hot water circulates to the group. 0 = no loop: the group never heats and shots are cold. Wider = hotter group and shots.",
    "gm": "Light group = heats faster and cheaper, but less thermal buffer, so shots swing more. Heavy group = steady but slow and cooler.",
    "trim": "Adds a cold mixing valve and a small heater at the group that steer every shot to the brew target. Best fix for temperature stability, +$45.",
    "pt": "More trim power can lift a cold shot further towards the target.",
    "tt": "The brew temperature the trim stage aims for.",
    "rec": "Re-uses waste heat to pre-warm incoming water. Small improvement in shot stability; little effect on daily energy in this model.",
    "eps": "How much of the drain water's heat is recovered. Higher = warmer inlet water.",
    "steam": "Steaming takes 1.2 kW from the boiler for 40 s after each shot, which cools the next shot slightly.",
    "iv": "Shots close together don't give the machine time to recover, so later shots drift further from the first.",
    "spd": "Only changes the daily energy estimate (kWh/day).",
}

RECIPES = """
| Goal | What moves it most | Try |
|---|---|---|
| ⏱️ **Heats quick** (ready ≤ 15 min) | The brass group is the slow part. The boiler is ready in about 8 min; the group needs 25+ min to settle through the thermosiphon. | Lighter group, or turn on **Hybrid brew trim** (the group then only needs to reach the brew target). Heater power hardly helps. |
| 🔋 **Low heat loss** (idle ≤ 40 W) | Heat leaking from the boiler skin, then the group. | **Insulation** first (wool or aerogel), then a smaller boiler or a lower setpoint. |
| 🎯 **Holds temperature** (shot 1 starts 91–96 °C, swing ≤ 3 K, shot-to-shot ≤ 1.5 K) | How hot the group and stored HX water are, and how much buffer they have. | **Hybrid brew trim** is the strongest fix. Without it, tune **thermosiphon restrictor**, **tube diameter** and **setpoint** together. |
| 💰 **Cheap** (parts ≤ $200) | Vacuum jacket (+$120), trim stage (+$45), PID (+$35), heat recovery. | Wool instead of aerogel/vacuum, pressurestat instead of PID, skip recovery if you don't need it. |
"""

GUIDE = [
    ("Heat-exchanger tube", [
        ("Geometry",
         "The HX tube carries fresh brew water through the steam boiler. A **straight** tube is simplest. A **helical coil** "
         "or **long low serpentine** packs much more tube into the same boiler, and a **finned** tube adds outside surface "
         "(about ×2 heat transfer on the boiling side).",
         "On its own the shape changes little, because a straight 0.2 m tube already fills the boiler. Shape matters once you "
         "also raise **tube length**: only a coil or serpentine can actually fit a longer tube. Fins add about +1 °C to the shot. "
         "Cost: coil +$7, serpentine +$10, fins +$19."),
        ("Tube length",
         "More length means more surface for picking up heat and more hot water stored in the tube.",
         "A straight or finned tube is capped at about 0.9 × the boiler length (≈0.2 m for 1.8 L). Anything longer is "
         "shortened automatically, so the slider seems to do nothing. Switch to a coil or serpentine to use a longer tube."),
        ("Inner diameter",
         "The width of the tube. It sets how much water the HX holds (63 ml at 20 mm) and how fast water moves through it.",
         "One of the biggest levers on brew temperature. Between shots, the water in the tube sits at boiler temperature, and "
         "the start of each shot is pushed out from that stored hot water. A **wider** tube stores more → hotter, steadier shots "
         "(classic at 25 mm: +5 °C mean, −4 K swing). A **narrow** tube runs out of stored water quickly → much cooler shots that "
         "sag (10 mm: about −20 °C)."),
        ("Coil diameter",
         "Only for the helical coil. A tighter coil spins the water (Dean flow), which mixes it and improves heat transfer a little.",
         "Small effect. The coil is also limited to what fits inside the boiler."),
        ("Tube material",
         "Copper conducts heat 25× better than stainless steel.",
         "Surprisingly, it hardly matters here (under 0.5 °C). The slowest step is heat moving from the tube wall into the "
         "slow-moving water inside, not through the metal. So pick on cost and durability: aluminium corrodes in hot water and "
         "needs a food-safe coating."),
    ]),
    ("Steam boiler", [
        ("Boiler volume",
         "How much water is kept hot (filled 70%). The boiler is a horizontal cylinder, so a bigger one has more surface area.",
         "On a bare boiler, a smaller boiler cuts idle loss a lot (1.8 → 1.0 L: about −36 W) but shots come out a little "
         "cooler and less steady. Once insulated, volume matters much less."),
        ("Boiler material",
         "Copper, brass or stainless steel shell.",
         "Mostly a cost choice. The shell is thin, so it barely changes heat-up time or losses."),
        ("Insulation & thickness",
         "A layer around the boiler that slows heat escaping to the room. The bare boiler loses about 12 W per m² per °C.",
         "The single biggest lever on **idle power**. On the classic machine: ceramic wool −80 W, aerogel −94 W, vacuum −103 W. "
         "Shot temperatures don't change. Thicker is better but with diminishing returns. Vacuum adds about $120 to the cost."),
        ("Heater power",
         "The boiler's electric element.",
         "Less than you'd expect. The boiler reaches its setpoint in about 8 minutes either way, but **brew-ready** also waits for "
         "the heavy brass group to warm up through the thermosiphon, which is slow. So 1000 W vs 1800 W changes ready time by "
         "well under a minute. More power slightly raises shot temperature during recovery and costs a little more."),
        ("Boiler setpoint",
         "The boiler temperature the controller aims for. 123 °C is about 1.2 bar of steam pressure.",
         "Directly shifts brew temperature: roughly 0.7 °C of brew per 1 °C of setpoint. Lower = cooler shots and less idle "
         "loss; higher = hotter shots, more steam pressure and more loss."),
    ]),
    ("Group and control", [
        ("Boiler control",
         "How the heater is switched. **Bimetal thermostat**: on/off with a 6 °C band and a slow sensor. **Pressurestat**: "
         "on/off with a 3 °C band and fast response. **PID + SSR**: smoothly varies power to hold the setpoint.",
         "Thermostat is cheapest ($6) but lets the boiler swing, which shows up as shot-to-shot variation. PID ($35) holds "
         "the boiler nearly flat. On the HX path the effect on brew temperature is small, because the group and the stored "
         "HX water smooth it out."),
        ("Thermosiphon restrictor",
         "Hot water rises from the HX to the group and cooler water sinks back, with no pump. The restrictor is a small "
         "orifice that sets how much flows. Flow ∝ diameter² × √(temperature difference).",
         "The most important setting for brew temperature. **0 mm** = no loop: the group never heats, so shots come out cold "
         "(and \"ready\" looks fast only because the group settles at a low temperature). Narrower = cooler group and shots; "
         "wider = hotter. It's how real E61 owners tune their machines."),
        ("Group mass",
         "The brass E61 group head. Its weight is thermal mass: it stores heat.",
         "A **lighter** group warms up faster (about −3.5 min for 1.5 kg) and is cheaper, but has less buffer, so shots swing "
         "more and run hotter. A **heavier** group is steadier and cooler but slow to heat."),
        ("Hybrid brew trim",
         "A cold-water mixing valve and a small trim heater right at the group. They measure the brew water and nudge it "
         "towards the **brew target** within about half a second.",
         "The strongest fix for **holds temperature**: swing and shot-to-shot spread nearly vanish. It also makes the machine "
         "ready much sooner, because the group only needs to reach the brew target instead of fully settling. Costs $45 and "
         "uses a little extra power at idle. Trim power limits how far it can lift a cold shot."),
    ]),
    ("Heat recovery", [
        ("Recovery",
         "**Drain-water preheater**: hot water dumped into the drip tray warms the incoming cold water through a small heat "
         "exchanger. **Inlet coil on boiler skin**: cold inlet water passes around the outside of the boiler, catching heat that "
         "would otherwise leak away.",
         "Both pre-warm the water entering the HX during a shot, which slightly steadies shots (about −1 K swing and spread). "
         "In this model the daily energy saving is small because shots use little water. Drain preheater +$30, inlet coil +$8."),
    ]),
    ("How it is used", [
        ("Steam milk after each shot",
         "Steaming draws 1.2 kW of steam from the boiler for 40 seconds after each shot.",
         "It cools the boiler briefly, so the next shot is slightly cooler. It also adds to the daily energy estimate."),
        ("Time between shots",
         "How long the machine has to recover between the four shots.",
         "Shots 1 minute apart give the HX and group no time to reheat, so the shot-to-shot spread grows (about +5 K). "
         "5 minutes apart lets the machine recover almost fully."),
        ("Shots per day",
         "Used only for the daily energy estimate.",
         "Changes kWh/day and nothing else."),
    ]),
]

# ----------------------------------------------------------------------------
# What-if table
# ----------------------------------------------------------------------------
LABELS = {
    "geo": {"straight": "Straight tube", "helix": "Helical coil", "serp": "Long low serpentine", "fin": "Finned tube"},
    "mat": {"cu": "copper", "br": "brass", "ss": "stainless", "al": "aluminium"},
    "bm": {"cu": "copper", "br": "brass", "ss": "stainless"},
    "ins": {"none": "No insulation", "wool": "Ceramic wool", "aer": "Aerogel", "vac": "Vacuum jacket"},
    "ctrl": {"th": "Bimetal thermostat", "ps": "Pressurestat", "pid": "PID + SSR"},
    "rec": {"none": "No heat recovery", "drain": "Drain-water preheater", "jacket": "Inlet coil on boiler skin"},
}


def _num(p, key, delta, lo, hi, name, unit, fmt="{:g}"):
    out = []
    for d in (-delta, delta):
        v = round(min(max(p[key] + d, lo), hi), 4)
        if abs(v - p[key]) > 1e-9:
            out.append((f"{name} {fmt.format(p[key])} → {fmt.format(v)} {unit}".strip(), {key: v}))
    return out


def variants(p: dict) -> list[tuple[str, str, dict]]:
    """(section, label, changes) for one-step changes to the current design."""
    V = []
    add = lambda sec, items: V.extend((sec, lab, ch) for lab, ch in items)
    add("HX tube", [(LABELS["geo"][g], {"geo": g}) for g in LABELS["geo"] if g != p["geo"]])
    add("HX tube", _num(p, "L", max(0.1, p["L"]), 0.1, 3.0, "Tube length", "m", "{:.2f}"))
    add("HX tube", _num(p, "d", 4, 4, 25, "Inner diameter", "mm", "{:.0f}"))
    if p["geo"] == "helix":
        add("HX tube", _num(p, "coil", 20, 30, 100, "Coil diameter", "mm", "{:.0f}"))
    add("HX tube", [(f"Tube in {LABELS['mat'][m]}", {"mat": m}) for m in LABELS["mat"] if m != p["mat"]])
    add("Boiler", _num(p, "bv", 0.5, 0.5, 3.0, "Boiler volume", "L", "{:.1f}"))
    add("Boiler", [(f"Boiler in {LABELS['bm'][m]}", {"bm": m}) for m in LABELS["bm"] if m != p["bm"]])
    add("Boiler", [(LABELS["ins"][i], {"ins": i}) for i in LABELS["ins"] if i != p["ins"]])
    if p["ins"] in ("wool", "aer"):
        add("Boiler", _num(p, "it", 5, 3, 25, "Insulation", "mm", "{:.0f}"))
    add("Boiler", _num(p, "P", 300, 800, 2000, "Heater", "W", "{:.0f}"))
    add("Boiler", _num(p, "ts", 4, 110, 130, "Setpoint", "°C", "{:.0f}"))
    add("Group & control", [(LABELS["ctrl"][c], {"ctrl": c}) for c in LABELS["ctrl"] if c != p["ctrl"]])
    add("Group & control", _num(p, "gic", 0.4, 0, 2, "Thermosiphon restrictor", "mm", "{:.1f}"))
    add("Group & control", _num(p, "gm", 1.0, 0.8, 4.5, "Group mass", "kg", "{:.1f}"))
    add("Group & control", [("Turn brew trim " + ("off" if p["trim"] else "on"), {"trim": not p["trim"]})])
    if p["trim"]:
        add("Group & control", _num(p, "pt", 100, 50, 500, "Trim power", "W", "{:.0f}"))
        add("Group & control", _num(p, "tt", 1.5, 88, 97, "Brew target", "°C", "{:.1f}"))
    add("Heat recovery", [(LABELS["rec"][r], {"rec": r}) for r in LABELS["rec"] if r != p["rec"]])
    if p["rec"] == "drain":
        add("Heat recovery", _num(p, "eps", 0.15, 0.1, 0.7, "Preheater effectiveness", "", "{:.2f}"))
    add("Use", [("Steaming " + ("off" if p["steam"] else "on"), {"steam": not p["steam"]})])
    add("Use", _num(p, "iv", 1, 1, 5, "Time between shots", "min", "{:.1f}"))
    return V


def _metrics(R: hx.Result) -> dict:
    s1 = R.shots[0]
    return {"Warm-up (min)": R.ready / 60, "Idle (W)": R.idleW, "kWh/day": R.day,
            "Shot 1 start (°C)": s1.start, "Swing (K)": s1.swing, "Shot-to-shot (K)": R.spread,
            "Parts ($)": R.total, "Goals": sum(g["ok"] for g in hx.goals(R))}


def what_if(p: dict, sim) -> tuple[pd.DataFrame, dict]:
    """Change one setting at a time on design p; return the differences."""
    base = _metrics(sim(p))
    rows = []
    for sec, label, ch in variants(p):
        q = dict(p, **ch)
        m = _metrics(sim(q))
        row = {"Area": sec, "Change": label}
        for k, v in m.items():
            row[k] = v - base[k] if k != "Shot 1 start (°C)" else v
        rows.append(row)
    return pd.DataFrame(rows), base


def style_what_if(df: pd.DataFrame, base: dict):
    """Colour each cell green (better) or pink (worse)."""
    GOOD, BAD = "background-color:#c9f2e4", "background-color:#ffd1dc"
    lower_better = ["Warm-up (min)", "Idle (W)", "kWh/day", "Swing (K)", "Shot-to-shot (K)", "Parts ($)"]
    tol = {"Warm-up (min)": .1, "Idle (W)": .5, "kWh/day": .01, "Swing (K)": .1, "Shot-to-shot (K)": .1, "Parts ($)": .5}

    def colour(col):
        out = []
        for v in col:
            if col.name in lower_better:
                out.append("" if abs(v) < tol[col.name] else (GOOD if v < 0 else BAD))
            elif col.name == "Shot 1 start (°C)":
                old, new = abs(base[col.name] - 93.5), abs(v - 93.5)
                out.append("" if abs(new - old) < .1 else (GOOD if new < old else BAD))
            elif col.name == "Goals":
                out.append("" if v == 0 else (GOOD if v > 0 else BAD))
            else:
                out.append("")
        return out

    def signed(n):
        return lambda v: "±0" if round(v, n) == 0 else f"{v:+.{n}f}"
    fmt = {"Warm-up (min)": signed(1), "Idle (W)": signed(0), "kWh/day": signed(2), "Shot 1 start (°C)": "{:.1f}",
           "Swing (K)": signed(1), "Shot-to-shot (K)": signed(1), "Parts ($)": signed(0), "Goals": signed(0)}
    return df.style.apply(colour, axis=0).format(fmt)
