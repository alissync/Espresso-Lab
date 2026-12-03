"""Smart Eco machine design study.

Finds the heat-exchanger espresso machine that uses the least energy per day while
still meeting all four game goals and making a "perfect cup" (every shot averages
92-95 °C). Run it from the project folder:

    python eco_study.py

It writes study_results.csv (every design tried) and study_best.json (the winner),
which the app's "Smart Eco study" page reads.

Method
------
1. Fixed features required by the brief: copper HX tube, smart PID control,
   energy-saving standby with smart wake, self-cleaning flush and a smart screen.
   Requirements: all four game goals, every shot averaging 92-95 °C, and the boiler
   staying at or above 110 °C while steaming milk (so the steam wand still works).
2. Random search: N_RANDOM designs drawn from the ranges in SPACE.
3. Local refinement: starting from the best few feasible designs, change one
   setting at a time to its neighbouring values and keep any change that lowers
   daily energy (ties broken by cost) while staying feasible. Repeat until no
   single change helps.
"""
from __future__ import annotations

import json
import random
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

import hx_model as hx

SEED = 2026
N_RANDOM = 6000
N_REFINE_STARTS = 6
STEAM_MIN = 110.0   # boiler must stay at or above this while steaming milk (about 0.4 bar)

FIXED = dict(mat="cu", ctrl="pid", eco=True, clean=True, screen=True, steam=True, iv=2, spd=60)

SPACE = {
    "geo": ["straight", "helix", "serp", "fin"],
    "L": [0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5],
    "d": [8, 10, 12, 14, 16, 18, 20, 22],
    "coil": [40, 50, 60, 70],
    "bv": [0.6, 0.8, 1.0, 1.2, 1.5, 1.8, 2.0],
    "bm": ["ss", "br", "cu"],
    "ins": ["wool", "aer", "vac"],
    "it": [5, 8, 10, 15, 20, 25],
    "P": [800, 1000, 1200, 1400, 1600],
    "ts": [115, 116, 118, 120, 122, 124, 126],      # real HX machines run about 0.7-1.4 bar
    "gic": [0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6],
    "gm": [1.0, 1.5, 2.0, 2.5, 3.0, 4.0],
    "trim": [False, True],
    "pt": [100, 150, 200, 250, 300, 400],
    "tt": [93.0, 93.5, 94.0],
    "rec": ["none", "drain", "jacket"],
    "eps": [0.3, 0.4, 0.5, 0.6],
    "eco_drop": [10, 20, 30, 40, 50, 60],
    "wake": [6, 8, 10, 12, 14],
}


def evaluate(p: dict) -> dict:
    R = hx.simulate(p)
    G = hx.goals(R)
    means = [s.mean for s in R.shots]
    perfect = all(92 <= m <= 95 for m in means)
    out = {k: p[k] for k in SPACE}
    out.update(ready_min=R.ready / 60, idle_W=R.idleW, standby_W=R.ecoW, kwh_day=R.day,
               shot1_start=R.shots[0].start, shot1_mean=R.shots[0].mean, swing=R.shots[0].swing,
               spread=R.spread, mean_all=sum(means) / 4, cost=R.total, goals=sum(g["ok"] for g in G),
               perfect=perfect, steam_min=R.steamTmin)
    out["feasible"] = out["goals"] == 4 and perfect and R.steamTmin >= STEAM_MIN
    out["violation"] = violation(out, means)
    return out


def violation(r: dict, means: list) -> float:
    """How far a design is from meeting every requirement (0 = meets them all)."""
    v = max(0, r["ready_min"] - 15) / 5 + max(0, r["idle_W"] - 40) / 10 + max(0, r["cost"] - 200) / 20
    v += max(0, abs(r["shot1_start"] - 93.5) - 2.5) + max(0, r["swing"] - 3) + max(0, r["spread"] - 1.5)
    v += sum(max(0, 92 - m) + max(0, m - 95) for m in means)
    v += max(0, STEAM_MIN - r["steam_min"]) / 2
    return round(v, 4)


def design(choice: dict) -> dict:
    p = hx.presets("classic")
    p.update(FIXED)
    p.update(choice)
    p["name"] = "eco"
    return p


def better(a: dict, b: dict) -> bool:
    """Is result a better than result b? Feasible first, then lowest energy, then cost."""
    if a["feasible"] != b["feasible"]:
        return a["feasible"]
    if not a["feasible"]:
        return a["violation"] < b["violation"]
    return (round(a["kwh_day"], 4), a["cost"]) < (round(b["kwh_day"], 4), b["cost"])


def refine(start: dict) -> tuple[dict, list[dict]]:
    tried = []
    cur = dict(start)
    best = evaluate(design(cur))
    tried.append(best)
    improved = True
    while improved:
        improved = False
        for key, vals in SPACE.items():
            i = vals.index(cur[key])
            for j in (i - 1, i + 1) if not isinstance(vals[0], (str, bool)) else range(len(vals)):
                if j < 0 or j >= len(vals) or j == i:
                    continue
                cand = dict(cur, **{key: vals[j]})
                r = evaluate(design(cand))
                tried.append(r)
                if better(r, best):
                    cur, best, improved = cand, r, True
    return cur, tried


def main():
    rng = random.Random(SEED)
    samples = [{k: rng.choice(v) for k, v in SPACE.items()} for _ in range(N_RANDOM)]
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(evaluate, (design(s) for s in samples), chunksize=50))
    for r in rows:
        r["stage"] = "random"
    df = pd.DataFrame(rows)
    feas = df[df.feasible].sort_values(["kwh_day", "cost"])
    print(f"random search: {len(df)} designs, {len(feas)} feasible")
    # start the refinement from the best feasible designs, topped up with the closest near-misses
    near = df[~df.feasible].sort_values(["violation", "kwh_day"])
    pool = pd.concat([feas.head(N_REFINE_STARTS), near.head(N_REFINE_STARTS)])
    starts = [{k: (bool(r[k]) if k == "trim" else r[k]) for k in SPACE} for _, r in pool.iterrows()]
    with ProcessPoolExecutor() as ex:
        results = list(ex.map(refine, starts))
    refined = []
    for _, tried in results:
        for t in tried:
            t["stage"] = "refine"
        refined += tried
    df = pd.concat([df, pd.DataFrame(refined)], ignore_index=True)
    best_choice, best = None, None
    for choice, _ in results:
        r = evaluate(design(choice))
        if best is None or better(r, best):
            best_choice, best = choice, r
    print("refine:", len(refined), "designs; feasible:", sum(r["feasible"] for r in refined))
    print("best:", {k: best[k] for k in ("kwh_day", "cost", "ready_min", "idle_W", "shot1_mean", "swing", "spread")})

    for n in hx.PRESET_NAMES:  # reference machines, run with the same daily use
        r = evaluate(dict(hx.presets(n), spd=FIXED["spd"]))
        r["stage"] = f"preset:{n}"
        df = pd.concat([df, pd.DataFrame([r])], ignore_index=True)

    df.to_csv("study_results.csv", index=False, float_format="%.4g")
    json.dump({"design": best_choice, "result": best, "fixed": FIXED, "n_designs": int(len(df)),
               "seed": SEED}, open("study_best.json", "w"), indent=2, default=float)


if __name__ == "__main__":
    main()
