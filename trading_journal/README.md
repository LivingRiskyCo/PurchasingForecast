# ICT / FVG NY-Session Trading Journal

Practice journal for the session-open liquidity-sweep / Fair Value Gap strategy discussed in the strategy feasibility chat.

## What it tracks

- **Phase 1 observations** — Asia/London highs & lows, whether a NY-open sweep happened, reverse vs continuation
- **Phase 2/3 trades** — entry checklist, risk, P/L, R-multiple
- **Dashboard** — win rate, average P/L, expectancy (R), equity curve, max drawdown, best/worst setups

## Entry checklist (must all pass)

1. Price sweeps an Asia or London high/low  
2. Market structure shift  
3. Fair Value Gap present  
4. Confirmation before entry  
5. Risk ≤ 1% of account  
6. Target ≥ 2R  

## Quick start

```bash
# Blank journal (Plan + empty Observations/Trades sheets)
python -m trading_journal create -o my_journal.xlsx

# Demo journal with sample paper trades
python -m trading_journal create --sample -o sample_journal.xlsx

# After logging trades in Excel, rebuild the Dashboard
python -m trading_journal refresh my_journal.xlsx

# Print stats as JSON
python -m trading_journal report sample_journal.xlsx
```

## Workbook sheets

| Sheet | Purpose |
|-------|---------|
| Dashboard | Live stats, equity curve chart, setup performance, hypothesis answers |
| Plan | Phase 1–3 practice plan |
| Observations | Morning watch log (no risk) |
| Trades | Paper/live trade log with checklist columns |
| How to use | Short usage guide |

## Suggested process

1. Observe only for 1–2 weeks (Observations sheet).  
2. Paper trade 50–100 setups with the checklist.  
3. Use the Dashboard to answer: sweep reversal rate, FVG filter value, 2R hit rate, best weekday.  
4. Only then consider a tiny live account ($20–$100). Process target: grow $20 → $25 without breaking rules.

## Tests

```bash
python -m trading_journal.tests.test_journal
```
