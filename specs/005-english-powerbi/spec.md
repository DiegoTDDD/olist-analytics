# Spec 005: the Power BI report in English

## Problem
Every other part of the portfolio is in English; the Power BI report (OlistEntregas) had
Portuguese tables, columns, measures, descriptions, page names, titles and texts.

## Requirement
- The generator writes OlistDeliveries.pbip with English names everywhere and the en-US culture.
  Product categories show the English names; the Portuguese names stay as a hidden column.
  Amounts stay in reais (R$), the currency of the data.
- The .pbix is rebuilt in Power BI Desktop from the new project, refreshed from the committed
  Parquet files, and the three README screenshots are retaken.
- The test that compares the committed project with a fresh build keeps passing.

## Tasks
- [x] T1 Translate the generator; regenerate the project; rename to OlistDeliveries
- [x] T2 README and test names
- [ ] T3 Rebuild OlistDeliveries.pbix in Power BI Desktop and check every visual renders
- [ ] T4 Retake the three screenshots; update the portfolio site and profile links
