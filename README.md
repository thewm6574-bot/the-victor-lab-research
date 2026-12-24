![The Victor Lab Banner](assets/banner.png)

# The Victor Lab — Open-Source Quantitative Research

**Real Data. Objective Backtests. Zero Hype.**

[![YouTube](https://img.shields.io/badge/YouTube-The%20Victor%20Lab-red?logo=youtube)](https://www.youtube.com/@TheVictorLab)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-089981.svg)](LICENSE)

This repository contains the open-source research summaries, statistical outputs, and verification scripts behind every study published on **The Victor Lab** YouTube channel.

Our goal is simple: test trading claims, stop-loss mechanics, and risk management rules against real historical **MetaTrader 5 (MT5)** data using strict non-lookahead backtesting—and publish both the winning trends and the losing whipsaws.

---

## Study Index

| # | Asset | Study Pillar | Core Libraries | Summary & Proof |
| :-: | :--- | :--- | :--- | :--- |
| **001** | `XAUUSD` | Fixed vs. 1.5x ATR Stop-Loss Backtest | `MetaTrader5`, `numpy`, `pandas` | [View Study](studies/001_xauusd_fixed_vs_atr_stops/research_summary.md) |
| **002** | `EURUSD` | Fixed vs. 1.5x ATR Stop-Loss Backtest | `MetaTrader5`, `numpy`, `pandas` | [View Study](studies/002_eurusd_fixed_vs_atr_stops/research_summary.md) |
| **003** | `NAS100` | Fixed vs. 1.5x ATR Stop-Loss Backtest | `MetaTrader5`, `numpy`, `pandas` | [View Study](studies/003_nas100_fixed_vs_atr_stops/research_summary.md) |
| **004** | `XAUUSD` | 1,000-Path Monte Carlo & Prop-Firm Survival | `quantstats`, `numpy`, `MetaTrader5` | [View Study](studies/004_xauusd_monte_carlo_survival/research_summary.md) |
| **005** | `NAS100` | 400-Combo MA Parameter Heatmap & Overfitting Audit | `vectorbt`, `numpy`, `MetaTrader5` | [View Study](studies/005_nas100_param_heatmap_overfitting/research_summary.md) |

---

## Research Standards

Every study in this repository follows four strict rules:

1. **Zero Lookahead Bias:** All signals, moving averages, and ATR volatility filters are computed strictly on closed historical bars. See [METHODOLOGY.md](METHODOLOGY.md).
2. **Dynamic Contract & Risk Math:** Position sizes are normalized to live MT5 tick value, tick size, and volume steps so risk per trade stays calibrated across Gold (`$/oz`), Forex (`pips`), and Indices (`pts`).
3. **Full Transparency on Losses:** Every deep-dive includes losing trade replays, underwater drawdown curves, and spread/slippage friction stress tests.
4. **Reproducible Open-Source Stack:** Statistical tear sheets, Monte Carlo simulations, and robustness audits are verified using established Python libraries including [`quantstats`](https://github.com/ranaroussi/quantstats), [`numpy`](https://github.com/numpy/numpy), and [`pandas`](https://pandas.pydata.org/).

---

## Verify a Study Locally

You can inspect any episode's `research_summary.md` directly on GitHub, or run our standalone verification script on your own trade-return CSV:

```bash
git clone https://github.com/thewm6574-bot/the-victor-lab-research.git
cd the-victor-lab-research
pip install -r requirements.txt
python notebooks/verify_monte_carlo.py
```

To test your own exported MT5 or broker trade R-multiples CSV (columns: `date,r_multiple`):

```bash
python notebooks/verify_monte_carlo.py --csv path/to/your_trades.csv --sims 1000 --bust -10
```

---

## Disclaimer

All code, data, backtest outputs, and research summaries in this repository are strictly for *educational and quantitative research purposes only* and do not constitute financial, investment, or trading advice. Historical backtest results and Monte Carlo simulations do not guarantee future performance. Trading leveraged financial instruments involves substantial risk of loss.
