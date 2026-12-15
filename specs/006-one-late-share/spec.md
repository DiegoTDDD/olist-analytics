# Spec: one late share across the dashboard and the report

## Problem
The Streamlit dashboard showed 6.6% "% delayed", late orders over all 99,441 orders, including
canceled and undelivered ones. The Power BI report shows 6.8%, late orders over the 96,478
delivered ones. Two numbers for one question.

## Requirement
- The dashboard's KPI is "Late deliveries": late delivered orders over delivered orders (6.8%),
  with a tooltip saying so.
- README and ADR 0003 state which base each number uses.

## Tasks
- [x] T1 Dashboard query and label
- [x] T2 README and ADR note
- [x] T3 Check the live app after the deploy
