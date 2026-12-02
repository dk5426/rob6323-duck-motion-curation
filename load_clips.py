"""Minimal loader for the motion libraries in data/.

  python load_clips.py                          summary of data/experiment2
  python load_clips.py data/experiment1         summary of another library
  python load_clips.py data/experiment2 <id>    one motion: type, kind, unavoidable error U, array shapes
"""
import json
import os
import sys
from collections import Counter

import numpy as np


def load(lib="data/experiment2"):
    """Returns (arrays, motions by id, lists). arrays[key][m["index"], :m["length"]] is motion m."""
    arrays = np.load(os.path.join(lib, "library.npz"))
    man = json.load(open(os.path.join(lib, "manifest.json")))
    motions = {c["id"]: c for c in man["clips"]}
    lists = {k: json.load(open(os.path.join(lib, k + ".json"))) for k in ("A", "V", "D", "eval")}
    return arrays, motions, lists


def motion(arrays, m):
    """All arrays of one motion, cut to its length (50 Hz)."""
    return {k: arrays[k][m["index"], : m["length"]] for k in arrays.files if k != "length"}


if __name__ == "__main__":
    lib = sys.argv[1] if len(sys.argv) > 1 else "data/experiment2"
    arrays, motions, lists = load(lib)
    if len(sys.argv) > 2:
        m = motions[sys.argv[2]]
        print(json.dumps({k: m[k] for k in m if k != "check"}, indent=1))
        for k, v in motion(arrays, m).items():
            print(f"  {k:10s} {v.shape}")
        sys.exit()
    feasible = set(lists["A"])
    print(f"{lib}: {len(motions)} motions")
    for k in ("A", "V", "D"):
        bad = [motions[i] for i in lists[k] if i not in feasible]
        print(f"  {k}: {len(lists[k])} training motions, {len(lists[k]) - len(bad)} feasible + {len(bad)} infeasible"
              + (f" ({dict(Counter(m['kind'] for m in bad))})" if bad else ""))
    print(f"  evaluation: {len(lists['eval'])} motions, {dict(Counter(motions[i]['split'] for i in lists['eval']))}")
    print(f"  types: {sorted({motions[i]['category'] for i in lists['A']})}")
