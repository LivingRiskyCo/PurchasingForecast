"""Excel workbook creation and loading for the trading journal."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Union

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.datavalidation import DataValidation

from .analytics import JournalAnalytics
from .models import Observation, Trade

PathLike = Union[str, Path]

TRADE_HEADERS = [
    "trade_id",
    "date",
    "symbol",
    "side",
    "setup_type",
    "entry_price",
    "stop_price",
    "target_price",
    "exit_price",
    "shares",
    "account_balance",
    "risk_pct",
    "outcome",
    "swept_asia_or_london",
    "market_structure_shift",
    "fvg_present",
    "confirmation_entry",
    "risk_at_or_under_1pct",
    "target_at_least_2r",
    "planned_rr",
    "risk_dollars",
    "pnl",
    "r_multiple",
    "checklist_passed",
    "reason",
    "lesson",
    "screenshot_before",
    "screenshot_after",
    "tags",
]

OBSERVATION_HEADERS = [
    "date",
    "symbol",
    "asia_high",
    "asia_low",
    "london_high",
    "london_low",
    "sweep_occurred",
    "sweep_level",
    "reverse_after_sweep",
    "fvg_formed",
    "notes",
]

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)
PASS_FILL = PatternFill("solid", fgColor="C6EFCE")
FAIL_FILL = PatternFill("solid", fgColor="FFC7CE")


def _style_header(ws, headers: Sequence[str]) -> None:
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = THIN
        ws.column_dimensions[get_column_letter(col)].width = max(12, min(22, len(header) + 2))


def _write_plan_sheet(ws) -> None:
    ws["A1"] = "ICT / FVG NY Open — Practice Plan"
    ws["A1"].font = Font(size=16, bold=True, color="1F4E79")
    ws.merge_cells("A1:B1")

    sections = [
        (
            "Phase 1 — Observe (no risk)",
            [
                "Pick one liquid market (SPY recommended).",
                "Watch 8:45–9:15 AM ET.",
                "Mark Asian session high/low and London session high/low.",
                "Record whether a sweep happens after the NY open and what follows.",
                "Log every session in the Observations sheet — do not trade yet.",
            ],
        ),
        (
            "Phase 2 — Paper trade checklist",
            [
                "Price sweeps an Asia or London high/low.",
                "Wait for a market structure shift.",
                "Wait for a Fair Value Gap (FVG).",
                "Enter only after confirmation.",
                "Risk no more than 1% of account.",
                "Aim for at least 2:1 reward-to-risk.",
            ],
        ),
        (
            "Phase 3 — Small real-money account",
            [
                "Only after paper results show positive expectancy.",
                "Keep position sizes tiny; goal is process, not income.",
                "Consistency target example: grow $20 → $25 without breaking rules.",
            ],
        ),
        (
            "Research questions (answered on Dashboard after ~100 trades)",
            [
                "Does a London high sweep reverse ~60% of the time?",
                "Does waiting for an FVG improve results?",
                "Is 1:2 reward-to-risk actually achievable?",
                "Which weekday performs best?",
            ],
        ),
    ]

    row = 3
    for title, bullets in sections:
        ws.cell(row=row, column=1, value=title).font = Font(bold=True, size=12, color="1F4E79")
        row += 1
        for bullet in bullets:
            ws.cell(row=row, column=1, value=f"• {bullet}")
            row += 1
        row += 1

    ws.column_dimensions["A"].width = 90


def _add_trade_validations(ws, max_row: int = 1000) -> None:
    side_dv = DataValidation(type="list", formula1='"long,short"', allow_blank=True)
    setup_dv = DataValidation(
        type="list",
        formula1='"asia_high_sweep,asia_low_sweep,london_high_sweep,london_low_sweep,other"',
        allow_blank=True,
    )
    outcome_dv = DataValidation(
        type="list",
        formula1='"win,loss,breakeven,open,skipped"',
        allow_blank=True,
    )
    bool_dv = DataValidation(type="list", formula1='"TRUE,FALSE"', allow_blank=True)
    for dv in (side_dv, setup_dv, outcome_dv, bool_dv):
        ws.add_data_validation(dv)

    side_dv.add(f"D2:D{max_row}")
    setup_dv.add(f"E2:E{max_row}")
    outcome_dv.add(f"M2:M{max_row}")
    for col in ("N", "O", "P", "Q", "R", "S"):
        bool_dv.add(f"{col}2:{col}{max_row}")


def _write_dashboard(ws, analytics: Optional[JournalAnalytics]) -> None:
    ws["A1"] = "Trading Journal Dashboard"
    ws["A1"].font = Font(size=16, bold=True, color="1F4E79")
    ws.merge_cells("A1:C1")

    summary = analytics.summary() if analytics else None
    metrics = [
        ("Starting equity", analytics.starting_equity if analytics else 20.0),
        ("Closed trades", summary.closed_count if summary else 0),
        ("Win rate", f"{(summary.win_rate * 100):.1f}%" if summary else "—"),
        ("Average P/L", summary.avg_pnl if summary else "—"),
        ("Average R", summary.avg_r_multiple if summary else "—"),
        ("Expectancy (R)", summary.expectancy_r if summary else "—"),
        ("Total P/L", summary.total_pnl if summary else "—"),
        ("Ending equity", summary.ending_equity if summary else "—"),
        ("Max drawdown $", summary.max_drawdown if summary else "—"),
        ("Max drawdown %", f"{(summary.max_drawdown_pct * 100):.1f}%" if summary else "—"),
        ("Checklist compliance", f"{(summary.checklist_compliance * 100):.1f}%" if summary else "—"),
        ("Best setup", summary.best_setup if summary else "—"),
        ("Worst setup", summary.worst_setup if summary else "—"),
    ]

    for col, header in enumerate(["Metric", "Value"], start=1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.border = THIN
    for i, (label, value) in enumerate(metrics, start=4):
        ws.cell(row=i, column=1, value=label)
        ws.cell(row=i, column=2, value=value)

    # Research answers
    ws["A19"] = "Strategy hypotheses"
    ws["A19"].font = Font(bold=True, size=12, color="1F4E79")
    answers = analytics.hypothesis_answers() if analytics else {}
    hyp_rows = [
        ("London high sweep win rate", answers.get("london_high_sweep_reversal_rate")),
        ("FVG-filtered win rate", answers.get("fvg_filtered_win_rate")),
        ("Trades that achieved ≥2R", answers.get("achieved_2r_rate")),
        ("Best weekday", answers.get("best_weekday")),
        ("Best weekday win rate", answers.get("best_weekday_win_rate")),
    ]
    ws["A20"] = "Question"
    ws["B20"] = "Result"
    for col in (1, 2):
        cell = ws.cell(row=20, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
    for i, (label, value) in enumerate(hyp_rows, start=21):
        ws.cell(row=i, column=1, value=label)
        if isinstance(value, float):
            ws.cell(row=i, column=2, value=f"{value * 100:.1f}%")
        else:
            ws.cell(row=i, column=2, value=value if value is not None else "Need more data")

    # Equity curve table + chart
    ws["D3"] = "Equity curve"
    ws["D3"].font = Font(bold=True, size=12, color="1F4E79")
    ws["D4"] = "trade_id"
    ws["E4"] = "date"
    ws["F4"] = "equity"
    ws["G4"] = "drawdown"
    for col in range(4, 8):
        cell = ws.cell(row=4, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    if analytics:
        curve = analytics.equity_curve()
        for i, row in enumerate(curve.itertuples(index=False), start=5):
            ws.cell(row=i, column=4, value=row.trade_id)
            ws.cell(row=i, column=5, value=row.date.isoformat())
            ws.cell(row=i, column=6, value=round(row.equity, 4))
            ws.cell(row=i, column=7, value=round(row.drawdown, 4))

        if len(curve) >= 2:
            chart = LineChart()
            chart.title = "Equity Curve"
            chart.style = 10
            chart.y_axis.title = "Equity ($)"
            chart.x_axis.title = "Trade"
            data = Reference(ws, min_col=6, min_row=4, max_row=4 + len(curve))
            cats = Reference(ws, min_col=4, min_row=5, max_row=4 + len(curve))
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            chart.shape = 4
            chart.width = 15
            chart.height = 8
            ws.add_chart(chart, "I3")

    # Setup performance
    ws["A28"] = "Setup performance"
    ws["A28"].font = Font(bold=True, size=12, color="1F4E79")
    setup_headers = ["setup_type", "trades", "wins", "win_rate", "avg_pnl", "avg_r", "total_pnl"]
    for col, header in enumerate(setup_headers, start=1):
        cell = ws.cell(row=29, column=col, value=header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    if analytics:
        setup_df = analytics.setup_performance()
        for r_idx, row in enumerate(setup_df.itertuples(index=False), start=30):
            values = [
                row.setup_type,
                row.trades,
                row.wins,
                round(row.win_rate, 4),
                round(row.avg_pnl, 4),
                round(row.avg_r, 4) if pd.notna(row.avg_r) else None,
                round(row.total_pnl, 4),
            ]
            for c_idx, value in enumerate(values, start=1):
                ws.cell(row=r_idx, column=c_idx, value=value)

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["D"].width = 14
    ws.column_dimensions["E"].width = 12
    ws.column_dimensions["F"].width = 12
    ws.column_dimensions["G"].width = 12


def create_journal_workbook(
    path: PathLike,
    trades: Optional[Sequence[Trade]] = None,
    observations: Optional[Sequence[Observation]] = None,
    starting_equity: float = 20.0,
) -> Path:
    """Create a complete Excel trading journal workbook."""
    path = Path(path)
    trades = list(trades or [])
    observations = list(observations or [])

    wb = Workbook()

    # Plan
    ws_plan = wb.active
    ws_plan.title = "Plan"
    _write_plan_sheet(ws_plan)

    # Observations
    ws_obs = wb.create_sheet("Observations")
    _style_header(ws_obs, OBSERVATION_HEADERS)
    for r_idx, obs in enumerate(observations, start=2):
        row = obs.to_row()
        for c_idx, key in enumerate(OBSERVATION_HEADERS, start=1):
            ws_obs.cell(row=r_idx, column=c_idx, value=row.get(key))

    # Trades
    ws_trades = wb.create_sheet("Trades")
    _style_header(ws_trades, TRADE_HEADERS)
    _add_trade_validations(ws_trades)
    for r_idx, trade in enumerate(trades, start=2):
        row = trade.to_row()
        for c_idx, key in enumerate(TRADE_HEADERS, start=1):
            cell = ws_trades.cell(row=r_idx, column=c_idx, value=row.get(key))
            if key == "checklist_passed":
                cell.fill = PASS_FILL if row.get(key) else FAIL_FILL

    # Conditional formatting for checklist_passed column (X)
    ws_trades.conditional_formatting.add(
        "X2:X1000",
        FormulaRule(formula=['X2=TRUE'], fill=PASS_FILL),
    )
    ws_trades.conditional_formatting.add(
        "X2:X1000",
        FormulaRule(formula=['X2=FALSE'], fill=FAIL_FILL),
    )

    # Dashboard
    analytics = JournalAnalytics(trades, starting_equity=starting_equity) if trades else None
    ws_dash = wb.create_sheet("Dashboard", 0)
    _write_dashboard(ws_dash, analytics)

    # Instructions
    ws_help = wb.create_sheet("How to use")
    help_lines = [
        "1. Start on the Plan sheet and complete Phase 1 observations first.",
        "2. Log each morning session on Observations (Asia/London levels + sweep notes).",
        "3. When paper trading, add one row per trade on the Trades sheet.",
        "4. Fill every checklist column (TRUE/FALSE). Valid entries should pass all six.",
        "5. Set outcome to win/loss/breakeven and fill exit_price when the trade closes.",
        "6. Re-run `python -m trading_journal refresh path/to/journal.xlsx` to rebuild Dashboard stats.",
        "7. Aim for 50–100 paper trades before risking real money.",
        "8. Focus on process: a move from $20 → $25 with rules intact beats chasing $2,000.",
    ]
    ws_help["A1"] = "How to use this journal"
    ws_help["A1"].font = Font(size=14, bold=True, color="1F4E79")
    for i, line in enumerate(help_lines, start=3):
        ws_help.cell(row=i, column=1, value=line)
    ws_help.column_dimensions["A"].width = 100

    wb.save(path)
    return path


def load_trades_from_workbook(path: PathLike) -> List[Trade]:
    """Load trade rows from the Trades sheet of a journal workbook."""
    path = Path(path)
    df = pd.read_excel(path, sheet_name="Trades")
    if df.empty:
        return []
    df = df.dropna(how="all")
    trades: List[Trade] = []
    for _, row in df.iterrows():
        if pd.isna(row.get("trade_id")) or pd.isna(row.get("entry_price")):
            continue
        trades.append(Trade.from_row(row.to_dict()))
    return trades


def load_observations_from_workbook(path: PathLike) -> List[Observation]:
    path = Path(path)
    df = pd.read_excel(path, sheet_name="Observations")
    if df.empty:
        return []
    df = df.dropna(how="all")
    observations: List[Observation] = []
    for _, row in df.iterrows():
        if pd.isna(row.get("date")):
            continue
        date_val = row["date"]
        if hasattr(date_val, "date"):
            date_val = date_val.date()
        else:
            from datetime import date as date_cls

            date_val = date_cls.fromisoformat(str(date_val)[:10])
        observations.append(
            Observation(
                date=date_val,
                symbol=str(row.get("symbol") or "SPY"),
                asia_high=None if pd.isna(row.get("asia_high")) else float(row["asia_high"]),
                asia_low=None if pd.isna(row.get("asia_low")) else float(row["asia_low"]),
                london_high=None if pd.isna(row.get("london_high")) else float(row["london_high"]),
                london_low=None if pd.isna(row.get("london_low")) else float(row["london_low"]),
                sweep_occurred=bool(row.get("sweep_occurred")) if not pd.isna(row.get("sweep_occurred")) else False,
                sweep_level="" if pd.isna(row.get("sweep_level")) else str(row.get("sweep_level")),
                reverse_after_sweep=(
                    None
                    if pd.isna(row.get("reverse_after_sweep"))
                    else bool(row.get("reverse_after_sweep"))
                ),
                fvg_formed=None if pd.isna(row.get("fvg_formed")) else bool(row.get("fvg_formed")),
                notes="" if pd.isna(row.get("notes")) else str(row.get("notes")),
            )
        )
    return observations


def refresh_workbook(path: PathLike, starting_equity: float = 20.0) -> Path:
    """Reload trades/observations and rewrite the workbook with an updated Dashboard."""
    path = Path(path)
    trades = load_trades_from_workbook(path)
    observations = load_observations_from_workbook(path)
    return create_journal_workbook(
        path,
        trades=trades,
        observations=observations,
        starting_equity=starting_equity,
    )
