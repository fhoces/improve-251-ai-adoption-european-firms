"""Read the outputs of a test run and write passed or failed for each check.
Prints and writes no number. Usage: python3 check.py DATA.csv RUN_DEFAULT RUN_IV RESULT.txt STATUS_DEFAULT STATUS_IV"""
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from common import load  # noqa: E402

data, run_d, run_iv, result, st_d, st_iv = sys.argv[1:7]
PLANTED = 0.10  # same value as in make_data.py

def ok(b):
    return "passed" if b else "failed"

lines = []
fin_d = st_d == "0" and os.path.exists(os.path.join(run_d, "table2.csv"))
fin_iv = st_iv == "0" and os.path.exists(os.path.join(run_iv, "table2.csv"))
lines.append(f"Scripts 01, 02 and 03 finish, default (matched value in the OLS), 20 replications: {ok(fin_d)}")
lines.append(f"Scripts 01, 02 and 03 finish, --iv (two-stage least squares), 20 replications: {ok(fin_iv)}")

df = load(data)
n_eu = (df["region"] == "EU").sum()
for name, run in (("default", run_d), ("--iv", run_iv)):
    try:
        m = pd.read_csv(os.path.join(run, "matched.csv"))
        good = len(m) == n_eu and m["matched"].notna().all() and set(m["matched"].unique()) <= {0, 1}
    except Exception:
        good = False
    lines.append(f"Every EU firm-year gets a matched value of 0 or 1 ({name} run): {ok(good)}")

try:
    T = pd.read_csv(os.path.join(run_iv, "table2.csv"))
    for c in ("3", "4"):
        r = T[(T["column"].astype(str) == c) & (T["variable"] == "ai_instrumented_by_ai_us")].iloc[0]
        inside = r["coef"] - 1.96 * r["se"] <= PLANTED <= r["coef"] + 1.96 * r["se"]
        boot = str(r["se_type"]).startswith("bootstrap")
        lines.append(f"Planted effect inside the bootstrap 95 percent interval (normal approximation), column {c}, --iv run: {ok(inside and boot)}")
except Exception:
    lines.append("Planted effect inside the bootstrap 95 percent interval, --iv run: failed (no output)")

with open(result, "w") as f:
    f.write("Test of the code for Table 2 on made-up data (header line MADE UP, FOR EXECUTION ONLY).\n")
    f.write("Only passed or failed is recorded; no number from the made-up data is kept.\n\n")
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
