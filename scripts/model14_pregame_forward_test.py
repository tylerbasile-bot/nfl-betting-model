#!/usr/bin/env python3
"""Freeze a prospective Model 14 versus market probability comparison.

This is a research ledger, not a wagering tool. It trains the already
predeclared Model 14 and market-only calibration on completed historical
games, then freezes one prediction per upcoming game from a timestamped
odds snapshot at least 12 hours before kickoff. Frozen predictions are
append-only so later market movement cannot rewrite the test.
"""
import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from build_nflverse_pregame_ratings import (
    games_and_plays, load_year, per_game_records, pregame_frames,
)
from evaluate_model14_market_plus_epa import (
    FEATURE_COLS, combined_pipeline, market_only_pipeline, prepare,
)
from evaluate_historical_epa_probabilities import (
    TRAIN, canonical_team, moneyline_implied,
)
from collect_results import get_scoreboard, match_finals

TEAM_NAMES = {
    "Arizona Cardinals":"ARI", "Atlanta Falcons":"ATL", "Baltimore Ravens":"BAL",
    "Buffalo Bills":"BUF", "Carolina Panthers":"CAR", "Chicago Bears":"CHI",
    "Cincinnati Bengals":"CIN", "Cleveland Browns":"CLE", "Dallas Cowboys":"DAL",
    "Denver Broncos":"DEN", "Detroit Lions":"DET", "Green Bay Packers":"GB",
    "Houston Texans":"HOU", "Indianapolis Colts":"IND", "Jacksonville Jaguars":"JAX",
    "Kansas City Chiefs":"KC", "Las Vegas Raiders":"LV", "Los Angeles Chargers":"LAC",
    "Los Angeles Rams":"LA", "Miami Dolphins":"MIA", "Minnesota Vikings":"MIN",
    "New England Patriots":"NE", "New Orleans Saints":"NO", "New York Giants":"NYG",
    "New York Jets":"NYJ", "Philadelphia Eagles":"PHI", "Pittsburgh Steelers":"PIT",
    "San Francisco 49ers":"SF", "Seattle Seahawks":"SEA", "Tampa Bay Buccaneers":"TB",
    "Tennessee Titans":"TEN", "Washington Commanders":"WAS",
}
PREDICTION_FIELDS = [
    "event_id", "season", "week", "game_id", "home_team", "away_team", "kickoff_utc",
    "snapshot_utc", "book_count", "market_home_prob", "market_calibrated_home_prob",
    "model14_home_prob", "model14_minus_market_pp", "frozen_utc",
]
RESULT_FIELDS = ["event_id", "status", "winner", "home_score", "away_score",
                 "source", "source_event_id", "verified_utc"]


def parse_time(value):
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc)


def read_csv(path):
    path = Path(path)
    return pd.read_csv(path, dtype={"event_id":str}) if path.exists() else pd.DataFrame()


def validate_model13(repo_root):
    ledger = read_csv(repo_root / "data/model13/frozen_price_candidates.csv")
    results = read_csv(repo_root / "data/model13/verified_results.csv")
    if ledger.empty or results.empty:
        raise ValueError("Model 13 ledger or verified-results file is missing; cannot complete integrity preflight.")
    if ledger["event_id"].duplicated().any() or results["event_id"].duplicated().any():
        raise ValueError("Duplicate Model 13 event IDs found; resolve before the Model 14 run.")
    joined = ledger.merge(results, on="event_id", validate="one_to_one")
    if len(joined) != len(results):
        raise ValueError("A verified Model 13 result has no matching frozen selection.")
    errors = []
    for row in joined.itertuples(index=False):
        hs, aas = int(row.home_score), int(row.away_score)
        expected_status = "tie" if hs == aas else "final"
        if row.status != expected_status:
            errors.append(f"{row.event_id}: status conflicts with score")
            continue
        expected_winner = "" if hs == aas else row.home_team if hs > aas else row.away_team
        actual_winner = "" if pd.isna(row.winner) else str(row.winner)
        if actual_winner != expected_winner:
            errors.append(f"{row.event_id}: winner conflicts with home/away score")
        if row.status == "final":
            picked = row.home_team if row.selected_side == "HOME" else row.away_team
            won = int(picked == expected_winner)
    audit_path=repo_root/"reports/model13_audit.csv"
    if audit_path.exists():
        audit=read_csv(audit_path)
        if not audit.empty and {"event_id","candidate_won"}.issubset(audit.columns):
            checked=ledger[["event_id","selected_side","home_team","away_team"]].merge(
                results[["event_id","winner","status"]],on="event_id",validate="one_to_one"
            ).merge(audit[["event_id","candidate_won"]],on="event_id",how="left",validate="one_to_one")
            for row in checked.itertuples(index=False):
                if pd.isna(row.candidate_won) or row.status!="final":
                    continue
                picked=row.home_team if row.selected_side=="HOME" else row.away_team
                if int(row.candidate_won)!=int(picked==row.winner):
                    errors.append(f"{row.event_id}: audit candidate_won conflicts with verified winner")
    if errors:
        raise ValueError("Model 13 record integrity errors: " + "; ".join(errors[:10]))
    return len(ledger), len(results)


