"""FastSAC summary: steps to 0.9 coverage (the parent's coverage at the selection is the first point), final coverage and
skill per seed and arm -> diag/fsac_an.json."""
import json, os, sys, glob, re
R = os.environ["OPENDUCK_ROOT"] + "/"; sys.path.insert(0, R + "diag"); import x1_stats as X
D = R + "diag/fsac/"; st = X.still_travel(); es = X.e_still()[0]
ARMS = ["perfect", "keep84", "thr", "openloop", "everything", "random", "raw"]
def summ(f):
    c = json.load(open(f))["clips"]; s = X.summary(X.skills(c, st, es), st, c); return s["cov50"], s["mean_skill"]
def cross(pts, y=.9):
    for (a, ca), (b, cb) in zip(pts, pts[1:]):
        if ca < y <= cb: return (a + (y - ca) / (cb - ca) * (b - a)) / 1e6
    return None
out = {}
for sd in (1, 2, 3):
    f = D + f"s{sd}_select.json"
    if not os.path.exists(f): continue
    sel = json.load(open(f)); start = sel["step"]; out[sd] = {"select_step": start, "select_cov": sel["coverage"]}
    for a in ARMS:
        fs = {int(re.search(r"_(\d+)\.json$", x)[1]): x for x in glob.glob(D + f"s{sd}/{a}_*.json")}
        if not fs: continue
        m = {k: summ(v) for k, v in fs.items()}; pts = [(start, sel["coverage"])] + [(k, m[k][0]) for k in sorted(m)]
        out[sd][a] = dict(points=len(m), last=max(m), n90=cross(pts), cov_last=m[max(m)][0], skill_last=m[max(m)][1])
        r = out[sd][a]; print(f"s{sd} {a:10s} pts {r['points']:2d} last {r['last']/1e6:5.1f}M  N90 {r['n90'] and round(r['n90'],1)}  cov {r['cov_last']:.3f}  skill {r['skill_last']:.3f}")
json.dump(out, open(R + "diag/fsac_an.json", "w"), indent=1)
