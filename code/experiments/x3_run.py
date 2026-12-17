"""Experiment 3 queue: per seed a parent trained on library B to 14.4M, scored on B, selections (x3_lists.py), then each
arm continued to 64.9M and read on the 210 evaluation motions. --overlap evaluates an arm while the next one trains.
  python3 x3_run.py --gpus 0 --seeds 1 2 3 --arms everything perfect within_v5 thr_v5 raw_v5 random phys_within phys_cal phys_strict --overlap"""
import argparse, json, os, subprocess, threading, time, datetime, queue
R=os.environ["OPENDUCK_ROOT"]; C=R+"/open-duck-curation"; PG=R+"/Open_Duck_Playground"; LIB=C+"/data/clips_x3"; PY=PG+"/.venv/bin/python"
U=3604480; P=4; STEPS=14*U; NE=15; UNITS=[0,1,2,3,4,6,8,10,12,14]
V4={"fixes.reset_angvel_body":True,"fixes.vel_at_base":True,"fixes.resample_on_reset":True,"fixes.reset_in_range":True}
lock=threading.Lock(); D=R+"/diag/x3"; EVQ=queue.Queue(); OVERLAP=False
def log(s):
    with lock: open(R+"/x3_run.out","a").write(datetime.datetime.now().strftime("%m-%d %H:%M:%S ")+s+"\n")
OUT=lambda sd: f"{D}/s{sd}"; parent=lambda sd: f"x3s{sd}_parent"
def finished(n):
    f=f"{R}/runs/{n}/launch.txt"; return os.path.exists(f) and "exit rc=0" in open(f).read()
def base_env(sd,clips,ne): return dict(os.environ,**({"ALLOW_BUSY_GPU":"1"} if OVERLAP else {}),OPENDUCK_ROOT=R,CURATION_LIBRARY=LIB,CURATION_CLIPS=clips,TRACKING_OVERRIDES=json.dumps(V4),PPO_OVERRIDES_JSON=json.dumps({"seed":sd,"num_evals":ne}))
def ck_of(run,label): return [f"{R}/runs/{run}/{x}" for x in os.listdir(f"{R}/runs/{run}") if x[:4].isdigit() and not x.endswith(".onnx") and x.endswith(f"_{label}")][0]
def gpu_env(g): return dict(os.environ,CUDA_VISIBLE_DEVICES=str(g),XLA_PYTHON_CLIENT_PREALLOCATE="false",CURATION_LIBRARY=LIB,OPENDUCK_ROOT=R)
def launch(n,g,steps,env,args,logfile):
    for _ in range(60):
        if finished(n): return True
        rc=subprocess.call([R+"/tools/launch_train.sh",str(g),n,str(steps),"--env","tracking"]+args,env=env,cwd=R,stdout=open(logfile,"a"),stderr=subprocess.STDOUT)
        if rc==0 and finished(n): return True
        if rc in (2,3,4): log(f"{n}: GPU {g} busy (rc {rc}), retry in 2 min"); time.sleep(120); continue
        log(f"FAILED {n} rc {rc}"); return False
    return finished(n)
def prepare(sd,g):
    os.makedirs(OUT(sd)+"/launch",exist_ok=True); n=parent(sd)
    if not os.path.exists(f"{D}/s{sd}_list_everything.json"):
        log(f"parent of seed {sd}: training to 14.4M on GPU {g}")
        if not launch(n,g,P*U,base_env(sd,LIB+"/B.json",5),[],OUT(sd)+"/launch/parent.out"): raise RuntimeError("parent")
        json.dump({"learner":"ppo","tracking_overrides":V4,"clip_weights":None},open(f"{R}/runs/{n}/learner.json","w"),indent=1)
        sc=f"{D}/B_s{sd}_14417920.json"
        if not os.path.exists(sc):
            x=subprocess.run([PY,C+"/curation/eval/eval_clips.py","--ckpt",ck_of(n,P*U),"--clips",LIB+"/B.json","--rollouts","10","--out",sc+".tmp"],cwd=PG,env=gpu_env(g),capture_output=True,text=True)
            if x.returncode: log(f"FAILED parent scoring {sd}: {x.stderr[-300:]}"); raise RuntimeError("scoring")
            os.replace(sc+".tmp",sc)
        y=subprocess.run([PY,R+"/diag/x3_lists.py",str(sd)],capture_output=True,text=True); log(f"lists seed {sd}: "+(y.stdout.replace(chr(10)," | ") if y.returncode==0 else "FAILED "+y.stderr[-300:]))
        if y.returncode: raise RuntimeError("lists")
