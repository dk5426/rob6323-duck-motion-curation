"""Threshold arm on Experiment 2 and the contamination levels, seeds 1-3: continued from each library's parent at 14.4M to
64.9M and read on eval.json. Run x2t_lists.py first.  python3 x2t_run.py [--wait <pid>]"""
import argparse, json, os, subprocess, threading, time, datetime, queue
R = os.environ["OPENDUCK_ROOT"]; C = R + "/open-duck-curation"; PG = R + "/Open_Duck_Playground"; PY = PG + "/.venv/bin/python"
U = 3604480; P = 4; STEPS = 14 * U; NE = 15; UNITS = [0, 1, 2, 3, 4, 6, 8, 10, 12, 14]
V4 = {"fixes.reset_angvel_body": True, "fixes.vel_at_base": True, "fixes.resample_on_reset": True, "fixes.reset_in_range": True}
LIB = {"p324": "clips_x1b2", "r84": "clips_x1b2", "r162": "clips_x1b2", "r632": "clips_x1b4"}
PARENT = lambda lib, sd: f"x2s{sd}_parent" if lib == "p324" else f"x2{lib}_parent_s{sd}"
lock = threading.Lock(); EVQ = queue.Queue()
def log(s):
    with lock: open(R + "/x2t_run.out", "a").write(datetime.datetime.now().strftime("%m-%d %H:%M:%S ") + s + "\n")
finished = lambda n: os.path.exists(f"{R}/runs/{n}/launch.txt") and "exit rc=0" in open(f"{R}/runs/{n}/launch.txt").read()
def ck(run, label): return [f"{R}/runs/{run}/{x}" for x in os.listdir(f"{R}/runs/{run}") if x[:4].isdigit() and not x.endswith(".onnx") and x.endswith(f"_{label}")][0]
def train(lib, sd):
    n = f"x2t_{lib}_thr_policy_s{sd}"; out = f"{R}/diag/x2t/{lib}_s{sd}"; os.makedirs(out + "/launch", exist_ok=True)
    e = dict(os.environ, ALLOW_BUSY_GPU="1", OPENDUCK_ROOT=R, CURATION_LIBRARY=f"{C}/data/{LIB[lib]}", CURATION_CLIPS=f"{R}/diag/x2/t_{lib}_s{sd}_list_thr_policy.json",
             TRACKING_OVERRIDES=json.dumps(V4), PPO_OVERRIDES_JSON=json.dumps({"seed": sd, "num_evals": NE}))
    for _ in range(60):
        if finished(n): break
        rc = subprocess.call([R + "/tools/launch_train.sh", "0", n, str(STEPS), "--env", "tracking", "--restore_checkpoint_path", ck(PARENT(lib, sd), P * U)], env=e, cwd=R, stdout=open(out + "/launch/train.out", "a"), stderr=subprocess.STDOUT)
        if rc == 0 and finished(n): break
        if rc in (2, 3, 4): log(f"{n}: GPU busy (rc {rc}), retry in 2 min"); time.sleep(120); continue
        log(f"FAILED {n} rc {rc}"); return
    if not finished(n): log(f"FAILED {n}: not finished"); return
    json.dump({"learner": "ppo", "tracking_overrides": V4, "clip_weights": None}, open(f"{R}/runs/{n}/learner.json", "w"), indent=1); log(f"trained {n}"); EVQ.put((lib, sd, n, out))
def evals(lib, sd, n, out):
    d = f"{R}/runs/{n}"; cks = {int(x.rsplit("_", 1)[1]): x for x in os.listdir(d) if x[:4].isdigit() and not x.endswith(".onnx")}
    g = dict(os.environ, CUDA_VISIBLE_DEVICES="0", XLA_PYTHON_CLIENT_PREALLOCATE="false", CURATION_LIBRARY=f"{C}/data/{LIB[lib]}", OPENDUCK_ROOT=R)
    for u in UNITS[1:]:
        f = f"{out}/thr_policy_{(P + u) * U}.json"
        if os.path.exists(f) or u * U not in cks: continue
        x = subprocess.run([PY, C + "/curation/eval/eval_clips.py", "--ckpt", f"{d}/{cks[u * U]}", "--clips", f"{C}/data/{LIB[lib]}/eval.json", "--rollouts", "10", "--out", f + ".tmp"], cwd=PG, env=g, capture_output=True, text=True)
        if x.returncode == 0: os.replace(f + ".tmp", f); log(f"eval {lib} s{sd} {(P + u) * U}")
        else: log(f"EVAL FAILED {lib} s{sd} {(P + u) * U}: {x.stderr[-300:]}")
def eval_worker():
    while True:
        j = EVQ.get()
        if j is None: break
        try: evals(*j)
        except Exception as ex: log(f"EVALS FAILED {j[:2]}: {ex}")
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--wait", type=int); a = p.parse_args()
    if a.wait:
        log(f"waiting for pid {a.wait}")
        while os.path.exists(f"/proc/{a.wait}"): time.sleep(60)
    log("x2t queue: thr_policy on p324 r84 r162 r632, seeds 1-3"); ev = threading.Thread(target=eval_worker); ev.start()
    for lib in ("p324", "r84", "r162", "r632"):
        for sd in (1, 2, 3):
            try: train(lib, sd)
            except Exception as ex: log(f"FAILED {lib} s{sd}: {ex}")
    EVQ.put(None); ev.join(); log("X2T QUEUE DONE")
