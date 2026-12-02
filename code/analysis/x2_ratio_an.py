"""Ratio study, seeds 1-3: skill, walk/turn skill and steps to 0.9 coverage per arm and ratio. Writes diag/x2_ratio3_an.json."""
import os, sys, json, glob, re, numpy as np
R=os.environ["OPENDUCK_ROOT"]+"/"; sys.path.insert(0,R+"diag"); import x1_stats as X
st=X.still_travel(); es=X.e_still()[0]; W=("side_step","turn_in_place","walk_back","walk_fwd","walk_turn")
LIB=R+"open-duck-curation/data/clips_x1b2/"; good=set(json.load(open(LIB+"A.json")))
def summ(f):
    c=json.load(open(f))["clips"]; sk=X.skills(c,st,es); s=X.summary(sk,st,c); by={t:float(np.mean([sk[i] for i in sk if st[i]["type"]==t])) for t in sorted({v["type"] for v in st.values()})}
    return dict(skill=s["mean_skill"],cov=s["cov50"],walk=float(np.mean([by[t] for t in W])),by=by,falls=100*sum(x["falls"] for x in c.values())/sum(x["rollouts"] for x in c.values()))
def cross(m,y):
    k=sorted(m)
    for a,b in zip(k,k[1:]):
        if m[a]["cov"]<y<=m[b]["cov"]: return (a+(y-m[a]["cov"])/(m[b]["cov"]-m[a]["cov"])*(b-a))/1e6
def arm(D,a,pre=""):
    m={int(re.search(r"_(\d+)\.json$",f)[1]):summ(f) for f in glob.glob(f"{D}/{pre}{a}_*.json") if re.search(rf"/{pre}{a}_(\d+)\.json$",f)}
    if not m: return None
    e=m[max(m)]; return dict(end=max(m)/1e6,points=len(m),skill=e["skill"],cov=e["cov"],walk=e["walk"],head=e["by"]["head"],steps09=cross(m,.9),maxfall=max(v["falls"] for v in m.values()),curve={str(k):v["skill"] for k,v in sorted(m.items())},covcurve={str(k):v["cov"] for k,v in sorted(m.items())})
ARMS=["perfect","within_policy","within_zero","everything","raw_policy"]
fmt=lambda r: "-" if not r else (f"{r['skill']:.3f} w{r['walk']:.2f} 0.9@"+(f"{r['steps09']:.1f}" if r['steps09'] else "never")+("" if r['end']>64 else f" (to {r['end']:.1f})"))
out={}
for n in (84,162,324,632):
    out[n]={}
    for s in (1,2,3):
        D=R+(f"diag/x2/pilot_s{s}" if n==324 else f"diag/x2/ratio_{n}_s{s}")
        out[n][s]={a:arm(D,a) for a in ARMS}
json.dump({str(k):{str(s):v for s,v in d.items()} for k,d in out.items()},open(R+"diag/x2_ratio3_an.json","w"))
print("RATIO: skill at 64.9M / walk-turn skill / total steps to 0.9 coverage, seeds 1|2|3")
for n in (84,162,324,632):
    print(f"== {n} infeasible")
    for a in ARMS: print(f"  {a:14s} "+" | ".join(fmt(out[n][s][a]) for s in (1,2,3)))
