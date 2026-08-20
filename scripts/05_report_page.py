"""M5: generate report.html from the frozen series + scores.

Chart geometry is computed from series/*.csv at build time so the page
cannot drift from the data. House style; palette pairs validated
(#2a78d6/#d95926 on light, #3987e5/#d95926 on dark).

    python scripts/05_report_page.py
"""
import pandas as pd

s = pd.read_csv("series/weekly_net_revenue.csv", parse_dates=["week_start"])
fc = pd.read_csv("series/backtest_forecasts.csv", parse_dates=["week_start"])
sc = pd.read_csv("series/backtest_scores.csv")

W, H, PAD = 740, 190, 10
ymax = 400_000
xs = lambda i: PAD + i * (W - 2 * PAD) / (len(s) - 1)
ys = lambda v: H - PAD - (v / ymax) * (H - 2 * PAD)
pts = " ".join(f"{xs(i):.1f},{ys(v):.1f}" for i, v in enumerate(s.net_revenue))
h0 = len(s) - len(fc)
sn_pts = " ".join(f"{xs(h0+i):.1f},{ys(v):.1f}" for i, v in enumerate(fc.seasonal_naive))
shade_x = xs(h0)
grid = "".join(
    f'<line x1="{PAD}" y1="{ys(v):.1f}" x2="{W-PAD}" y2="{ys(v):.1f}" class="grid"/>'
    f'<text x="{PAD}" y="{ys(v)-3:.1f}" class="axis">{v//1000}k</text>'
    for v in (0, 100_000, 200_000, 300_000, 400_000))
year_ticks = "".join(
    f'<line x1="{xs(i):.1f}" y1="{H-PAD}" x2="{xs(i):.1f}" y2="{H-PAD+4}" class="grid"/>'
    f'<text x="{xs(i):.1f}" y="{H+8}" class="axis" text-anchor="middle">{d.year}</text>'
    for i, d in enumerate(s.week_start) if d.month == 1 and d.day <= 7)

score_rows = "\n".join(
    f'<tr><td>{ {"seasonal_naive":"seasonal-naive (this week last year)","moving_avg_4":"moving average (last 4 weeks)","holt_damped":"Holt, damped trend","naive":"naive (last week)"}[r.method] }</td>'
    f'<td class="num">{"<b>" if r.method=="seasonal_naive" else ""}{r.MAE_gbp:,.0f}{"</b>" if r.method=="seasonal_naive" else ""}</td>'
    f'<td class="num">{"<b>" if r.method=="seasonal_naive" else ""}{r.MAPE_pct:.1f}%{"</b>" if r.method=="seasonal_naive" else ""}</td></tr>'
    for r in sc.itertuples())

holdout_rows = "\n".join(
    f'<tr><td>{r.week_start.date()}</td><td class="num">{r.actual:,.0f}</td><td class="num">{r.seasonal_naive:,.0f}</td><td class="num">{r.actual-r.seasonal_naive:+,.0f}</td></tr>'
    for r in fc.itertuples())

html = open("scripts/report_template.html", encoding="utf-8").read()
for k, v in {
    "{{SERIES_PTS}}": pts, "{{SN_PTS}}": sn_pts, "{{SHADE_X}}": f"{shade_x:.1f}",
    "{{SHADE_W}}": f"{W-PAD-shade_x:.1f}", "{{GRID}}": grid, "{{YEARS}}": year_ticks,
    "{{SCORE_ROWS}}": score_rows, "{{HOLDOUT_ROWS}}": holdout_rows,
    "{{W}}": str(W), "{{H}}": str(H + 18),
}.items():
    html = html.replace(k, v)
assert "{{" not in html, "unfilled placeholder"
open("report.html", "w", encoding="utf-8", newline="\n").write(html)
print("report.html written,", len(html), "bytes")
