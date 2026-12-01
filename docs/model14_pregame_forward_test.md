# Model 14 — prospective pre-kickoff comparison

**Research only. No wager recommendations, verified +EV claim, or automated betting.**

This experiment freezes one probability forecast for every eligible upcoming game and later compares Model 14 with the market baseline on the same games. It is intended to test probabilities, not to choose or size wagers.

## Data and model

- Build weekly pregame EPA features from nflverse play-by-play. Week N inputs use games completed before Week N; upcoming schedule rows are added so the builder emits features for future games.
- Fit both models on completed 2015–2021 games, using the fixed logistic-regression settings and feature set from the historical Model 14 study.
- Compare three home-win probabilities: the median same-snapshot no-vig market probability, market-only calibration, and Model 14 market plus pregame EPA.
- Require a fresh, complete paired quote from at least five books, captured at least 12 hours before kickoff. For each book, `book_last_update` must be within 15 minutes of the snapshot and no later than it.
- Freeze the latest eligible snapshot available at the chosen run time. Existing event rows are never overwritten on later runs.
- Later scores belong in a separate verified-results file; they never change frozen probabilities.

The market-model training rows use nflverse closing prices because timestamp-matched historical early prices are not available in this data pipeline. Applying that model to pre-kickoff prices creates a timing mismatch. The raw market baseline is captured at the same time as the current forecast, but the prospective comparison remains a pilot, not a complete historical early-price backtest. Feed quotes also do not prove a price was available or fillable at a sportsbook.

## Model 13 integrity check

Before predictions are created, the script checks that Model 13 event IDs are unique, every verified result has a frozen selection, score/winner/status fields agree, and the published `candidate_won` audit agrees with the selected side. The current ledger passed this check; no score correction was needed.

## Run

With the nflverse PBP cache, the schedules CSV, and repository odds snapshots available:

```bash
python -m pip install "pandas>=2.0,<3" numpy "scikit-learn>=1.4,<2" pyarrow
python scripts/build_nflverse_pregame_ratings.py \
  --seasons 2015:2026 --cache /path/to/nflverse_pbp \
  --outdir /path/to/historical_matchups --download
python scripts/model14_pregame_forward_test.py \
  --pbp-cache /path/to/nflverse_pbp \
  --schedules /path/to/historical_matchups/games.csv --download-schedules
```

For a reproducible historical cutoff, pass `--as-of 2026-12-01T06:56:47Z`. For a Colab run, use `--repo-root` pointing to the checked-out repository; keep large PBP files and feature outputs outside the repository.

Outputs:

- `data/model14/pregame_predictions.csv` — append-only frozen forecasts.
- `reports/model14_pregame_forward_test.md` — protocol, predictions, and result status.

The script does not infer EV or ROI, tune on the forward cohort, change Model 13, or fetch sportsbook prices. A prospective result needs later independently verified outcomes and enough observations to quantify uncertainty.
