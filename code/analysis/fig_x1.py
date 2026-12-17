"""Fig. 1: mean skill against training steps, libraries A, V and D (mean of two seeds, shaded range). usage: fig_x1.py out.pdf"""
from style import *
T = json.load(open(D + "experiment1.json")); fig, a = plt.subplots(figsize=(3.4, 2.0))
for g, lab, c, ls in (("A", "A: feasible motions", BLUE, "-"), ("V", "V: A + infeasible variations", VERM, "-"), ("D", "D: A + infeasible families", K, (0, (4, 1.5)))):
    k = sorted(set.intersection(*[set(int(v) for v in T[f"x1_{g}_s{s}"] if int(v) <= 1e8) for s in (0, 1)]))
    Y = np.array([[T[f"x1_{g}_s{s}"][str(v)]["mean_skill"] for v in k] for s in (0, 1)]); X = np.array(k) / 1e6
    a.fill_between(X, Y.min(0), Y.max(0), color=c, alpha=.15, lw=0); a.plot(X, Y.mean(0), color=c, ls=ls, label=lab)
a.set_xlim(0, 100); a.set_ylim(.2, .9); a.set_xlabel("training steps (millions)"); a.set_ylabel("mean skill"); a.legend(loc="lower right")
save(fig, sys.argv[1])
