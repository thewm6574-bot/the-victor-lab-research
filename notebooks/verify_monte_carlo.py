"""Standalone Monte Carlo & Prop-Firm Survival Verifier — The Victor Lab.

Run with no arguments for a reproducible synthetic demo, or pass your own trade-return CSV
with columns `date,r_multiple` (one row per closed trade in R-multiples, e.g., -1.0 or +1.5):

    python notebooks/verify_monte_carlo.py
    python notebooks/verify_monte_carlo.py --csv my_mt5_trades.csv --sims 1000 --bust -10
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import quantstats as qs


def load_trade_returns(csv_path: str | None) -> pd.DataFrame:
    if csv_path:
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")
        df = pd.read_csv(path)
        cols = {c.strip().lower(): c for c in df.columns}
        date_col = cols.get("date") or cols.get("time") or cols.get("close_time")
        r_col = cols.get("r_multiple") or cols.get("atr_r") or cols.get("r")
        if not r_col:
            raise ValueError(f"Expected an 'r_multiple' (or 'r') column in {path}. Found: {list(df.columns)}")
        out = pd.DataFrame()
        out["date"] = pd.to_datetime(df[date_col]) if date_col else pd.date_range("2026-06-24", periods=len(df), freq="D")
        out["r_multiple"] = df[r_col].astype(float)
        return out.dropna().reset_index(drop=True)

    # Built-in reproducible demo (~370 trades with realistic ~44% win rate, 1.5R target, PF ~1.12)
    rng = np.random.default_rng(42)
    n = 370
    dates = pd.date_range("2026-06-24", periods=n, freq="12h").floor("D")
    rs = np.where(rng.random(n) < 0.43, rng.uniform(0.6, 1.5, size=n), -rng.uniform(0.6, 1.0, size=n))
    return pd.DataFrame({"date": dates, "r_multiple": np.round(rs, 3)})


def run_verification(df: pd.DataFrame, sims: int = 1000, bust_pct: float = -10.0, goal_pct: float = 10.0, seed: int = 42):
    trade_rs = df["r_multiple"].to_numpy(dtype=np.float32)
    n_trades = len(trade_rs)

    # 1) Daily return series at 1.0% risk per trade -> QuantStats audit
    tmp = df.copy()
    tmp["ret"] = np.clip(tmp["r_multiple"] * 0.01, -0.95, 5.0)
    daily = tmp.groupby("date")["ret"].apply(lambda s: float(np.prod(1.0 + s.to_numpy(dtype=float)) - 1.0))
    daily = daily.reindex(pd.date_range(daily.index.min(), daily.index.max(), freq="B"), fill_value=0.0)

    mc = qs.stats.montecarlo(daily, sims=sims, bust=bust_pct / 100.0, goal=goal_pct / 100.0, seed=seed)
    sharpe = float(qs.stats.sharpe(daily))
    sortino = float(qs.stats.sortino(daily))
    cvar95 = abs(float(qs.stats.conditional_value_at_risk(daily))) * 100.0

    gp = float(trade_rs[trade_rs > 0].sum())
    gl = abs(float(trade_rs[trade_rs < 0].sum()))
    pf = gp / gl if gl > 1e-9 else 0.0

    print("=" * 76)
    print(f"THE VICTOR LAB :: Monte Carlo & Prop-Firm Survival Verifier ({n_trades} trades)")
    print("=" * 76)
    print(f"Strategy PF          : {pf:.2f}")
    print(f"QuantStats Sharpe    : {sharpe:.2f}")
    print(f"QuantStats Sortino   : {sortino:.2f}")
    print(f"QuantStats CVaR 95%  : -{cvar95:.2f}% / day")
    print(f"QuantStats Bust ({bust_pct:.0f}%): {float(mc.bust_probability) * 100.0:.1f}%")
    print(f"QuantStats Goal (+{goal_pct:.0f}%): {float(mc.goal_probability) * 100.0:.1f}%")
    print("-" * 76)
    print(f"{'Risk/Trade':>10} | {'Bust(' + str(int(bust_pct)) + '%)':>10} | {'Goal(+' + str(int(goal_pct)) + '%)':>10} | {'Med Max DD':>10} | {'95th-Pct DD':>11} | {'Med Ret':>9}")
    print("-" * 76)

    for idx, risk_pct in enumerate((0.5, 1.0, 2.0, 3.0)):
        rng = np.random.default_rng(seed + idx)
        sample_idx = rng.integers(0, n_trades, size=(sims, n_trades), dtype=np.int32)
        factors = np.clip(1.0 + (risk_pct / 100.0) * trade_rs[sample_idx], 0.001, 5.0).astype(np.float32)
        eq = np.empty((sims, n_trades + 1), dtype=np.float32)
        eq[:, 0] = 100.0
        np.cumprod(factors, axis=1, out=eq[:, 1:])
        eq[:, 1:] *= 100.0

        peaks = np.maximum.accumulate(eq, axis=1)
        max_dd = np.min(((eq - peaks) / np.where(peaks > 0, peaks, 1.0)) * 100.0, axis=1)
        bust_prob = float(np.mean(max_dd <= bust_pct)) * 100.0
        goal_prob = float(np.mean(np.max(eq, axis=1) >= 100.0 + goal_pct)) * 100.0
        med_dd = abs(float(np.median(max_dd)))
        p95_dd = abs(float(np.percentile(max_dd, 5)))
        med_ret = float(np.median(eq[:, -1] - 100.0))

        print(f"{risk_pct:9.1f}% | {bust_prob:9.1f}% | {goal_prob:9.1f}% | {-med_dd:9.1f}% | {-p95_dd:10.1f}% | {med_ret:+8.1f}%")
    print("=" * 76)


def main():
    parser = argparse.ArgumentParser(description="Verify Monte Carlo & Prop-Firm Survival on any trade-return CSV")
    parser.add_argument("--csv", type=str, default="", help="Optional path to CSV with columns date,r_multiple")
    parser.add_argument("--sims", type=int, default=1000, help="Number of Monte Carlo paths per risk tier")
    parser.add_argument("--bust", type=float, default=-10.0, help="Max drawdown bust threshold in percent (default: -10.0)")
    parser.add_argument("--goal", type=float, default=10.0, help="Profit target in percent (default: 10.0)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    df = load_trade_returns(args.csv.strip() or None)
    run_verification(df, sims=args.sims, bust_pct=args.bust, goal_pct=args.goal, seed=args.seed)


if __name__ == "__main__":
    main()
