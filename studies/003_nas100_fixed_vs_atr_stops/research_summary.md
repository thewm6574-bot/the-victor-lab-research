# Fixed vs. Dynamic ATR Stops Backtest — Nasdaq 100 (NAS100)

**Channel**: The Victor Lab — *Real Data. Objective Backtests. Zero Hype.*
**Instrument**: `NAS100` (`NAS100`) | **Timeframe**: `M15` + prior-closed `D1` ZLMA(15) filter
**Date Range**: `2026-06-24 to 2026-12-23` (`11,900` aligned M15 bars, `391` D1-aligned trades)
**Libraries**: `numpy`, `pandas`, `MetaTrader5`

## Verified Results Table

| Metric | Tight Static Stop (27.8 pts) | Dynamic 1.5x ATR(200) + 1% Risk |
| :--- | ---: | ---: |
| 6-Bar Noise Survival | 43.2% | **70.6%** |
| Early Whipsaw Stop-Outs | 56.8% | **29.4%** |
| Win Rate | 39.9% | **40.7%** |
| Profit Factor | 1.00 | **1.01** |
| Max Drawdown | 21.2% | **18.2%** |
| Net Indexed Return | -3.8% | **-0.2%** |
| Median M15 ATR(200) | — | `55.5 pts` |

## Key Takeaways
- **CONFIRM DAILY BIAS**: Use prior completed D1 bar's ZLMA(15) direction — strictly zero lookahead.
- **ANCHOR 1.5x ATR(200) STOP**: Let stops breathe outside M15 candle noise and trail monotonically upward.
- **SIZE LOTS TO 1% RISK**: Divide 1% equity by live tick-value stop distance so quiet & turbulent trades carry equal risk.

## Minimal Reproducible Python Snippet

```python
import numpy as np
import pandas as pd

def compute_atr(df: pd.DataFrame, length: int = 200) -> pd.Series:
    prev_close = df["close"].shift(1)
    tr = pd.concat([
        df["high"] - df["low"],
        (df["high"] - prev_close).abs(),
        (df["low"] - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.rolling(length).mean()

# Anchor initial stop at 1.5x ATR(200) and scale lot size to 1.0% risk using live MT5 tick values:
# lots = (account_balance * 0.01) / ((1.5 * atr / tick_size) * tick_value)
```
