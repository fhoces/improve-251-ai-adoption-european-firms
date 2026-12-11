# Improvement report: AI adoption, productivity and employment in European firms

| | |
|---|---|
| Study | AI adoption, productivity and employment: Evidence from European firms |
| Authors | Inaki Aldasoro, Leonardo Gambacorta, Rozalia Pal, Debora Revoltella, Christoph Weiss and Marcin Wolski, 2026 |
| Version used | EIB Working Paper 2026/02, title page dated December 8, 2025 (https://doi.org/10.2867/1772538) |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the authors' data; mark "our code" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan and code), under the census project's improvement protocol |
| Cost | 3.49 dollars at list prices (search and plan 0.57, code 2.92) |

## 1. Summary
The paper estimates that AI adoption raises the labor productivity of EU firms by about 4 percent (Table 2, column 4),
using the adoption of matched US firms as an external source of variation. The authors published no code and their
data are not public. This repository adds Python code, written from the paper, that would produce Table 2 from the
EIBIS and ORBIS data; it raises the census score from 3 to 4 of 7, because code now exists, while the result itself
still cannot be re-run without the data.

## 2. What the authors published
The paper only. No code, no data, no availability statement. Searched on 17 November and 10 December 2026: the EU
Publications Office page of the working paper, the BIS page of WP 1325, GitHub, Harvard Dataverse, Zenodo and OSF.
None holds materials of the authors.

## 3. What was improved
`improved/code/` holds three scripts. The first matches each EU firm-year to its five nearest US firm-years on a
propensity score within sector and size strata, and sets the US-matched adoption value by majority. The second
estimates the four columns of Table 2 with the paper's fixed effects. The third runs the paper's bootstrap: US firms
are resampled 500 times, the matching is redone each time, and the standard deviation of the estimates is the standard
error. `improved/out/layout.md` gives the input file's columns, and `improved/out/choices.tsv` lists 26 choices.

## 4. How it was checked
On a made-up panel with a planted effect (header line "MADE UP, FOR EXECUTION ONLY"), six checks passed: the three
scripts finish under both readings of the instrument, every EU firm-year gets a matched value of 0 or 1, and the
planted effect falls inside the bootstrap 95 percent interval in columns 3 and 4. The census project ran the test
again from this repository's copy, with the same result. No number from the made-up files is kept.

## 5. What it does not do
It does not reproduce the paper's numbers: that needs the EIBIS and ORBIS data. The made-up test shows that the code
runs, not that it matches the authors' code. The paper's bootstrap keeps the EU sample fixed, so its standard errors
leave out EU sampling variation; the code follows the paper.

## 6. Choices the paper does not state
The main ones: whether the US-matched value replaces actual adoption in the same regression (the default, following
the paper's words "predicted values of AI adoption" and "the same OLS specification") or instruments it in two-stage
least squares (switch `--iv`); the outcome (log turnover per employee, from the table's note); the logit per stratum;
five neighbours; ties; singleton cells. All 26 are in `improved/out/choices.tsv`, each with its paper line and switch.

## 7. How to get the data
EIBIS (EIB Investment Survey): firm-level microdata of the European Investment Bank, released to researchers on
request through the EIB's own procedure. ORBIS: commercial firm accounts licensed by Moody's. Both as far as known, not
checked. Nothing was obtained in this improvement. The repository holds no data.

## 8. How to run it
Python 3 with pandas, numpy, statsmodels and scikit-learn. The commands are in `README.md`; the switches in
`improved/README.md`.

## 9. Files
`original/README.md`: what the authors published and where we looked. `improved/`: the code, the input layout, the
choices, the test and its result.
