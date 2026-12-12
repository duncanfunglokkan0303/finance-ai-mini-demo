# T3 candidate selection evidence (design-only)

- Design input: `artifacts/t3/portfolio/inputs/design.json`
- design.json SHA-256: `3e22e18f681111e545c86f852507506bb3ab4b10659aff480f5100e78b694763`
- Design period: requested 2021-09-01..2024-08-31; actual first 2021-09-01, last 2024-08-30; observations 754

## Fixed selection rule (applied independently, EPS=1e-12)

1. Baseline = exact equal thirds SPY/TLT/GLD (computed by this script, not read from the Baseline worker's file).
2. Eligible: design total return >= baseline (0.1242581855813576) - EPS; count = 39.
3. Minimize nonnegative max-drawdown loss magnitude; minimum loss = 0.1781355498579864.
4. Ties (loss within 1e-12 of minimum): count = 1; tie-break applied: higher return, then ascending SPY/TLT/GLD weights.
5. Fallback: No fallback: selected candidate improves design max-drawdown by more than 1e-12.

## Baseline (equal thirds)

- weights: {SPY: 0.333333, TLT: 0.333333, GLD: 0.333333}
- design total_return: 0.1242581855813576 (decimal fraction)
- design max_drawdown: -0.22812971277165162

## Selected candidate

- weights: {SPY: 0.4, TLT: 0, GLD: 0.6}
- design total_return: 0.3393694951641868
- design max_drawdown: -0.1781355498579864
- improved design drawdown (beyond 1e-12): True
- candidate.json SHA-256: `03a0ef1ac1481e75488e7e4acee6f6e26741410d91e70b8d3ab02eb804cf2095`

## Eligible set (weights sorted ascending SPY/TLT/GLD; decimal-fraction metrics)

| SPY | TLT | GLD | total_return | max_drawdown |
|---|---|---|---|---|
| 0 | 0 | 1 | 0.3629345754005837 | -0.21032844203783352 |
| 0 | 0.1 | 0.9 | 0.2972229285139152 | -0.21699211723980538 |
| 0 | 0.2 | 0.8 | 0.23151128162724643 | -0.22508592247010006 |
| 0 | 0.3 | 0.7 | 0.16579963474057768 | -0.23347656428703323 |
| 0.1 | 0 | 0.9 | 0.35704330534148454 | -0.20232196825156756 |
| 0.1 | 0.1 | 0.8 | 0.2913316584548158 | -0.20885578928376336 |
| 0.1 | 0.2 | 0.7 | 0.22562001156814704 | -0.2169524917740432 |
| 0.1 | 0.3 | 0.6 | 0.1599083646814785 | -0.225351823944124 |
| 0.2 | 0 | 0.8 | 0.35115203528238514 | -0.1940197432962959 |
| 0.2 | 0.1 | 0.7 | 0.2854403883957166 | -0.20041339723755813 |
| 0.2 | 0.2 | 0.6 | 0.2197287415090481 | -0.208507385498937 |
| 0.2 | 0.3 | 0.5 | 0.15401709462237934 | -0.21690980892080336 |
| 0.3 | 0 | 0.7 | 0.34526076522328597 | -0.18540507168414855 |
| 0.3 | 0.1 | 0.6 | 0.27954911833661744 | -0.19164734024529062 |
| 0.3 | 0.2 | 0.5 | 0.2138374714499487 | -0.1997323384234826 |
| 0.3 | 0.3 | 0.4 | 0.14812582456328016 | -0.21678154492265855 |
| 0.333333 | 0.333333 | 0.333333 | 0.1242581855813576 | -0.22812971277165162 |
| 0.4 | 0 | 0.6 | 0.3393694951641868 | -0.1781355498579864 |
| 0.4 | 0.1 | 0.5 | 0.27365784827751805 | -0.18478553432514666 |
| 0.4 | 0.2 | 0.4 | 0.20794620139084952 | -0.20436894439279896 |
| 0.4 | 0.3 | 0.3 | 0.142234554504181 | -0.2278565920085136 |
| 0.5 | 0 | 0.5 | 0.3334782251050874 | -0.1827321792768205 |
| 0.5 | 0.1 | 0.4 | 0.26776657821841887 | -0.1946454522995381 |
| 0.5 | 0.2 | 0.3 | 0.20205493133175034 | -0.21645699225417503 |
| 0.5 | 0.3 | 0.2 | 0.1363432844450816 | -0.23940812143734147 |
| 0.6 | 0 | 0.4 | 0.3275869550459882 | -0.18917761454611248 |
| 0.6 | 0.1 | 0.3 | 0.2618753081593197 | -0.20834828372611125 |
| 0.6 | 0.2 | 0.2 | 0.19616366127265095 | -0.2305715159818943 |
| 0.6 | 0.3 | 0.1 | 0.13045201438598242 | -0.252765787305264 |
| 0.7 | 0 | 0.3 | 0.32169568498688905 | -0.20094751486218532 |
| 0.7 | 0.1 | 0.2 | 0.2559840381002203 | -0.22243435215622054 |
| 0.7 | 0.2 | 0.1 | 0.19027239121355177 | -0.24450939277076822 |
| 0.7 | 0.3 | 0 | 0.12456074432688302 | -0.2665558454754505 |
| 0.8 | 0 | 0.2 | 0.3158044149277899 | -0.2149504899176441 |
| 0.8 | 0.1 | 0.1 | 0.2500927680411211 | -0.2363451131937755 |
| 0.8 | 0.2 | 0 | 0.1843811211544526 | -0.25827391817209444 |
| 0.9 | 0 | 0.1 | 0.3099131448686905 | -0.2291569582071321 |
| 0.9 | 0.1 | 0 | 0.24420149798202195 | -0.2509819458575523 |
| 1 | 0 | 0 | 0.3040218748095913 | -0.24496382047506826 |

## Drawdown-loss ties (within 1e-12 of minimum)

| SPY | TLT | GLD | total_return | max_drawdown |
|---|---|---|---|---|
| 0.4 | 0 | 0.6 | 0.3393694951641868 | -0.1781355498579864 |

## Cross-checks against candidate.json

- candidate_sha256_matches_printed: True
- candidate_weights_match_selection: True
- candidate_metrics_match_selection: True
- candidate_design_sha256_matches_input: True
- candidate_count_is_67: True
- eligible_count_matches: True
- selection_message_consistent: True

## Reproduction command

```bash
python3 scripts/t3_portfolio.py optimize \
  --design artifacts/t3/portfolio/inputs/design.json \
  --out artifacts/t3/portfolio/candidate.json
```
