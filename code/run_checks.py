"""Checks of the Walsh formula and the comparison with the one-particle model."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transfer import Grid, transfer, walsh, brute_kernel, charged_levels, dressing, one_particle

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def check_kernel():
    """Walsh formula against the direct sum over time-like variables, 2x3 open grid."""
    g = Grid(3, 2)
    beta, b = 0.7, 0.3
    n = len(g.links)
    const = (2 * np.cosh(beta)) ** n * (2 * np.cosh(b)) ** len(g.sites)
    worst = 0.0
    for charge in (None, 1):
        _, kernel = transfer(g, beta, b, charge)
        from_walsh = const / 2 ** n * walsh(kernel) * np.sqrt(2 ** n)
        for u in range(1 << n):
            direct = brute_kernel(g, beta, b, u, charge)
            worst = max(worst, abs(direct - from_walsh[u]) / abs(direct).max())
    return worst


def compare(lx, ly, origin, beta, bs):
    g = Grid(lx, ly)
    pot = dressing(g, beta, origin)
    rows = []
    for b in bs:
        kappa = float(np.tanh(b))
        exact = charged_levels(g, beta, b, origin, k=len(g.sites))
        model = one_particle(g, pot, kappa)[0]
        rows.append({"b": b, "kappa": kappa, "exact": exact.tolist(), "model": model.tolist()})
    return {"lx": lx, "ly": ly, "origin": origin, "beta": beta, "rows": rows}


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    print("kernel check, largest relative error:", check_kernel())
    out = []
    for beta in (1.0, 1.2, 1.5, 2.0, 2.5):
        res = compare(3, 3, 4, beta, [0.0002, 0.001, 0.004])
        out.append(res)
        for r in res["rows"]:
            ex, mo = np.array(r["exact"]), np.array(r["model"])
            print(f"3x3 beta={beta} kappa={r['kappa']:.4g}  max|exact-model|={np.abs(ex-mo).max():.3e}"
                  f"  spread={mo.max()-mo.min():.3e}")
            print("   exact", " ".join(f"{v: .5f}" for v in ex[:6]))
            print("   model", " ".join(f"{v: .5f}" for v in mo[:6]))
    with open(os.path.join(DATA, "compare33.json"), "w") as fh:
        json.dump(out, fh)
