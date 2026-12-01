# Model 14 — Prospective Pre-Kickoff Market Comparison

> **PAPER RESEARCH ONLY. NO WAGER RECOMMENDATIONS OR VERIFIED +EV CLAIM.**

Frozen at/as-of: `2026-12-01T06:56:47.525467+00:00`.
Model 13 integrity preflight: **18 / 18 finalized records consistent** across the frozen ledger, team sides, final scores, winners, and reported selection outcomes.

## Protocol

- Train only on completed 2015–2021 regular-season games; fixed logistic regression and feature set from the historical Model 14 experiment.
- At most one frozen prediction per upcoming event. The first run that records an event is retained; later snapshots do not overwrite it.
- Freeze the latest synchronized snapshot at least 12 hours before kickoff, requiring at least five books and each book update no more than 15 minutes old.
- Raw-market baseline is the median of same-snapshot, per-book no-vig home probabilities. The calibrated-market and Model 14 probabilities use fits trained on historical nflverse closing prices.
- The model fit therefore uses closing-price training data but is applied here to earlier prices. This forward study checks actual pre-kickoff deployment, while that timing difference remains a limitation; it is not a fully time-matched historical backtest.
- Scores, winner, calibration, Brier/log loss, and hypothetical betting returns are withheld until verified finals are available. The ledger stores probabilities only.

## Frozen upcoming predictions

| Kickoff (UTC) | Matchup | Books | Snapshot (UTC) | Market home p | Calibrated market p | Model 14 home p | Difference vs market | Status |
|---|---|---:|---|---:|---:|---:|---:|---|
| 2026-12-04T01:15:00+00:00 | Kansas City Chiefs @ Los Angeles Rams | 9 | 2026-12-01T06:56:47.525467+00:00 | 44.9% | 43.4% | 45.6% | +0.74 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Jacksonville Jaguars @ Chicago Bears | 9 | 2026-12-01T06:56:47.525467+00:00 | 63.2% | 62.3% | 63.1% | -0.11 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Green Bay Packers @ New Orleans Saints | 9 | 2026-12-01T06:56:47.525467+00:00 | 26.2% | 24.7% | 24.2% | -1.97 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Miami Dolphins @ Denver Broncos | 9 | 2026-12-01T06:56:47.525467+00:00 | 89.6% | 89.5% | 92.5% | +2.94 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | San Francisco 49ers @ New York Giants | 9 | 2026-12-01T06:56:47.525467+00:00 | 29.7% | 28.2% | 27.9% | -1.75 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Washington Commanders @ Tennessee Titans | 9 | 2026-12-01T06:56:47.525467+00:00 | 30.6% | 29.1% | 33.1% | +2.46 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Cincinnati Bengals @ Cleveland Browns | 9 | 2026-12-01T06:56:47.525467+00:00 | 25.3% | 23.8% | 24.1% | -1.16 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Detroit Lions @ Atlanta Falcons | 9 | 2026-12-01T06:56:47.525467+00:00 | 31.7% | 30.2% | 28.4% | -3.32 pp | PENDING |
| 2026-12-06T18:00:00+00:00 | Los Angeles Chargers @ Tampa Bay Buccaneers | 6 | 2026-12-01T06:56:47.525467+00:00 | 74.7% | 74.2% | 80.9% | +6.13 pp | PENDING |
| 2026-12-06T21:05:00+00:00 | Philadelphia Eagles @ Arizona Cardinals | 9 | 2026-12-01T06:56:47.525467+00:00 | 33.4% | 31.9% | 35.7% | +2.29 pp | PENDING |
| 2026-12-06T21:25:00+00:00 | Buffalo Bills @ New England Patriots | 9 | 2026-12-01T06:56:47.525467+00:00 | 20.5% | 19.1% | 16.8% | -3.70 pp | PENDING |
| 2026-12-06T21:25:00+00:00 | Carolina Panthers @ Minnesota Vikings | 6 | 2026-12-01T06:56:47.525467+00:00 | 71.6% | 70.9% | 69.4% | -2.13 pp | PENDING |
| 2026-12-07T01:20:00+00:00 | Houston Texans @ Pittsburgh Steelers | 9 | 2026-12-01T06:56:47.525467+00:00 | 42.1% | 40.6% | 41.9% | -0.19 pp | PENDING |
| 2026-12-08T01:15:00+00:00 | Dallas Cowboys @ Seattle Seahawks | 9 | 2026-12-01T06:56:47.525467+00:00 | 72.7% | 72.1% | 73.7% | +1.03 pp | PENDING |

## Verified-outcome comparison

No verified non-tie finals yet; all prospective scores remain pending.

## Interpretation

- A negative Brier/log-loss difference versus the same-snapshot market baseline would indicate better probability forecasts on these frozen games; it would not by itself establish profitable betting.
- Do not tune model settings or thresholds using this forward cohort. Keep every event, including games with no apparent edge.
- Price availability is inferred from provider snapshots, not independently confirmed at a sportsbook or verified as fillable.
