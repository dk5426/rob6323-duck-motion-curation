"""Fig. 3 (one column): skill by motion type at 64.9M steps, mean of three seeds, for every Experiment 2 method. usage: fig_types.py out.pdf"""
from style import *
nice = {"walk_fwd": "Walk forward", "walk_back": "Walk back", "walk_turn": "Walk and turn", "side_step": "Side step", "turn_in_place": "Turn in place", "leg_lift": "Leg lift"}
O = json.load(open(D + "experiment2.json"))["seeds"]; TB = {s: v["by_type"] for s, v in json.load(open(D + "threshold.json"))["p324"].items()}; S = ["1", "2", "3"]
types = sorted(O["1"]["perfect"]["by_type"]["64880640"])
def m(arm, t): return np.mean([(TB[s][t] if arm == "thr" else O[s][arm]["by_type"]["64880640"][t]) for s in S])
M = [("perfect", "Oracle"), ("within_policy", "Ours,\nkeep 84"), ("thr", "Ours,\nthreshold"), ("within_zero", "Open-\nloop"), ("everything", "Full\nlibrary"), ("random", "Random"), ("raw_policy", "Raw\nerror")]
d = sorted(types, key=lambda t: m("everything", t)); Z = np.array([[m(a, t) for a, _ in M] for t in d])
fig, c = plt.subplots(figsize=(3.4, 3.35)); im = c.imshow(Z, cmap="Blues", vmin=0, vmax=1, aspect="auto")
for i in range(Z.shape[0]):
    for j in range(Z.shape[1]): c.text(j, i, f"{Z[i, j]:.2f}", ha="center", va="center", fontsize=6.3, color="white" if Z[i, j] > .62 else K)
c.set_xticks(range(len(M))); c.set_xticklabels([l for _, l in M], fontsize=6.8); c.xaxis.tick_top(); c.set_yticks(range(len(d))); c.set_yticklabels([nice.get(t, t.replace("_", " ").capitalize()) for t in d], fontsize=7)
c.tick_params(length=0, top=False, bottom=False, left=False, right=False, labeltop=True, labelbottom=False)
for sp in c.spines.values(): sp.set_linewidth(.5)
cb = fig.colorbar(im, ax=c, fraction=.04, pad=.02); cb.set_label("skill at 64.9M steps"); cb.ax.tick_params(labelsize=6.5, direction="out", right=True, left=False); cb.outline.set_linewidth(.5)
save(fig, sys.argv[1])
