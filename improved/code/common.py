"""Shared functions for the code written from Aldasoro and others,
"AI adoption, productivity and employment: Evidence from European firms",
EIB Working Paper 2026/02 (Table 2).

The authors published no code. Everything here is written from the paper text.
Every choice the paper does not settle is listed in out/choices.tsv; the switch
that controls it is named there.

Paper lines below refer to the text of the working paper (one line per PDF text line).
"""
import argparse
import sys

import numpy as np
import pandas as pd

MADE_UP_MARK = "MADE UP, FOR EXECUTION ONLY"

# Matching covariates (paper lines 572 to 576; Figure 6; Figure A.1 note).
MATCH_COVS = ["inv_per_emp_log", "bond_equity", "innovator", "monitor"]
# Lagged firm controls (paper lines 625 to 627; Table 2 note).
CONTROLS = ["inv_lag", "profit_lag", "leverage_lag", "log_assets_lag"]
REQUIRED = ["firm_id", "region", "country", "sector", "size_class", "age_group",
            "wave", "ai"] + MATCH_COVS
EU_REQUIRED = ["turnover", "employees"] + CONTROLS


def add_common_args(p):
    """Switches shared by the three scripts (see out/choices.tsv)."""
    p.add_argument("--data", required=True, help="input CSV, layout in out/layout.md")
    p.add_argument("--k", type=int, default=5, help="nearest neighbours (footnote 5: 5; robustness 3 and 7)")
    p.add_argument("--by-wave", action="store_true",
                   help="add the survey wave to the matching strata (default: sector x size class only)")
    p.add_argument("--pooled-logit", action="store_true",
                   help="one logit with stratum dummies instead of one logit per stratum")
    p.add_argument("--tie", choices=["zero", "one"], default="zero",
                   help="matched value when exactly half the neighbours adopt (only possible with fewer than k US rows or even k)")
    p.add_argument("--outcome", choices=["turnover", "value_added"], default="turnover",
                   help="labor productivity as log turnover per employee (Table 2) or log value added per employee (Table B.3)")
    p.add_argument("--iv", action="store_true",
                   help="columns 3 and 4 as two-stage least squares, matched value instruments actual adoption "
                        "(default: matched value replaces actual adoption in the same OLS, lines 653 to 662)")
    p.add_argument("--keep-singletons", action="store_true",
                   help="keep rows alone in their country-sector-wave cell (default: drop them)")
    return p


def load(path):
    """Read the input CSV. A first line equal to the made-up mark is skipped."""
    with open(path) as f:
        first = f.readline().strip().strip('"')
    skip = 1 if first == MADE_UP_MARK else 0
    df = pd.read_csv(path, skiprows=skip, dtype={"firm_id": str, "country": str, "sector": str,
                                                  "size_class": str, "age_group": str, "region": str})
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        sys.exit(f"input lacks columns: {missing}")
    if not set(df["region"].dropna().unique()) <= {"EU", "US"}:
        sys.exit("region must be EU or US")
    eu_missing = [c for c in EU_REQUIRED if c not in df.columns]
    if eu_missing:
        sys.exit(f"input lacks EU columns: {eu_missing}")
    df = df.reset_index(drop=True)
    df["row"] = np.arange(len(df))
    return df


# ---------------------------------------------------------------- matching

def _logit_pscore(X, d):
    """Propensity of being a US firm. Unpenalized logit; if it fails
    (perfect separation, singular design), fall back to a ridge logit."""
    import warnings
    import statsmodels.api as sm
    Xc = sm.add_constant(X, has_constant="add")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = sm.Logit(d, Xc).fit(disp=0, maxiter=200)
        p = res.predict(Xc)
        if np.all(np.isfinite(p)) and res.mle_retvals.get("converged", True):
            return np.asarray(p), "logit"
    except Exception:
        pass
    from sklearn.linear_model import LogisticRegression
    if len(np.unique(d)) < 2:
        return np.full(len(d), 0.5), "constant"
    m = LogisticRegression(C=1.0, max_iter=1000).fit(X, d)
    return m.predict_proba(X)[:, 1], "ridge-fallback"


def strata_cols(by_wave):
    return ["sector", "size_class"] + (["wave"] if by_wave else [])


