"""Writes the two figures of the section on magnetic charges into ../figs.  Standard library only."""
import io
import math
import os

FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")


def write(name, lines):
    with io.open(os.path.join(FIGS, name), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


body = ["\\begin{tikzpicture}[x={(1cm,0cm)},y={(0.55cm,0.38cm)},z={(0cm,1cm)},scale=1.3,line cap=round]"]
for level in range(4):
    z = level + 0.5
    body.append("\\draw[orange!80!black,fill=orange!35,fill opacity=0.5] (0,0,%.1f)--(1,0,%.1f)--(1,1,%.1f)--(0,1,%.1f)"
                "--cycle;" % (z, z, z, z))
for x in (0, 1):
    for y in (0, 1):
        body.append("\\draw[gray!50] (%d,%d,0)--(%d,%d,4);" % (x, y, x, y))
body.append("\\draw[red!80!black,line width=1.6pt] (0.5,0.5,0)--(0.5,0.5,4);")
for end in (0, 4):
    body.append("\\fill[red!80!black] (0.5,0.5,%d) circle (1.8pt);" % end)
body.append("\\node[anchor=west] at (1.4,1,3.5) {dual path $P_n$};")
body.append("\\node[anchor=west] at (1.4,1,1.5) {pierced plaquettes: $\\theta_{\\partial p}\\to\\theta_{\\partial p}+t$};")
body.append("\\end{tikzpicture}")
write("dualstring.tex", body)

scale = 1 - math.cos(2 * math.pi / 5)


def points(f):
    return " ".join("(%.3f,%.4f)" % (b, f(b)) for b in [1 + 0.25 * i for i in range(33)])


write("tworegions.tex", [
    "\\begin{tikzpicture}",
    "\\begin{axis}[width=0.82\\textwidth,height=0.48\\textwidth,xlabel={$\\beta$},ylabel={$\\ln\\kappa$},xmin=1,xmax=9,"
    "ymin=-22,ymax=3,legend style={font=\\small,at={(0.98,0.5)},anchor=east}]",
    "\\addplot[thick,blue] coordinates {%s};" % points(lambda b: -4 * b * scale),
    "\\addlegendentry{$\\kappa=e^{-4\\beta_N}$}",
    "\\addplot[thick,red] coordinates {%s};" % points(lambda b: -b * scale / 4),
    "\\addlegendentry{$\\kappa=e^{-\\beta_N/4}$}",
    "\\node[font=\\small] at (axis cs:3,-16) {electric charge bound (below blue)};",
    "\\node[font=\\small] at (axis cs:4.5,1.3) {magnetic charge bound (above red)};",
    "\\node[font=\\small] at (axis cs:3.4,-5) {not decided here};",
    "\\end{axis}",
    "\\end{tikzpicture}"])
