#!/bin/bash
# Torch venv for FastSAC at $OPENDUCK_ROOT/fasttd3/.venv: the Playground venv's packages plus torch 2.8.0 (CUDA 12.8).
set -e; cd "${OPENDUCK_ROOT:?set OPENDUCK_ROOT}"
mkdir -p fasttd3; [ -d fasttd3/.venv ] || uv venv fasttd3/.venv --python 3.12
uv pip freeze --python Open_Duck_Playground/.venv/bin/python > fasttd3/playground_freeze.txt
uv pip install --python fasttd3/.venv/bin/python -r fasttd3/playground_freeze.txt
uv pip install --python fasttd3/.venv/bin/python torch==2.8.0
# mujoco_playground clones the large mujoco_menagerie on first import if this folder is missing; Open Duck does not use it
M=lib/python3.12/site-packages/mujoco_playground/external_deps/mujoco_menagerie
mkdir -p fasttd3/.venv/$M && cp -r Open_Duck_Playground/.venv/$M/. fasttd3/.venv/$M/
fasttd3/.venv/bin/python -c "import torch, jax; print(torch.__version__, torch.cuda.is_available(), jax.devices())"