def arm(sd,a,g):
    n=f"x3_{a}_s{sd}"
    if not launch(n,g,STEPS,base_env(sd,f"{D}/s{sd}_list_{a}.json",NE),["--restore_checkpoint_path",ck_of(parent(sd),P*U)],OUT(sd)+f"/launch/{n}.out"): return
    json.dump({"learner":"ppo","tracking_overrides":V4,"clip_weights":None},open(f"{R}/runs/{n}/learner.json","w"),indent=1); log(f"trained {n} (GPU {g})")
    if OVERLAP: EVQ.put((sd,a,g)); log(f"evals of {n} queued"); return
    evals(sd,a,g)
def evals(sd,a,g):
    n=f"x3_{a}_s{sd}"; d=f"{R}/runs/{n}"; cks={int(x.rsplit("_",1)[1]):x for x in os.listdir(d) if x[:4].isdigit() and not x.endswith(".onnx")}
    for u in UNITS:
        if u==0 and a!="everything": continue
        s=u*U; out=f"{OUT(sd)}/{a}_{(P+u)*U}.json"
        if os.path.exists(out) or s not in cks: continue
        x=subprocess.run([PY,C+"/curation/eval/eval_clips.py","--ckpt",f"{d}/{cks[s]}","--clips",LIB+"/eval.json","--rollouts","10","--out",out+".tmp"],cwd=PG,env=gpu_env(g),capture_output=True,text=True)
        if x.returncode==0: os.replace(out+".tmp",out); log(f"eval s{sd} {a} {(P+u)*U}")
        else: log(f"EVAL FAILED s{sd} {a} {(P+u)*U}: {x.stderr[-300:]}")
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--gpus",type=int,nargs="+",required=True); p.add_argument("--seeds",type=int,nargs="+",default=[1,2,3]); p.add_argument("--arms",nargs="+",required=True); p.add_argument("--overlap",action="store_true"); A=p.parse_args(); OVERLAP=A.overlap
    def eval_worker():
        while True:
            j=EVQ.get()
            if j is None: break
            try: evals(*j)
            except Exception as ex: log(f"EVALS FAILED s{j[0]} {j[1]}: {ex}")
    ev=threading.Thread(target=eval_worker); ev.start()
    os.makedirs(D,exist_ok=True); todo=[(s,a) for a in A.arms for s in A.seeds]; ready={s:threading.Event() for s in A.seeds}; bad=set(); claimed=set()
    def worker(g):
        while True:
            with lock:
                s=next((s for s in A.seeds if s not in claimed and not ready[s].is_set()),None)
                if s is not None: claimed.add(s)
            if s is not None:
                try: prepare(s,g)
                except Exception as ex: log(f"FAILED preparing seed {s}: {ex}"); bad.add(s)
                ready[s].set(); continue
            with lock:
                i=next((k for k,(s_,_) in enumerate(todo) if ready[s_].is_set() and s_ not in bad),None)
                job=todo.pop(i) if i is not None else None
                left=any(s_ not in bad for s_,_ in todo)
            if job is None:
                if not left: break
                time.sleep(30); continue
            try: log(f"next s{job[0]} {job[1]} on GPU {g}"); arm(job[0],job[1],g)
            except Exception as ex: log(f"FAILED s{job[0]} {job[1]}: {ex}")
        log(f"worker {g} done")
    log(f"x3 queue: gpus {A.gpus} seeds {A.seeds} arms {A.arms} overlap {A.overlap}"); ts=[threading.Thread(target=worker,args=(g,)) for g in A.gpus]; [t.start() for t in ts]; [t.join() for t in ts]; EVQ.put(None); ev.join(); log("X3 QUEUE DONE")
