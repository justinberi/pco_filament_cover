#!/usr/bin/env bash
# Rebuild the SolidCraft model, STEP and print STLs from design/parameters.json, then check them.
#   tools/make_cad.sh
# Needs solidcraft-cli on PATH. Memory is capped at 10 GB (systemd-run), as agreed for this machine.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/gen_concepts.py > /dev/null          # dimension checks (exits 1 on a failure)
python3 tools/build_cad.py
mkdir -p cad/stl
cap=(systemd-run --user --scope -q -p MemoryMax=10G)
command -v systemd-run > /dev/null || cap=()
"${cap[@]}" solidcraft-cli run cad/build/cover.json --save cad/pco_filament_cover.sc
"${cap[@]}" solidcraft-cli run cad/build/checks.json --in cad/pco_filament_cover.sc --results --quiet --json-out cad/model_checks.json
python3 tools/check_model.py
python3 tools/check_stl.py
