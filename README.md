# Improvement of "AI adoption, productivity and employment: Evidence from European firms" (Aldasoro and others)

EIB Working Paper 2026/02, also BIS Working Paper 1325 and CEPR Discussion Paper 21082.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code and no data, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code for Table 2 of the paper (the effect of AI adoption on labor productivity, with the US-matched instrument and the paper's bootstrap), its input layout, every choice the paper leaves open, and a test on made-up files | the census project |

## How to get the data

The code needs the EIB Investment Survey (EIBIS) matched to ORBIS firm accounts. Neither is public: EIBIS microdata are
released by the European Investment Bank to researchers on request, and ORBIS is licensed by Moody's (as far as known,
not checked). See `improved/README.md`, section "Data access".

## Running

Python 3 with pandas, numpy, statsmodels and scikit-learn. With the data in one CSV laid out as in `improved/out/layout.md`:

    python3 improved/code/01_match.py     --data firms.csv --out results
    python3 improved/code/02_table2.py    --data firms.csv --out results
    python3 improved/code/03_bootstrap.py --data firms.csv --out results --reps 500

The test on made-up files: `bash improved/test/run_test.sh` (writes passed or failed to `improved/test/RESULT.txt`).
