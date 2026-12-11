"""Step 3: bootstrap standard errors of columns 3 and 4 (paper lines 653 to 663).
Each replication resamples US firms with replacement within each sector x
size-class stratum, keeps the EU sample fixed, redoes the matching for every EU
firm and re-estimates columns 3 and 4. The standard error is the standard
deviation of the replicated coefficients.

Writes OUT/boot_draws.csv (one line per replication) and OUT/table2.csv
(table2_point.csv with the bootstrap standard errors in columns 3 and 4).
"""
import os
import numpy as np
import pandas as pd
from common import parser, load, match, table2_columns, key_var, CONTROLS

p = parser(__doc__)
p.add_argument("--out", required=True, help="output folder (must hold table2_point.csv from step 2)")
p.add_argument("--reps", type=int, default=500, help="replications (paper: 500; use fewer for tests)")
p.add_argument("--seed", type=int, default=1)
a = p.parse_args()
df = load(a.data)
rng = np.random.default_rng(a.seed)
us = df[df["region"] == "US"]
# resampling strata are sector x size class (line 660), whatever --by-wave says
groups = []
for _, g in us.groupby(["sector", "size_class"]):
    groups.append(({i: grp for i, grp in g.groupby("firm_id")}, g["firm_id"].unique()))

draws = []
for r in range(a.reps):
    parts = []
    for by_id, ids in groups:
        pick = rng.choice(ids, size=len(ids), replace=True)
        parts += [by_id[i] for i in pick]
    us_b = pd.concat(parts)
    res, _ = match(df, k=a.k, by_wave=a.by_wave, pooled_logit=a.pooled_logit, tie=a.tie, us=us_b)
    cols = table2_columns(df, res["matched"], a, se=False)
    rec = {"rep": r + 1}
    for c in ("3", "4"):
        for v in [key_var(c, a)] + (CONTROLS if c == "4" else []):
            rec[f"col{c}_{v}"] = cols[c]["coef"][v]
    draws.append(rec)
D = pd.DataFrame(draws)
D.to_csv(os.path.join(a.out, "boot_draws.csv"), index=False)

T = pd.read_csv(os.path.join(a.out, "table2_point.csv"))
for c in ("3", "4"):
    for v in [key_var(c, a)] + (CONTROLS if c == "4" else []):
        name = "ai_instrumented_by_ai_us" if (a.iv and v == "ai") else v
        sel = (T["column"].astype(str) == c) & (T["variable"] == name)
        T.loc[sel, "se"] = D[f"col{c}_{v}"].std(ddof=1)
        T.loc[sel, "se_type"] = f"bootstrap_{a.reps}"
T.to_csv(os.path.join(a.out, "table2.csv"), index=False)
print("wrote", os.path.join(a.out, "table2.csv"), "and boot_draws.csv")
