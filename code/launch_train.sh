#!/bin/bash
# Train one run on one GPU: launch_train.sh <gpu> <run_name> <num_timesteps> [extra runner.py args...]
# The experiment queues call it as $OPENDUCK_ROOT/tools/launch_train.sh. The run goes to $OPENDUCK_ROOT/runs/<run_name>;
# a run that finished writes "exit rc=0" to its launch.txt, which the queues check.
# Exit 3 if the GPU already has a process (the queues wait and retry), unless ALLOW_BUSY_GPU=1 (the queues set it with
# --overlap, where the previous arm's evaluation shares the GPU). TRAIN_ENTRY replaces the default trainer script.
set -u
GPU=$1; RUN=$2; STEPS=$3; shift 3
ROOT=${OPENDUCK_ROOT:?set OPENDUCK_ROOT}; OUT=$ROOT/runs/$RUN
BUSY=$(nvidia-smi -i "$GPU" --query-compute-apps=pid --format=csv,noheader | wc -l)
if [ "$BUSY" != "0" ] && [ "${ALLOW_BUSY_GPU:-0}" != "1" ]; then echo "GPU $GPU has $BUSY process(es); not launching"; exit 3; fi
mkdir -p "$OUT"; cd "$ROOT/Open_Duck_Playground"
export CUDA_VISIBLE_DEVICES=$GPU XLA_PYTHON_CLIENT_PREALLOCATE=false XLA_PYTHON_CLIENT_MEM_FRACTION=${MEM_FRACTION:-0.75}
git rev-parse HEAD > "$OUT/git_head.txt"; git diff > "$OUT/git_diff.patch"
cp playground/open_duck_mini_v2/data/polynomial_coefficients.pkl "$OUT/"
echo "$(date -Is) start gpu=$GPU steps=$STEPS args=$*" >> "$OUT/launch.txt"
uv run "${TRAIN_ENTRY:-playground/open_duck_mini_v2/runner.py}" --task flat_terrain_backlash --num_timesteps "$STEPS" \
  --output_dir "$OUT" "$@" > "$OUT/train.log" 2>&1
RC=$?; echo "$(date -Is) exit rc=$RC" >> "$OUT/launch.txt"; exit $RC
