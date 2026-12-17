"""FastSAC with the selection at matched coverage, library V of Experiment 2, seeds 1-3.
1. A parent per seed trains on all 408 motions to 3.6M steps (checkpoint every 0.225M).
2. Its checkpoints are read on eval.json until coverage reaches PPO's at its own selection (TARGET); the checkpoint
   nearest that coverage is the selection point.
3. That checkpoint scores the 408 motions; selections as for PPO.
4. Each arm continues to 25.2M steps (checkpoint every 1.8M), every checkpoint read on eval.json.
  python3 fsac_run.py   (needs the torch venv, learners/setup_fastsac_env.sh)"""
import argparse, json, os, subprocess, threading, time, datetime, queue, sys
R = os.environ["OPENDUCK_ROOT"]; C = R + "/open-duck-curation"; PG = R + "/Open_Duck_Playground"; PY = PG + "/.venv/bin/python"
LIB = C + "/data/clips_x1b2"; D = R + "/diag/fsac"; ENTRY = C + "/curation/study/resume_alt.py"
U = 3604480; NE = 1024; P_STEPS = U; P_SAVE = U // 16; A_END = 7 * U; A_SAVE = U // 2
V4 = {"fixes.reset_angvel_body": True, "fixes.vel_at_base": True, "fixes.resample_on_reset": True, "fixes.reset_in_range": True}
ALT = {"gamma": 0.97}
TARGET = {1: 0.314, 2: 0.381, 3: 0.352}  # PPO parents at 14.4M (results/experiment2.json, everything at 14417920)
ARMS = ["everything", "perfect", "keep84", "thr", "raw", "random", "openloop"]
lock = threading.Lock(); EVQ = queue.Queue(); SEL = {}
def log(s):
    with lock: open(R + "/fsac_run.out", "a").write(datetime.datetime.now().strftime("%m-%d %H:%M:%S ") + s + "\n")
finished = lambda n: os.path.exists(f"{R}/runs/{n}/launch.txt") and "exit rc=0" in open(f"{R}/runs/{n}/launch.txt").read()
def cks(run):
    d = f"{R}/runs/{run}"
    return {int(x.rsplit("_", 1)[1]): f"{d}/{x}" for x in os.listdir(d) if x[:4].isdigit() and os.path.exists(f"{d}/{x}/fastsac_actor.npz")}
def genv():
    return dict(os.environ, CUDA_VISIBLE_DEVICES="0", XLA_PYTHON_CLIENT_PREALLOCATE="false", CURATION_LIBRARY=LIB, OPENDUCK_ROOT=R)
def train(n, steps, clips, sd, extra):
    e = dict(os.environ, ALLOW_BUSY_GPU="1", OPENDUCK_ROOT=R, CURATION_LIBRARY=LIB, CURATION_CLIPS=clips, TRAIN_ENTRY=ENTRY,
             TRACKING_OVERRIDES=json.dumps(V4), ALT_OVERRIDES_JSON=json.dumps(ALT))
    os.makedirs(D + "/launch", exist_ok=True)
    for _ in range(120):
        if finished(n): return True
        rc = subprocess.call([R + "/tools/launch_train.sh", "0", n, str(steps), "--learner", "fastsac", "--seed", str(sd)] + extra,
                             env=e, cwd=R, stdout=open(f"{D}/launch/{n}.out", "a"), stderr=subprocess.STDOUT)
        if rc == 0 and finished(n): return True
        if rc in (2, 3, 4): time.sleep(120); continue
        log(f"FAILED {n} rc {rc}"); return False
    return finished(n)
def evaluate(ck, clips, out):
    if os.path.exists(out): return True
    x = subprocess.run([PY, C + "/curation/eval/eval_clips.py", "--ckpt", ck, "--clips", clips, "--rollouts", "10", "--out", out + ".tmp"],
                       cwd=PG, env=genv(), capture_output=True, text=True)
    if x.returncode: log(f"EVAL FAILED {out}: {x.stderr[-400:]}"); return False
    os.replace(out + ".tmp", out); return True
def coverage(f):
    sys.path.insert(0, R + "/diag"); import x1_stats as X
    st = X.still_travel(); es = X.e_still()[0]; c = json.load(open(f))["clips"]
    return X.summary(X.skills(c, st, es), st, c)["cov50"]
