# Spec 005: the Power BI report in English

## Problem
Every other part of the portfolio is in English; the Power BI report (OlistEntregas) had
Portuguese tables, columns, measures, descriptions, page names, titles and texts.

## Requirement
- The generator writes OlistDeliveries.pbip with English names everywhere and the en-US culture.
  Product categories show the English names; the Portuguese names stay as a hidden column.
  Amounts stay in reais (R$), the currency of the data.
- Number and date formats follow en-US in any Power BI Desktop language: the report sets
  `locale: en-US`, and cards and data labels use no display units, whose suffix ("Mi", "M")
  would follow the app language.
- The table that holds the measures is named Metrics: Power BI reserves "Measures".
- Every product has an English category: two Olist categories with no translation get one
  (gaming_pc, portable_kitchen_and_food_preparers) and the 610 products with none show as
  Uncategorized.
- The .pbix is rebuilt in Power BI Desktop from the new project, refreshed from the committed
  Parquet files, and the three README screenshots are retaken.
- The test that compares the committed project with a fresh build keeps passing.

## Tasks
- [x] T1 Translate the generator; regenerate the project; rename to OlistDeliveries
- [x] T2 README and test names
- [x] T3 Rebuild OlistDeliveries.pbix in Power BI Desktop and check every visual renders
- [x] T4 Retake the three screenshots; update the portfolio site and profile links
