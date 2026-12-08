#!/usr/bin/env python3
"""Génère les diagrammes en araignée (notes de 1 à 5) à partir des CSV de data/.

Usage (depuis la racine du dépôt) :
    python3 scripts/radar.py

Pour ajouter un diagramme : créer data/scores-xxx.csv (colonnes option,critere,score)
puis ajouter une ligne dans JOBS. Dépendance : pip install matplotlib
"""
import csv
import math
import textwrap
from collections import OrderedDict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# (fichier de notes, titre, fichier de sortie sans extension)
JOBS = [
    ("data/scores-scenarios.csv", "Choix du scénario : notes sur 5", "docs/images/radar-scenarios"),
    ("data/scores-plans.csv", "Choix du plan : notes sur 5", "docs/images/radar-plans"),
]

# Palette catégorielle validée (3 premiers slots), repères visuels distincts
COLORS = ["#257de0", "#f47230", "#00b894"]
MARKERS = ["o", "s", "^"]
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SURFACE = "#ffffff"
MAX_SCORE = 5

plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]


def load(path):
    data = OrderedDict()
    criteres = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            data.setdefault(row["option"], OrderedDict())[row["critere"]] = float(row["score"])
            if row["critere"] not in criteres:
                criteres.append(row["critere"])
    return criteres, data


def polygon(ax, radius, n):
    angles = [2 * math.pi * i / n for i in range(n)] + [0]
    ax.plot(angles, [radius] * (n + 1), color=GRID if radius < MAX_SCORE else AXIS, lw=1, zorder=1)


def draw(csv_path, title, out_base):
    criteres, data = load(ROOT / csv_path)
    n = len(criteres)
    angles = [2 * math.pi * i / n for i in range(n)]

    fig = plt.figure(figsize=(8.6, 8.0), facecolor=SURFACE)
    ax = fig.add_axes([0.22, 0.22, 0.56, 0.6], projection="polar", facecolor=SURFACE)
    ax.set_theta_offset(math.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, MAX_SCORE)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines["polar"].set_visible(False)
    ax.grid(False)

    # Grille polygonale discrète + rayons
    for r in range(1, MAX_SCORE + 1):
        polygon(ax, r, n)
    for a in angles:
        ax.plot([a, a], [0, MAX_SCORE], color=GRID, lw=1, zorder=1)
    for r in range(1, MAX_SCORE + 1):
        ax.text(math.radians(4), r - 0.05, str(r), color=INK_2, fontsize=9, ha="left", va="top", zorder=5)

    # Libellés des axes
    for a, label in zip(angles, criteres):
        deg = math.degrees(a) % 360
        ha = "center" if deg in (0, 180) else ("left" if deg < 180 else "right")
        va = "bottom" if deg == 0 else ("top" if deg == 180 else "center")
        ax.text(a, MAX_SCORE + 0.4, "\n".join(textwrap.wrap(label, 16)), color=INK, fontsize=11,
                ha=ha, va=va, clip_on=False)

    # Séries : contour 2 px, remplissage léger, marqueurs 8 px avec anneau de la couleur du fond
    for i, (option, values) in enumerate(data.items()):
        vals = [values[c] for c in criteres]
        ang = angles + [angles[0]]
        val = vals + [vals[0]]
        color = COLORS[i % len(COLORS)]
        ax.fill(ang, val, color=color, alpha=0.10, zorder=2)
        ax.plot(ang, val, color=color, lw=2, zorder=3, clip_on=False)
        ax.plot(angles, vals, linestyle="none", marker=MARKERS[i % len(MARKERS)], markersize=9,
                markerfacecolor=color, markeredgecolor=SURFACE, markeredgewidth=2, zorder=4, clip_on=False,
                label=f"{option}  (total {int(sum(vals))}/{n * MAX_SCORE})")

    fig.text(0.5, 0.955, title, ha="center", va="center", fontsize=15, color=INK, fontweight="bold")
    leg = fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=1, frameon=False,
                     fontsize=11, bbox_to_anchor=(0.5, 0.03), labelcolor=INK, handlelength=1.8)
    for line in leg.get_lines():
        line.set_linewidth(2)

    for ext in ("png", "svg"):
        out = ROOT / f"{out_base}.{ext}"
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=160, facecolor=SURFACE)
        print("écrit :", out.relative_to(ROOT))
    plt.close(fig)


if __name__ == "__main__":
    for job in JOBS:
        draw(*job)
