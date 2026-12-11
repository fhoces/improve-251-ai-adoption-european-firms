#!/bin/bash
# Execution test on made-up data. All outputs go to a temporary folder that is
# deleted at the end; only test/RESULT.txt (passed or failed) is kept.
# Usage: bash test/run_test.sh   (from the WORK folder or anywhere)
HERE="$(cd "$(dirname "$0")" && pwd)"
CODE="$HERE/../code"
TMP="$(mktemp -d)"
python3 "$HERE/make_data.py" "$TMP/madeup.csv"
run() {  # $1 = output folder, rest = switches
  out="$1"; shift
  python3 "$CODE/01_match.py" --data "$TMP/madeup.csv" --out "$out" "$@" >/dev/null &&
  python3 "$CODE/02_table2.py" --data "$TMP/madeup.csv" --out "$out" "$@" >/dev/null &&
  python3 "$CODE/03_bootstrap.py" --data "$TMP/madeup.csv" --out "$out" --reps 20 --seed 7 "$@" >/dev/null
}
run "$TMP/default"; s1=$?
run "$TMP/iv" --iv; s2=$?
python3 "$HERE/check.py" "$TMP/madeup.csv" "$TMP/default" "$TMP/iv" "$HERE/RESULT.txt" "$s1" "$s2"
rm -rf "$TMP"
