# T1 Project Plan

## Project Goal

Develop a clear and reproducible research workflow for comparing three familiar asset classes: SPY (US equities), TLT (long-term US Treasury bonds), and GLD (gold). The workflow will be built in small, verifiable steps so that later tutorials can reuse the same repository for bounded, agent-assisted analysis tasks.

## Available Data

`data/etf_snapshot.csv` contains one illustrative snapshot row per ETF with six columns: `ticker`, `asset_class`, `expected_return_pct`, `volatility_pct`, `max_drawdown_pct`, and `expense_ratio_pct`. Field meanings and units are defined in `data/data_dictionary.md`. The dataset is **synthetic teaching data**: all numeric values are illustrative assumptions, not live or historical market observations.

## Expected Final Deliverable

By the end of the tutorials, the project is expected to produce a concise comparison of the three ETFs that documents the analysis inputs, the calculation steps (for example, planned return/volatility and drawdown checks), and a verified result, saved as a Markdown report in `artifacts/`. No analysis has been run yet; this deliverable is planned, not completed.

## Three Project Milestones

1. **Project setup (T1)**: Write this initial project plan describing the data and workflow. (Planned: this document is the current step.)
2. **Data analysis (T2)**: Have an agent write and run a small, reproducible analysis of the prepared price data, then verify the result and save a report.
3. **Review and saving**: Review the produced report for correctness, resolve any discrepancies, and commit the final artifacts to Git.

## One Data Limitation

The snapshot values are synthetic teaching assumptions, so they are not current quotations, verified historical estimates, or forecasts; they also omit correlations, taxes, transaction costs, liquidity, currency exposure, and investor-specific constraints. They must not be used as investment advice.

## Next Action

The immediate next action is for the student to review this plan, then save it with Git as part of the T1 setup. After that, proceed to the T2 data analysis milestone.
