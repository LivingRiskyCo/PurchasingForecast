"""
ICT / FVG NY-session trading journal.

Tracks Phase 1 observations, paper/live trades, and computes edge metrics:
win rate, average P/L, reward-to-risk, equity curve, and max drawdown.
"""

from .models import Observation, Trade, TradeSide, SetupType, TradeOutcome
from .analytics import JournalAnalytics
from .workbook import create_journal_workbook, load_trades_from_workbook

__all__ = [
    "Observation",
    "Trade",
    "TradeSide",
    "SetupType",
    "TradeOutcome",
    "JournalAnalytics",
    "create_journal_workbook",
    "load_trades_from_workbook",
]

__version__ = "1.0.0"
