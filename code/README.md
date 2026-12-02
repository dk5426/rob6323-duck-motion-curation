# Code

The scripts are the ones that produced the results in the report, with the machine-specific paths replaced by the
environment variable `OPENDUCK_ROOT`. They expect one folder layout under `OPENDUCK_ROOT`, which `setup_layout.sh`
builds from this repository with symbolic links.

## Setup (Linux, one or more NVIDIA GPUs)

```bash
export OPENDUCK_ROOT=$HOME/openduck            # any empty folder
mkdir -p $OPENDUCK_ROOT && cd $OPENDUCK_ROOT
git clone https://github.com/apirrone/Open_Duck_Playground.git && cd Open_Duck_Playground
git checkout -b local b9be205                  # the upstream commit our changes apply to
git am <this repo>/code/patches/open_duck_playground/*.patch
cp <this repo>/code/patches/locks/playground.uv.lock uv.lock && uv sync
bash <this repo>/code/setup_layout.sh
```

The 16 patches are our changes to Open_Duck_Playground. The ones used here are 0010 to 0016: the motion-tracking
environment (`tracking.py`), the residual action on the next reference pose, and the corrections the experiments switch
on through `TRACKING_OVERRIDES`. The earlier patches pin dependencies and add tasks we do not use here.

## What each part does

| File | Role |
|---|---|
| `launch_train.sh` | trains one PPO run (`runner.py --env tracking`) on one GPU; the queues below call it |
| `eval_clips.py` | rolls a checkpoint out on a list of motions (10 rollouts each) and writes per-motion errors and falls |
| `experiments/x1_stats.py` | motion skill, coverage and the standing-still reference (`reference/`) |
| `experiments/x2_zero.py` | `eval_clips.py` with a zero action: the reference played open loop (the Open-loop score) |
| `experiments/x2_lists_seed.py` | builds the selections of Experiment 2 from the scores at 14.4M steps: type-normalised, raw error, open-loop, random, oracle, keep half |
| `analysis/` | the tables (`x1b_table.py`, `x2_phase1_an.py`, `x2_ratio_an.py`), the figures (`fig_*.py`, read `results/`) and the motion GIFs (`imp_anim.py`) |

In the scripts the arms have their internal names: `perfect` = Oracle, `within_policy` = Type-normalised,
`within_zero` = Open-loop, `within_policy_50` = Type-normalised keeping half, `everything` = Full library,
`raw_policy` = Raw error, `random` = Random.

## Order of the runs

The queues run on GPUs 1 and 2; change the GPU numbers in their worker threads to match your machine.

1. **Experiment 1**: `python3 diag/x1_night.py` trains the six runs of `x1_jobs.json` (libraries A, V, D; seeds 0
   and 1) to 100M steps on GPUs 1 and 2 and scores their checkpoints on the 210 evaluation motions (in the report, the
   seed-0 runs went on to 202M steps); `python3 diag/x1b_table.py`
   summarises them.
2. **Experiment 2**, open-loop scores of library V: `x2_zero.py --ckpt <any checkpoint> --clips <V.json> --rollouts 10
   --out $OPENDUCK_ROOT/diag/x2/V_zero.json`, run from `Open_Duck_Playground`.
3. **Experiment 2**, seed 1: `x2_pilot_s1.py` trains the parent on all 408 motions to 14.4M steps, scores them, builds
   the selections and continues four methods to 64.9M steps; `x2_phase1.py` then adds the other methods of seed 1 and
   runs seeds 2 and 3 the same way. `x2_phase1_an.py` writes the summary (`results/experiment2.json`).
4. **Ratio study**: `x2_ratio.py` (seed 1) and `x2_ratio_seeds.py` (seeds 2 and 3). 84 and 162 infeasible motions are
   drawn from library V of Experiment 2, the same draw in every seed (`x2_ratio_lists.py base`); 324 is Experiment 2
   itself; 632 is `data/ratio_632`. `x2_ratio_an.py` writes `results/ratio_study.json`.

Each PPO run uses 8,192 parallel environments. On our GPUs a 14.4M-step parent took about 15 minutes and a
continuation to 64.9M steps about 30 minutes, plus about 2 minutes per scored checkpoint (ten per method).

## Figures

`cd code/analysis` and run `python3 fig_x1.py out.pdf`, `python3 fig_main.py out.pdf 1,2,3`,
`python3 fig_types.py out.pdf 1,2,3` or `python3 fig_ratio3.py out.pdf`. They read `results/` and need matplotlib only.

The library generators (gait generation, inverse kinematics, keyframes, the infeasible versions) are in the working
repository of the project, [open-duck-curation](https://github.com/dk5426/open-duck-curation) (`curation/clips/`);
this repository ships the libraries they produced.
