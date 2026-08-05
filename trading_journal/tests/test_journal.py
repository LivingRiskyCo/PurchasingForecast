"""Tests for trading journal models, analytics, and workbook I/O."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

# Allow `python trading_journal/tests/test_journal.py` and package runs
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from trading_journal.analytics import JournalAnalytics
from trading_journal.models import SetupType, Trade, TradeOutcome, TradeSide
from trading_journal.sample_data import sample_observations, sample_trades
from trading_journal.workbook import (
    create_journal_workbook,
    load_observations_from_workbook,
    load_trades_from_workbook,
    refresh_workbook,
)


class TradeModelTests(unittest.TestCase):
    def test_planned_rr_and_pnl(self):
        trade = Trade(
            trade_id="T001",
            date=date(2026, 7, 13),
            symbol="SPY",
            side=TradeSide.LONG,
            setup_type=SetupType.LONDON_LOW_SWEEP,
            entry_price=100.0,
            stop_price=99.0,
            target_price=102.0,
            exit_price=102.0,
            shares=2.0,
            outcome=TradeOutcome.WIN,
            swept_asia_or_london=True,
            market_structure_shift=True,
            fvg_present=True,
            confirmation_entry=True,
            risk_at_or_under_1pct=True,
            target_at_least_2r=True,
        )
        self.assertEqual(trade.planned_rr, 2.0)
        self.assertEqual(trade.pnl, 4.0)
        self.assertEqual(trade.r_multiple, 2.0)
        self.assertTrue(trade.checklist_passed)

    def test_short_pnl(self):
        trade = Trade(
            trade_id="T002",
            date=date(2026, 7, 14),
            symbol="SPY",
            side=TradeSide.SHORT,
            setup_type=SetupType.LONDON_HIGH_SWEEP,
            entry_price=100.0,
            stop_price=101.0,
            target_price=98.0,
            exit_price=98.0,
            shares=1.0,
            outcome=TradeOutcome.WIN,
        )
        self.assertEqual(trade.pnl, 2.0)
        self.assertEqual(trade.r_multiple, 2.0)


class AnalyticsTests(unittest.TestCase):
    def test_sample_summary_has_positive_closed_trades(self):
        trades = sample_trades()
        summary = JournalAnalytics(trades, starting_equity=20.0).summary()
        self.assertEqual(summary.closed_count, 10)
        self.assertGreater(summary.wins, 0)
        self.assertGreater(summary.losses, 0)
        self.assertTrue(0.0 <= summary.win_rate <= 1.0)
        curve = JournalAnalytics(trades, starting_equity=20.0).equity_curve()
        self.assertEqual(len(curve), 10)
        self.assertIn("equity", curve.columns)
        dd, dd_pct = JournalAnalytics(trades, starting_equity=20.0).max_drawdown()
        self.assertGreaterEqual(dd, 0.0)
        self.assertGreaterEqual(dd_pct, 0.0)

    def test_setup_performance_ranks(self):
        trades = sample_trades()
        setups = JournalAnalytics(trades).setup_performance()
        self.assertFalse(setups.empty)
        self.assertIn("win_rate", setups.columns)


class WorkbookTests(unittest.TestCase):
    def test_create_load_refresh_roundtrip(self):
        trades = sample_trades()
        observations = sample_observations()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.xlsx"
            create_journal_workbook(path, trades=trades, observations=observations)
            self.assertTrue(path.exists())

            loaded = load_trades_from_workbook(path)
            self.assertEqual(len(loaded), len(trades))
            self.assertEqual(loaded[0].trade_id, trades[0].trade_id)

            obs = load_observations_from_workbook(path)
            self.assertEqual(len(obs), len(observations))

            refresh_workbook(path, starting_equity=20.0)
            again = load_trades_from_workbook(path)
            self.assertEqual(len(again), len(trades))

            report = JournalAnalytics(again, starting_equity=20.0).summary().to_dict()
            # Ensure JSON-serializable for CLI report
            json.dumps(report)


def main() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
