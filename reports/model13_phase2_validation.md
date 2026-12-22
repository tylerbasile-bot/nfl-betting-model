# Model 13 — Phase 2 Prospective Validation

Generated UTC: `2026-12-22T15:55:42.852920+00:00`

> **NO VERIFIED POSITIVE EV. PAPER RESEARCH ONLY.** No bets are placed by this workflow.

## 1. Sample accrual (no forced picks)

- Frozen prospective selections: **45/100** (planning target, not a sufficient statistical sample guarantee).
- Independently verified results: **39**.
- Games with kickoff reached: **39**; games not yet kicked off: **6**.
- The target is an observation milestone; do not adjust selection criteria to meet it.

## 2. Market validation coverage

- Later five-book market references: **44/45**.
- Later selected-book quotes: **44/45**.
- Near-kickoff (<=3h) five-book references: **20/45**.
- Near-kickoff selected-book quotes: **20/45**.
- Matured games missing a near-kickoff market quote: **19/39**.
- Observed near-kickoff market shift mean: **-0.322 percentage points** (n=20).
- Observed same-book near-kickoff implied-price shift mean: **+1.419 percentage points** (n=20).
- These measures are market-price movement proxies, **not** certified closing-line value.

## 3. Execution/availability evidence

- ACCOUNT_RESTRICTED: **0**.
- LIMITED_LIQUIDITY: **0**.
- PRICE_CONFIRMED: **0**.
- PRICE_UNAVAILABLE: **0**.
- REGION_RESTRICTED: **0**.
- UNKNOWN: **0**.
- UNREVIEWED: **45**.

Prices from the odds feed are **not proof of fillability**. The optional manual CSV
`data/model13/execution_observations.csv` can document independently checked
availability, stake limits, fees and evidence references. Never store credentials,
personal financial data, or identifying screenshots in the repository.

## 4. Probability calibration, selected-side reference only

- Mean predicted selected-side win probability (other-book no-vig median): **23.38%**.
- Actual selected-side win rate: **23.08%**.
- Selected-side Brier score: **0.16027**.
- Selected-side log loss: **0.49301**.
- Calibration gap (actual minus reference mean): **-0.30%**.

| Probability bin | Count | Mean predicted | Observed win rate |
|---|---:|---:|---:|
| 0%–20% | 16 | 15.5% | 12.5% |
| 20%–40% | 21 | 27.6% | 23.8% |
| 40%–60% | 2 | 42.2% | 100.0% |

### Interpretation requirements

- The probability used here is the other-books' median no-vig *market estimate*, NOT an independently trained probability model.
- This is a *selected-only* cohort and may be biased by selecting cross-book discrepancies. Do not extrapolate calibration to all NFL games.
- No candidate is added retroactively, and all evaluation timestamps follow the original freeze.
- Outcomes are sourced only from independently matched Model 13 final-score observations.
- Missing prices and finals remain missing, never interpreted as losses or zero movement.

## 5. Data-quality / pending work

- Candidates with audit warnings: **0**.
- Candidates awaiting verified finals: **6**.
- Candidates missing near-kickoff market observations: **25**.
- Candidates without independent execution confirmation: **45**.

The live Model 13 selection rule remains unchanged. Do not use this dashboard as a wagering signal.
