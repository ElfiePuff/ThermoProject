"""Reproduces the game-level studies and checks in the project report.
Run from the project folder:   py engine_checks.py
"""
from itertools import product
from engines import ENGINES, compute
import validation


def span(low, high, n):
    return [low + (high - low) * i / (n - 1) for i in range(n)]


def stock(key):
    e = ENGINES[key]
    return dict(pr=float(e["pr"][1]), t3=float(e["t3"][1]), m=float(e["m"][1]), alt=0.0, speed=0.0)


def run(key, **changes):
    return compute(key, {**stock(key), **changes})


def game_checks():
    """Energy bookkeeping, stalls, and whether every mission can be completed."""
    shaft = fan = 0.0
    total = stalls = bad_output = 0
    unreachable, effs = [], []
    for key, e in ENGINES.items():
        base = run(key)
        m_goal = (e["m"][1] + e["m"][2]) / 2
        t_goal = e["t3"][1] + .6 * (e["t3"][2] - e["t3"][1])
        met = [False] * 6
        for m, pr, t3, alt in product(span(e["m"][0], e["m"][2], 9), span(e["pr"][0], e["pr"][2], 17),
                                      span(e["t3"][0], e["t3"][2], 17), (0, 5, 9, 11)):
            total += 1
            try:
                r = run(key, m=m, pr=pr, t3=t3, alt=alt)
            except ValueError:
                stalls += 1
                continue
            effs.append(r["eff"])
            bad_output += r["out"] <= 0
            power = r['m'] * 1.005 * (r["T4"] - r["T5"])  # kW taken from the gas after the compressor turbine
            if e["kind"] == "shaft":
                shaft = max(shaft, abs(r["eff"] / 100 * r["fuel"] * 43000 - .98 * power) / (.98 * power))
            if e["kind"] == "fan":
                jet_kw = r["eff"] / 100 * r["fuel"] * 43000
                fan = max(fan, abs(jet_kw - .875 * power) / (.875 * power))
            goals = (m >= m_goal, r["P2"] >= base["P2"] * 1.3, t3 >= t_goal, r["out"] >= base["out"] * 1.4,
                     r["T4"] <= base["T4"] - 80, alt >= 9)
            met = [a or b for a, b in zip(met, goals)]
        unreachable += [(key, i + 1) for i, ok in enumerate(met) if not ok]
    return dict(total=total, stalls=stalls, bad_output=bad_output, unreachable=unreachable,
                shaft=shaft, fan=fan, eff_low=min(effs), eff_high=max(effs))


if __name__ == "__main__":
    rows = validation.run_all()
    print(f"validation.py: {sum(r['passed'] for r in rows)}/{len(rows)} checks passed")
    for key, e in ENGINES.items():
        r = run(key)
        print(f"{e['name']:<24}{r['out']:9.3f} {r['unit']:<10} efficiency {r['eff']:.1f}%  fuel {r['fuel']:.4f} kg/s")
    print(game_checks())
