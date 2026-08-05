"""Journal analytics: win rate, expectancy, equity curve, drawdown, setup stats."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from .models import Trade, TradeOutcome


CLOSED_OUTCOMES = {TradeOutcome.WIN, TradeOutcome.LOSS, TradeOutcome.BREAKEVEN}


@dataclass
class AnalyticsSummary:
    trade_count: int
    closed_count: int
    wins: int
    losses: int
    breakevens: int
    win_rate: float
    avg_pnl: float
    avg_win: float
    avg_loss: float
    avg_r_multiple: float
    avg_planned_rr: float
    expectancy_r: float
    total_pnl: float
    max_drawdown: float
    max_drawdown_pct: float
    ending_equity: float
    checklist_compliance: float
    best_setup: str
    worst_setup: str

    def to_dict(self) -> Dict:
        return {
            "trade_count": self.trade_count,
            "closed_count": self.closed_count,
            "wins": self.wins,
            "losses": self.losses,
            "breakevens": self.breakevens,
            "win_rate": round(self.win_rate, 4),
            "avg_pnl": round(self.avg_pnl, 4),
            "avg_win": round(self.avg_win, 4),
            "avg_loss": round(self.avg_loss, 4),
            "avg_r_multiple": round(self.avg_r_multiple, 4),
            "avg_planned_rr": round(self.avg_planned_rr, 4),
            "expectancy_r": round(self.expectancy_r, 4),
            "total_pnl": round(self.total_pnl, 4),
            "max_drawdown": round(self.max_drawdown, 4),
            "max_drawdown_pct": round(self.max_drawdown_pct, 4),
            "ending_equity": round(self.ending_equity, 4),
            "checklist_compliance": round(self.checklist_compliance, 4),
            "best_setup": self.best_setup,
            "worst_setup": self.worst_setup,
        }


class JournalAnalytics:
    """Compute edge metrics from a sequence of trades."""

    def __init__(self, trades: Sequence[Trade], starting_equity: float = 20.0):
        self.trades = list(trades)
        self.starting_equity = float(starting_equity)

    def closed_trades(self) -> List[Trade]:
        return [t for t in self.trades if t.outcome in CLOSED_OUTCOMES and t.pnl is not None]

    def equity_curve(self) -> pd.DataFrame:
        closed = sorted(self.closed_trades(), key=lambda t: (t.date, t.trade_id))
        rows = []
        equity = self.starting_equity
        peak = equity
        for t in closed:
            equity += t.pnl or 0.0
            peak = max(peak, equity)
            drawdown = peak - equity
            drawdown_pct = (drawdown / peak) if peak else 0.0
            rows.append(
                {
                    "trade_id": t.trade_id,
                    "date": t.date,
                    "pnl": t.pnl,
                    "r_multiple": t.r_multiple,
                    "equity": equity,
                    "peak": peak,
                    "drawdown": drawdown,
                    "drawdown_pct": drawdown_pct,
                    "setup_type": t.setup_type.value,
                    "outcome": t.outcome.value,
                }
            )
        return pd.DataFrame(rows)

    def max_drawdown(self) -> tuple[float, float]:
        curve = self.equity_curve()
        if curve.empty:
            return 0.0, 0.0
        idx = curve["drawdown"].idxmax()
        return float(curve.loc[idx, "drawdown"]), float(curve.loc[idx, "drawdown_pct"])

    def setup_performance(self) -> pd.DataFrame:
        closed = self.closed_trades()
        if not closed:
            return pd.DataFrame(
                columns=[
                    "setup_type",
                    "trades",
                    "wins",
                    "win_rate",
                    "avg_pnl",
                    "avg_r",
                    "total_pnl",
                ]
            )

        records = []
        for t in closed:
            records.append(
                {
                    "setup_type": t.setup_type.value,
                    "pnl": t.pnl,
                    "r_multiple": t.r_multiple,
                    "win": 1 if t.outcome == TradeOutcome.WIN else 0,
                }
            )
        df = pd.DataFrame(records)
        grouped = (
            df.groupby("setup_type", as_index=False)
            .agg(
                trades=("pnl", "count"),
                wins=("win", "sum"),
                avg_pnl=("pnl", "mean"),
                avg_r=("r_multiple", "mean"),
                total_pnl=("pnl", "sum"),
            )
        )
        grouped["win_rate"] = grouped["wins"] / grouped["trades"]
        return grouped.sort_values("total_pnl", ascending=False).reset_index(drop=True)

    def summary(self) -> AnalyticsSummary:
        closed = self.closed_trades()
        pnls = [t.pnl for t in closed if t.pnl is not None]
        wins = [t for t in closed if t.outcome == TradeOutcome.WIN]
        losses = [t for t in closed if t.outcome == TradeOutcome.LOSS]
        breakevens = [t for t in closed if t.outcome == TradeOutcome.BREAKEVEN]

        win_pnls = [t.pnl for t in wins if t.pnl is not None]
        loss_pnls = [t.pnl for t in losses if t.pnl is not None]
        r_mults = [t.r_multiple for t in closed if t.r_multiple is not None]
        planned = [t.planned_rr for t in self.trades if t.planned_rr]

        win_rate = (len(wins) / len(closed)) if closed else 0.0
        avg_win_r = float(np.mean([t.r_multiple for t in wins if t.r_multiple is not None] or [0.0]))
        avg_loss_r = float(np.mean([abs(t.r_multiple) for t in losses if t.r_multiple is not None] or [0.0]))
        expectancy_r = (win_rate * avg_win_r) - ((1 - win_rate) * avg_loss_r) if closed else 0.0

        curve = self.equity_curve()
        ending = float(curve["equity"].iloc[-1]) if not curve.empty else self.starting_equity
        dd, dd_pct = self.max_drawdown()

        setup_df = self.setup_performance()
        best = setup_df.iloc[0]["setup_type"] if not setup_df.empty else ""
        worst = setup_df.iloc[-1]["setup_type"] if not setup_df.empty else ""

        compliance = (
            sum(1 for t in self.trades if t.checklist_passed) / len(self.trades)
            if self.trades
            else 0.0
        )

        return AnalyticsSummary(
            trade_count=len(self.trades),
            closed_count=len(closed),
            wins=len(wins),
            losses=len(losses),
            breakevens=len(breakevens),
            win_rate=win_rate,
            avg_pnl=float(np.mean(pnls)) if pnls else 0.0,
            avg_win=float(np.mean(win_pnls)) if win_pnls else 0.0,
            avg_loss=float(np.mean(loss_pnls)) if loss_pnls else 0.0,
            avg_r_multiple=float(np.mean(r_mults)) if r_mults else 0.0,
            avg_planned_rr=float(np.mean(planned)) if planned else 0.0,
            expectancy_r=expectancy_r,
            total_pnl=float(np.sum(pnls)) if pnls else 0.0,
            max_drawdown=dd,
            max_drawdown_pct=dd_pct,
            ending_equity=ending,
            checklist_compliance=compliance,
            best_setup=str(best),
            worst_setup=str(worst),
        )

    def hypothesis_answers(self) -> Dict[str, Optional[float]]:
        """Answer the research questions from the strategy plan."""
        closed = self.closed_trades()
        if not closed:
            return {
                "london_high_sweep_reversal_rate": None,
                "fvg_filtered_win_rate": None,
                "achieved_2r_rate": None,
                "best_weekday": None,
            }

        london_high = [t for t in closed if t.setup_type.value == "london_high_sweep"]
        london_rev = (
            sum(1 for t in london_high if t.outcome == TradeOutcome.WIN) / len(london_high)
            if london_high
            else None
        )

        fvg_trades = [t for t in closed if t.fvg_present]
        fvg_wr = (
            sum(1 for t in fvg_trades if t.outcome == TradeOutcome.WIN) / len(fvg_trades)
            if fvg_trades
            else None
        )

        achieved_2r = (
            sum(1 for t in closed if (t.r_multiple or 0) >= 2.0) / len(closed)
            if closed
            else None
        )

        by_day: Dict[str, List[Trade]] = {}
        for t in closed:
            day = t.date.strftime("%A")
            by_day.setdefault(day, []).append(t)
        best_day = None
        best_wr = -1.0
        for day, trades in by_day.items():
            wr = sum(1 for t in trades if t.outcome == TradeOutcome.WIN) / len(trades)
            if wr > best_wr:
                best_wr = wr
                best_day = day

        return {
            "london_high_sweep_reversal_rate": london_rev,
            "fvg_filtered_win_rate": fvg_wr,
            "achieved_2r_rate": achieved_2r,
            "best_weekday": best_day,
            "best_weekday_win_rate": best_wr if best_day else None,
        }