def match(df, k=5, by_wave=False, pooled_logit=False, tie="zero", us=None):
    """Return a DataFrame indexed like the EU rows of df with columns
    matched (0, 1 or NaN) and n_neighbours, plus a list of (eu_row, us_row)
    neighbour pairs for the balance table.

    us: optional replacement set of US rows (used by the bootstrap)."""
    eu = df[df["region"] == "EU"]
    if us is None:
        us = df[df["region"] == "US"]
    eu = eu.dropna(subset=MATCH_COVS)
    us = us.dropna(subset=MATCH_COVS + ["ai"])
    keys = strata_cols(by_wave)

    pool = pd.concat([eu.assign(_us=0), us.assign(_us=1)], ignore_index=True)
    pool["_stratum"] = pool[keys].astype(str).agg("|".join, axis=1)
    pool["_p"] = np.nan
    if pooled_logit:
        X = pd.concat([pool[MATCH_COVS].astype(float),
                       pd.get_dummies(pool["_stratum"], drop_first=True, dtype=float)], axis=1).values
        pool["_p"], _ = _logit_pscore(X, pool["_us"].values)

    out_rows, out_val, out_n, pairs = [], [], [], []
    for s, g in pool.groupby("_stratum", sort=True):
        ge, gu = g[g["_us"] == 0], g[g["_us"] == 1]
        if len(ge) == 0:
            continue
        if len(gu) == 0:
            out_rows += list(ge["row"]); out_val += [np.nan] * len(ge); out_n += [0] * len(ge)
            continue
        if pooled_logit:
            p = g["_p"].values
        else:
            p, _ = _logit_pscore(g[MATCH_COVS].astype(float).values, g["_us"].values)
        is_us = g["_us"].values == 1
        pe, pu = p[~is_us], p[is_us]
        ai_u = gu["ai"].values.astype(float)
        kk = min(k, len(gu))
        dist = np.abs(pe[:, None] - pu[None, :])
        # stable sort: equal distances keep the order of the US rows in the file
        nn = np.argsort(dist, axis=1, kind="stable")[:, :kk]
        share = ai_u[nn].mean(axis=1)
        val = np.where(share > 0.5, 1.0, np.where(share < 0.5, 0.0, 1.0 if tie == "one" else 0.0))
        out_rows += list(ge["row"]); out_val += list(val); out_n += [kk] * len(ge)
        us_rows = gu["row"].values
        for i, r in enumerate(ge["row"].values):
            pairs += [(r, us_rows[j]) for j in nn[i]]
    res = pd.DataFrame({"row": out_rows, "matched": out_val, "n_neighbours": out_n}).set_index("row").sort_index()
    return res, pairs


def balance(df, pairs):
    """Standardized percentage bias of each matching covariate, EU minus US,
    before and after matching (Figure 6). After matching, the US side is the
    set of matched neighbours, each counted once per match."""
    eu = df[df["region"] == "EU"].dropna(subset=MATCH_COVS)
    us = df[df["region"] == "US"].dropna(subset=MATCH_COVS)
    mus = df.set_index("row").loc[[u for _, u in pairs]]
    meu = df.set_index("row").loc[sorted({e for e, _ in pairs})]
    rows = []
    for c in MATCH_COVS:
        sd = np.sqrt((eu[c].var() + us[c].var()) / 2)
        before = 100 * (eu[c].mean() - us[c].mean()) / sd if sd > 0 else np.nan
        after = 100 * (meu[c].mean() - mus[c].mean()) / sd if sd > 0 else np.nan
        rows.append({"covariate": c, "bias_before_pct": before, "bias_after_pct": after})
    return pd.DataFrame(rows)


# -------------------------------------------------------------- regression

def outcome(df, which="turnover"):
    num = df["turnover"] if which == "turnover" else df["value_added"]
    with np.errstate(divide="ignore", invalid="ignore"):
        y = np.log(num / df["employees"])
    return y.where(np.isfinite(y))


def _demean(M, groups):
    """Subtract group means (country-sector-wave fixed effects)."""
    M = pd.DataFrame(M)
    return (M - M.groupby(groups).transform("mean")).values