def odds_candidates(odds_dir, as_of, min_hours, max_update_age_minutes, min_books):
    paths=sorted(Path(odds_dir).glob("*.csv"))
    pieces=[]
    for path in paths:
        try: datetime.strptime(path.stem,"%Y-%m-%d")
        except ValueError: continue
        frame=read_csv(path)
        if not frame.empty: pieces.append(frame)
    if not pieces: raise ValueError(f"No dated odds snapshots in {odds_dir}")
    odds=pd.concat(pieces,ignore_index=True)
    odds["snapshot_dt"]=pd.to_datetime(odds["snapshot_utc"],utc=True,errors="coerce")
    odds["kickoff_dt"]=pd.to_datetime(odds["kickoff_utc"],utc=True,errors="coerce")
    odds["book_update_dt"]=pd.to_datetime(odds["book_last_update"],utc=True,errors="coerce")
    odds["home_price"]=pd.to_numeric(odds["home_moneyline"],errors="coerce")
    odds["away_price"]=pd.to_numeric(odds["away_moneyline"],errors="coerce")
    odds=odds[
        odds["snapshot_dt"].notna() & odds["kickoff_dt"].notna() & odds["book_update_dt"].notna()
        & (odds["snapshot_dt"]<=as_of)
        & ((odds["kickoff_dt"]-odds["snapshot_dt"]).dt.total_seconds()>=min_hours*3600)
        & (odds["book_update_dt"]<=odds["snapshot_dt"])
        & ((odds["snapshot_dt"]-odds["book_update_dt"]).dt.total_seconds()<=max_update_age_minutes*60)
        & odds["home_price"].notna() & odds["away_price"].notna()
        & odds["home_price"].ne(0) & odds["away_price"].ne(0)
    ].copy()
    odds["home_imp"]=odds["home_price"].map(moneyline_implied)
    odds["away_imp"]=odds["away_price"].map(moneyline_implied)
    odds["home_no_vig"]=odds["home_imp"]/(odds["home_imp"]+odds["away_imp"])
    odds=odds[np.isfinite(odds["home_no_vig"])]
    rows=[]
    for (event_id,snapshot),g in odds.groupby(["event_id","snapshot_dt"],sort=False):
        g=g.drop_duplicates("sportsbook_key",keep="last")
        if g["sportsbook_key"].nunique()<min_books: continue
        rows.append({
            "event_id":event_id,"snapshot_dt":snapshot,"kickoff_dt":g["kickoff_dt"].iloc[0],
            "home_team":g["home_team"].iloc[0],"away_team":g["away_team"].iloc[0],
            "book_count":g["sportsbook_key"].nunique(),"market_home_prob":g["home_no_vig"].median(),
        })
    if not rows:return pd.DataFrame()
    eligible=pd.DataFrame(rows).sort_values(["event_id","snapshot_dt"])
    return eligible.groupby("event_id",as_index=False).tail(1).reset_index(drop=True)


