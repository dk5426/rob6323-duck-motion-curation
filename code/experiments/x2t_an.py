"""Threshold summary: steps to 0.9 coverage, motions retained, coverage per checkpoint and final skill by type
-> diag/x2t_an.json."""
import sys, os, json, glob, re
R = os.environ["OPENDUCK_ROOT"] + "/"; sys.path.insert(0, R + "diag"); import x1_stats as X
st = X.still_travel(); es = X.e_still()[0]; types = sorted({v["type"] for v in st.values()})
def summ(f):
    c = json.load(open(f))["clips"]; sk = X.skills(c, st, es)
    return X.summary(sk, st, c)["cov50"], {t: sum(sk[i] for i in sk if st[i]["type"] == t) / sum(st[i]["type"] == t for i in sk) for t in types}
def cross(m, y=.9):
    k = sorted(m)
    for a, b in zip(k, k[1:]):
        if m[a] < y <= m[b]: return (a + (y - m[a]) / (m[b] - m[a]) * (b - a)) / 1e6
    return None
out = {}
for lib in ("r84", "r162", "p324", "r632"):
    for sd in (1, 2, 3):
        fs = {int(re.search(r"_(\d+)\.json$", f)[1]): f for f in glob.glob(R + f"diag/x2t/{lib}_s{sd}/thr_policy_*.json")}
        if not fs: continue
        s = {k: summ(f) for k, f in fs.items()}; cov = {k: v[0] for k, v in s.items()}
        out.setdefault(lib, {})[str(sd)] = dict(n90=cross(cov), retained=len(json.load(open(R + f"diag/x2/t_{lib}_s{sd}_list_thr_policy.json"))),
                                                cov={str(k): v for k, v in sorted(cov.items())}, by_type=s[max(s)][1])
        print(lib, sd, out[lib][str(sd)]["n90"], out[lib][str(sd)]["retained"])
json.dump(out, open(R + "diag/x2t_an.json", "w"), indent=1)