def fe_regress(d, y, regs, endog=None, instrument=None, keep_singletons=False, se=True):
    """Equation (1): y on regs plus size-group and age-group dummies,
    with country-sector-wave fixed effects absorbed.

    If endog and instrument are given, endog is instrumented by instrument
    (two-stage least squares). Returns a dict with coefficients, clustered
    standard errors (cluster = country-sector-wave), N, R2 and adjusted R2.
    """
    d = d.copy()
    d["_y"] = y
    need = ["_y"] + regs + ([endog, instrument] if endog else []) + ["size_class", "age_group", "country", "sector", "wave"]
    d = d.dropna(subset=need)
    d["_csw"] = d["country"].astype(str) + "|" + d["sector"].astype(str) + "|" + d["wave"].astype(str)
    if not keep_singletons:
        n = d.groupby("_csw")["_csw"].transform("size")
        d = d[n > 1]
    dummies = pd.get_dummies(d[["size_class", "age_group"]].astype(str), drop_first=True, dtype=float)
    xnames = ([endog] if endog else []) + regs
    X = pd.concat([d[xnames].astype(float), dummies], axis=1)
    names = list(X.columns)
    g = d["_csw"].values
    yt = _demean(d[["_y"]].values, g).ravel()
    Xt = _demean(X.values, g)
    if endog:
        Zcols = [instrument] + regs
        Z = pd.concat([d[Zcols].astype(float), dummies], axis=1)
        Zt = _demean(Z.values, g)
        # first stage fitted values for all regressors
        coef_fs, *_ = np.linalg.lstsq(Zt, Xt, rcond=None)
        Xh = Zt @ coef_fs
        beta, *_ = np.linalg.lstsq(Xh, yt, rcond=None)
        u = yt - Xt @ beta
        Xs = Xh
    else:
        beta, *_ = np.linalg.lstsq(Xt, yt, rcond=None)
        u = yt - Xt @ beta
        Xs = Xt
    N, K = Xt.shape
    out = {"coef": dict(zip(names, beta)), "N": N}
    yraw = d["_y"].values
    tss = ((yraw - yraw.mean()) ** 2).sum()
    ssr = (u ** 2).sum()
    G_fe = pd.Series(g).nunique()
    out["r2"] = 1 - ssr / tss
    out["adj_r2"] = 1 - (1 - out["r2"]) * (N - 1) / (N - K - G_fe)
    if se:
        bread = np.linalg.pinv(Xs.T @ Xs)
        meat = np.zeros((K, K))
        dfu = pd.DataFrame(Xs * u[:, None])
        sums = dfu.groupby(g).sum().values
        meat = sums.T @ sums
        G = len(sums)
        # small-sample factor as in Stata with fixed effects nested in clusters:
        # absorbed effects not counted in K
        c = G / (G - 1) * (N - 1) / (N - K - 1)
        V = c * bread @ meat @ bread
        out["se"] = dict(zip(names, np.sqrt(np.clip(np.diag(V), 0, None))))
    return out


def table2_columns(df, matched, args, se=True):
    """The four columns of Table 2. matched: Series of US-matched values indexed by row."""
    eu = df[df["region"] == "EU"].copy()
    eu["ai_us"] = matched.reindex(eu["row"]).values
    y = outcome(eu, args.outcome)
    cols = {}
    cols["1"] = fe_regress(eu, y, ["ai"], keep_singletons=args.keep_singletons, se=se)
    cols["2"] = fe_regress(eu, y, ["ai"] + CONTROLS, keep_singletons=args.keep_singletons, se=se)
    if args.iv:
        cols["3"] = fe_regress(eu, y, [], endog="ai", instrument="ai_us", keep_singletons=args.keep_singletons, se=se)
        cols["4"] = fe_regress(eu, y, CONTROLS, endog="ai", instrument="ai_us", keep_singletons=args.keep_singletons, se=se)
    else:
        cols["3"] = fe_regress(eu, y, ["ai_us"], keep_singletons=args.keep_singletons, se=se)
        cols["4"] = fe_regress(eu, y, ["ai_us"] + CONTROLS, keep_singletons=args.keep_singletons, se=se)
    return cols


def key_var(col, args):
    """Name of the adoption regressor in a column."""
    if col in ("1", "2") or args.iv:
        return "ai"
    return "ai_us"


def columns_to_frame(cols, args):
    shown = ["ai", "ai_us"] + CONTROLS
    recs = []
    for c, r in cols.items():
        for v in shown:
            if v in r["coef"]:
                name = v
                if args.iv and c in ("3", "4") and v == "ai":
                    name = "ai_instrumented_by_ai_us"
                recs.append({"column": c, "variable": name, "coef": r["coef"][v],
                             "se": r.get("se", {}).get(v, np.nan), "se_type": "clustered_csw"})
        recs.append({"column": c, "variable": "N", "coef": r["N"], "se": np.nan, "se_type": ""})
        recs.append({"column": c, "variable": "R2", "coef": r["r2"], "se": np.nan, "se_type": ""})
        recs.append({"column": c, "variable": "adj_R2", "coef": r["adj_r2"], "se": np.nan, "se_type": ""})
    return pd.DataFrame(recs)


def parser(desc):
    return add_common_args(argparse.ArgumentParser(description=desc))
