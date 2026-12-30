"""All numbers behind the figures.  Writes ../data/*.json.  Runs in a few minutes on a laptop."""
import json
import os
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ellipkm1, i0e
from scipy.sparse import diags, kron, identity
from scipy.sparse.linalg import expm_multiply

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from transfer import Grid, charged_levels, dressing, one_particle, connected_cuts

DATA = os.path.join(HERE, "..", "data")


def save(name, obj):
    with open(os.path.join(DATA, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(obj, fh)
    print("wrote", name, flush=True)


def exact_and_model(grid, origin, beta, kappa, k):
    exact = charged_levels(grid, beta, float(np.arctanh(kappa)), origin, k=k)
    model = one_particle(grid, dressing(grid, beta, origin), kappa)[0][:k]
    return {"beta": beta, "kappa": kappa, "exact": exact.tolist(), "model": model.tolist()}


def small_grids():
    g = Grid(3, 3)
    save("vs_beta", [exact_and_model(g, 4, b, 0.001, 9) for b in np.linspace(1.0, 2.6, 9).round(2)])
    save("vs_kappa", [exact_and_model(g, 4, 2.0, float(k), 9) for k in np.linspace(1e-4, 6e-3, 13)])
    wide = Grid(4, 3)
    save("wide", [exact_and_model(wide, 5, b, 0.001, 6) for b in (1.6, 2.0, 2.4)])
    save("cuts", {"sites": g.sites, "links": g.links,
                  "cuts": [[s, c] for s, c in connected_cuts(g)],
                  "potential": {str(b): dressing(g, b, 4).tolist() for b in (1.0, 1.5, 2.0)}})


def binding_2d(ratio):
    """Binding energy / kappa for potential U = kappa / ratio on the square lattice."""
    u = 1.0 / ratio

    def f(logeps):
        eps = np.exp(logeps)
        big = 4.0 + eps
        one_minus_m = eps * (eps + 8.0) / big ** 2
        return u * 2.0 / (np.pi * big) * ellipkm1(one_minus_m) - 1.0

    return float(np.exp(brentq(f, -600.0, np.log(10.0 * u + 10.0))))


def green_3d(eps):
    """(0|(eps - Laplacian)^-1|0) on the cubic lattice."""
    body = lambda t: np.exp(-eps * t) * i0e(2.0 * t) ** 3
    head = quad(body, 0.0, 50.0, limit=400)[0]
    tail = quad(body, 50.0, np.inf, limit=400)[0]
    return head + tail


def one_particle_data():
    ratios = np.linspace(0.08, 1.6, 77)
    save("binding2d", {"ratio": ratios.tolist(), "eps": [binding_2d(r) for r in ratios]})
    g0 = green_3d(0.0)
    r3 = np.linspace(0.04, 0.999 * g0, 40)
    eps3 = []
    for r in r3:
        u = 1.0 / r
        eps3.append(float(brentq(lambda e: u * green_3d(e) - 1.0, 1e-12, 10.0 * u)))
    save("binding3d", {"g0": g0, "ratio": r3.tolist(), "eps": eps3})
    n = 1024
    k = 2.0 * np.pi * np.arange(n) / n
    band = 4.0 - 2.0 * np.cos(k)[:, None] - 2.0 * np.cos(k)[None, :]
    prof = {}
    for r in (0.2, 0.4, 0.6):
        eps = binding_2d(r)
        psi = np.fft.ifft2(1.0 / (eps + band)).real
        psi /= np.sqrt((psi ** 2).sum())
        prof[str(r)] = {"eps": eps, "axis": psi[:61, 0].tolist(), "origin_weight": float(psi[0, 0] ** 2)}
    save("profile", prof)


def string_correlation():
    """G(n) kappa^-n e^(-4 kappa n) in the one-particle model, kappa = 1 time unit."""
    size = 161
    path = diags([np.ones(size - 1), np.ones(size - 1)], [-1, 1])
    adj = kron(identity(size), path) + kron(path, identity(size))
    centre = (size // 2) * size + size // 2
    times = np.linspace(0.0, 24.0, 49)
    out = {"t": times.tolist()}
    for ratio in (None, 0.2, 0.4):
        u = 0.0 if ratio is None else 1.0 / ratio
        pot = np.full(size * size, u)
        pot[centre] = 0.0
        ham = diags(pot) - adj
        shift = u - 4.0
        start = np.zeros(size * size)
        start[centre] = 1.0
        gen = -(ham - shift * identity(size * size)).tocsr()
        states = expm_multiply(gen, start, start=0.0, stop=24.0, num=49, endpoint=True)
        out["free" if ratio is None else str(ratio)] = states[:, centre].tolist()
    save("string", out)


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    one_particle_data()
    string_correlation()
    small_grids()
