# Input layout for the Table 2 code (row 251)

One CSV file, one row per firm and survey wave, EU and US firms together. Paper lines refer to the text of EIB Working Paper 2026/02 (one line per PDF text line). If the first line of the file is exactly `MADE UP, FOR EXECUTION ONLY`, the loader skips it (test files only).

| Column | Type | Meaning | Source | Paper line |
|---|---|---|---|---|
| firm_id | text | firm identifier, stable across waves | EIBIS | 659 to 661 (US firms resampled by firm) |
| region | EU or US | EU firm or US firm | EIBIS | 271 to 273 |
| country | text | country (US firms: any constant) | EIBIS | 631 (country-sector-wave fixed effects) |
| sector | text | EIBIS sector | EIBIS | 572 (strata), 631 |
| size_class | micro, small, medium, large | size group; used both as matching stratum and size fixed effect | EIBIS | 572, 628 to 629 |
| age_group | <5, 5-10, 10-20, >20 (years) | age group fixed effect | EIBIS | 629 to 630 |
| wave | integer | survey wave (year) | EIBIS | 631 |
| ai | 0 or 1 | 1 if big data and AI are "used in parts of the business" or "entire business is organized around this technology" | EIBIS | 290 to 295 |
| inv_per_emp_log | number | log investment per employee (matching covariate i) | EIBIS | 573 to 574 |
| bond_equity | 0 or 1 | issued bonds or equity (matching covariate ii) | EIBIS | 574 to 575 |
| innovator | 0 or 1 | innovation activity (matching covariate iii) | EIBIS | 575, Table 1 note |
| monitor | 0 or 1 | formal strategic business monitoring system (matching covariate iv) | EIBIS | 575 to 576, Table 1 note |
| turnover | number | annual turnover (EU rows) | EIBIS | Table 2 note (line 767) |
| employees | number | number of employees (EU rows) | EIBIS | Table 2 note |
| value_added | number | value added, optional (only with `--outcome value_added`, Table B.3) | ORBIS | 893 to 894 |
| inv_lag | number | "annual change in total fixed assets", year t-1 | ORBIS | 626, Table 2 note (lines 769 to 770) |
| profit_lag | number | EBIT / total assets, year t-1 | ORBIS | Table 2 note (line 770) |
| leverage_lag | number | (loans + long-term debt) / total assets, year t-1 | ORBIS | Table 2 note (line 771) |
| log_assets_lag | number | log total assets, year t-1 | ORBIS | 627, Table 2 note |

US rows need firm_id, region, country, sector, size_class, wave, ai and the four matching covariates; their outcome and control columns may be empty. EU rows need all columns except value_added.

## Building the lagged controls from ORBIS

The controls "come from ORBIS and are lagged by 1 year" (Table 2 note, lines 771 to 772). The code expects them already lagged. Build them from the ORBIS accounts matched to each EIBIS firm, taking the accounts of the year before the wave (accounts year = wave minus 1). The change in fixed assets at t-1 needs fixed assets at t-1 and t-2. Whether "annual change" is a growth rate or a difference is not stated (choices.tsv). Rows with a missing control drop out of columns 2 and 4 only, as the falling N in Table 2 suggests.

## Checks against the paper

- Matching covariates: the four of lines 573 to 576, the same four as in Figure 6 and the Figure A.1 note (lines 1434 to 1436).
- Table 2 rows: AI adoption (actual), AI adoption (US-based), Investment, Profitability, Financial leverage and Total assets (log), all lagged. Footer: Size FE, Age FE, Country-sector-wave FE, Observations, R-squared, Adjusted R-squared. `02_table2.py` writes each of these.
