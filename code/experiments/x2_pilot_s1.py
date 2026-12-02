"""X2 pilot seed 1: parent (seed 1, 14.4M) trained on GPU 1, its clips scored on GPU 2, then four arms continued from it; GPUs 1 and 2."""
import json, os, subprocess, threading, time, datetime
R=os.environ["OPENDUCK_ROOT"]; C=R+"/open-duck-curation"; PG=R+"/Open_Duck_Playground"; LIB=C+"/data/clips_x1b2"; PY=PG+"/.venv/bin/python"
OUT=R+"/diag/x2/pilot_s1"; os.makedirs(OUT+"/launch",exist_ok=True); U=3604480; P=4; STEPS=14*U; NE=15; UNITS=[0,1,2,3,4,6,8,10,12,14]
PARENT=None
def parent_ck(): return [f"{R}/runs/x2s1_parent/{x}" for x in os.listdir(R+"/runs/x2s1_parent") if x[:4].isdigit() and x.endswith(f"_{P*U}")][0]
V4={"fixes.reset_angvel_body":True,"fixes.vel_at_base":True,"fixes.resample_on_reset":True,"fixes.reset_in_range":True}
ARMS=["everything","within_policy","within_zero","raw_policy"]
lock=threading.Lock(); todo=list(ARMS)
def log(s):
    with lock: open(R+"/x2_pilot_s1.out","a").write(datetime.datetime.now().strftime("%m-%d %H:%M:%S ")+s+"\n")
def finished(n):
    f=f"{R}/runs/{n}/launch.txt"; return os.path.exists(f) and "exit rc=0" in open(f).read()
def train(arm,g):
    n=f"x2p_{arm}_s1"
    env=dict(os.environ,OPENDUCK_ROOT=R,CURATION_LIBRARY=LIB,CURATION_CLIPS=f"{R}/diag/x2/s1_list_{arm}.json",TRACKING_OVERRIDES=json.dumps(V4),PPO_OVERRIDES_JSON=json.dumps({"seed":1,"num_evals":NE}))
    for _ in range(60):
        if finished(n): break
        rc=subprocess.call([R+"/tools/launch_train.sh",str(g),n,str(STEPS),"--env","tracking","--restore_checkpoint_path",parent_ck()],env=env,cwd=R,stdout=open(f"{OUT}/launch/{n}.out","a"),stderr=subprocess.STDOUT)
        if rc==0 and finished(n): break
        if rc in (2,3,4): log(f"{n}: GPU {g} busy (rc {rc}), retry in 2 min"); time.sleep(120); continue
        log(f"FAILED {n} rc {rc}"); return False
    json.dump({"learner":"ppo","tracking_overrides":V4,"clip_weights":None},open(f"{R}/runs/{n}/learner.json","w"),indent=1); log(f"trained {n} (GPU {g})"); return True
def score(arm,g):
    n=f"x2p_{arm}_s1"; d=f"{R}/runs/{n}"; cks={int(x.rsplit("_",1)[1]):x for x in os.listdir(d) if x[:4].isdigit() and not x.endswith(".onnx")}
    env=dict(os.environ,CUDA_VISIBLE_DEVICES=str(g),XLA_PYTHON_CLIENT_PREALLOCATE="false",CURATION_LIBRARY=LIB,OPENDUCK_ROOT=R)
    for u in UNITS:
        if u==0 and arm!="everything": continue   # the restored parent itself, scored once
        s=u*U; out=f"{OUT}/{arm}_{(P+u)*U}.json"
        if os.path.exists(out) or s not in cks: continue
        x=subprocess.run([PY,C+"/curation/eval/eval_clips.py","--ckpt",f"{d}/{cks[s]}","--clips",LIB+"/eval.json","--rollouts","10","--out",out+".tmp"],cwd=PG,env=env,capture_output=True,text=True)
        if x.returncode==0: os.replace(out+".tmp",out); log(f"eval {arm} {(P+u)*U}")
        else: log(f"EVAL FAILED {arm} {(P+u)*U}: {x.stderr[-300:]}")
def worker(g):
    while True:
        with lock:
            if not todo: break
            arm=todo.pop(0)
        log(f"next {arm} on GPU {g}")
        if train(arm,g): score(arm,g)
    log(f"worker {g} done")

def prepare():
    env=dict(os.environ,OPENDUCK_ROOT=R,CURATION_LIBRARY=LIB,CURATION_CLIPS=LIB+"/V.json",TRACKING_OVERRIDES=json.dumps(V4),PPO_OVERRIDES_JSON=json.dumps({"seed":1,"num_evals":5}))
    n="x2s1_parent"; log("parent: training to 14.4M")
    if not finished(n):
        for _ in range(60):
            rc=subprocess.call([R+"/tools/launch_train.sh","1",n,str(4*U),"--env","tracking"],env=env,cwd=R,stdout=open(f"{OUT}/launch/parent.out","a"),stderr=subprocess.STDOUT)
            if rc==0 and finished(n): break
            if rc in (2,3,4): log(f"parent: GPU 1 busy (rc {rc}), retry"); time.sleep(120); continue
            raise SystemExit("FAILED parent training")
    json.dump({"learner":"ppo","tracking_overrides":V4,"clip_weights":None},open(f"{R}/runs/{n}/learner.json","w"),indent=1)
    ck=parent_ck(); log("parent: scoring training clips")
    e=dict(os.environ,CUDA_VISIBLE_DEVICES="2",XLA_PYTHON_CLIENT_PREALLOCATE="false",CURATION_LIBRARY=LIB,OPENDUCK_ROOT=R)
    x=subprocess.run([PY,C+"/curation/eval/eval_clips.py","--ckpt",ck,"--clips",LIB+"/V.json","--rollouts","10","--out",R+"/diag/x2/V_s1_14417920.json"],cwd=PG,env=e,capture_output=True,text=True)
    if x.returncode: log("FAILED parent scoring "+x.stderr[-300:]); raise SystemExit(1)
    x=subprocess.run(["python3",R+"/diag/x2_lists_seed.py","1"],capture_output=True,text=True); log("lists "+(x.stdout.replace("\n"," | ") if x.returncode==0 else "FAILED "+x.stderr[-300:]))
    if x.returncode: raise SystemExit(1)
if __name__=="__main__":
    prepare(); log("pilot seed 1 queue started"); ts=[threading.Thread(target=worker,args=(g,)) for g in (1,2)]; [t.start() for t in ts]; [t.join() for t in ts]; log("PILOT DONE")
