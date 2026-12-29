#!/usr/bin/env bash
# Runs the 3D model viewer and nothing else. The Style Guide Agent may run only this. Usage: orchestration/view_model.sh <model> <out folder> [viewer options]
cd "$(dirname "$0")/.." || exit 1
exec python3 -I -B agent_design/3d_model_pipeline/reference/view_glb.py "$@"
