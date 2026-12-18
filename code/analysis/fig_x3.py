"""Fig. 4 (one column): Experiment 3, steps to 0.9 coverage, same methods and order as Table III. usage: fig_x3.py out.pdf"""
from style import *
O = json.load(open(D + "experiment3.json"))
def v(a): return [O[s][a]["n90"] for s in sorted(O) if a in O[s] and O[s][a]["points"] >= 9]
R = [("Oracle", "perfect", None), ("Ours, keep 84", "within_v5", BLUE), ("Ours, threshold", "thr_v5", SKY), ("Physics, ranked in type", "phys_within", None),
     ("Physics, calibrated", "phys_cal", None), ("Physics, strict", "phys_strict", None), ("Full library", "everything", None), ("Random", "random", None), ("Raw error", "raw_v5", None)]
fig, a = plt.subplots(figsize=(3.4, 2.15)); steps_bars(a, [(lab, v(arm), col) for lab, arm, col in R]); save(fig, sys.argv[1])
