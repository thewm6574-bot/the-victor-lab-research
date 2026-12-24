# The Overfitting Trap — 400 Moving Average Parameter Heatmap Audit (Nasdaq 100 / NAS100)

**Channel**: The Victor Lab — *Real Data. Objective Backtests. Zero Hype.*
**Instrument**: `NAS100` (`NAS100`) | **Timeframe**: `M15` | **Split**: `70% In-Sample` (`2026-06-22 to 2026-10-28`) / `30% Out-of-Sample` (`2026-10-28 to 2026-12-23`)
**Sample Size**: `12,173` real M15 bars (`8,521` IS + `3,652` OOS) | **Grid**: `20 × 20 = 400` combos (`328` valid where `fast < slow`)
**Libraries**: `vectorbt`, `numpy`, `pandas`, `MetaTrader5`

## 1. Methodology (Strict Non-Lookahead & RAM-Safe VectorBT Sweep)

1. Fetch real M15 OHLCV bars directly from MetaTrader 5 and split chronologically into **70% In-Sample** and **30% Out-of-Sample**.
2. Build a 20×20 Simple Moving Average crossover grid: Fast windows `5..100` (step `5`) × Slow windows `25..215` (step `10`), masking `fast >= slow` as `NaN`.
3. Shift all crossover signals forward by **1 closed bar** (`shift(1)`) and execute at the next bar's `open` price with asset-aware broker `fees` and `slippage`.
4. Process `vbt.Portfolio.from_signals()` in chunks of `44` valid parameter pairs per batch with explicit `del pf; gc.collect()` to keep RAM flat on a 4 GB VPS.
5. Contrast the **#1 Overfit Spike** (highest IS Sharpe with `>= 30` trades and sharp 3×3 neighborhood drop) against the **Robust Plateau** (highest 3×3 neighborhood median Sharpe) on unseen OOS data.

## 2. In-Sample (70%) vs. Out-of-Sample (30%) Audit

| Parameter Profile | Fast / Slow | IS Sharpe | OOS Sharpe | IS Return | OOS Return | IS PF | OOS PF | OOS Max DD | 3×3 Median IS Sharpe |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **#1 Overfit Spike (`peak_combo`)** | `70 / 215` | **3.15** | **-2.84** | +18.58% | -11.70% | 2.37 | 0.53 | -19.50% | 2.84 |
| **Robust Plateau (`plateau_combo`)** | `100 / 205` | **2.95** | **-4.15** | +17.26% | -16.35% | 2.09 | 0.40 | -22.86% | **2.91** |

- **Grid Profitability (In-Sample)**: `51.8%` of `328` valid combinations finished positive In-Sample (`170/328`).
- **Local Neighborhood Cliff**: `peak_combo` drops `+0.34` Sharpe points relative to its immediate neighbors vs. `+0.08` on the `plateau_combo` stability island.

## 3. Top Robust Plateau Coordinates (3×3 Neighborhood Median Sharpe)

| Rank | Fast MA | Slow MA | Own IS Sharpe | 3×3 Median IS Sharpe | 3×3 Local Std | IS Trades |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `100` | `205` | 2.95 | **2.91** | 0.15 | 39 |
| 2 | `75` | `215` | 3.10 | **2.87** | 0.33 | 35 |
| 3 | `95` | `215` | 2.96 | **2.75** | 0.15 | 31 |
| 4 | `95` | `195` | 3.19 | **2.68** | 0.33 | 41 |
| 5 | `100` | `185` | 2.68 | **2.67** | 0.66 | 47 |

## 4. Out-of-Sample Spread & Slippage Friction Stress Test

| Friction Tier | Round-Trip Cost | Overfit Spike OOS PF | Robust Plateau OOS PF | Overfit Spike OOS Sharpe | Robust Plateau OOS Sharpe |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Raw | 0.0 bps | 0.54 | **0.41** | -2.70 | **-4.01** |
| Tight ECN | 3.0 bps | 0.53 | **0.40** | -2.84 | **-4.15** |
| Standard | 6.0 bps | 0.51 | **0.39** | -2.97 | **-4.28** |
| News Slip | 12.0 bps | 0.49 | **0.37** | -3.24 | **-4.55** |

## 5. Key Takeaways

- **NEVER PICK AN ISOLATED OPTIMIZER SPIKE**: SMA(70/215) topped In-Sample at Sharpe 3.15 beside a +0.34 neighbor cliff, then collapsed to -2.84 Out-of-Sample.
- **VERIFY BROAD 3×3 PLATEAUS OUT-OF-SAMPLE**: Even the broadest 3×3 IS plateau (SMA(100/205), med Sharpe 2.91) fell to OOS Sharpe -4.15 (-16.4%), proving raw MA crossovers require an OOS regime filter before going live.
- **REQUIRE 70/30 OOS + FRICTION STRESS TESTS**: Reserve the final 30% of broker history untouched and double live spread/slippage before risking real capital on any indicator.

## 6. Minimal Reproducible VectorBT Snippet

```python
import gc
import numpy as np
import pandas as pd
import vectorbt as vbt

# df: M15 OHLCV DataFrame sorted by UTC timestamp (70% IS / 30% OOS)
split = int(len(df) * 0.70)
fast_windows = list(range(5, 105, 5))    # 20 values
slow_windows = list(range(25, 225, 10))  # 20 values
close_is = df['close'].iloc[:split]
open_is = df['open'].iloc[:split]

# Evaluate valid (fast < slow) pairs in RAM-safe chunks of 44
valid_pairs = [(f, s) for f in fast_windows for s in slow_windows if f < s]
results = {}
for start in range(0, len(valid_pairs), 44):
    chunk = valid_pairs[start:start + 44]
    ent, sh = {}, {}
    for f, s in chunk:
        fma = close_is.rolling(f).mean()
        sma = close_is.rolling(s).mean()
        bull = (fma > sma) & (fma.shift(1) <= sma.shift(1))
        bear = (fma < sma) & (fma.shift(1) >= sma.shift(1))
        ent[f'F{f}_S{s}'] = bull.shift(1).fillna(False)
        sh[f'F{f}_S{s}'] = bear.shift(1).fillna(False)
    pf = vbt.Portfolio.from_signals(
        close=close_is, entries=pd.DataFrame(ent), exits=pd.DataFrame(sh),
        short_entries=pd.DataFrame(sh), short_exits=pd.DataFrame(ent),
        price=open_is, fees=0.00010, slippage=0.00005, init_cash=10000.0, freq='15min'
    )
    for col, sr in pf.sharpe_ratio().items():
        results[col] = float(sr)
    del pf; gc.collect()
```

*Disclaimer: Educational quantitative research only. Past simulated performance does not guarantee future results.*