def build_report(ledger, results_path, m13_counts, as_of):
    lines=[
        "# Model 14 — Prospective Pre-Kickoff Market Comparison", "",
        "> **PAPER RESEARCH ONLY. NO WAGER RECOMMENDATIONS OR VERIFIED +EV CLAIM.**", "",
        f"Frozen at/as-of: `{as_of.isoformat()}`.",
        f"Model 13 integrity preflight: **{m13_counts[1]} / {m13_counts[1]} finalized records consistent** across the frozen ledger, team sides, final scores, winners, and reported selection outcomes.", "",
        "## Protocol", "",
        "- Train only on completed 2015–2021 regular-season games; fixed logistic regression and feature set from the historical Model 14 experiment.",
        "- At most one frozen prediction per upcoming event. The first run that records an event is retained; later snapshots do not overwrite it.",
        "- Freeze the latest synchronized snapshot at least 12 hours before kickoff, requiring at least five books and each book update no more than 15 minutes old.",
        "- Raw-market baseline is the median of same-snapshot, per-book no-vig home probabilities. The calibrated-market and Model 14 probabilities use fits trained on historical nflverse closing prices.",
        "- The model fit therefore uses closing-price training data but is applied here to earlier prices. This forward study checks actual pre-kickoff deployment, while that timing difference remains a limitation; it is not a fully time-matched historical backtest.",
        "- Scores, winner, calibration, Brier/log loss, and hypothetical betting returns are withheld until verified finals are available. The ledger stores probabilities only.", "",
        "## Frozen upcoming predictions", "",
    ]
    if ledger.empty:
        lines.append("No events passed the predeclared snapshot, freshness, and coverage rules.")
    else:
        lines += ["| Kickoff (UTC) | Matchup | Books | Snapshot (UTC) | Market home p | Calibrated market p | Model 14 home p | Difference vs market | Status |",
                  "|---|---|---:|---|---:|---:|---:|---:|---|"]
        result=read_csv(results_path)
        result_map={str(r.event_id):r for r in result.itertuples(index=False)} if not result.empty else {}
        scored=[]
        for row in ledger.sort_values("kickoff_utc").itertuples(index=False):
            resolved=result_map.get(str(row.event_id))
            status="PENDING" if resolved is None else str(resolved.status).upper()
            lines.append(f"| {row.kickoff_utc} | {row.away_team} @ {row.home_team} | {row.book_count} | {row.snapshot_utc} | {row.market_home_prob:.1%} | {row.market_calibrated_home_prob:.1%} | {row.model14_home_prob:.1%} | {row.model14_minus_market_pp:+.2f} pp | {status} |")
            if resolved is not None and status in {"FINAL","TIE"}:
                hs,aas=int(resolved.home_score),int(resolved.away_score)
                expected="tie" if hs==aas else row.home_team if hs>aas else row.away_team
                actual="" if pd.isna(resolved.winner) else str(resolved.winner).strip()
                if actual!=expected:
                    raise ValueError(f"Model 14 result {row.event_id} has a winner/score mismatch")
                if status=="FINAL": scored.append((row, int(hs>aas)))
        lines += ["", "## Verified-outcome comparison", ""]
        if not scored:
            lines.append("No verified non-tie finals yet; all prospective scores remain pending.")
        else:
            lines += ["| Model | Games | Brier ↓ | Log loss ↓ |", "|---|---:|---:|---:|"]
            for label,col in [("Same-snapshot market","market_home_prob"),
                              ("Market-only calibrated","market_calibrated_home_prob"),
                              ("Model 14","model14_home_prob")]:
                ps=np.clip(np.array([float(getattr(row,col)) for row,_ in scored]),1e-6,1-1e-6)
                ys=np.array([y for _,y in scored],dtype=float)
                brier=float(np.mean((ps-ys)**2))
                logloss=float(np.mean(-(ys*np.log(ps)+(1-ys)*np.log(1-ps))))
                lines.append(f"| {label} | {len(scored)} | {brier:.5f} | {logloss:.5f} |")
            lines.append("")
            for label,col in [("Market-only calibrated","market_calibrated_home_prob"),
                              ("Model 14","model14_home_prob")]:
                ps=np.clip(np.array([float(getattr(row,col)) for row,_ in scored]),1e-6,1-1e-6)
                ys=np.array([y for _,y in scored],dtype=float)
                delta=float(np.mean((ps-ys)**2)-np.mean((np.array([float(r.market_home_prob) for r,_ in scored])-ys)**2))
                lines.append(f"- {label} minus raw market Brier: **{delta:+.5f}** (negative favors {label.lower()}).")
    lines += ["", "## Interpretation", "",
              "- A negative Brier/log-loss difference versus the same-snapshot market baseline would indicate better probability forecasts on these frozen games; it would not by itself establish profitable betting.",
              "- Do not tune model settings or thresholds using this forward cohort. Keep every event, including games with no apparent edge.",
              "- Price availability is inferred from provider snapshots, not independently confirmed at a sportsbook or verified as fillable.", ""]
    return "\n".join(lines)


