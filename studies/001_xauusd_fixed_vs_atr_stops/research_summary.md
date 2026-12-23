# Fixed vs. Dynamic ATR Stops Backtest — Gold (XAUUSD)

**Channel**: The Victor Lab — *Real Data. Objective Backtests. Zero Hype.*
**Instrument**: `XAUUSD+` (`XAUUSD`) | **Timeframe**: `M15` + prior-closed `D1` ZLMA(15) filter
**Date Range**: `2026-06-24 to 2026-12-23` (`11,918` aligned M15 bars, `373` D1-aligned trades)
**Libraries**: `numpy`, `pandas`, `MetaTrader5`

## Verified Results Table

| Metric | Tight Static Stop ($4.09) | Dynamic 1.5x ATR(200) + 1% Risk |
| :--- | ---: | ---: |
| 6-Bar Noise Survival | 40.5% | **74.0%** |
| Early Whipsaw Stop-Outs | 59.5% | **26.0%** |
| Win Rate | 38.1% | **43.2%** |
| Profit Factor | 0.92 | **1.11** |
| Max Drawdown | 18.8% | **16.6%** |
| Net Indexed Return | -18.7% | **+21.6%** |
| Median M15 ATR(200) | — | `$8.18` |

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
