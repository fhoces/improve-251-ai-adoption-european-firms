# Code for Table 2 of "AI adoption, productivity and employment: Evidence from European firms"

Aldasoro and others, EIB Working Paper 2026/02 (also BIS Working Paper 1325 and CEPR DP21082).

The authors published no code and no data. This folder holds Python code written from the paper's text. It matches each EU firm to US firms, builds the US-matched adoption value, and estimates the four columns of Table 2 (effect of AI adoption on log labor productivity) with the paper's bootstrap. It has not been run on the authors' data, so it cannot show that it reproduces their numbers. On made-up files it runs end to end (test/RESULT.txt).

Paper lines below refer to the text of the working paper, one line per PDF text line.

## Scripts (code/)

| Script | What it does | Paper |
|---|---|---|
| `common.py` | loading, the matching, the fixed-effect regression, shared switches | |
| `01_match.py` | propensity score of being a US firm (logit) on the four matching covariates, within sector x size-class strata; the 5 nearest US firm-years of each EU firm-year; matched value 1 if most neighbours adopt AI. Writes `matched.csv` and `balance.csv` (standardized bias before and after matching, as in Figure 6) | lines 568 to 613, footnote 7 (646 to 647), Figure 6 |
| `02_table2.py` | equation (1): columns 1 and 2 with actual adoption (standard errors clustered by country-sector-wave), columns 3 and 4 with the US-matched value; size, age and country-sector-wave fixed effects. Writes `table2_point.csv` | lines 618 to 632, Table 2 and its note |
| `03_bootstrap.py` | resamples US firms with replacement within each sector x size-class stratum, keeps the EU sample fixed, redoes the matching and re-estimates columns 3 and 4; the standard deviation of the replications is the standard error. Writes `boot_draws.csv` and `table2.csv` | lines 653 to 663 |

## Input

One CSV file, one row per firm and survey wave, EU and US firms together. The columns, their types and the paper lines are in `out/layout.md`.

## How to run

Python 3 with pandas, numpy, statsmodels and scikit-learn.

```
python3 code/01_match.py     --data firms.csv --out results
python3 code/02_table2.py    --data firms.csv --out results
python3 code/03_bootstrap.py --data firms.csv --out results --reps 500
```

Give the same switches to all three scripts. `results/table2.csv` is the table: one line per column and variable, with the coefficient, the standard error and its type (clustered for columns 1 and 2, bootstrap for columns 3 and 4), then N, R-squared and adjusted R-squared.

Test on made-up data: `bash test/run_test.sh`. It writes a made-up panel to a temporary folder, runs the three scripts twice with 20 replications (default, and `--iv`), writes passed or failed for each check to `test/RESULT.txt`, and deletes the temporary folder.

## Switches

Every choice the paper leaves open is listed in `out/choices.tsv` with the paper line that bears on it. The switches:

| Switch | Default | Other reading | Paper |
|---|---|---|---|
| `--iv` | the US-matched value replaces actual adoption in the same OLS | two-stage least squares, the matched value instruments actual adoption | 625, 654, 661 to 662 against 166 and 170 |
| `--k` | 5 | 3 or 7 (the paper's robustness) | 607 to 613 |
| `--by-wave` | strata are sector x size class | strata also split by survey wave | 572, 660 |
| `--pooled-logit` | one logit per stratum | one logit with stratum dummies | 572 to 573 |
| `--tie` | exactly half adopting gives 0 | gives 1 | 646 to 647 |
| `--outcome` | log turnover per employee | log value added per employee (Table B.3) | Table 2 note, 893 to 894 |
| `--keep-singletons` | rows alone in their country-sector-wave cell are dropped | kept | 631 |
| `--reps`, `--seed` | 500 replications | fewer for tests | 659 |

The default for columns 3 and 4 is not two-stage least squares. The paper calls the approach an IV strategy (line 166), but it says the matched value enters as "predicted values of AI adoption" in "the same OLS specification" (lines 654 and 661 to 662). Table 2 also prints "AI adoption (US-based)" in place of the actual adoption row. `--iv` gives the two-stage reading.

## What the test shows and does not show

The made-up panel plants a known effect of adoption on productivity. An unobserved firm trait raises both adoption and productivity, so ordinary least squares on actual adoption is biased. The planted-effect check runs under `--iv`, where the target is the planted effect itself. Under the default, the coefficient is the planted effect times the first-stage slope, which has no fixed value to check against. The test shows that the code runs and that every EU firm-year gets a matched value. It does not show that the code reproduces the paper's numbers. Only a run on the EIBIS and ORBIS data can show that. No number from the made-up files is kept anywhere.

The paper's bootstrap holds the EU sample fixed and resamples only US firms (lines 660 to 661). Its standard errors therefore leave out the sampling variation of the EU firms. The code follows the paper here.

## Data access (as far as known, not checked)

- EIBIS (EIB Investment Survey): firm-level survey microdata of the European Investment Bank. The EIB releases them to researchers on request, through its own access procedure. They include the US sample surveyed since 2019.
- ORBIS (Moody's, formerly Bureau van Dijk): commercial firm accounts, available by licence. The paper says EIBIS is complemented with ORBIS financial statements (lines 305 to 310). Whether a matched file comes with EIBIS access was not checked.

## Folder

- `code/`: the scripts.
- `test/`: `make_data.py` (made-up panel, header line `MADE UP, FOR EXECUTION ONLY`), `run_test.sh`, `check.py`, `RESULT.txt`.
- `out/`: `layout.md` (input layout) and `choices.tsv` (every unsettled choice).