def lists(sd, step):
    from selection import fixed_count, threshold, raw_error, random_pick
    typ = {c["id"]: c["category"] for c in json.load(open(LIB + "/manifest.json"))["clips"]}; ids = json.load(open(LIB + "/V.json")); good = set(json.load(open(LIB + "/A.json")))
    sc = {i: c["score"] for i, c in json.load(open(f"{D}/V_s{sd}_{step}.json"))["clips"].items()}
    out = {"everything": ids, "perfect": [i for i in ids if i in good], "keep84": fixed_count(ids, sc, typ), "thr": threshold(ids, sc, typ),
           "raw": raw_error(ids, sc), "random": random_pick(ids, sd), "openloop": json.load(open(f"{R}/diag/x2/s{sd}_list_within_zero.json"))}
    for a, L in out.items():
        json.dump(L, open(f"{D}/s{sd}_list_{a}.json", "w"))
    log(f"lists s{sd} at {step}: " + ", ".join(f"{a} {len(L)} ({sum(i in good for i in L)} feasible)" for a, L in out.items()))
def select(sd):
    """Parent checkpoints on eval.json -> first reaching TARGET[sd]; then score V at it and write the lists."""
    n = f"fsac_parent_s{sd}"; c = cks(n); cov = {}
    for st in sorted(c):
        if st == 0: continue
        f = f"{D}/s{sd}/parent_{st}.json"; os.makedirs(os.path.dirname(f), exist_ok=True)
        if not evaluate(c[st], LIB + "/eval.json", f): return
        cov[st] = coverage(f); log(f"parent s{sd} {st}: coverage {cov[st]:.3f} (target {TARGET[sd]})")
        if cov[st] >= TARGET[sd]: break
    pick = min(cov, key=lambda s: (abs(cov[s] - TARGET[sd]), s))
    if max(cov.values()) < TARGET[sd]: log(f"WARNING s{sd}: target not reached by {max(cov)} ({cov[max(cov)]:.3f})")
    log(f"select s{sd}: {pick} steps, coverage {cov[pick]:.3f} (target {TARGET[sd]})")
    json.dump({"step": pick, "coverage": cov[pick], "target": TARGET[sd], "all": cov}, open(f"{D}/s{sd}_select.json", "w"), indent=1)
    if not evaluate(c[pick], LIB + "/V.json", f"{D}/V_s{sd}_{pick}.json"): return
    lists(sd, pick); SEL[sd].set()
def arm_evals(sd, a, n, start):
    for st, ck in sorted(cks(n).items()):
        if st == start: continue
        if evaluate(ck, LIB + "/eval.json", f"{D}/s{sd}/{a}_{st}.json"): log(f"eval s{sd} {a} {st}")
def eval_worker():
    while True:
        j = EVQ.get()
        if j is None: break
        try: (select if j[0] == "select" else arm_evals)(*j[1:])
        except Exception as ex: log(f"EVAL JOB FAILED {j}: {ex}")
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3]); p.add_argument("--arms", nargs="+", default=ARMS); A = p.parse_args()
    os.makedirs(D, exist_ok=True); log(f"fsac queue: seeds {A.seeds} arms {A.arms}"); ev = threading.Thread(target=eval_worker); ev.start()
    for sd in A.seeds:
        SEL[sd] = threading.Event()
        if os.path.exists(f"{D}/s{sd}_select.json") and all(os.path.exists(f"{D}/s{sd}_list_{a}.json") for a in ARMS): SEL[sd].set(); continue
        n = f"fsac_parent_s{sd}"
        if train(n, P_STEPS, LIB + "/V.json", sd, ["--save_every", str(P_SAVE)]): log(f"trained {n}"); EVQ.put(("select", sd))
    for sd in A.seeds:
        SEL[sd].wait(); start = json.load(open(f"{D}/s{sd}_select.json"))["step"]; pt = f"{R}/runs/fsac_parent_s{sd}/models/{start}.pt"
        for a in A.arms:
            n = f"fsac_{a}_s{sd}"
            if train(n, A_END - start, f"{D}/s{sd}_list_{a}.json", sd, ["--restore", pt, "--save_every", str(A_SAVE)]):
                log(f"trained {n}"); EVQ.put(("arm", sd, a, n, start))
    EVQ.put(None); ev.join(); log("FSAC QUEUE DONE")
