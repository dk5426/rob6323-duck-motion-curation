"""Take-off check: 95th percentile of the base-height error (each rollout's median offset removed), from the parents'
per-frame dumps (EVAL_DUMP=diag/x3/hdump_B_s<seed>.npz eval_clips.py ... on B.json)."""
import json, os, numpy as np
R = os.environ["OPENDUCK_ROOT"] + "/"; L = R + "open-duck-curation/data/clips_x3/"
man = {c["id"]: c for c in json.load(open(L + "manifest.json"))["clips"]}; A = set(json.load(open(L + "A.json")))
for sd in (1, 2, 3):
    d = np.load(R + f"diag/x3/hdump_B_s{sd}.npz"); ids = list(d["ids"]); h95 = {}
    for ci, cid in enumerate(ids):
        p = []
        for r in np.where(d["clips"] == ci)[0]:
            n = int(d["L"][r]); a = d["alive"][:n, r] > 0.5
            if a.sum() < 5: p.append(0.06); continue
            dz = d["z"][:n, r][a] - d["ref_z"][ci, 1:n + 1][a]; p.append(np.percentile(np.abs(dz - np.median(dz)), 95))
        h95[cid] = float(np.mean(p))
    good = [1000 * h95[i] for i in ids if man[i]["category"] == "hop" and i in A]
    take = [1000 * h95[i] for i in ids if i not in A and "takeoff" in i]
    print(f"seed {sd}: feasible hops {min(good):.1f}-{max(good):.1f} mm, take-offs {min(take):.1f}-{max(take):.1f} mm, separated: {max(good) < min(take)}")
