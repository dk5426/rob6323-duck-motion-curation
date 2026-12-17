"""Shared paper style for the final report figures: Times (IEEE body font), black axes, inward ticks, Okabe-Ito colours, legends, no in-plot notes."""
import json, sys, os, numpy as np, matplotlib; matplotlib.use("pdf"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIX Two Text"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.2,
    "axes.linewidth": .6, "xtick.major.width": .6, "ytick.major.width": .6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True, "lines.linewidth": 1.2,
    "legend.frameon": True, "legend.framealpha": 1, "legend.edgecolor": "#888", "legend.fancybox": False, "legend.borderpad": .35,
    "legend.handlelength": 1.8, "pdf.fonttype": 42, "savefig.dpi": 300})
D = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "results") + "/"
K, BLUE, SKY, ORANGE, GREEN, VERM, PURPLE, GRAY = "#000000", "#0072B2", "#56B4E9", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#8c8c8c"
END = 64.88064; SEL = 14.41792
def save(fig, path): fig.savefig(path, bbox_inches="tight", pad_inches=.02)
def steps_bars(ax, rows, xmax=70, key=True):
    """rows: (label, [n90 per seed or None], colour or None). Bar = mean (only if every seed reaches 0.9), whiskers = min-max, dots = seeds,
    x = a seed that never reaches 0.9 within 64.9M steps (dotted line), hatched bar = no seed reaches it."""
    from matplotlib.patches import Patch; from matplotlib.lines import Line2D
    n = len(rows)
    for i, (lab, v, col) in enumerate(rows):
        y = n - 1 - i; ok = [x for x in v if x is not None]; miss = len(v) - len(ok)
        if ok and not miss:
            ax.barh(y, np.mean(ok), height=.62, color=col or "#d9d9d9", edgecolor=K, lw=.5, zorder=2)
            ax.errorbar(np.mean(ok), y, xerr=[[np.mean(ok) - min(ok)], [max(ok) - np.mean(ok)]], fmt="none", ecolor=K, elinewidth=.6, capsize=1.8, capthick=.6, zorder=3)
        if not ok: ax.barh(y, END, height=.62, color="white", edgecolor="#9a9a9a", hatch="////", lw=.5, zorder=2)
        for j, x in enumerate(ok): ax.plot(x, y + (j - (len(v) - 1) / 2) * .1, "o", ms=1.9, color=K, zorder=4)
        if ok:
            for j in range(miss): ax.plot(END, y + (len(ok) + j - (len(v) - 1) / 2) * .1, "x", ms=3.2, mew=.8, color=K, zorder=4)
    ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in rows][::-1]); ax.set_ylim(-.6, n - .4); ax.set_xlim(0, xmax)
    ax.axvline(END, color=K, lw=.5, ls=(0, (2, 2)), zorder=1); ax.tick_params(axis="y", length=0, which="both", right=False)
    ax.set_xlabel("training steps to 0.9 coverage (millions)")
    if key:
        h = [Line2D([], [], marker="o", ms=2.2, color=K, ls="none"), Line2D([], [], marker="x", ms=3.2, mew=.8, color=K, ls="none"), Patch(facecolor="white", edgecolor="#9a9a9a", hatch="////", lw=.5)]
        ax.legend(h, ["one seed", "seed not at 0.9 by 64.9M", "no seed at 0.9 by 64.9M"], loc="upper center", bbox_to_anchor=(.42, -.2), ncol=3, frameon=False, fontsize=6.5, handlelength=1.2, handletextpad=.3, columnspacing=.8, borderaxespad=0)
