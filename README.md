# When fiscal series move together but disagree on levels

Can a high correlation justify joining two government revenue series? This audit preserves the reporting perimeter of each regional series and checks how much its level differs from the IMF observation for the same year.

![Fiscal series screened by correlation and discrepancy](fiscal_finding.svg)

## Empirical run · 2000–2024

The extract produced **1,629 paired annual observations** across 33 economies represented in the regional file. Of 78 economy–perimeter–concept combinations, 74 have at least five common years. Twelve meet both review criteria. For example, the central-government revenue comparison for Chile has a correlation of 0.995 and a median signed ECLAC minus IMF gap of −1.81 percentage points of GDP.

## Decision rule

Compare taxes and total revenue including grants separately. Never add taxes to total revenue or combine central, general and nonfinancial public sector observations. Each regional perimeter is paired against the available IMF series. An IMF observation can consequently appear in multiple comparisons. The 1,629 pairs are not independent observations.

Calculate Pearson correlation with at least five paired years and variation in both series. Report the median signed difference, median absolute difference and median absolute change in the gap across consecutive years only. The illustrative review flag requires correlation of at least 0.90 and median absolute gap of at least **one percentage point of GDP**. A flag calls for checking coverage, accounting conventions and vintage. It does not identify which source is correct or authorize a splice. No values are imputed.

## Reproduce the analysis

Keep the files together at the repository root. Tested with Python 3.12. From a clean environment run

```bash
python -m pip install -r requirements-fiscal.txt
python fiscal_analysis.py
```

The first run requests [indicator 1246 in Spanish](https://api-cepalstat.cepal.org/cepalstat/api/v1/indicator/1246/data?lang=es) from the [CEPALSTAT public API](https://statistics.cepal.org/portal/cepalstat/open-data.html?lang=es). It decodes the dimensions returned with the data. The local copy in `results/cepal_1246.json` permits offline reruns. To refresh, move that file outside the project and rerun. Keep the entire results directory private, including when uploading manually.

| Local output | How to read it |
|---|---|
| paired_years.csv | 78 series × 25 years. Only rows with both sources count as pairs. |
| audit.csv | One row per economy, perimeter and concept. Sort by median_abs_pp to inspect discrepancies. |

### Validation and revisions

On 26 December 2026 all 1,833 regional values in scope matched the earlier spreadsheet. Both output CSVs were byte-identical to the spreadsheet run. The script reports changes in headline counts. Later releases can change individual values even when counts remain constant. To check a local CEPALSTAT workbook with a Spanish `datos` sheet, set the environment variable `CEPAL_XLSX` to its path and run again. That separate run writes to `results_excel/`. Unset the variable for API mode.

## Sources and reuse

- International Monetary Fund, [World Revenue Longitudinal Database](https://data.imf.org/Datasets/WORLD), IMF.FAD WORLD 3.0.1. The included `imf_world_revenue.csv` retains 390 annual G1 and G11 series in percent of GDP, OBS_VALUE, 2000–2024. The analysis selects the regional economies. Retain attribution, describe changes and consult the [IMF data terms](https://www.imf.org/en/About/copyright-and-terms), including permission for potential commercial reuse.
- United Nations ECLAC, CEPALSTAT, government operations as a percentage of GDP, indicator 1246. The repository supplies the query only. Consult the [ECLAC terms](https://www.cepal.org/es/terminos-condiciones-uso-sitio-web-la-cepal-usuario) before reuse or redistribution.

The analysis is independent. The institutions do not endorse it. Code and documentation were prepared with AI assistance.
