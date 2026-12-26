#!/bin/bash
# verify.sh WORKDIR      repeats every check (about a minute).  The last line must be ALL OK.
set -euo pipefail
mkdir -p "${1:?folder for work files}"; W=$(cd "$1" && pwd); cd "$(dirname "$0")"
g++ -O2 -std=c++17 -o "$W/check_b" paths/check_b.cpp
echo "== paths on given solids"
python3 -B paths/check_a.py paths/*.txt
"$W/check_b" paths/*.txt
echo "== Table 1"
python3 -B mirrors/count_a.py
python3 -B mirrors/count_b.py
echo "== tests"
python3 -B tests/known_answer.py
python3 -B tests/damaged.py "$W/check_b" "$W/damaged"
python3 -B tests/random_bipyramids.py "$W/check_b" "$W/random" 300
echo "ALL OK"
