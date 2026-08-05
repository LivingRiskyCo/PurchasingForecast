"""CLI for creating and refreshing the ICT/FVG trading journal workbook."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analytics import JournalAnalytics
from .sample_data import sample_observations, sample_trades
from .workbook import create_journal_workbook, load_trades_from_workbook, refresh_workbook


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_journal",
        description="ICT/FVG NY-session trading journal (Excel + analytics)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="Create a blank or sample-filled journal workbook")
    create.add_argument(
        "-o",
        "--output",
        default="trading_journal.xlsx",
        help="Output Excel path (default: trading_journal.xlsx)",
    )
    create.add_argument(
        "--sample",
        action="store_true",
        help="Include sample observations and paper trades",
    )
    create.add_argument(
        "--starting-equity",
        type=float,
        default=20.0,
        help="Starting account equity for equity curve (default: 20)",
    )

    refresh = sub.add_parser("refresh", help="Rebuild Dashboard from Trades/Observations sheets")
    refresh.add_argument("workbook", help="Path to existing journal.xlsx")
    refresh.add_argument("--starting-equity", type=float, default=20.0)

    report = sub.add_parser("report", help="Print analytics summary as JSON")
    report.add_argument("workbook", help="Path to journal.xlsx")
    report.add_argument("--starting-equity", type=float, default=20.0)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "create":
        trades = sample_trades(starting_equity=args.starting_equity) if args.sample else []
        observations = sample_observations() if args.sample else []
        path = create_journal_workbook(
            args.output,
            trades=trades,
            observations=observations,
            starting_equity=args.starting_equity,
        )
        print(f"Created journal: {Path(path).resolve()}")
        if args.sample:
            analytics = JournalAnalytics(trades, starting_equity=args.starting_equity)
            summary = analytics.summary().to_dict()
            print(
                f"Sample stats — closed={summary['closed_count']} "
                f"win_rate={summary['win_rate']:.1%} "
                f"expectancy_R={summary['expectancy_r']:.3f} "
                f"ending_equity=${summary['ending_equity']:.2f}"
            )
        return 0

    if args.command == "refresh":
        path = refresh_workbook(args.workbook, starting_equity=args.starting_equity)
        print(f"Refreshed dashboard: {Path(path).resolve()}")
        return 0

    if args.command == "report":
        trades = load_trades_from_workbook(args.workbook)
        analytics = JournalAnalytics(trades, starting_equity=args.starting_equity)
        payload = {
            "summary": analytics.summary().to_dict(),
            "hypotheses": analytics.hypothesis_answers(),
            "setups": analytics.setup_performance().to_dict(orient="records"),
        }
        print(json.dumps(payload, indent=2, default=str))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
