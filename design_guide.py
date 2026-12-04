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
    "eco": "When nobody is using the machine, the boiler cools to a lower standby temperature, then wakes up before the next rush. Saves most when there are long quiet gaps.",
    "eco_drop": "How far the boiler cools in standby. Deeper standby can save more energy, but takes longer to wake up.",
    "wake": "How many minutes before the first shot the machine starts reheating. Too short and the group isn't fully hot; too long wastes energy.",
    "clean": "Rinses hot water through the group for 4 s after every shot. Uses a little energy and cools the group slightly. Adds $25.",
    "screen": "Shows temperature, pressure and energy use on the machine. Helpful for the barista, but doesn't change the physics. Adds $18.",
    "arch": "How the brew water gets hot. Heat exchanger: one steam boiler heats a tube of fresh water. Single boiler: one small boiler does both, so you wait to switch between brewing and steaming. Dual boiler: a separate PID brew boiler, steady but pricier.",
    "tb": "Single and dual boilers: the temperature the brew water is held at. The group loses a few degrees, so set it a little above your target cup temperature.",
    "bb_v": "Dual boiler: a bigger brew boiler is steadier from shot to shot but slower to warm up and loses more heat.",
    "bb_P": "Dual boiler: the brew boiler's heater. More power warms it faster.",
    "pump": "Vibratory pumps are cheap; their pressure rises and falls with how tightly the coffee is packed. A rotary pump holds a set pressure whatever the puck does (+$95).",
    "opv": "The over-pressure valve caps the pump pressure. Espresso wants about 9 bar; many cheap machines ship set to 12–15 bar.",
}

RECIPES = """
| Goal | What moves it most | Try |
|---|---|---|
| ⏱️ **Heats quick** (ready ≤ 15 min) | The brass group is the slow part. The boiler is ready in about 8 min; the group needs 25+ min to settle through the thermosiphon. | Lighter group, or turn on **Hybrid brew trim** (the group then only needs to reach the brew target). Heater power hardly helps. |
| 🔋 **Low heat loss** (idle ≤ 40 W) | Heat leaking from the boiler skin, then the group. | **Insulation** first (wool or aerogel), then a smaller boiler or a lower setpoint. |
| 🎯 **Holds temperature** (shot 1 starts 91–96 °C, swing ≤ 3 K, shot-to-shot ≤ 1.5 K) | How hot the group and stored HX water are, and how much buffer they have. | **Hybrid brew trim** is the strongest fix. Without it, tune **thermosiphon restrictor**, **tube diameter** and **setpoint** together. |
| 🧭 **Right pressure** (every shot 8.5–9.5 bar) | The pump type and the over-pressure valve (OPV). A vibratory pump pushes harder when the puck is tight. | Set the **OPV to 9–9.5 bar**, or fit a **rotary pump** that holds its pressure. |
| 💰 **Cheap** (parts ≤ $200) | Vacuum jacket (+$120), trim stage (+$45), PID (+$35), heat recovery. | Wool instead of aerogel/vacuum, pressurestat instead of PID, skip recovery if you don't need it. |
"""

