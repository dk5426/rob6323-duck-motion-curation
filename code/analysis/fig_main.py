"""Fig. 2: Experiment 2, (a) steps to 0.9 coverage per method, (b) coverage after the selection. usage: fig_main.py out.pdf"""
from style import *
O = json.load(open(D + "experiment2.json"))["seeds"]; S = ["1", "2", "3"]; T = json.load(open(D + "threshold.json"))["p324"]; TC = {s: T[s]["cov"] for s in S}
ARMS = [("perfect", "Oracle", K, (0, (4, 1.5))), ("within_policy", "Ours, keep 84", BLUE, "-"), ("thr", "Ours, threshold", SKY, "-"),
        ("within_zero", "Open-loop", PURPLE, "-"), ("everything", "Full library", VERM, "-"), ("random", "Random", GRAY, "-"), ("raw_policy", "Raw error", GREEN, "-")]
def n90(a): return [T[s]["n90"] for s in S] if a == "thr" else [O[s][a]["steps09"] for s in S]
def cov(a):
    k = sorted(set(map(int, TC["1"])) if a == "thr" else set.intersection(*[set(map(int, O[s][a]["cov"])) for s in S]) - {14417920})
    Y = np.array([[O[s]["everything"]["cov"]["14417920"]] + [(TC[s] if a == "thr" else O[s][a]["cov"])[str(x)] for x in k] for s in S]) * 100
    return np.r_[SEL, np.array(k) / 1e6], Y
fig, (a, b) = plt.subplots(1, 2, figsize=(7.16, 2.45), gridspec_kw=dict(width_ratios=[1, 1], wspace=.38))
steps_bars(a, [(lab, n90(arm), {"within_policy": BLUE, "thr": SKY}.get(arm)) for arm, lab, c, ls in ARMS]); a.set_title("(a)", loc="left")
for arm, lab, c, ls in ARMS:
    X, Y = cov(arm); b.fill_between(X, Y.min(0), Y.max(0), color=c, alpha=.15, lw=0); b.plot(X, Y.mean(0), color=c, ls=ls, lw=1.5 if arm in ("within_policy", "thr") else 1.1, label=lab)
b.axhline(90, color=K, lw=.5, ls=(0, (2, 2))); b.set_xlim(SEL, END); b.set_ylim(30, 102); b.set_xticks([20, 30, 40, 50, 60])
b.set_xlabel("training steps (millions)"); b.set_ylabel("coverage (%)"); b.set_title("(b)", loc="left"); b.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), borderaxespad=0)
save(fig, sys.argv[1])
