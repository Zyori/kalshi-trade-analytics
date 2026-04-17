from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from .models import AbandonedPosition, SessionSummary, Trade

SESSIONS_DIR = Path(__file__).resolve().parent.parent / "data" / "sessions"


def load_sessions(sessions_dir: Path = SESSIONS_DIR) -> list[dict]:
    raw = []
    for f in sorted(sessions_dir.glob("*_summary.json")):
        with open(f) as fh:
            raw.append(json.load(fh))
    return raw


def _parse_trade(raw: dict, session_id: str, data_quality: str | None) -> Trade | None:
    try:
        return Trade(
            session_id=session_id,
            market=raw["market"],
            side=raw["side"],
            entry_price=raw["entryPrice"],
            exit_price=raw["exitPrice"],
            net_pnl_cents=raw.get("netPnlCents"),
            entered_at=raw["enteredAt"],
            closed_at=raw["closedAt"],
            hold_time_ms=raw["holdTimeMs"],
            reprice_count=raw.get("repriceCount", 0),
            event_ticker=raw.get("eventTicker"),
            sport=raw.get("sport"),
            strategy_name=raw.get("strategyName"),
            exit_type=raw.get("exitType"),
            temperature=raw.get("temperature"),
            contracts=raw.get("contracts", 1),
            estimated_pnl_cents=raw.get("estimatedPnlCents"),
            kalshi_pnl_cents=raw.get("kalshiPnlCents"),
            kalshi_fees_cents=raw.get("kalshiFeesCents"),
            kalshi_contracts=raw.get("kalshiContracts"),
            exchange_trade_id=raw.get("exchangeTradeId"),
            kalshi_order_ids=raw.get("kalshiOrderIds", []),
            session_data_quality=data_quality,
        )
    except (ValidationError, KeyError):
        return None


def _parse_abandoned(raw: dict, session_id: str) -> AbandonedPosition | None:
    try:
        return AbandonedPosition(
            session_id=session_id,
            market=raw["market"],
            side=raw["side"],
            entry_price=raw["entryPrice"],
            current_exit_price=raw.get("currentExitPrice"),
            state=raw.get("state"),
            entered_at=raw["enteredAt"],
            contracts=raw.get("contracts", 1),
        )
    except (ValidationError, KeyError):
        return None


def _parse_session_summary(raw: dict) -> SessionSummary | None:
    stats = raw.get("stats", {})
    try:
        return SessionSummary(
            session_id=raw["sessionId"],
            started_at=raw["startedAt"],
            ended_at=raw.get("endedAt"),
            duration_ms=raw["durationMs"],
            starting_balance_cents=raw["startingBalanceCents"],
            ending_balance_cents=raw["endingBalanceCents"],
            data_quality=raw.get("dataQuality"),
            dataset=raw.get("dataset"),
            total_trades=stats["totalTrades"],
            wins=stats["wins"],
            losses=stats["losses"],
            breakeven=stats.get("breakeven", 0),
            win_rate=stats["winRate"],
            gross_pnl_cents=stats.get("grossPnlCents", 0),
            total_fees_cents=stats.get("totalFeesCents", 0),
            net_pnl_cents=stats.get("netPnlCents"),
            avg_hold_time_ms=stats.get("avgHoldTimeMs", 0),
            best_trade_cents=stats.get("bestTradeCents", 0),
            worst_trade_cents=stats.get("worstTradeCents", 0),
            abandoned_count=len(raw.get("abandonedPositions", [])),
        )
    except (ValidationError, KeyError):
        return None


def build_dataframes(
    sessions_dir: Path = SESSIONS_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    raw_sessions = load_sessions(sessions_dir)

    trades: list[Trade] = []
    abandoned: list[AbandonedPosition] = []
    summaries: list[SessionSummary] = []
    skipped_trades = 0
    skipped_sessions = 0

    for session in raw_sessions:
        sid = session["sessionId"]
        dq = session.get("dataQuality")

        summary = _parse_session_summary(session)
        if summary:
            summaries.append(summary)
        else:
            skipped_sessions += 1

        for raw_trade in session.get("trades", []):
            trade = _parse_trade(raw_trade, sid, dq)
            if trade:
                trades.append(trade)
            else:
                skipped_trades += 1

        for raw_pos in session.get("abandonedPositions", []):
            pos = _parse_abandoned(raw_pos, sid)
            if pos:
                abandoned.append(pos)

    trades_df = pd.DataFrame([t.model_dump() for t in trades])
    abandoned_df = pd.DataFrame([a.model_dump() for a in abandoned])
    sessions_df = pd.DataFrame([s.model_dump() for s in summaries])

    if not trades_df.empty:
        trades_df["entered_at"] = pd.to_datetime(trades_df["entered_at"], utc=True)
        trades_df["closed_at"] = pd.to_datetime(trades_df["closed_at"], utc=True)

    if not abandoned_df.empty:
        abandoned_df["entered_at"] = pd.to_datetime(abandoned_df["entered_at"], utc=True)

    if not sessions_df.empty:
        sessions_df["started_at"] = pd.to_datetime(sessions_df["started_at"], utc=True)
        sessions_df["ended_at"] = pd.to_datetime(sessions_df["ended_at"], utc=True)

    print(f"Loaded {len(trades_df)} trades, {len(abandoned_df)} abandoned positions, {len(sessions_df)} sessions")
    if skipped_trades:
        print(f"  Skipped {skipped_trades} unparseable trades")
    if skipped_sessions:
        print(f"  Skipped {skipped_sessions} unparseable sessions")

    return trades_df, abandoned_df, sessions_df
