"""M4 backtest: baselines first, then damped-trend Holt, on the frozen series.

Pre-registered (SOW + M3 close): train < 2011-09-05, holdout = final 13
weeks; seasonal-naive is the bar; MAE in pounds + MAPE, never one alone.

Note on the model: the SOW allowed Holt-Winters ETS. Seasonal HW with a
52-week period needs >= 2 full cycles; training has 89 weeks, so the
seasonal variant is infeasible BY CONSTRUCTION and the fitted family
member is Holt's damped linear trend (hand-rolled, grid-searched on
training one-step MAE; no dependency, no black box).

    python scripts/04_forecast.py
"""
import numpy as np
import pandas as pd

SPLIT = pd.Timestamp("2011-09-05")
H = 13
SEASON = 52

s = pd.read_csv("series/weekly_net_revenue.csv", parse_dates=["week_start"])
y = s.net_revenue.to_numpy()
train = s[s.week_start < SPLIT]
hold = s[s.week_start >= SPLIT]
assert len(hold) == H, len(hold)
ytr, yho = train.net_revenue.to_numpy(), hold.net_revenue.to_numpy()
print(f"train: {len(ytr)} weeks .. {train.week_start.iloc[-1].date()} | "
      f"holdout: {H} weeks {hold.week_start.iloc[0].date()} .. {hold.week_start.iloc[-1].date()}")

def holt_damped(z, alpha, beta, phi, h):
    """Additive damped-trend exponential smoothing. Returns h-step forecasts."""
    level, trend = z[0], z[1] - z[0]
    for t in range(1, len(z)):
        prev_level = level
        level = alpha * z[t] + (1 - alpha) * (prev_level + phi * trend)
        trend = beta * (level - prev_level) + (1 - beta) * phi * trend
    damp = np.cumsum(phi ** np.arange(1, h + 1))
    return level + damp * trend

def holt_insample_mae(z, alpha, beta, phi):
    level, trend, errs = z[0], z[1] - z[0], []
    for t in range(1, len(z)):
        errs.append(abs(z[t] - (level + phi * trend)))
        prev_level = level
        level = alpha * z[t] + (1 - alpha) * (prev_level + phi * trend)
        trend = beta * (level - prev_level) + (1 - beta) * phi * trend
    return float(np.mean(errs))

# grid fit on TRAINING only
grid = [(a, b, p) for a in np.arange(0.05, 1.0, 0.05)
        for b in np.arange(0.05, 1.0, 0.05)
        for p in np.arange(0.80, 1.0, 0.02)]
best = min(grid, key=lambda g: holt_insample_mae(ytr, *g))
print(f"holt fit (train one-step MAE grid): alpha={best[0]:.2f} beta={best[1]:.2f} phi={best[2]:.2f}")

forecasts = {
    "naive": np.repeat(ytr[-1], H),
    "seasonal_naive": y[len(ytr) - SEASON : len(ytr) - SEASON + H],
    "moving_avg_4": np.repeat(ytr[-4:].mean(), H),
    "holt_damped": holt_damped(ytr, *best, H),
}
# leakage guard: seasonal-naive source indices must be inside training
assert len(ytr) - SEASON + H <= len(ytr)

rows, fc = [], pd.DataFrame({"week_start": hold.week_start.to_numpy(), "actual": yho})
for name, f in forecasts.items():
    mae = float(np.mean(np.abs(yho - f)))
    mape = float(np.mean(np.abs(yho - f) / yho) * 100)
    rows.append({"method": name, "MAE_gbp": round(mae, 2), "MAPE_pct": round(mape, 2)})
    fc[name] = np.round(f, 2)
scores = pd.DataFrame(rows).sort_values("MAE_gbp").reset_index(drop=True)
fc.to_csv("series/backtest_forecasts.csv", index=False)
scores.to_csv("series/backtest_scores.csv", index=False)
print(scores.to_string(index=False))
bar = scores.set_index("method").MAE_gbp
verdict = "BEATS" if bar.idxmin() != "seasonal_naive" else "does NOT beat"
print(f"\nverdict: best method '{bar.idxmin()}' | anything non-baseline {verdict} seasonal-naive"
      if bar.idxmin() == "holt_damped" or verdict else "")
print(f"holdout actual total: {yho.sum():,.0f} | seasonal-naive total: {forecasts['seasonal_naive'].sum():,.0f} | holt total: {forecasts['holt_damped'].sum():,.0f}")
