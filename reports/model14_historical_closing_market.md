# Model 14 — Closing Market + Pregame Football Efficiency

> **HISTORICAL RESEARCH ONLY. NO VALIDATED +EV, NO REAL BETS, NO LIVE MODEL 14 PICKS.**

## Study protocol

- Models fitted on 2015–2021; development check 2022–2023; later historical evaluation 2024–2025.
- All models evaluate *exactly the same games* within each split, with both sportsbook moneylines available.
- Model 14 predictors: closing-market logit plus pre-week EPA, defense, rolling form, matchup and ranking features.
- Comparators: raw de-vigged closing-market probability; a market-only, training-calibrated logistic regression.
- Logistic regression C=1.0, fixed features; imputation/scaling fit on training observations only.
- Season weeks with fewer than three prior games per team and tied games are excluded.
- Closing odds were **not known at an early-week selection timestamp**. This is a closing-market *conditional experiment*, not a bettable pregame forecast.
- nflverse closing moneylines are offered without per-bookside executable timestamps or stake limits.
- 2024–2025 have appeared in prior project analyses; chronological test does not mean scientifically untouched.

## Paired predictive accuracy (lower is better)

| Split | Games | Raw market Brier | Calibrated-market Brier | Model 14 Brier | Model 14 minus raw market | Raw market log loss | Model 14 log loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| train | 1467 | 0.21159 | 0.21147 | 0.20876 | -0.00283 | 0.61141 | 0.60502 |
| validation | 446 | 0.21036 | 0.21073 | 0.20794 | -0.00242 | 0.60825 | 0.60395 |
| historical_test | 447 | 0.20085 | 0.20060 | 0.20150 | +0.00064 | 0.58628 | 0.58720 |

## Later historical test: individual seasons

| Season | Games | Raw market Brier | Market-only calibrated Brier | Model 14 Brier | Model 14 minus raw market |
|---|---:|---:|---:|---:|---:|
| 2024 | 224 | 0.18597 | 0.18552 | 0.18245 | -0.00352 |
| 2025 | 223 | 0.21580 | 0.21574 | 0.22063 | +0.00483 |

## Historical test reliability (descriptive)

| Predicted probability bucket | Games | Model 14 predicted mean | Actual home win rate |
|---|---:|---:|---:|
| 0%–20% | 17 | 15.1% | 17.6% |
| 20%–40% | 117 | 30.6% | 29.1% |
| 40%–60% | 138 | 50.2% | 50.7% |
| 60%–80% | 123 | 69.8% | 70.7% |
| 80%–100% | 52 | 86.3% | 86.5% |

- Model 14 versus raw closing market on 2024–25 Brier: **not lower (no improvement)**.
- Model 14 versus calibrated-market-only on 2024–25 Brier: **+0.00090** (negative favors football features).

## Coverage and caveats

- Eligible game outcomes after predeclared football eligibility and ties exclusions: **2361**.
- Complete two-sided closing-market price records evaluated: **2360**.
- Games omitted for incomplete prices: **1**.
- Brier and log loss assess predictions, not wager returns; apparent improvements do not establish EV.
- This design cannot evaluate whether a Model 14 price was bettable before kickoff, nor whether it beat an *early* market.
- Avoid selection/tuning based on the 2024–25 scores; require fresh prospective prices and a new independent forward test.
- Live prospective Model 13 and its original frozen ledger are unchanged.