def collect_verified_results(ledger, results_path, now):
    """Append exact-team ESPN finals for frozen Model 14 events only."""
    if ledger.empty: return 0
    results_path=Path(results_path)
    existing=read_csv(results_path)
    done=set(existing["event_id"].astype(str)) if not existing.empty else set()
    pending=[]
    for row in ledger.itertuples(index=False):
        if str(row.event_id) in done or parse_time(row.kickoff_utc)>=now: continue
        pending.append({"event_id":str(row.event_id),"kickoff_utc":row.kickoff_utc,
                        "home_team":row.home_team,"away_team":row.away_team})
    if not pending:return 0
    days=set()
    for row in pending:
        kick=parse_time(row["kickoff_utc"])
        for offset in (-1,0,1): days.add((kick+timedelta(days=offset)).date())
    scoreboards={day:get_scoreboard(day) for day in sorted(days)}
    new=match_finals(pending,scoreboards,now)
    if not new:return 0
    results_path.parent.mkdir(parents=True,exist_ok=True)
    existed=results_path.exists()
    with results_path.open("a",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=RESULT_FIELDS)
        if not existed:writer.writeheader()
        writer.writerows(new)
    return len(new)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root",default=".")
    parser.add_argument("--pbp-cache",default="/content/drive/MyDrive/NFL_Betting_Data/nflverse_pbp")
    parser.add_argument("--schedules",default="/content/drive/MyDrive/NFL_Betting_Data/historical_matchups/games.csv")
    parser.add_argument("--odds-dir",default="data/odds")
    parser.add_argument("--ledger",default="data/model14/pregame_predictions.csv")
    parser.add_argument("--report",default="reports/model14_pregame_forward_test.md")
    parser.add_argument("--results",default="data/model14/verified_results.csv")
    parser.add_argument("--as-of",default=None,help="UTC timestamp for a reproducible cutoff; default is current UTC time.")
    parser.add_argument("--min-hours",type=float,default=12.0)
    parser.add_argument("--max-update-age-minutes",type=float,default=15.0)
    parser.add_argument("--min-books",type=int,default=5)
    parser.add_argument("--download-pbp",action="store_true")
    parser.add_argument("--download-schedules",action="store_true")
    parser.add_argument("--collect-results",action="store_true",help="Append exact-team completed finals to the separate Model 14 results file.")
    args=parser.parse_args()
    root=Path(args.repo_root).resolve()
    as_of=parse_time(args.as_of) if args.as_of else datetime.now(timezone.utc)
    m13_counts=validate_model13(root)

    schedule_path=Path(args.schedules)
    if not schedule_path.exists():
        if not args.download_schedules:
            raise SystemExit(f"Missing nflverse schedules: {schedule_path}; use --download-schedules to fetch the public schedule CSV.")
        from urllib.request import urlretrieve
        schedule_path.parent.mkdir(parents=True,exist_ok=True)
        temp=schedule_path.with_suffix(".partial")
        try:
            urlretrieve("https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv",temp)
            temp.replace(schedule_path)
        except Exception:
            temp.unlink(missing_ok=True)
            raise
    schedules=pd.read_csv(schedule_path)
    years=list(range(2015,2027))
    frames=[]
    for year in years:
        frames.append(load_year(year,Path(args.pbp_cache),download=args.download_pbp))
    raw=pd.concat(frames,ignore_index=True)
    played,plays=games_and_plays(raw)
    future=schedules[(schedules["game_type"].eq("REG")) & pd.to_numeric(schedules["season"],errors="coerce").eq(2026)][["season","week","game_id","home_team","away_team"]]
    games=pd.concat([played,future],ignore_index=True).drop_duplicates(["season","week","game_id"],keep="first")
    _,features=pregame_frames(games,per_game_records(plays))
    for col in FEATURE_COLS:
        features[col]=pd.to_numeric(features[col],errors="coerce")

    completed=prepare(features,schedules)
    historical=completed[completed["season"].between(2015,2025)].copy()
    train=historical[historical["season"].isin(TRAIN)]
    if len(train)<30 or train["home_win"].nunique()!=2:
        raise ValueError("Insufficient historical training rows.")
    market_model=market_only_pipeline().fit(train[["market_logit"]],train["home_win"])
    model14=combined_pipeline().fit(train[["market_logit",*FEATURE_COLS]],train["home_win"])

    candidates=odds_candidates(args.odds_dir,as_of,args.min_hours,args.max_update_age_minutes,args.min_books)
    existing=read_csv(root/args.ledger)
    existing_ids=set(existing["event_id"].astype(str)) if not existing.empty else set()
    new=[]
    for row in candidates.itertuples(index=False):
        if str(row.event_id) in existing_ids or row.kickoff_dt<=as_of: continue
        home_code=canonical_team(TEAM_NAMES.get(row.home_team))
        away_code=canonical_team(TEAM_NAMES.get(row.away_team))
        if home_code is None or away_code is None:
            raise ValueError(f"Unknown team name in odds snapshot: {row.home_team} / {row.away_team}")
        matches=features[
            features["season"].eq(2026)
            & features["home_team"].map(canonical_team).eq(home_code)
            & features["away_team"].map(canonical_team).eq(away_code)
        ]
        if len(matches)!=1:
            raise ValueError(f"Expected one 2026 pregame feature row for {row.away_team} @ {row.home_team}; found {len(matches)}")
        f=matches.iloc[0]
        if int(f.home_prior_games)<3 or int(f.away_prior_games)<3:
            continue
        p=float(row.market_home_prob)
        x=pd.DataFrame([{**{c:f[c] for c in FEATURE_COLS},"market_logit":np.log(p/(1-p))}])
        calibrated=float(market_model.predict_proba(x[["market_logit"]])[:,1][0])
        predicted=float(model14.predict_proba(x[["market_logit",*FEATURE_COLS]])[:,1][0])
        new.append({
            "event_id":str(row.event_id),"season":2026,"week":int(f.week),"game_id":str(f.game_id),
            "home_team":row.home_team,"away_team":row.away_team,"kickoff_utc":row.kickoff_dt.isoformat(),
            "snapshot_utc":row.snapshot_dt.isoformat(),"book_count":int(row.book_count),
            "market_home_prob":p,"market_calibrated_home_prob":calibrated,"model14_home_prob":predicted,
            "model14_minus_market_pp":(predicted-p)*100,"frozen_utc":as_of.isoformat(),
        })
    if new:
        ledger_path=root/args.ledger
        ledger_path.parent.mkdir(parents=True,exist_ok=True)
        rows=(existing.to_dict("records") if not existing.empty else [])+new
        pd.DataFrame(rows,columns=PREDICTION_FIELDS).to_csv(ledger_path,index=False)
    ledger=read_csv(root/args.ledger)
    if args.collect_results:
        n_results=collect_verified_results(ledger,root/args.results,datetime.now(timezone.utc))
        if n_results: print(f"Appended {n_results} verified Model 14 finals.")
    report=build_report(ledger,root/args.results,m13_counts,as_of)
    report_path=root/args.report
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(report,encoding="utf-8")
    print(f"Model 13 preflight: {m13_counts[1]} / {m13_counts[1]} finalized results consistent.")
    print(f"New frozen Model 14 predictions: {len(new)}; total: {len(ledger)}.")
    print(report)


if __name__=="__main__":
    main()
