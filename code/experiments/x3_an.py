"""Experiment 3 summary: per seed and arm, steps to 0.9 coverage, final skill and coverage -> diag/x3_an.json."""
import sys, os, json, glob, re
R = os.environ["OPENDUCK_ROOT"] + "/"; sys.path.insert(0, R + "diag"); import x1_stats as X
st = X.still_travel(); es = X.e_still()[0]; D = R + "diag/x3/"
ARMS = ["perfect", "within_v5", "thr_v5", "phys_within", "phys_cal", "phys_strict", "everything", "random", "raw_v5"]
def summ(f):
    c = json.load(open(f))["clips"]; s = X.summary(X.skills(c, st, es), st, c); return s["mean_skill"], s["cov50"]
def cross(m, y=.9):
    k = sorted(m)
    for a, b in zip(k, k[1:]):
        if m[a][1] < y <= m[b][1]: return (a + (y - m[a][1]) / (m[b][1] - m[a][1]) * (b - a)) / 1e6
    return None
out = {}
for sd in range(1, 7):
    base = D + f"s{sd}/everything_14417920.json"
    for a in ARMS:
        fs = [f for f in glob.glob(D + f"s{sd}/{a}_*.json") if re.search(rf"/{a}_(\d+)\.json$", f)]
        if not fs: continue
        if os.path.exists(base) and base not in fs: fs.append(base)
        m = {int(re.search(r"_(\d+)\.json$", f)[1]): summ(f) for f in fs}; L = max(m)
        out.setdefault(str(sd), {})[a] = dict(points=len(m), n90=cross(m), skill_last=m[L][0], cov_last=m[L][1])
        print(f"s{sd} {a:12s} N90 {out[str(sd)][a]['n90']} skill {m[L][0]:.3f} cov {m[L][1]:.3f}")
json.dump(out, open(R + "diag/x3_an.json", "w"), indent=1)
