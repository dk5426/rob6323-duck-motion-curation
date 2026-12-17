"""Experiment 3 selections for one seed from its parent's scores at 14.4M (score_v5). usage: x3_lists.py <seed>"""
import json, os, sys
from selection import fixed_count, threshold, raw_error, random_pick
R = os.environ["OPENDUCK_ROOT"] + "/"; LIB = R + "open-duck-curation/data/clips_x3/"; sd = int(sys.argv[1])
typ = {c["id"]: c["category"] for c in json.load(open(LIB + "manifest.json"))["clips"]}
B = json.load(open(LIB + "B.json")); A = set(json.load(open(LIB + "A.json")))
sc = {i: c["score_v5"] for i, c in json.load(open(R + f"diag/x3/B_s{sd}_14417920.json"))["clips"].items()}
out = {"everything": B, "perfect": [i for i in B if i in A], "random": random_pick(B, sd), "within_v5": fixed_count(B, sc, typ),
       "thr_v5": threshold(B, sc, typ), "raw_v5": raw_error(B, sc),
       **{n: json.load(open(LIB + n + ".json")) for n in ("phys_strict", "phys_cal", "phys_within")}}
for n, v in out.items():
    json.dump(v, open(R + f"diag/x3/s{sd}_list_{n}.json", "w"))
    print(n, len(v), "feasible", sum(i in A for i in v))
