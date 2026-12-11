"""Step 1: match each EU firm-year to its k nearest US firm-years by propensity
score within sector x size-class strata, and set the US-matched adoption value
by the majority rule (paper lines 568 to 576, footnotes 5 and 7, Figure 6).

Writes OUT/matched.csv (row, firm_id, wave, matched, n_neighbours) and
OUT/balance.csv (standardized percentage bias before and after matching).
"""
import os
from common import parser, load, match, balance

p = parser(__doc__)
p.add_argument("--out", required=True, help="output folder")
a = p.parse_args()
os.makedirs(a.out, exist_ok=True)
df = load(a.data)
res, pairs = match(df, k=a.k, by_wave=a.by_wave, pooled_logit=a.pooled_logit, tie=a.tie)
res = res.join(df.set_index("row")[["firm_id", "wave"]])
res.reset_index().to_csv(os.path.join(a.out, "matched.csv"), index=False)
balance(df, pairs).to_csv(os.path.join(a.out, "balance.csv"), index=False)
print("wrote", os.path.join(a.out, "matched.csv"), "and balance.csv")
