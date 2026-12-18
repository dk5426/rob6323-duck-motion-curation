"""Table II: Experiment 2 skill by motion type at 64.9M steps (mean of three seeds), locomotion types and means.
usage: table_types.py   (reads results/)"""
import json, os
D = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "results") + "/"
O = json.load(open(D + "experiment2.json"))["seeds"]; T = json.load(open(D + "threshold.json"))["p324"]; S = ["1", "2", "3"]
W = ["walk_fwd", "walk_back", "side_step", "turn_in_place", "walk_turn"]
M = [("Oracle", "perfect"), ("Ours, keep 84", "within_policy"), ("Ours, threshold", "thr"), ("Open-loop", "within_zero"),
     ("Full library", "everything"), ("Random", "random"), ("Raw error", "raw_policy")]
def by(a, s): return T[s]["by_type"] if a == "thr" else O[s][a]["by_type"]["64880640"]
mean = lambda v: sum(v) / len(v)
types = sorted(by("perfect", "1")); other = [t for t in types if t not in W]
print("method          " + " ".join(f"{t[:9]:>9s}" for t in W) + "  locomotion  other")
for lab, a in M:
    v = [mean([by(a, s)[t] for s in S]) for t in W]
    loco = mean([mean([by(a, s)[t] for t in W]) for s in S]); oth = mean([mean([by(a, s)[t] for t in other]) for s in S])
    print(f"{lab:16s}" + " ".join(f"{x:9.2f}" for x in v) + f"  {loco:10.2f}  {oth:5.2f}")
