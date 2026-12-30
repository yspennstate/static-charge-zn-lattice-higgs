"""Writes one TikZ picture per figure to ../figs, from the data in ../data."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
FIGS = os.path.join(HERE, "..", "figs")

BOX = r"x={(1cm,0cm)}, y={(0.46cm,0.30cm)}, z={(0cm,1cm)}, line cap=round, line join=round"
STATIC = "very thick, red!75!black"
LOOP = "very thick, blue!70!black"
OTHER = "very thick, green!45!black"
GRID = "gray!35, thin"


def load(name):
    with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def write(name, body, options=BOX):
    with open(os.path.join(FIGS, name + ".tex"), "w", encoding="utf-8") as fh:
        fh.write("\\begin{tikzpicture}[%s]\n%s\n\\end{tikzpicture}\n" % (options, "\n".join(body)))


def c(p):
    return "(" + ",".join("%.3f" % v for v in p) + ")"


def path(points, style):
    return "\\draw[%s] %s;" % (style, " -- ".join(c(p) for p in points))


def quad_fill(points, style="fill=orange!45, opacity=0.6, draw=orange!80!black"):
    return "\\path[%s] %s -- cycle;" % (style, " -- ".join(c(p) for p in points))


def label(p, text, opts="right"):
    return "\\node[%s] at %s {%s};" % (opts, c(p), text)


def lattice(nx, ny, nt):
    out = []
    for y in range(ny):
        for t in range(nt):
            out.append(path([(0, y, t), (nx - 1, y, t)], GRID))
    for x in range(nx):
        for t in range(nt):
            out.append(path([(x, 0, t), (x, ny - 1, t)], GRID))
    for x in range(nx):
        for y in range(ny):
            out.append(path([(x, y, 0), (x, y, nt - 1)], GRID))
    return out


def dot(p, colour="black", r="1.6pt"):
    return "\\fill[%s] %s circle (%s);" % (colour, c(p), r)


def time_arrow(x, y=0.0):
    return "\\draw[->, gray] %s -- %s node[above,text=black]{time};" % (c((x, y, 0)), c((x, y, 1.2)))


# vortex = the four faces dual to one time link: a small square around it at half height
def vortex(x, y, t, radius=0.5, style="draw=orange!85!black, very thick, fill=orange!25, fill opacity=0.45"):
    r = radius
    pts = [(x - r, y - r, t + .5), (x + r, y - r, t + .5), (x + r, y + r, t + .5), (x - r, y + r, t + .5)]
    return quad_fill(pts, style)


def schematic_figures():
    body = lattice(3, 2, 3)
    body += [quad_fill([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
             path([(1, 0, 1), (2, 0, 1)], LOOP), dot((1, 0, 1)), dot((2, 0, 1)),
             label((1.5, 0, 1), "$s_l$", "above"),
             label((0, 0, 0.5), "$s_{\\partial p}$", "left"),
             time_arrow(3.0)]
    write("f01", body, BOX + ", scale=1.5")

    body = lattice(3, 2, 5)
    body += [path([(1, 0, 0), (1, 0, 4)], STATIC), dot((1, 0, 0), "red!75!black"), dot((1, 0, 4), "red!75!black"),
             label((1, 0, 2), "$P_n$", "left"), label((1, 0, 0), "$(0,0)$", "below"),
             label((1, 0, 4), "$(0,n)$", "above"), time_arrow(3.0)]
    write("f02", body)

    walk = [(1, 0, 0), (2, 0, 0), (2, 0, 1), (2, 0, 2), (3, 0, 2), (3, 0, 3), (2, 0, 3), (1, 0, 3), (1, 0, 4)]
    body = lattice(4, 2, 5)
    body += [path([(1, 0, 0), (1, 0, 4)], STATIC), path(walk, LOOP + ", double=white, double distance=0.6pt"),
             label((3, 0, 2.5), "dynamical charge", "right"), label((1, 0, 1.5), "$P_n$", "left")]
    body += ["\\begin{scope}[shift={(6.2cm,0cm)}]"] + lattice(4, 2, 5)
    body += [path([(1, 0, 0), (2, 0, 0), (2, 0, 2), (3, 0, 2), (3, 0, 3), (1, 0, 3), (1, 0, 0)], LOOP),
             path([(1, 0, 3), (1, 0, 4)], "very thick, dashed, gray"),
             label((2.3, 0, 1), "$C$", "right"), "\\end{scope}"]
    write("f03", body)

    body = lattice(5, 2, 5)
    body += [path([(0, 0, 0), (0, 0, 4)], "very thick, red!75!black, dashed"),
             path([(0, 0, 0), (1, 0, 0), (1, 0, 3), (0, 0, 3), (0, 0, 0)], LOOP),
             path([(3, 0, 1), (4, 0, 1), (4, 0, 3), (3, 0, 3), (3, 0, 1)], OTHER),
             label((1, 0, 1.5), "$\\gamma_1$"), label((4, 0, 2), "$\\gamma_2$")]
    write("f04", body)

    shapes = [("$\nu=2$", [(0, 0, 0), (1, 0, 0), (1, 0, 3), (0, 0, 3), (0, 0, 0)]),
              ("$\nu=4$", [(0, 0, 0), (1, 0, 0), (1, 0, 1), (2, 0, 1), (2, 0, 2), (1, 0, 2), (1, 0, 3), (0, 0, 3), (0, 0, 0)]),
              ("$\nu=4$", [(0, 0, 0), (2, 0, 0), (2, 0, 3), (0, 0, 3), (0, 0, 0)])]
    body = []
    for i, (name, pts) in enumerate(shapes):
        body += ["\\begin{scope}[shift={(%.1fcm,0cm)}]" % (3.9 * i)] + lattice(3, 2, 4)
        body += [path([(0, 0, 0), (0, 0, 3)], "very thick, red!75!black, dashed"), path(pts, LOOP),
                 label((1, 0, -0.45), name, "anchor=center"), "\\end{scope}"]
    write("f05", body)

    body = lattice(4, 2, 4)
    loop = [(0, 0, 0), (2, 0, 0), (2, 0, 3), (1, 0, 3), (1, 0, 2), (0, 0, 2), (0, 0, 0)]
    body += [path(loop, LOOP),
             quad_fill([(-.3, -.3, 1.5), (3.3, -.3, 1.5), (3.3, 1.3, 1.5), (-.3, 1.3, 1.5)],
                       "fill=blue!12, fill opacity=0.55, draw=blue!50"),
             dot((0, 0, 1.5), "red!75!black", "2.2pt"), dot((2, 0, 1.5), "red!75!black", "2.2pt"),
             label((3.3, 1.3, 1.5), "cut between times $k$ and $k+1$")]
    write("f06", body)

    body = lattice(3, 3, 3)
    body += [path([(1, 1, 0), (1, 1, 2)], LOOP), vortex(1, 1, 0),
             path([(1, 1, .5), (1, 1, 1)], LOOP), label((1.6, 1.6, .5), "4 plaquettes", "right"),
             label((1, 1, 2), "$\\gamma$", "above")]
    write("f07", body)

    body = lattice(4, 3, 3)
    six = [(0.5, .5, .5), (2.5, .5, .5), (2.5, 1.5, .5), (0.5, 1.5, .5)]
    body += [path([(1, 1, 0), (1, 1, 2)], STATIC), path([(2, 1, 0), (2, 1, 2)], LOOP),
             quad_fill(six, "draw=orange!85!black, very thick, fill=orange!25, fill opacity=0.45"),
             path([(1, 1, .5), (1, 1, 1)], STATIC), path([(2, 1, .5), (2, 1, 1)], LOOP),
             label((2.6, 1.6, .5), "6 plaquettes", "right")]
    write("f08", body)

    body = lattice(5, 2, 5)
    loop = [(0, 0, 0), (4, 0, 0), (4, 0, 4), (0, 0, 4), (0, 0, 0)]
    body += [path(loop, "thick, blue!35")]
    for a, b in [((0, 0, 0), (1, 0, 0)), ((2, 0, 0), (3, 0, 0)), ((4, 0, 1), (4, 0, 2)), ((4, 0, 3), (4, 0, 4)),
                 ((3, 0, 4), (2, 0, 4)), ((1, 0, 4), (0, 0, 4)), ((0, 0, 3), (0, 0, 2))]:
        body.append(path([a, b], "line width=2.6pt, blue!80!black"))
    write("f09", body)


def run_figure():
    before = [(0, 0, 0), (1, 0, 0), (1, 0, 5), (2, 0, 5), (2, 0, 6), (0, 0, 6), (0, 0, 0)]
    after = [(0, 0, 0), (1, 0, 0), (1, 0, 2), (2, 0, 2), (2, 0, 3), (0, 0, 3), (0, 0, 0)]
    body = lattice(3, 2, 7) + [path(before, LOOP)]
    body += ["\\draw[decorate, decoration={brace, amplitude=5pt}] %s -- %s node[midway, left=6pt]{plain run};"
             % (c((-.25, 0, 0.1)), c((-.25, 0, 4.9)))]
    body += ["\\begin{scope}[shift={(6.4cm,0cm)}]"] + lattice(3, 2, 4) + [path(after, LOOP)]
    body += [quad_fill([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], "fill=yellow!50, opacity=0.5"),
             label((2.2, 0, .5), "kept step, with length $\\ell$"), "\\end{scope}"]
    body += ["\\draw[->, very thick] (3.3cm,2cm) -- (4.9cm,2cm);"]
    write("f10", body)


def cluster_figures():
    body = lattice(7, 2, 4)
    body += [path([(0, 0, 0), (2, 0, 0), (2, 0, 3), (0, 0, 3), (0, 0, 0)], LOOP),
             path([(4, 0, 0), (6, 0, 0), (6, 0, 3), (4, 0, 3), (4, 0, 0)], OTHER),
             quad_fill([(1.5, -.5, 1.5), (4.5, -.5, 1.5), (4.5, .5, 1.5), (1.5, .5, 1.5)],
                       "draw=orange!85!black, very thick, fill=orange!30, fill opacity=0.5"),
             label((0, 0, 1.5), "$\\gamma_1$", "left"), label((6, 0, 1.5), "$\\gamma_2$"),
             label((3, 0, 1.5), "$X$", "above=4pt")]
    write("f11", body)

    flat = "line cap=round, line join=round"
    body = []
    for i, text in enumerate(["loops share a site", "a cluster of one links a loop of the other"]):
        body += ["\\begin{scope}[shift={(%.1fcm,0cm)}]" % (6.6 * i),
                 "\\draw[%s] (0,0) rectangle (1.6,2);" % LOOP]
        if i == 0:
            body += ["\\draw[%s] (1.6,1) rectangle (3.0,2.6);" % OTHER, "\\fill (1.6,1) circle (2.4pt);"]
        else:
            body += ["\\draw[%s] (3.2,0) rectangle (4.8,2);" % OTHER,
                     "\\draw[orange!85!black, very thick, fill=orange!30, fill opacity=0.5] (1.3,.8) rectangle (3.5,1.2);"]
        body += ["\\node[below] at (2,-0.2) {%s};" % text, "\\end{scope}"]
    write("f12", body, flat)

    tree = [r"\node[loop] (g0) at (0,0) {$\gamma_0$};", r"\node[cl] (x1) at (-1.8,-1.1) {$X_1$};",
            r"\node[cl] (x2) at (1.8,-1.1) {$X_2$};", r"\node[loop] (g1) at (-2.7,-2.2) {$\gamma_1$};",
            r"\node[loop] (g2) at (-.9,-2.2) {$\gamma_2$};", r"\node[loop] (g3) at (1.8,-2.2) {$\gamma_3$};",
            r"\node[cl] (x3) at (1.8,-3.3) {$X_3$};", r"\node[loop] (g4) at (1.8,-4.4) {$\gamma_4$};"]
    for a, b in [("g0", "x1"), ("g0", "x2"), ("x1", "g1"), ("x1", "g2"), ("x2", "g3"), ("g3", "x3"), ("x3", "g4")]:
        tree.append("\\draw (%s) -- (%s);" % (a, b))
    write("f13", tree, "loop/.style={circle, draw=blue!70!black, very thick}, "
                       "cl/.style={rectangle, draw=orange!85!black, very thick}")


def physics_figures():
    rng = np.random.default_rng(7)
    body = []
    for i, name in enumerate(["charge on the static charge", "charges apart"]):
        body.append("\\begin{scope}[shift={(%.1fcm,0cm)}]" % (6.2 * i))
        body.append("\\draw[gray!35] (0,0) grid (4,4);")
        for x, y in [(1, 1), (3, 3), (.5, 3.2), (3.3, .7), (1.5, 2.6)]:
            body.append("\\draw[orange!80!black, thick] (%.2f,%.2f) circle (3.2pt);" % (x + .2, y + .1))
        if i == 0:
            body += ["\\fill[red!75!black] (2,2) circle (4.5pt);", "\\fill[blue!70!black] (2,2) circle (2.2pt);"]
        else:
            body += ["\\fill[red!75!black] (1,2) circle (4pt);", "\\fill[blue!70!black] (3,2) circle (4pt);",
                     "\\draw[dashed, thick] (1,2) -- (3,2);"]
            for cx in (1, 3):
                body.append("\\draw[orange!85!black, very thick] (%d,2) circle (0.55);" % cx)
        body += ["\\node[below] at (2,-.2) {%s};" % name, "\\end{scope}"]
    write("f14", body, "line cap=round")

    body = ["\\draw[->] (0,0) -- (0,4.4) node[above]{energy};",
            "\\fill[blue!18] (.6,2.1) rectangle (4,4);",
            "\\node at (2.3,3.1) {charges apart (continuum)};",
            "\\draw[very thick, red!75!black] (.6,1.1) -- (4,1.1);",
            "\\node[below] at (2.3,1.05) {bound state};",
            "\\draw[<->] (4.3,1.1) -- (4.3,2.1) node[midway, right]{binding energy};"]
    write("f15", body, "line cap=round")

    body = ["\\draw[->] (0,0) -- (7,0) node[right]{$\\beta$};", "\\draw[->] (0,0) -- (0,4) node[above]{$\\kappa$};",
            "\\fill[red!22] (2.2,0) -- plot[domain=2.2:6.6, samples=40] (\\x, {3.4*exp(-0.75*(\\x-2.2))}) -- (6.6,0) -- cycle;",
            "\\draw[red!75!black, very thick] plot[domain=2.2:6.6, samples=40] (\\x, {3.4*exp(-0.75*(\\x-2.2))});",
            "\\draw[dashed, very thick] plot[domain=2.2:6.6, samples=40] (\\x, {3.6*exp(-0.34*(\\x-2.2))});",
            "\\draw[dotted] (2.2,0) -- (2.2,3.9) node[above]{$\\beta_0$};",
            "\\node[align=center] at (8.0,.6) {shaded: proved, $\\kappa\\le c_0e^{-8\\beta}$};",
            "\\node[align=left] at (7.4,2.6) {dashed: the particle picture\\\\suggests a bound state\\\\above the shaded region too};"]
    write("f16", body, "line cap=round")

    body = []
    for x in range(-3, 4):
        for y in range(-3, 4):
            fill = "white" if (x, y) == (0, 0) else "blue!30"
            body.append("\\node[draw=gray, fill=%s, minimum size=7mm, inner sep=0] at (%.2f,%.2f) {\\scriptsize $%s$};"
                        % (fill, .72 * x, .72 * y, "0" if (x, y) == (0, 0) else "U"))
    write("f17", body, "line cap=round")


def cut_figures():
    cuts = load("cuts")
    sites, links = cuts["sites"], cuts["links"]
    chosen = []
    for side, mask in cuts["cuts"]:
        separated = ((side >> 1) ^ (side >> 4)) & 1
        if separated and bin(mask).count("1") == 3:
            chosen.append((side, mask))
    body = []
    for n, (side, mask) in enumerate(chosen):
        inside = [i for i in range(9) if ((side >> i) & 1) != ((side >> 4) & 1)]
        body.append("\\begin{scope}[shift={(%.1fcm,0cm)}]" % (3.3 * n))
        for k, (i, j) in enumerate(links):
            style = "very thick, orange!90!black, densely dashed" if (mask >> k) & 1 else "gray!45"
            body.append("\\draw[%s] (%d,%d) -- (%d,%d);" % (style, *sites[i], *sites[j]))
        for i, (x, y) in enumerate(sites):
            colour = "red!75!black" if i == 4 else ("blue!70!black" if i == 1 else "gray!70")
            body.append("\\fill[%s] (%d,%d) circle (%s);" % (colour, x, y, "3.4pt" if i in (1, 4) else "2pt"))
            if i in inside:
                body.append("\\draw[blue!50] (%d,%d) circle (6pt);" % (x, y))
        body.append("\\end{scope}")
    write("f18", body, "line cap=round")

    pot = cuts["potential"]["1.5"]
    top = max(pot)
    body = []
    for i, (x, y) in enumerate(sites):
        shade = int(round(70 * pot[i] / top))
        body.append("\\node[draw=gray, fill=red!%d, minimum width=20mm, minimum height=11mm] at (%.1f,%.1f) {\\small $%.2f$};"
                    % (shade, 2.15 * x, 1.25 * y, 1000 * pot[i]))
    write("f19", body, "line cap=round")
    return len(chosen)


def axis(name, options, plots):
    body = ["\\begin{axis}[width=10.5cm, height=6.4cm, tick label style={font=\\small}, "
            "legend style={font=\\small, draw=none, fill=none}, %s]" % options]
    body += plots + ["\\end{axis}"]
    write(name, body, "")


def coords(xs, ys):
    return " ".join("(%.6g,%.8g)" % (x, y) for x, y in zip(xs, ys))


def plot(xs, ys, style, legend=None):
    text = "\\addplot[%s] coordinates {%s};" % (style, coords(xs, ys))
    if legend:
        text += " \\addlegendentry{%s}" % legend
    return text


def data_figures():
    rows = load("vs_beta")
    betas = [r["beta"] for r in rows]
    plots = []
    for n, colour in [(1, "blue!70!black"), (3, "green!45!black"), (5, "orange!90!black"), (8, "red!75!black")]:
        plots.append(plot(betas, [r["exact"][n] - r["exact"][0] for r in rows], "only marks, mark=*, " + colour,
                          "exact, level %d" % n))
        plots.append(plot(betas, [r["model"][n] - r["model"][0] for r in rows], "thick, forget plot, " + colour))
    axis("f20", "ymode=log, xlabel={$\\beta$}, ylabel={$E_n-E_0$}, legend pos=north east", plots)

    err = [max(abs(a - b) for a, b in zip(r["exact"], r["model"])) for r in rows]
    guide = [err[2] * math.exp(-6 * (b - betas[2])) for b in betas]
    axis("f21", "ymode=log, xlabel={$\\beta$}, ylabel={largest $|E^{\\rm exact}_n-E^{\\rm model}_n|$}, "
                "legend pos=north east",
         [plot(betas, err, "thick, mark=*, blue!70!black", "computed"),
          plot(betas[:7], guide[:7], "dashed, black", "$e^{-6\\beta}$")])

    rows = load("vs_kappa")
    ks = [1000 * r["kappa"] for r in rows]
    plots = []
    for n in range(9):
        plots.append(plot(ks, [1000 * r["model"][n] for r in rows], "thick, blue!70!black"))
        plots.append(plot(ks, [1000 * r["exact"][n] for r in rows], "only marks, mark=o, mark size=1.6pt, red!75!black"))
    axis("f22", "xlabel={$10^3\\kappa$}, ylabel={$10^3 E_n$}", plots)

    rows = load("wide")
    plots = []
    for r, mark in zip(rows, ["*", "square*", "triangle*"]):
        plots.append(plot([1000 * v for v in r["model"]], [1000 * v for v in r["exact"]],
                          "only marks, mark=%s" % mark, "$\\beta=%.1f$" % r["beta"]))
    vals = [1000 * v for r in rows for v in r["model"]]
    plots.append(plot([min(vals), max(vals)], [min(vals), max(vals)], "gray, dashed"))
    axis("f23", "xlabel={$10^3 E_n$, one particle}, ylabel={$10^3 E_n$, exact}, legend pos=north west", plots)

    d = load("binding2d")
    axis("f24", "ymode=log, xlabel={$\\kappa/U$}, ylabel={binding energy $/\\kappa$}, legend pos=north east",
         [plot(d["ratio"], d["eps"], "very thick, blue!70!black", "exact"),
          plot(d["ratio"][12:], [32 * math.exp(-4 * math.pi * r) for r in d["ratio"][12:]],
               "dashed, very thick, red!75!black", "$32\\,e^{-4\\pi\\kappa/U}$")])

    d3 = load("binding3d")
    axis("f25", "xlabel={$\\kappa/U$}, ylabel={binding energy $/\\kappa$}, restrict y to domain=0:6, ymin=0, ymax=6, "
                "xmin=0, xmax=0.33",
         [plot(d3["ratio"], d3["eps"], "very thick, blue!70!black"),
          "\\draw[dashed] (axis cs:%.5f,0) -- (axis cs:%.5f,6) node[pos=.75, left]{$\\kappa/U=%.4f$};"
          % (d3["g0"], d3["g0"], d3["g0"])])

    p = load("profile")
    plots = []
    for key, colour in zip(sorted(p), ["red!75!black", "orange!90!black", "blue!70!black"]):
        ys = [abs(v) for v in p[key]["axis"][:31]]
        plots.append(plot(range(31), ys, "thick, mark=*, mark size=1.2pt, " + colour, "$\\kappa/U=%s$" % key))
    axis("f26", "ymode=log, ymin=1e-9, xlabel={distance from the static charge}, ylabel={amplitude}, "
                "legend pos=north east", plots)

    s = load("string")
    t = s["t"][1:]
    free = s["free"][1:]
    plots = [plot(t, free, "very thick, black", "$U=0$")]
    for key, colour in [("0.2", "red!75!black"), ("0.4", "blue!70!black")]:
        eps = p[key]["eps"]
        ys = [v * math.exp(-eps * tt) for v, tt in zip(s[key][1:], t)]
        plots.append(plot(t, ys, "very thick, " + colour, "$\\kappa/U=%s$" % key))
        plots.append(plot([t[0], t[-1]], [p[key]["origin_weight"]] * 2, "dashed, forget plot, " + colour))
    axis("f27", "xmode=log, ymode=log, xlabel={$\\kappa n$}, ylabel={$G(n)/\\lambda^n$}, legend pos=south west", plots)


def experiment_figures():
    body = []
    for x in range(5):
        for y in range(5):
            if x < 4:
                body.append("\\draw[gray!50] (%d,%d) -- (%d,%d);" % (x, y, x + 1, y))
                body.append("\\fill[black!65] (%.1f,%d) circle (2pt);" % (x + .5, y))
            if y < 4:
                body.append("\\draw[gray!50] (%d,%d) -- (%d,%d);" % (x, y, x, y + 1))
                body.append("\\fill[black!65] (%d,%.1f) circle (2pt);" % (x, y + .5))
    body += ["\\fill[red!75!black] (2,2) circle (5pt);",
             "\\node[right, align=left] at (4.5,3.3) {qubits on links: gauge field};",
             "\\node[right, align=left] at (4.5,2.0) {static charge: one vertex term\\\\held with the opposite sign};",
             "\\node[right, align=left] at (4.5,0.7) {probe: weak periodic drive on the\\\\links at that vertex};"]
    write("f28", body, "line cap=round")

    n = 1024
    k = 2 * np.pi * np.arange(n) / n
    band = 2 * np.cos(k)[:, None] + 2 * np.cos(k)[None, :]
    u = 2.5
    ws = np.linspace(u - 4 - 1.2, u + 4.3, 240)
    eta = 0.06
    ys = []
    for w in ws:
        g0 = np.mean(1.0 / (w + 1j * eta - u + band[::4, ::4]))
        ys.append(float(-(g0 / (1 + u * g0)).imag / np.pi))
    axis("f29", "xlabel={frequency $/\\kappa$}, ylabel={response}, ymin=0",
         [plot(ws, ys, "very thick, blue!70!black"),
          "\\draw[dashed] (axis cs:%.3f,0) -- (axis cs:%.3f,%.3f) node[pos=.8, right]{continuum edge};"
          % (u - 4, u - 4, max(ys))])


if __name__ == "__main__":
    os.makedirs(FIGS, exist_ok=True)
    schematic_figures()
    run_figure()
    cluster_figures()
    physics_figures()
    print("cuts of size 3 separating an edge site from the centre:", cut_figures())
    data_figures()
    experiment_figures()
    print("figures written:", len([f for f in os.listdir(FIGS) if f.endswith(".tex")]))
