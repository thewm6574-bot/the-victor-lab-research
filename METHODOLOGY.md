# Quantitative Research Methodology — The Victor Lab

All studies published in this repository follow a uniform, strictly non-lookahead backtesting and statistical verification protocol across Gold (`XAUUSD`), Forex (`EURUSD`), and Equity Indices (`NAS100`).

---

## 1. Non-Lookahead Execution Protocol

1. **Higher-Timeframe Bias (`D1`)**:
   - Compute a 15-period Zero-Lag Moving Average (`ZLMA(15)`) on daily close prices:
     $$\text{ZLMA}_t = \text{EMA}_{15}\!\left(C_t + (C_t - \text{EMA}_{15}(C_t))\right)$$
   - Shift daily directional slope strictly by **1 full completed daily bar** (`prior_d1_dir = d1_dir.shift(1)`).
   - Align `D1` bias onto `M15` bars via backward `merge_asof` on UTC trading date so intraday bars never peek into the current unfinished daily close.

2. **Intraday Trigger (`M15`)**:
   - Evaluate a signal only on closed `M15` candles when `M15 ZLMA(15)` flips slope in the exact direction of `prior_d1_dir`, with bar close on the trend side and a minimum 10-bar cooldown between consecutive triggers.

3. **Stop-Loss & Monotonic Trailing Mechanics**:
   - **Tight Static Baseline**: Dynamically calibrated per asset to `0.50 × median M15 ATR(200)` rounded cleanly to instrument display units (`$/oz`, `pips`, `pts`).
   - **Adaptive Volatility Stop**: Initial stop anchored at `1.5 × ATR(200)` (simple moving average of True Range over 200 closed M15 bars). Any trailing stop updates monotonically in the profitable direction only—it never widens risk.

---

## 2. Dynamic MT5 Contract & 1% Risk Position Sizing

To avoid hardcoded Gold-only or Forex-only formulas, every instrument reads live broker specifications (`trade_tick_value`, `trade_tick_size`, `digits`, `volume_min`, `volume_max`, `volume_step`):

$$\text{Risk}_{\$} = \text{Account Equity} \times r, \qquad \text{Loss per Lot} = \frac{\text{Stop Distance}_{\text{price}}}{\text{tick\_size}} \times \text{tick\_value}$$

$$\text{Lots} = \text{round\_to\_step}\!\left(\frac{\text{Risk}_{\$}}{\text{Loss per Lot}},\; \text{volume\_step}\right)$$

---

## 3. Spread & Slippage Friction Stress Model

Clean historical OHLC candles exclude real-world execution friction. Every study re-evaluates all trades under four friction tiers scaled dynamically to the asset's `1.5 × median ATR(200)` stop distance:

| Friction Tier | ATR Trade Deduction | Static Stop Deduction | Interpretation |
| :--- | :---: | :---: | :--- |
| **Raw** | `0.00R` | `0.00R` | Idealized candle mid-price baseline |
| **Tight ECN** | `0.03R` | `0.09R` | Raw ECN spread + low commission |
| **Standard** | `0.06R` | `0.18R` | Typical retail spread + minor slippage |
| **News Slip** | `0.10R` | `0.30R` | Elevated volatility / macro release slippage |

---

## 4. Monte Carlo & Prop-Firm Survival Protocol (`quantstats` + `numpy`)

1. **QuantStats Daily-Return Audit**:
   - Per-trade returns at `1.0%` baseline risk are compounded per trading day into a `pandas.Series`.
   - `quantstats.stats.montecarlo(daily_returns, sims=1000, bust=-0.10, goal=0.10, seed=42)` computes path-order bust/goal probabilities and drawdown distribution alongside annualized `sharpe()`, `sortino()`, and daily `conditional_value_at_risk()` (95% CVaR).

2. **Bootstrap Risk-Scaling Sweep (`0.5%`, `1.0%`, `2.0%`, `3.0%`)**:
   - Using fixed seeds (`np.random.default_rng(42 + idx)`), we run `1,000` bootstrap resamples with replacement of the empirical trade R-multiple sequence at each risk tier.
   - For every tier we measure exact probability of breaching a `-10%` peak-to-trough max drawdown rule, `+10%` profit target hit probability, median max drawdown, and 95th-percentile worst-case drawdown.
