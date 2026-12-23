# 1,000-Path Monte Carlo & Prop-Firm Survival Lab — Gold (XAUUSD)

**Channel**: The Victor Lab — *Real Data. Objective Backtests. Zero Hype.*
**Instrument**: `XAUUSD+` (`XAUUSD`) | **Timeframe**: `M15` + prior-closed `D1` ZLMA(15) filter
**Date Range**: `2026-06-24 to 2026-12-23` (`11,915` aligned M15 bars, `373` real non-lookahead trades)
**Libraries**: `quantstats`, `numpy`, `pandas`, `MetaTrader5`

## 1. Methodology

1. Extract real M15 and D1 historical OHLC candles directly from MetaTrader 5 with strictly non-lookahead daily trend alignment (`prior_d1_dir = d1_dir.shift(1)`).
2. Evaluate every D1-aligned M15 ZLMA(15) entry using a monotonic `1.5x ATR(200)` stop and `2.25x ATR(200)` target to obtain the empirical R-multiple sequence.
3. Aggregate daily compounded returns (at `1.0%` baseline risk per trade) into a `pandas.Series` and run `quantstats.stats.montecarlo(daily_returns, sims=1000, bust=-0.10, goal=0.10, seed=42)` alongside `sharpe()`, `sortino()`, and `conditional_value_at_risk()`.
4. Run an independent 1,000-shuffle discrete trade-sequence Monte Carlo sweep across four position-sizing tiers (`0.5%`, `1.0%`, `2.0%`, `3.0%` risk per trade) to measure exact `-10%` prop-firm drawdown bust probabilities and 95th-percentile worst-case drawdowns.

## 2. QuantStats Baseline Metrics (1.0% Risk Daily Series)

| QuantStats Metric | Value |
| :--- | ---: |
| Real Aligned Trades | 373 |
| Strategy Profit Factor | 1.11 |
| Annualized Sharpe Ratio | 1.21 |
| Annualized Sortino Ratio | 1.82 |
| Daily CVaR (95% Expected Shortfall) | -4.63% |
| QuantStats Bust Prob (-10% DD) | 99.9% |
| QuantStats Goal Prob (+10% Target) | 100.0% |
| QuantStats Median Max Drawdown | -19.0% |
| QuantStats Worst-Case (95th Pct) DD | -27.9% |

## 3. Trade-Sequence Risk-Scaling Sweep (1,000 Shuffles per Tier)

| Risk / Trade | -10% Max DD Bust Prob | +10% Target Hit Prob | Median Max DD | 95th-Pct Worst DD | Median Final Return |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **0.5%** | **41.7%** | 71.8% | -9.1% | -17.5% | +11.2% |
| **1.0%** | **97.3%** | 86.0% | -18.1% | -32.8% | +19.6% |
| **2.0%** | **100.0%** | 93.3% | -32.7% | -54.7% | +47.2% |
| **3.0%** | **100.0%** | 93.8% | -46.5% | -72.3% | +52.8% |

## 4. Key Takeaways

- **CAP PROP-FIRM RISK AT 0.5%–1.0%**: At 0.5% risk, -10% drawdown bust odds drop to 41.7% vs. 100.0% at 3.0% risk on the exact same edge.
- **PLAN FOR THE 95TH-PERCENTILE TAIL**: Median drawdown hides losing clusters: at 1.0% risk, worst-case 95th-pct drawdown reaches -32.8%.
- **STRESS-TEST SEQUENCE ORDER BEFORE GOING LIVE**: One backtest equity curve is just one random sequence; always run 1,000 Monte Carlo shuffles with QuantStats & NumPy first.

## 5. Minimal Reproducible Python Snippet

```python
import numpy as np
import pandas as pd
import quantstats as qs

# 1) Daily-return QuantStats Monte Carlo (1,000 paths, -10% prop-firm bust, +10% goal)
# daily_returns: pd.Series indexed by trading date at 1.0% risk per trade
mc = qs.stats.montecarlo(daily_returns, sims=1000, bust=-0.10, goal=0.10, seed=42)
print('Bust Prob:', f'{mc.bust_probability * 100:.1f}%')
print('Goal Prob:', f'{mc.goal_probability * 100:.1f}%')
print('Sharpe   :', round(qs.stats.sharpe(daily_returns), 2))
print('Sortino  :', round(qs.stats.sortino(daily_returns), 2))
print('CVaR 95% :', f'{qs.stats.conditional_value_at_risk(daily_returns) * 100:.2f}%')

# 2) Discrete trade-sequence bootstrap sweep (1,000 paths per risk tier)
rng = np.random.default_rng(42)
for risk_pct in (0.5, 1.0, 2.0, 3.0):
    idx = rng.integers(0, len(trade_rs), size=(1000, len(trade_rs)))
    eq = 100.0 * np.cumprod(1.0 + (risk_pct / 100.0) * trade_rs[idx], axis=1)
    peaks = np.maximum.accumulate(eq, axis=1)
    max_dd = np.min((eq - peaks) / peaks * 100.0, axis=1)
    print(f'{risk_pct:.1f}% risk -> Bust (-10% DD): {np.mean(max_dd <= -10.0)*100:.1f}% | 95th-pct DD: {abs(np.percentile(max_dd, 5)):.1f}%')
```

*Disclaimer: Educational quantitative research only. Past simulated performance does not guarantee future results.*
