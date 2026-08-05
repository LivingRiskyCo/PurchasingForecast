"""Data models for the ICT/FVG trading journal."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date, datetime
from enum import Enum
from typing import Any, Dict, Optional


class TradeSide(str, Enum):
    LONG = "long"
    SHORT = "short"


class SetupType(str, Enum):
    ASIA_HIGH_SWEEP = "asia_high_sweep"
    ASIA_LOW_SWEEP = "asia_low_sweep"
    LONDON_HIGH_SWEEP = "london_high_sweep"
    LONDON_LOW_SWEEP = "london_low_sweep"
    OTHER = "other"


class TradeOutcome(str, Enum):
    WIN = "win"
    LOSS = "loss"
    BREAKEVEN = "breakeven"
    OPEN = "open"
    SKIPPED = "skipped"


@dataclass
class Observation:
    """Phase 1: watch the open without trading."""

    date: date
    symbol: str = "SPY"
    asia_high: Optional[float] = None
    asia_low: Optional[float] = None
    london_high: Optional[float] = None
    london_low: Optional[float] = None
    sweep_occurred: bool = False
    sweep_level: str = ""  # e.g. "london_high"
    reverse_after_sweep: Optional[bool] = None
    fvg_formed: Optional[bool] = None
    notes: str = ""

    def to_row(self) -> Dict[str, Any]:
        return {
            "date": self.date.isoformat(),
            "symbol": self.symbol,
            "asia_high": self.asia_high,
            "asia_low": self.asia_low,
            "london_high": self.london_high,
            "london_low": self.london_low,
            "sweep_occurred": self.sweep_occurred,
            "sweep_level": self.sweep_level,
            "reverse_after_sweep": self.reverse_after_sweep,
            "fvg_formed": self.fvg_formed,
            "notes": self.notes,
        }


@dataclass
class Trade:
    """Phase 2/3 paper or live trade with ICT/FVG checklist fields."""

    trade_id: str
    date: date
    symbol: str
    side: TradeSide
    setup_type: SetupType
    entry_price: float
    stop_price: float
    target_price: float
    exit_price: Optional[float] = None
    shares: float = 1.0
    account_balance: float = 20.0
    risk_pct: float = 1.0
    outcome: TradeOutcome = TradeOutcome.OPEN
    # Checklist (must be True for a valid entry)
    swept_asia_or_london: bool = False
    market_structure_shift: bool = False
    fvg_present: bool = False
    confirmation_entry: bool = False
    risk_at_or_under_1pct: bool = False
    target_at_least_2r: bool = False
    # Journal fields
    reason: str = ""
    lesson: str = ""
    screenshot_before: str = ""
    screenshot_after: str = ""
    tags: str = ""
    recorded_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def risk_per_share(self) -> float:
        return abs(self.entry_price - self.stop_price)

    @property
    def reward_per_share(self) -> float:
        return abs(self.target_price - self.entry_price)

    @property
    def planned_rr(self) -> float:
        if self.risk_per_share <= 0:
            return 0.0
        return self.reward_per_share / self.risk_per_share

    @property
    def risk_dollars(self) -> float:
        return self.risk_per_share * self.shares

    @property
    def pnl(self) -> Optional[float]:
        if self.exit_price is None or self.outcome == TradeOutcome.OPEN:
            return None
        direction = 1.0 if self.side == TradeSide.LONG else -1.0
        return (self.exit_price - self.entry_price) * self.shares * direction

    @property
    def r_multiple(self) -> Optional[float]:
        pnl = self.pnl
        if pnl is None or self.risk_dollars <= 0:
            return None
        return pnl / self.risk_dollars

    @property
    def checklist_passed(self) -> bool:
        return all(
            [
                self.swept_asia_or_london,
                self.market_structure_shift,
                self.fvg_present,
                self.confirmation_entry,
                self.risk_at_or_under_1pct,
                self.target_at_least_2r,
            ]
        )

    def to_row(self) -> Dict[str, Any]:
        row = asdict(self)
        row["date"] = self.date.isoformat()
        row["side"] = self.side.value
        row["setup_type"] = self.setup_type.value
        row["outcome"] = self.outcome.value
        row["recorded_at"] = self.recorded_at.isoformat()
        row["planned_rr"] = round(self.planned_rr, 3)
        row["risk_dollars"] = round(self.risk_dollars, 4)
        row["pnl"] = None if self.pnl is None else round(self.pnl, 4)
        row["r_multiple"] = None if self.r_multiple is None else round(self.r_multiple, 3)
        row["checklist_passed"] = self.checklist_passed
        return row

    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> "Trade":
        def _bool(val: Any, default: bool = False) -> bool:
            if val is None or val == "":
                return default
            if isinstance(val, bool):
                return val
            return str(val).strip().lower() in {"1", "true", "yes", "y", "x"}

        def _float(val: Any, default: Optional[float] = None) -> Optional[float]:
            if val is None or val == "":
                return default
            return float(val)

        date_val = row.get("date")
        if isinstance(date_val, datetime):
            trade_date = date_val.date()
        elif isinstance(date_val, date):
            trade_date = date_val
        else:
            trade_date = date.fromisoformat(str(date_val)[:10])

        exit_price = _float(row.get("exit_price"))
        outcome_raw = str(row.get("outcome", "open")).strip().lower()
        try:
            outcome = TradeOutcome(outcome_raw)
        except ValueError:
            outcome = TradeOutcome.OPEN

        return cls(
            trade_id=str(row.get("trade_id", "")),
            date=trade_date,
            symbol=str(row.get("symbol", "SPY")),
            side=TradeSide(str(row.get("side", "long")).strip().lower()),
            setup_type=SetupType(str(row.get("setup_type", "other")).strip().lower()),
            entry_price=float(row["entry_price"]),
            stop_price=float(row["stop_price"]),
            target_price=float(row["target_price"]),
            exit_price=exit_price,
            shares=float(row.get("shares") or 1.0),
            account_balance=float(row.get("account_balance") or 20.0),
            risk_pct=float(row.get("risk_pct") or 1.0),
            outcome=outcome,
            swept_asia_or_london=_bool(row.get("swept_asia_or_london")),
            market_structure_shift=_bool(row.get("market_structure_shift")),
            fvg_present=_bool(row.get("fvg_present")),
            confirmation_entry=_bool(row.get("confirmation_entry")),
            risk_at_or_under_1pct=_bool(row.get("risk_at_or_under_1pct")),
            target_at_least_2r=_bool(row.get("target_at_least_2r")),
            reason=str(row.get("reason") or ""),
            lesson=str(row.get("lesson") or ""),
            screenshot_before=str(row.get("screenshot_before") or ""),
            screenshot_after=str(row.get("screenshot_after") or ""),
            tags=str(row.get("tags") or ""),
        )
