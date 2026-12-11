"""Write a made-up panel of EU and US firms for an execution test only.
Nothing in it is real. The data-generating process and the seed were fixed
before the first run. Usage: python3 make_data.py OUTPUT.csv
"""
import sys
import zlib
import numpy as np
import pandas as pd

PLANTED = 0.10          # planted effect of actual adoption on log labor productivity
SEED = 251
rng = np.random.default_rng(SEED)
EU_COUNTRIES = ["AA", "BB", "CC", "DD"]
SECTORS = ["manufacturing", "services", "construction"]
SIZES = ["micro", "small", "medium", "large"]
AGES = ["<5", "5-10", "10-20", ">20"]
WAVES = [2021, 2022, 2023]

def firms(n, region):
    f = pd.DataFrame({
        "firm_id": [f"{region}{i:05d}" for i in range(n)],
        "region": region,
        "country": rng.choice(EU_COUNTRIES, n) if region == "EU" else "US",
        "sector": rng.choice(SECTORS, n),
        "size_idx": rng.integers(0, 4, n),
        "age_group": rng.choice(AGES, n),
        "c": rng.normal(0, 1, n),          # unobserved firm quality: raises adoption and productivity
    })
    f["size_class"] = [SIZES[i] for i in f["size_idx"]]
    return f

rows = []
for region, n in (("EU", 1200), ("US", 150)):
    f = firms(n, region)
    us = region == "US"
    for w in WAVES:
        g = f.copy()
        g["wave"] = w
        m = len(g)
        g["inv_per_emp_log"] = rng.normal(8 + 0.3 * g["size_idx"] + (0.5 if us else 0), 1, m)
        g["bond_equity"] = rng.binomial(1, 0.08 if us else 0.04, m)
        g["innovator"] = rng.binomial(1, 0.5 if us else 0.4, m)
        g["monitor"] = rng.binomial(1, 0.6 if us else 0.45, m)
        idx = (-1.5 + 0.4 * (g["inv_per_emp_log"] - 8) + 0.8 * g["monitor"] + 0.5 * g["innovator"]
               + 0.4 * g["bond_equity"] + 0.7 * g["c"] + rng.logistic(0, 1, m))
        g["ai"] = (idx > 0).astype(int)
        g["inv_lag"] = rng.normal(0.1, 0.3, m)
        g["profit_lag"] = rng.normal(0.1, 0.1, m)
        g["leverage_lag"] = rng.uniform(0, 0.5, m)
        g["log_assets_lag"] = rng.normal(15 + g["size_idx"], 1, m)
        g["employees"] = np.round(np.exp(rng.normal(1.5 + 1.2 * g["size_idx"], 0.3, m))) + 5
        csw = (g["country"] + g["sector"] + g["wave"].astype(str)).map(lambda s: (zlib.crc32(s.encode()) % 100) / 200.0)
        size_fe = 0.05 * g["size_idx"]
        age_fe = g["age_group"].map({"<5": 0.0, "5-10": 0.03, "10-20": 0.05, ">20": 0.06})
        ylp = (11 + PLANTED * g["ai"] + 0.5 * g["c"] + 0.3 * g["profit_lag"] - 0.2 * g["leverage_lag"]
               + 0.2 * (g["log_assets_lag"] - 15) + 0.01 * g["inv_lag"] + size_fe + age_fe + csw
               + rng.normal(0, 0.5, m))
        g["turnover"] = np.exp(ylp) * g["employees"]
        g["value_added"] = g["turnover"] * 0.4
        rows.append(g)
df = pd.concat(rows, ignore_index=True).drop(columns=["size_idx", "c"])
with open(sys.argv[1], "w") as fh:
    fh.write("MADE UP, FOR EXECUTION ONLY\n")
    df.to_csv(fh, index=False)
