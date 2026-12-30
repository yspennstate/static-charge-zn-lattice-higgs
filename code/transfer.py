"""Exact transfer matrix of the Z2 Higgs model in 2+1 dimensions on a small spatial grid,
in unitary gauge, with and without a static charge, and the one-particle model it is
compared with.

The time-like variables are summed exactly.  In the Walsh basis (subsets A of the spatial
links) the resulting kernel is diagonal,  tanh(beta)^|A| * kappa^|dA|  for the vacuum and
tanh(beta)^|A| * kappa^|dA + {origin}|  with the static charge, where dA is the set of
sites of odd degree and kappa = tanh(b).  Both share the same overall constant.
"""
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh


class Grid:
    def __init__(self, lx, ly, periodic=False):
        self.lx, self.ly, self.periodic = lx, ly, periodic
        self.sites = [(x, y) for y in range(ly) for x in range(lx)]
        index = {s: i for i, s in enumerate(self.sites)}
        links, h, v = [], {}, {}
        for x, y in self.sites:
            if x + 1 < lx or periodic:
                h[x, y] = len(links)
                links.append((index[x, y], index[(x + 1) % lx, y]))
            if y + 1 < ly or periodic:
                v[x, y] = len(links)
                links.append((index[x, y], index[x, (y + 1) % ly]))
        self.links = links
        self.plaquettes = []
        for x, y in self.sites:
            if (x + 1 < lx or periodic) and (y + 1 < ly or periodic):
                edges = (h[x, y], v[x, y], h[x, (y + 1) % ly], v[(x + 1) % lx, y])
                self.plaquettes.append(sum(1 << e for e in edges))
        self.stars = [sum(1 << k for k, l in enumerate(links) if i in l)
                      for i in range(len(self.sites))]
        self.degree = [bin(m).count("1") for m in self.stars]


def walsh(v):
    """Normalised Walsh-Hadamard transform (an orthogonal involution)."""
    v = np.array(v, dtype=float)
    n = v.size
    h = 1
    while h < n:
        w = v.reshape(-1, 2 * h)
        a = w[:, :h].copy()
        w[:, :h] += w[:, h:]
        a -= w[:, h:]
        w[:, h:] = a
        h *= 2
    v /= np.sqrt(n)
    return v


def parity(idx, mask):
    return np.bitwise_count(idx & mask) & 1


def transfer(grid, beta, b, charge=None):
    """Return the diagonal half weight and the diagonal Walsh kernel.

    T = half * walsh(kernel * walsh(half * psi)).  charge is None for the vacuum, or the
    site index of the static charge."""
    n = len(grid.links)
    idx = np.arange(1 << n, dtype=np.int64)
    energy = b * (n - 2.0 * np.bitwise_count(idx))
    for p in grid.plaquettes:
        energy += beta * (1.0 - 2.0 * parity(idx, p))
    half = np.exp(0.5 * energy)
    odd = np.zeros(idx.size, dtype=np.int64)
    for i, star in enumerate(grid.stars):
        bit = parity(idx, star).astype(np.int64)
        if i == charge:
            bit = bit ^ 1
        odd += bit
    kappa = np.tanh(b)
    kernel = np.tanh(beta) ** np.bitwise_count(idx) * kappa ** odd
    return half, kernel


def top_eigenvalues(grid, beta, b, charge=None, k=12):
    half, kernel = transfer(grid, beta, b, charge)
    n = half.size
    if n <= 256:
        hmat = np.array([walsh(e) for e in np.eye(n)])
        mat = (half[:, None] * (hmat @ (kernel[:, None] * hmat))) * half[None, :]
        vals = np.linalg.eigvalsh(0.5 * (mat + mat.T))
        return vals[::-1][:k]
    op = LinearOperator((n, n), matvec=lambda p: half * walsh(kernel * walsh(half * np.ravel(p))),
                        dtype=float)
    vals = eigsh(op, k=k, which="LA", tol=1e-13, ncv=max(3 * k, 40),
                 v0=half / np.linalg.norm(half), return_eigenvectors=False)
    return np.sort(vals)[::-1]


def charged_levels(grid, beta, b, origin, k=None):
    """Energies of the charged sector above the vacuum, with -log(kappa) removed."""
    k = k or len(grid.sites)
    vac = top_eigenvalues(grid, beta, b, None, k=1)[0]
    q = top_eigenvalues(grid, beta, b, origin, k=k)
    return -np.log(q / vac) + np.log(np.tanh(b))


def connected_cuts(grid):
    """All cuts of the grid whose dual plaquette set is connected: (side, set of links).

    A set S of sites gives the time plaquettes over the links leaving S.  It is one
    polymer when those links hang together through common spatial plaquettes."""
    m = len(grid.sites)
    found = {}
    for s in range(1, 1 << m):
        cut = 0
        for k, (i, j) in enumerate(grid.links):
            if ((s >> i) ^ (s >> j)) & 1:
                cut |= 1 << k
        if not cut or cut in found:
            continue
        reached = cut & -cut
        while True:
            grown = reached
            for p in grid.plaquettes:
                if reached & p:
                    grown |= cut & p
            if grown == reached:
                break
            reached = grown
        if reached == cut:
            found[cut] = s
    return [(s, cut) for cut, s in found.items()]


def dressing(grid, beta, origin):
    """Leading potential felt by the dynamical charge at each site: twice the total weight
    exp(-2 beta |cut|) of the connected cuts separating it from the static charge."""
    pot = np.zeros(len(grid.sites))
    for s, cut in connected_cuts(grid):
        weight = 2.0 * np.exp(-2.0 * beta * bin(cut).count("1"))
        for c in range(len(grid.sites)):
            if ((s >> c) ^ (s >> origin)) & 1:
                pot[c] += weight
    return pot


def one_particle(grid, pot, kappa):
    m = len(grid.sites)
    h = np.diag(np.asarray(pot, dtype=float))
    for i, j in grid.links:
        h[i, j] -= kappa
        h[j, i] -= kappa
    return np.linalg.eigh(h)


def brute_kernel(grid, beta, b, u, charge=None):
    """Sum over the time-like variables directly, for checking the Walsh formula."""
    m = len(grid.sites)
    total = 0.0
    for t in range(1 << m):
        tau = [1 - 2 * ((t >> i) & 1) for i in range(m)]
        e = b * sum(tau)
        for k, (i, j) in enumerate(grid.links):
            e += beta * (1 - 2 * ((u >> k) & 1)) * tau[i] * tau[j]
        total += np.exp(e) * (tau[charge] if charge is not None else 1)
    return total
