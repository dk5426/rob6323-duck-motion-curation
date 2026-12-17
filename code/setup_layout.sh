#!/bin/bash
# Build the folder layout the scripts expect, from this repository, under $OPENDUCK_ROOT:
#   Open_Duck_Playground/                     the trainer (clone it yourself, see code/README.md)
#   open-duck-curation/data/                  clips_x1 (Exp. 1), clips_x1b2 (Exp. 2), clips_x1b4 (632 infeasible), clips_x3 (Exp. 3)
#   open-duck-curation/curation/eval/         eval_clips.py
#   open-duck-curation/curation/study/        FastSAC and the continued-training entry point
#   diag/                                     experiment and analysis scripts; diag/x1_early/ the standing-still reference
#   tools/launch_train.sh
set -eu
ROOT=${OPENDUCK_ROOT:?set OPENDUCK_ROOT}; REPO=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$ROOT/open-duck-curation/data" "$ROOT/open-duck-curation/curation/eval" "$ROOT/open-duck-curation/curation/study" \
         "$ROOT/diag/x1_early" "$ROOT/diag/x2" "$ROOT/diag/x2t" "$ROOT/diag/x3" "$ROOT/diag/fsac" "$ROOT/tools" "$ROOT/runs" "$ROOT/locks"
ln -sfn "$REPO/data/experiment1" "$ROOT/open-duck-curation/data/clips_x1"
ln -sfn "$REPO/data/experiment2" "$ROOT/open-duck-curation/data/clips_x1b2"
ln -sfn "$REPO/data/ratio_632"   "$ROOT/open-duck-curation/data/clips_x1b4"
ln -sfn "$REPO/data/experiment3" "$ROOT/open-duck-curation/data/clips_x3"
ln -sf "$REPO/code/eval_clips.py" "$ROOT/open-duck-curation/curation/eval/eval_clips.py"
for f in "$REPO"/code/learners/*.py; do ln -sf "$f" "$ROOT/open-duck-curation/curation/study/"; done
for f in "$REPO"/code/experiments/* "$REPO"/code/analysis/*.py; do ln -sf "$f" "$ROOT/diag/"; done
ln -sf "$REPO/code/reference/still_travel.json" "$REPO/code/reference/motion.npz" "$ROOT/diag/x1_early/"
ln -sf "$REPO/code/launch_train.sh" "$ROOT/tools/launch_train.sh"
echo "layout ready under $ROOT"
