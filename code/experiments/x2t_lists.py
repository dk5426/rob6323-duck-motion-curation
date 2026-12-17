"""Threshold selections for Experiment 2 (324 infeasible) and the contamination levels (84, 162, 632), seeds 1-3."""
import json, os
from selection import threshold
R = os.environ["OPENDUCK_ROOT"] + "/"; D = R + "diag/x2/"
LIB = {"p324": "clips_x1b2", "r84": "clips_x1b2", "r162": "clips_x1b2", "r632": "clips_x1b4"}
def scores(lib, sd):
    f = f"V_s{sd}_14417920.json" if lib == "p324" else f"V_{lib}_14417920.json" if sd == 1 else f"V_{lib}_s{sd}_14417920.json"
    return {i: c["score"] for i, c in json.load(open(D + f))["clips"].items()}
for lib, ln in LIB.items():
    L = R + f"open-duck-curation/data/{ln}/"; typ = {c["id"]: c["category"] for c in json.load(open(L + "manifest.json"))["clips"]}
    A = set(json.load(open(L + "A.json"))); ids = json.load(open(L + "V.json" if lib == "p324" else D + f"{lib}_train.json"))
    for sd in (1, 2, 3):
        keep = threshold(ids, scores(lib, sd), typ); json.dump(keep, open(D + f"t_{lib}_s{sd}_list_thr_policy.json", "w"))
        print(f"{lib} s{sd}: keeps {len(keep)}, feasible {sum(i in A for i in keep)}")
