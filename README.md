# Enavue Retail Intelligence

A retail analytics project focused on one decision: **Can finance and marketing use the same invoice data to report monthly sales and customer retention?**

The project starts with a UK online retailer's transaction history. The first release will reconcile monthly sales by country and show how cancellations, repeated lines, and missing customer identifiers affect the figures.

## Business questions

- How much merchandise value remains after recorded cancellations?
- How much sales value can be attributed to identifiable customers?
- Which changes in monthly sales warrant investigation before a report is released?

## Reporting principles

| Decision | Treatment |
| --- | --- |
| Counting transactions | Count invoices separately from product lines. An invoice can contain several products. |
| Handling cancellations | Identify cancellation invoices and review quantity signs before calculating net value. |
| Reviewing repeated rows | Measure the effect of potential duplicates before excluding them. |
| Measuring retention | State which customers are identifiable and disclose the share of sales outside that group. |
| Comparing periods | Flag incomplete months and use comparable reporting windows. |

## Planned deliverables

1. **Data quality audit** — Document the source fields, quantify exceptions, and recommend which records each report can use.
2. **Monthly sales report** — Summarize gross merchandise value, cancellations, and net merchandise value by country in GBP.
3. **Customer retention analysis** — Compare repeat purchasing across customer cohorts and document coverage gaps.
4. **Reporting dashboard** — Present monthly trends with metric definitions, quality checks, and reproducible refresh instructions.

## Data source

[Daqing Chen, Online Retail (2015)](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository. The dataset contains 541,909 invoice lines from 1 December 2010 through 9 December 2011 and is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The source contains quantities and unit prices, but no independent payment ledger. Calculated merchandise values cannot establish cash received or audited revenue.

## Project status

**Scoping and data profiling.** The first milestone is a documented assessment of reporting eligibility. The source workbook and working notebooks are maintained locally.

**Maintainer** · [Muhammad Hassan Shah](https://github.com/CodeByHassanX) · Enavue