GUIDE = [
    ("Machine type", [
        ("Machine type",
         "**Heat exchanger (HX):** one steam boiler above 100 °C; fresh brew water runs through a tube inside it. **Single boiler:** one small "
         "boiler at brew temperature, switched up to steam temperature for milk. **Dual boiler:** a steam boiler plus a separate small brew "
         "boiler with its own PID controller.",
         "HX machines brew and steam at the same time but shots drift unless tuned. Single boilers are cheap and quick to warm, but every milk "
         "drink means waiting for steam and then flushing to cool down, so shot-to-shot temperature suffers. Dual boilers hold the brew "
         "temperature steady whatever you steam, but cost more and lose more heat because there are two hot boilers."),
        ("Brew temperature (single and dual)",
         "The setpoint of the boiler that feeds the group in a single- or dual-boiler machine.",
         "The water cools a little in the group, so set it 2–7 °C above the cup temperature you want."),
        ("Brew boiler size and power (dual)",
         "The second, smaller boiler in a dual-boiler machine.",
         "Bigger is steadier but slower and lossier; more power warms it faster."),
    ]),
    ("Pump and pressure", [
        ("Pump",
         "Pushes water through the coffee. A **vibratory pump** is a coil and piston: small and cheap, but its pressure depends on how "
         "much the puck resists. A **rotary pump** is a motor-driven vane pump that holds a set pressure.",
         "With a vibratory pump the pressure drifts from shot to shot as the puck changes. A rotary pump keeps every shot at 9 bar, for about $95 more."),
        ("Over-pressure valve (OPV)",
         "A spring valve that opens and sends water back to the tank when the pressure gets too high.",
         "Setting it to 9–9.5 bar stops tight pucks from being blasted at 10+ bar, which over-extracts the coffee."),
    ]),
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
    ("Smart & eco features", [
        ("Energy-saving standby",
         "After the machine has been idle for 2 minutes, the boiler setpoint drops by the **standby temperature drop**, and the "
         "heater switches off until the boiler has cooled to it. A smart wake brings it back to full temperature before the next rush.",
         "It only saves energy if the boiler actually cools. Heat loss follows Newton's law of cooling, so a well-insulated boiler "
         "cools very slowly. In our tests on the Insulated machine, standby saved 0.06–0.13 kWh a day at home (6 shots, long gaps "
         "between rushes) but almost nothing in a busy café (60 shots, short gaps). In a busy café, insulation and a small boiler "
         "matter far more. Free on a PID machine (it's software); $15 otherwise."),
        ("Smart wake",
         "How many minutes before the first shot of the morning the machine starts reheating from standby.",
         "Too short and the brass group is still cool when the first shot is pulled, so shot 1 comes out cooler. Watch the "
         "boiler line dip and recover in the live chart."),
        ("Self-cleaning flush",
         "A 4-second rinse of hot water through the group straight after each shot, which washes away coffee oils.",
         "Each flush throws away about 2 kJ of heat, roughly 0.04 kWh a day for a café making 60 shots, and cools the group a "
         "little. A small price for a cleaner machine and better-tasting coffee. Adds $25."),
        ("Smart screen",
         "A display on the machine showing temperature, pressure and energy use.",
         "No effect on the physics. It's there for the barista, like the readouts above the machine in this game. Adds $18."),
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
    arch = p.get("arch", "hx")
    add("Machine type", [({"hx": "Heat-exchanger machine", "single": "Single-boiler machine", "dual": "Dual-boiler machine"}[a], {"arch": a})
                         for a in ("hx", "single", "dual") if a != arch])
    add("Pump", [("Rotary pump" if p.get("pump", "vibe") == "vibe" else "Vibratory pump", {"pump": "rotary" if p.get("pump", "vibe") == "vibe" else "vibe"})])
    add("Pump", [(f"OPV {p.get('opv', 12):.1f} → {v:.1f} bar", {"opv": v}) for v in (9.0, 9.5, 12.0) if abs(v - p.get("opv", 12)) > 1e-6])
    if arch != "hx":
        add("Brew boiler", _num(p, "tb", 2, 88, 106, "Brew temperature", "°C", "{:.0f}"))
    if arch == "dual":
        add("Brew boiler", _num(p, "bb_v", 0.25, 0.2, 1.5, "Brew boiler", "L", "{:.2f}"))
        add("Brew boiler", _num(p, "bb_P", 200, 400, 1600, "Brew heater", "W", "{:.0f}"))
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
    add("Smart & eco", [("Energy-saving standby " + ("off" if p.get("eco") else "on"), {"eco": not p.get("eco")})])
    if p.get("eco"):
        add("Smart & eco", _num(p, "eco_drop", 10, 5, 60, "Standby drop", "°C", "{:.0f}"))
        add("Smart & eco", _num(p, "wake", 3, 2, 15, "Smart wake", "min", "{:.0f}"))
    add("Smart & eco", [("Self-cleaning flush " + ("off" if p.get("clean") else "on"), {"clean": not p.get("clean")})])
    add("Smart & eco", [("Smart screen " + ("off" if p.get("screen") else "on"), {"screen": not p.get("screen")})])
    add("Use", [("Steaming " + ("off" if p["steam"] else "on"), {"steam": not p["steam"]})])
    add("Use", _num(p, "iv", 1, 1, 5, "Time between shots", "min", "{:.1f}"))
    if arch != "hx":
        V = [v for v in V if v[0] != "HX tube"]
    return V


def _metrics(R: hx.Result) -> dict:
    s1 = R.shots[0]
    return {"Warm-up (min)": R.ready / 60, "Idle (W)": R.idleW, "kWh/day": R.day,
            "Shot 1 start (°C)": s1.start, "Swing (K)": s1.swing, "Shot-to-shot (K)": R.spread,
            "Parts ($)": R.total, "Pressure gap (bar)": sum(max(0, hx.P_LO - s.bar) + max(0, s.bar - hx.P_HI) for s in R.shots),
            "Goals": sum(g["ok"] for g in hx.goals(R))}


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


# ----------------------------------------------------------------------------
# Card views (used on the Design guide screen)
# ----------------------------------------------------------------------------
GOAL_CARDS = [
    ("⏱️", "Heats quick", "Brew-ready within 15 minutes",
     "The heavy brass group is the slow part. The boiler is hot in about 8 minutes, but the group needs 25+ minutes "
     "to settle through the thermosiphon.",
     "Use a lighter group, or turn on hybrid brew trim (then the group only needs to reach the brew target). "
     "A bigger heater hardly helps."),
    ("🔋", "Low heat loss", "Idle power 40 W or less",
     "Heat leaking out of the boiler's skin, then out of the group.",
     "Add insulation first (ceramic wool or aerogel). Then try a smaller boiler or a lower setpoint."),
    ("🧭", "Right pressure", "Every shot 8.5–9.5 bar at the puck",
     "The pump and the over-pressure valve. A vibratory pump pushes harder on a tightly packed puck and softer on a loose one.",
     "Set the OPV to 9–9.5 bar, or upgrade to a rotary pump that holds 9 bar whatever the puck does."),
    ("🎯", "Holds temperature", "Shot 1 starts at 91–96 °C, swings 3 K or less, shots within 1.5 K of each other",
     "How hot the group and the stored HX water are, and how much heat they can buffer.",
     "Hybrid brew trim is the strongest fix. Without it, tune the thermosiphon restrictor, tube diameter and "
     "setpoint together."),
    ("💰", "Cheap", "Parts estimate $200 or less",
     "Expensive extras: vacuum jacket (+$120), trim stage (+$45), PID (+$35) and heat recovery.",
     "Choose wool over aerogel or vacuum and a pressurestat over PID, and skip heat recovery if you don't need it."),
]


def goal_cards_html() -> str:
    cards = []
    for icon, name, target, what, tip in GOAL_CARDS:
        cards.append(f"""<div class="gcard"><div class="gh"><span class="gi">{icon}</span><div><div class="gn">{name}</div>
<div class="gt">{target}</div></div></div><div class="gw"><b>What decides it</b>{what}</div>
<div class="gtry"><b>Try</b>{tip}</div></div>""")
    return '<div class="ggrid">' + "".join(cards) + "</div>"


_CHIPS = [  # column, icon, label, decimals, unit, smallest change worth showing, "one unit of importance"
    ("Warm-up (min)", "⏱️", "warm-up", 1, " min", .5, 2.0),
    ("Idle (W)", "🔋", "idle", 0, " W", 2, 10.0),
    ("Swing (K)", "〰️", "swing", 1, " K", .3, 1.0),
    ("Shot-to-shot (K)", "↕️", "shot-to-shot", 1, " K", .3, 1.0),
    ("Pressure gap (bar)", "🧭", "pressure off-target", 1, " bar", .1, .3),
]


def change_cards_html(df: pd.DataFrame, base: dict) -> tuple[str, list[str]]:
    """Return (cards HTML, names of changes with no noticeable effect)."""
    rows, quiet = [], []
    for _, r in df.iterrows():
        chips, score = [], 0
        old, new = abs(base["Shot 1 start (°C)"] - 93.5), abs(r["Shot 1 start (°C)"] - 93.5)
        if abs(new - old) >= .3:
            good = new < old
            score += old - new
            chips.append((good, f"🎯 shot 1 {base['Shot 1 start (°C)']:.1f} → {r['Shot 1 start (°C)']:.1f} °C"))
        for col, icon, lab, n, unit, tol, w in _CHIPS:
            v = r[col]
            if abs(v) >= tol:
                good = v < 0
                score -= v / w
                chips.append((good, f"{icon} {lab} {v:+.{n}f}{unit}".replace("-", "−")))
        if abs(r["Parts ($)"]) >= 1:
            good = r["Parts ($)"] < 0
            score -= r["Parts ($)"] / 10
            v = r["Parts ($)"]
            chips.append((good, f"💰 {'+' if v > 0 else '−'}${abs(v):.0f}"))
        if not chips and r["Goals"] == 0:
            quiet.append(r["Change"])
            continue
        badge = ""
        if r["Goals"] > 0:
            badge = f'<span class="badge up">⭐ +{int(r["Goals"])} goal{"s" if r["Goals"] > 1 else ""}</span>'
        elif r["Goals"] < 0:
            badge = f'<span class="badge down">−{int(-r["Goals"])} goal{"s" if r["Goals"] < -1 else ""}</span>'
        chip_html = "".join(f'<span class="chip {"good" if g else "bad"}">{t}</span>' for g, t in chips)
        rows.append((int(r["Goals"]), round(score, 3), f"""<div class="ccard{' star' if r['Goals'] > 0 else ''}">
<div class="ch"><div><div class="ca">{r['Area']}</div><div class="cn">{r['Change']}</div></div>{badge}</div>
<div class="chips">{chip_html}</div></div>"""))
    rows.sort(key=lambda x: (-x[0], -x[1]))
    return '<div class="cgrid">' + "".join(h for _, _, h in rows) + "</div>", quiet


GUIDE_CSS = """
<style>
.ggrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:14px;margin:6px 0 10px}
.gcard{background:#fff;border:3px solid #4a2c2a;border-radius:18px;box-shadow:0 5px 0 #4a2c2a;padding:14px 16px}
.gh{display:flex;gap:10px;align-items:center;margin-bottom:8px}.gi{font-size:1.9rem}
.gn{font-weight:700;font-size:1.1rem}.gt{color:#8c6a5e;font-size:.85rem;line-height:1.25}
.gw,.gtry{font-size:.92rem;line-height:1.4;margin-top:6px}.gw b,.gtry b{display:block;font-size:.78rem;color:#ff7aa2;letter-spacing:.2px}
.gtry{background:#fff4ea;border-radius:12px;padding:8px 10px}
.cgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px;margin:8px 0}
.ccard{background:#fff;border:3px solid #4a2c2a;border-radius:18px;box-shadow:0 5px 0 #4a2c2a;padding:12px 14px}
.ccard.star{background:#fffbe8;border-color:#e0a800;box-shadow:0 5px 0 #e0a800}
.ch{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:8px}
.ca{font-size:.75rem;color:#8c6a5e}.cn{font-weight:700;font-size:1.02rem;line-height:1.25}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-size:.84rem;padding:3px 9px;border-radius:999px;border:2px solid #4a2c2a;white-space:nowrap}
.chip.good{background:#c9f2e4}.chip.bad{background:#ffd1dc}
.badge{font-size:.8rem;font-weight:700;padding:3px 9px;border-radius:999px;border:2px solid #4a2c2a;white-space:nowrap}
.badge.up{background:#ffd86b}.badge.down{background:#ffd1dc}
.quiet{color:#8c6a5e;font-size:.9rem;margin:6px 2px 0}
</style>
"""
