from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class Trade(BaseModel):
    session_id: str
    market: str
    side: str
    entry_price: int
    exit_price: int
    net_pnl_cents: int | None = None
    entered_at: datetime
    closed_at: datetime
    hold_time_ms: int
    reprice_count: int = 0

    # V2 fields (available from ~March 20 onward)
    event_ticker: str | None = None
    sport: str | None = None
    strategy_name: str | None = None
    exit_type: str | None = None
    temperature: str | None = None
    contracts: int = 1
    estimated_pnl_cents: int | None = None
    kalshi_pnl_cents: int | None = None
    kalshi_fees_cents: int | None = None
    kalshi_contracts: int | None = None
    exchange_trade_id: str | None = None
    kalshi_order_ids: list[str] = Field(default_factory=list)

    # Derived at load time
    session_data_quality: str | None = None


class AbandonedPosition(BaseModel):
    session_id: str
    market: str
    side: str
    entry_price: int
    current_exit_price: int | None = None
    state: str | None = None
    entered_at: datetime
    contracts: int = 1


class SessionSummary(BaseModel):
    session_id: str
    started_at: datetime
    ended_at: datetime | None = None
    duration_ms: int
    starting_balance_cents: int
    ending_balance_cents: int
    data_quality: str | None = None
    dataset: str | None = None
    total_trades: int
    wins: int
    losses: int
    breakeven: int
    win_rate: float
    gross_pnl_cents: int
    total_fees_cents: int
    net_pnl_cents: int | None = None
    avg_hold_time_ms: float
    best_trade_cents: int
    worst_trade_cents: int
    abandoned_count: int = 0
