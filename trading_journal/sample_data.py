"""Sample Phase-1 observations and paper trades for demo / testing."""

from __future__ import annotations

from datetime import date, timedelta

from .models import (
    Observation,
    SetupType,
    Trade,
    TradeOutcome,
    TradeSide,
)


def sample_observations(start: date | None = None) -> list[Observation]:
    start = start or date(2026, 7, 6)
    notes = [
        ("london_high", True, True, "Sweep then reclaim; clean FVG short."),
        ("asia_low", True, False, "Sweep continued lower — no reversal."),
        ("london_low", True, True, "Liquidity grab + MSS + FVG long."),
        ("", False, False, "No sweep into NY open; stayed flat."),
        ("asia_high", True, True, "Shallow sweep, late FVG; choppy."),
    ]
    observations = []
    for i, (level, reverse, fvg, note) in enumerate(notes):
        observations.append(
            Observation(
                date=start + timedelta(days=i),
                symbol="SPY",
                asia_high=520.5 + i * 0.2,
                asia_low=518.0 + i * 0.2,
                london_high=521.2 + i * 0.2,
                london_low=518.8 + i * 0.2,
                sweep_occurred=bool(level),
                sweep_level=level,
                reverse_after_sweep=reverse if level else None,
                fvg_formed=fvg if level else None,
                notes=note,
            )
        )
    return observations


def sample_trades(start: date | None = None, starting_equity: float = 20.0) -> list[Trade]:
    """10 paper trades with mixed outcomes for dashboard demo."""
    start = start or date(2026, 7, 13)
    specs = [
        # id offset, side, setup, entry, stop, target, exit, outcome, checklist_ok
        (0, TradeSide.SHORT, SetupType.LONDON_HIGH_SWEEP, 521.40, 521.90, 520.40, 520.40, TradeOutcome.WIN, True),
        (1, TradeSide.LONG, SetupType.ASIA_LOW_SWEEP, 518.20, 517.70, 519.20, 517.70, TradeOutcome.LOSS, True),
        (2, TradeSide.LONG, SetupType.LONDON_LOW_SWEEP, 519.10, 518.60, 520.10, 520.10, TradeOutcome.WIN, True),
        (3, TradeSide.SHORT, SetupType.ASIA_HIGH_SWEEP, 522.00, 522.50, 521.00, 521.00, TradeOutcome.WIN, True),
        (4, TradeSide.SHORT, SetupType.LONDON_HIGH_SWEEP, 523.10, 523.60, 522.10, 523.60, TradeOutcome.LOSS, True),
        (5, TradeSide.LONG, SetupType.LONDON_LOW_SWEEP, 520.00, 519.50, 521.00, 520.00, TradeOutcome.BREAKEVEN, True),
        (6, TradeSide.SHORT, SetupType.ASIA_HIGH_SWEEP, 524.20, 524.70, 523.20, 523.20, TradeOutcome.WIN, False),  # rushed
        (7, TradeSide.LONG, SetupType.ASIA_LOW_SWEEP, 519.80, 519.30, 520.80, 519.30, TradeOutcome.LOSS, True),
        (8, TradeSide.SHORT, SetupType.LONDON_HIGH_SWEEP, 525.00, 525.50, 524.00, 524.00, TradeOutcome.WIN, True),
        (9, TradeSide.LONG, SetupType.LONDON_LOW_SWEEP, 521.50, 521.00, 522.50, 522.50, TradeOutcome.WIN, True),
    ]

    trades: list[Trade] = []
    for offset, side, setup, entry, stop, target, exit_px, outcome, ok in specs:
        risk = abs(entry - stop)
        shares = max(0.01, round((starting_equity * 0.01) / risk, 4)) if risk else 1.0
        trades.append(
            Trade(
                trade_id=f"T{offset + 1:03d}",
                date=start + timedelta(days=offset),
                symbol="SPY",
                side=side,
                setup_type=setup,
                entry_price=entry,
                stop_price=stop,
                target_price=target,
                exit_price=exit_px,
                shares=shares,
                account_balance=starting_equity,
                risk_pct=1.0,
                outcome=outcome,
                swept_asia_or_london=True,
                market_structure_shift=ok,
                fvg_present=ok,
                confirmation_entry=ok,
                risk_at_or_under_1pct=True,
                target_at_least_2r=abs(target - entry) / risk >= 2.0 if risk else False,
                reason="NY open liquidity sweep + FVG continuation plan",
                lesson="Follow checklist; skip if confirmation is unclear" if not ok else "Process followed",
                tags="paper,ny_open,ict",
            )
        )
    return trades
