# Code

These are the scripts that produced the results in the report. Paths come from the environment variable
`OPENDUCK_ROOT`, and `setup_layout.sh` builds the folder layout the scripts expect there from this repository.

## Setup (Linux, NVIDIA GPU)

```bash
export OPENDUCK_ROOT=$HOME/openduck            # any empty folder
mkdir -p $OPENDUCK_ROOT && cd $OPENDUCK_ROOT
git clone https://github.com/apirrone/Open_Duck_Playground.git && cd Open_Duck_Playground
git checkout -b local b9be205                  # the upstream commit our changes apply to
git am <this repo>/code/patches/open_duck_playground/*.patch
cp <this repo>/code/patches/locks/playground.uv.lock uv.lock && uv sync
bash <this repo>/code/setup_layout.sh
bash <this repo>/code/learners/setup_fastsac_env.sh   # FastSAC only: a second venv with torch
```

The patches are our changes to Open_Duck_Playground. The ones used here are 0010 to 0016: the motion-tracking
environment (`tracking.py`), the residual action on the next reference pose, and the corrections the experiments switch
on through `TRACKING_OVERRIDES`. The earlier patches pin dependencies and add tasks not used here.

## Files

| File | Role |
|---|---|
| `launch_train.sh` | trains one run on one GPU (PPO by default, `TRAIN_ENTRY` for another learner); the queues call it |
| `eval_clips.py` | rolls a checkpoint out on a list of motions (10 rollouts each) and writes per-motion errors and falls |
| `experiments/selection.py` | the selection rules: type-normalised fixed count and threshold, raw error, random |
| `experiments/x1_stats.py` | motion skill, coverage and the standing-still reference (`reference/`) |
| `experiments/x1_*`, `x2_*` | Experiment 1, Experiment 2 and the contamination levels (fixed count and baselines) |
| `experiments/x2t_*` | the threshold rule on Experiment 2 and the contamination levels |
| `experiments/x3_*` | Experiment 3 (dynamically infeasible motions) |
| `experiments/fsac_*` | FastSAC with the selection at PPO's coverage |
| `learners/` | FastSAC (ported from Holosoma) and the entry point that continues a saved FastSAC policy |
| `analysis/` | the summaries (`x1b_table.py`, `x2_phase1_an.py`, `x2_ratio_an.py`), the figures (`fig_*.py`), the skill-by-type table (`table_types.py`) and the motion GIFs |

Internal arm names: `perfect` = Oracle, `everything` = Full library, `random` = Random. Fixed count, threshold and raw
error are `within_policy`, `thr_policy`, `raw_policy` in Experiment 2, `within_v5`, `thr_v5`, `raw_v5` in Experiment 3
and `keep84`, `thr`, `raw` for FastSAC. `within_zero` / `openloop` = Open-loop; `phys_within`, `phys_cal`,
`phys_strict` = the physics checks of Experiment 3.

## Rerunning the experiments

Each queue is restartable: finished runs and existing outputs are skipped. Run them from `$OPENDUCK_ROOT/diag`.

1. **Experiment 1:** `python3 x1_night.py` trains libraries A, V and D (seeds 0 and 1) and scores their checkpoints;
   `x1b_table.py` summarises them (`results/experiment1.json`).
2. **Experiment 2, fixed count and baselines:** `x2_zero.py --ckpt <any checkpoint> --clips <V.json> --rollouts 10
   --out diag/x2/V_zero.json` (open-loop scores, run from `Open_Duck_Playground`), then `x2_pilot_s1.py` and
   `x2_phase1.py` (parents, scores, selections, arms for seeds 1 to 3). `x2_phase1_an.py` writes
   `results/experiment2.json`.
3. **Contamination levels:** `x2_ratio.py` (seed 1) and `x2_ratio_seeds.py` (seeds 2 and 3); `x2_ratio_an.py` writes
   `results/ratio_study.json`.
4. **Threshold (Experiment 2 and contamination levels):** `x2t_lists.py`, then `x2t_run.py`; `x2t_an.py` writes
   `results/threshold.json`.
5. **FastSAC:** `fsac_run.py`; `fsac_an.py` writes `results/fastsac.json`.
6. **Experiment 3:** `python3 x3_run.py --gpus 0 --seeds 1 2 3 --arms everything perfect within_v5 thr_v5 raw_v5
   random phys_within phys_cal phys_strict --overlap`, and `--seeds 4 5 6 --arms thr_v5 phys_within`; `x3_an.py`
   writes `results/experiment3.json`. For the take-off check, score each parent with
   `EVAL_DUMP=diag/x3/hdump_B_s<seed>.npz eval_clips.py --clips B.json ...` and run `x3_h95.py`.

Each PPO run uses 8,192 parallel environments and FastSAC 1,024. On one RTX 5090 a 14.4M-step PPO parent takes about
4 minutes, a PPO continuation to 64.9M about 8 minutes, a FastSAC continuation to 25.2M about 20 minutes, and each
scored checkpoint about 1 minute.

## Figures

`cd code/analysis` and run `python3 fig_x1.py out.pdf`, `fig_main.py` or `fig_x3.py` the same way; `python3
table_types.py` prints the skill-by-type table. They read `results/` and need matplotlib only.

The motion generators (gait generation, inverse kinematics, keyframes, the infeasible versions) are in the project's
working repository, [open-duck-curation](https://github.com/dk5426/open-duck-curation) (`curation/clips/`); this
repository ships the libraries they produced.
