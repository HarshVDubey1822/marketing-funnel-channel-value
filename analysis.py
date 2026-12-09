"""Marketing Funnel and Channel Value Analysis.

Personal practice project on public data (UCI Online Shoppers Purchasing Intention).
Run:  python fetch_data.py && python analysis.py
Writes: charts/*.png, outputs/metrics.json, dashboard.html, README.md, explainer.md
"""
import json
import pathlib
import re
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dashboard import ensure_chartjs, render_dashboard

ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "data" / "online_shoppers_intention.csv"
CHARTS = ROOT / "charts"
OUT = ROOT / "outputs"
for d in (CHARTS, OUT):
    d.mkdir(exist_ok=True)

INK, MUTED, GRID = "#1c2128", "#6b7280", "#e6e9ee"
ACCENT, ACCENT2, GREY = "#8a4b2a", "#2f6b5f", "#b8bec9"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "figure.dpi": 150, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": "#4a5057", "ytick.color": "#4a5057",
    "axes.edgecolor": "#c9ced6", "font.size": 10,
})
MONTH_ORDER = ["Feb", "Mar", "May", "June", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def tidy(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.xaxis.grid(False)


def note(fig, text):
    fig.text(0.005, 0.005, text, fontsize=6.8, color="#8a8f98", ha="left", va="bottom")


def save(fig, name):
    p = CHARTS / name
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return p


def pct(x):
    return f"{x:.1f}%"


def n_label(n):
    return f"n={int(n):,}"


# ---------------------------------------------------------------- load
raw = pd.read_csv(RAW)
n_rows, n_cols = raw.shape
df = raw.copy()
df["purchase"] = (df["Revenue"].astype(str).str.upper() == "TRUE").astype(int)
df["engaged"] = (df["ProductRelated"] > 0).astype(int)
df["high_intent"] = (df["PageValues"] > 0).astype(int)
assert set(df["Month"].unique()) <= set(MONTH_ORDER)
df["Month"] = pd.Categorical(df["Month"], categories=MONTH_ORDER, ordered=True)

sessions = int(len(df))
purchases = int(df.purchase.sum())
conv_rate = 100 * purchases / sessions
funnel = {
    "sessions": sessions,
    "reached_product_page": int(df.engaged.sum()),
    "high_intent": int(df.high_intent.sum()),
    "purchased": purchases,
}
assert funnel["high_intent"] >= funnel["purchased"], "a purchase without page value would break the funnel"
total_page_value = float(df["PageValues"].sum())
value_per_session = total_page_value / sessions


def rate_table(frame, col, order=None):
    g = frame.groupby(col, observed=True).agg(sessions=("purchase", "size"), purchases=("purchase", "sum"),
                                              page_value=("PageValues", "sum"))
    g["conversion_pct"] = (100 * g.purchases / g.sessions).round(2)
    g["value_per_session"] = (g.page_value / g.sessions).round(2)
    return g.reindex(order) if order else g


traffic = rate_table(df, "TrafficType").sort_values("sessions", ascending=False)
month = rate_table(df, "Month", MONTH_ORDER)
visitor = rate_table(df, "VisitorType").sort_values("sessions", ascending=False)
weekend = rate_table(df, "Weekend")

top_traffic = traffic.head(10)
best_channel = traffic[traffic.sessions >= 100].sort_values("conversion_pct", ascending=False)

# ---------------------------------------------------------------- charts
fig, ax = plt.subplots(figsize=(9.6, 5.2))
stages = [("Sessions", funnel["sessions"]), ("Reached a product page", funnel["reached_product_page"]),
          ("High intent (page value > 0)", funnel["high_intent"]), ("Purchased", funnel["purchased"])]
ypos = np.arange(len(stages))[::-1]
bars = ax.barh(ypos, [s[1] for s in stages], color=[ACCENT, ACCENT, ACCENT2, ACCENT2], height=0.6)
for b, (lab, v) in zip(bars, stages):
    ax.text(v + sessions * 0.012, b.get_y() + b.get_height() / 2,
            f"{v:,}  ({100 * v / sessions:.1f}% of sessions)", va="center", fontsize=9.2)
for i in range(len(stages) - 1):
    step_in = 100 * stages[i + 1][1] / stages[i][1]
    ax.text(sessions * 0.012, ypos[i] - 0.5, f"{step_in:.1f}% continue", fontsize=8.2, color=MUTED)
ax.set_yticks(ypos)
ax.set_yticklabels([s[0] for s in stages])
ax.set_xlim(0, sessions * 1.28)
ax.set_xticks([])
tidy(ax)
ax.xaxis.grid(False)
ax.set_title(f"From {sessions:,} sessions to {purchases:,} purchases", loc="left", fontsize=13, pad=26)
ax.text(0, 1.015, "The funnel, with the share of sessions reaching each stage", transform=ax.transAxes,
        fontsize=9.4, color=MUTED)
note(fig, "Source: UCI Online Shoppers Purchasing Intention, 12,330 sessions. Personal practice project on public data.")
save(fig, "01-funnel.png")

fig, ax = plt.subplots(figsize=(9.8, 5.4))
t = top_traffic.reset_index().sort_values("conversion_pct")
x = np.arange(len(t))
bars = ax.bar(x, t["conversion_pct"], color=ACCENT, width=0.62)
best = t["conversion_pct"].max()
for b, (_, r) in zip(bars, t.iterrows()):
    if r["conversion_pct"] == best:
        b.set_color(ACCENT2)
    ax.text(b.get_x() + b.get_width() / 2, r["conversion_pct"] + 0.25,
            f"{r['conversion_pct']:.1f}%\n{n_label(r['sessions'])}", ha="center", va="bottom", fontsize=8.2)
ax.axhline(conv_rate, color=GREY, ls="--", lw=1.2)
ax.text(-0.45, conv_rate + 0.35, f"all sessions {conv_rate:.1f}%", ha="left", fontsize=8.4, color=MUTED)
ax.set_xticks(x)
ax.set_xticklabels([f"Type {int(v)}" for v in t["TrafficType"]], fontsize=9, rotation=45, ha="right")
ax.set_ylabel("Conversion rate")
ax.set_yticks([])
ax.set_ylim(0, max(t["conversion_pct"]) * 1.32)
ax.set_xlabel("Traffic type (anonymised channel id in the dataset)")
tidy(ax)
ax.set_title("Conversion rate by channel: the ten largest by sessions", loc="left", fontsize=12.6, pad=26)
ax.text(0, 1.015, "Labels show the rate and the number of sessions", transform=ax.transAxes, fontsize=9.4, color=MUTED)
note(fig, "Source: UCI Online Shoppers Purchasing Intention, 12,330 sessions. Personal practice project on public data.")
save(fig, "02-conversion-by-traffic-type.png")

fig, ax = plt.subplots(figsize=(9.8, 5.2))
m = month.reset_index()
x = np.arange(len(m))
bars = ax.bar(x, m["conversion_pct"], color=ACCENT, width=0.62)
for b, (_, r) in zip(bars, m.iterrows()):
    ax.text(b.get_x() + b.get_width() / 2, r["conversion_pct"] + 0.3, f"{r['conversion_pct']:.1f}%",
            ha="center", va="bottom", fontsize=8.6)
ax.axhline(conv_rate, color=GREY, ls="--", lw=1.2)
ax.text(len(m) - 0.4, conv_rate + 0.4, f"all months {conv_rate:.1f}%", ha="right", fontsize=8.4, color=MUTED)
ax.set_xticks(x)
ax.set_xticklabels([f"{r['Month']}\n{n_label(r['sessions'])}" for _, r in m.iterrows()], fontsize=8.4, rotation=45, ha="right")
ax.set_ylabel("Conversion rate")
ax.set_yticks([])
ax.set_ylim(0, max(m["conversion_pct"]) * 1.3)
tidy(ax)
ax.set_title("Conversion rate by month, with session counts underneath", loc="left", fontsize=12.6, pad=26)
ax.text(0, 1.015, "Months are in calendar order; the dataset gives no year", transform=ax.transAxes,
        fontsize=9.4, color=MUTED)
note(fig, "Source: UCI Online Shoppers Purchasing Intention, 12,330 sessions. Personal practice project on public data.")
save(fig, "03-conversion-by-month.png")

fig, ax = plt.subplots(figsize=(9.8, 5.4))
v = top_traffic.reset_index().sort_values("value_per_session")
bars = ax.barh([f"Type {int(t)}" for t in v["TrafficType"]], v["value_per_session"], color=ACCENT2, height=0.62)
for b, (_, r) in zip(bars, v.iterrows()):
    ax.text(r["value_per_session"] + 0.25, b.get_y() + b.get_height() / 2,
            f"{r['value_per_session']:.1f}  ({n_label(r['sessions'])})", va="center", fontsize=8.4)
ax.set_xlabel("Average PageValues per session (dataset value proxy, not revenue)")
ax.set_xticks([])
ax.set_xlim(0, max(v["value_per_session"]) * 1.32)
tidy(ax)
ax.set_title("Value per session tells a different story from conversion rate", loc="left", fontsize=12.6, pad=26)
ax.text(0, 1.015, "Same ten channels, ranked by average page value per session", transform=ax.transAxes,
        fontsize=9.4, color=MUTED)
note(fig, "Source: UCI Online Shoppers Purchasing Intention, 12,330 sessions. Personal practice project on public data.")
save(fig, "04-value-per-session-by-traffic-type.png")

# ---------------------------------------------------------------- SQL check
con = sqlite3.connect(":memory:")
raw.to_sql("sessions", con, index=False)
sql_text = (ROOT / "queries.sql").read_text()
blocks = dict(re.findall(r"--\s*@query:\s*(\w+)\s*\n(.*?)(?=--\s*@query:|\Z)", sql_text, re.S))
need = {"overall", "funnel", "by_traffic_type", "by_month", "by_visitor_type", "weekend_split"}
assert need <= set(blocks), need - set(blocks)
q = {k: pd.read_sql(v.strip().rstrip(";"), con) for k, v in blocks.items()}
con.close()

checks = {
    "sessions_match": int(q["overall"]["sessions"].iloc[0]) == sessions,
    "purchases_match": int(q["overall"]["purchases"].iloc[0]) == purchases,
    "funnel_matches": all(int(q["funnel"][k].iloc[0]) == funnel[k]
                          for k in ("reached_product_page", "high_intent", "purchased")),
    "traffic_rates_match": bool(np.allclose(
        q["by_traffic_type"].set_index("traffic_type")["conversion_pct"].reindex(traffic.index).astype(float),
        traffic["conversion_pct"].astype(float), atol=0.02)),
    "month_rates_match": bool(np.allclose(
        q["by_month"].set_index("month")["conversion_pct"].reindex(MONTH_ORDER).astype(float),
        month["conversion_pct"].astype(float), atol=0.02)),
    "visitor_rates_match": bool(np.allclose(
        q["by_visitor_type"].set_index("visitor_type")["conversion_pct"].reindex(visitor.index).astype(float),
        visitor["conversion_pct"].astype(float), atol=0.02)),
}
assert all(checks.values()), checks


def table(frame):
    return [{"group": str(i), "sessions": int(r["sessions"]), "purchases": int(r["purchases"]),
             "conversion_pct": float(r["conversion_pct"]), "value_per_session": float(r["value_per_session"])}
            for i, r in frame.iterrows()]


metrics = {
    "dataset": {
        "name": "Online Shoppers Purchasing Intention (UCI 468)",
        "rows": int(n_rows), "columns": int(n_cols),
        "source": "https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset",
        "licence": "CC BY 4.0",
        "has_ad_spend": False,
    },
    "overall": {"sessions": sessions, "purchases": purchases, "conversion_pct": round(conv_rate, 2),
                "total_page_value": round(total_page_value, 2), "value_per_session": round(value_per_session, 2)},
    "funnel": funnel,
    "by_traffic_type": table(traffic),
    "by_month": table(month),
    "by_visitor_type": table(visitor),
    "by_weekend": table(weekend),
    "sql_checks": checks,
}
(OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))

# ---------------------------------------------------------------- dashboard
top_types = traffic.head(10).index.tolist()
df["traffic_bucket"] = np.where(df["TrafficType"].isin(top_types), df["TrafficType"].astype(str), "Other channels")
df["dow"] = np.where(df["Weekend"].astype(str).str.upper() == "TRUE", "Weekend", "Weekday")
dims = ["traffic_bucket", "VisitorType", "Month", "dow"]
grp = df.groupby(dims, observed=True).agg(n=("purchase", "size"), k=("purchase", "sum"),
                                          v=("PageValues", "sum")).reset_index()
rows = []
for _, r in grp.iterrows():
    rec = {d: str(r[d]) for d in dims}
    rec.update({"n": int(r["n"]), "k": int(r["k"]), "v": float(r["v"])})
    rows.append(rec)

spec = {
    "title": "Marketing funnel: where sessions drop off",
    "subtitle": ("12,330 e-commerce sessions from UCI's public Online Shoppers dataset. The dataset carries no ad spend, "
                 "so this page reports conversion and page value per session, not cost per acquisition."),
    "footer": ("Source: UCI Online Shoppers Purchasing Intention (CC BY 4.0), 12,330 sessions. PageValues is the value "
               "Google Analytics assigned to pages visited before a transaction, not booked revenue. Personal practice "
               "project on public data. Figures match analysis.py and outputs/metrics.json."),
    "filters": [
        {"id": "channel", "label": "Channel (traffic type)", "field": "traffic_bucket"},
        {"id": "visitor", "label": "Visitor type", "field": "VisitorType"},
    ],
    "kpis": [
        {"id": "sessions", "label": "Sessions in view", "kind": "sum_n"},
        {"id": "purchases", "label": "Purchases", "kind": "sum_k"},
        {"id": "rate", "label": "Conversion rate", "kind": "rate"},
        {"id": "value", "label": "Page value per session", "kind": "mean", "hint": "average PageValues"},
    ],
    "charts": [
        {"id": "month", "title": "Conversion rate by month", "group": "Month", "kind": "rate", "order": MONTH_ORDER},
        {"id": "channel", "title": "Conversion rate by channel", "group": "traffic_bucket", "kind": "rate", "rotate": 25},
        {"id": "dow", "title": "Conversion rate on weekdays vs weekends", "group": "dow", "kind": "rate"},
        {"id": "value", "title": "Page value per session by channel", "group": "traffic_bucket", "kind": "mean", "rotate": 25},
    ],
}
size = render_dashboard(ROOT / "dashboard.html", spec, rows, ensure_chartjs(ROOT), accent="#8a4b2a")

# ---------------------------------------------------------------- write-up
t_top = traffic.index[0]
best_name = best_channel.index[0]
best_row = best_channel.loc[best_name]
worst_name = best_channel.index[-1]
worst_row = best_channel.loc[worst_name]
m_top = month["conversion_pct"].idxmax()
m_low = month["conversion_pct"].idxmin()
v_new = visitor.loc["New_Visitor"] if "New_Visitor" in visitor.index else visitor.iloc[0]
v_ret = visitor.loc["Returning_Visitor"] if "Returning_Visitor" in visitor.index else visitor.iloc[-1]
wk_true = weekend.loc[True] if True in weekend.index else weekend.iloc[0]
wk_false = weekend.loc[False] if False in weekend.index else weekend.iloc[-1]

readme = f"""# Marketing Funnel and Channel Value Analysis

**Personal practice project on public data.** Not client work and not employment. The question is the one a growth or marketing analyst answers every week: where in the funnel do sessions drop off, which channels bring sessions that convert, and what is a session worth.

## Problem

Traffic is not the goal; converted sessions are. This project takes {sessions:,} e-commerce sessions and measures three things: the funnel from session to purchase, how conversion differs by channel, month and visitor type, and the value each session carries in `PageValues`.

## Data

- **Dataset:** Online Shoppers Purchasing Intention, {n_rows:,} rows and {n_cols} columns, one row per session, from UCI (dataset 468).
- **Source:** <https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset>
- **Licence:** CC BY 4.0.
- **Fields used:** page counts and durations by page type, bounce and exit rates, `PageValues`, month, `TrafficType`, `VisitorType`, weekend flag, and the purchase flag `Revenue`.
- **What is missing, and it matters:** there is **no advertising spend** in this file. Cost per acquisition cannot be computed honestly from it, so this project does not report one. The closest money-shaped field is `PageValues`, the value Google Analytics assigned to the pages a session touched before a transaction.

## Approach

1. Load the file, confirm the month labels, and turn `Revenue` into a 0/1 purchase flag.
2. Define the funnel in three steps the columns actually support: session, reached a product page (`ProductRelated > 0`), high intent (`PageValues > 0`), purchase.
3. Compute conversion and value per session by channel (`TrafficType`), month, visitor type and weekend flag. Channels with fewer than 100 sessions stay in the data but are excluded from the "best channel" call, because small samples swing wildly.
4. Run the same aggregations in SQL (`queries.sql`) and compare them with the pandas output; the script fails if they disagree. All {len(checks)} checks pass.

## Findings

- **{purchases:,} purchases from {sessions:,} sessions: {pct(conv_rate)} conversion.**
- **The funnel loses most of its sessions at the intent step.** {funnel['reached_product_page']:,} sessions reached a product page ({100 * funnel['reached_product_page'] / sessions:.1f}% of sessions), but only {funnel['high_intent']:,} carried any page value ({100 * funnel['high_intent'] / sessions:.1f}%), and {funnel['purchased']:,} converted ({pct(conv_rate)}). Between intent and purchase the drop is {100 - 100 * funnel['purchased'] / funnel['high_intent']:.1f}%: the hard part is getting a session to look seriously, not closing it.
- **Channel matters.** The largest channel, type {int(t_top)}, brings {int(traffic.loc[t_top, 'sessions']):,} sessions at {traffic.loc[t_top, 'conversion_pct']:.1f}%. Among channels with 100+ sessions, type {int(best_name)} converts best at {best_row['conversion_pct']:.1f}% ({int(best_row['purchases'])} of {int(best_row['sessions']):,}), type {int(worst_name)} worst at {worst_row['conversion_pct']:.1f}% ({int(worst_row['purchases'])} of {int(worst_row['sessions']):,}).
- **Month:** {m_top} is the strongest month at {month.loc[m_top, 'conversion_pct']:.1f}% on {int(month.loc[m_top, 'sessions']):,} sessions; {m_low} the weakest at {month.loc[m_low, 'conversion_pct']:.1f}% on {int(month.loc[m_low, 'sessions']):,}.
- **Visitor type:** new visitors convert at {v_new['conversion_pct']:.1f}% ({int(v_new['purchases'])} of {int(v_new['sessions']):,}), returning visitors at {v_ret['conversion_pct']:.1f}% ({int(v_ret['purchases'])} of {int(v_ret['sessions']):,}).
- **Weekend:** {wk_true['conversion_pct']:.1f}% on weekends against {wk_false['conversion_pct']:.1f}% on weekdays.
- **Value:** the sessions carry {total_page_value:,.0f} of page value in total, {value_per_session:.2f} per session.

## Limits

- **No spend, no CPA.** This is the honest limit of the dataset: without cost per channel there is no return on ad spend and no cost per acquisition. Reporting either would mean inventing a number.
- **`PageValues` is a proxy, not revenue.** It is Google Analytics' estimate of page value before a transaction; useful for ranking channels, not for a P&L.
- **Channels are anonymised.** `TrafficType` is an integer with no name attached, so nothing here can say "email beats paid search".
- **One year, one site, no dates.** Months appear in calendar order but no year is given, and sessions are not linked across visits, so there is no true cohort or repeat-purchase analysis.
- **Observation, not experiment.** The differences between channels and months are correlations in one site's traffic; a channel that converts well may simply be reaching better-intentioned visitors.

## Files

| File | What it is |
| --- | --- |
| `fetch_data.py` | Downloads the UCI zip into `data/` and prints the SHA-256 of the CSV |
| `analysis.py` | Cleans the data, computes every figure, draws the charts, builds the dashboard and writes this README |
| `queries.sql` | The six SQL queries behind the findings, executed and checked by `analysis.py` |
| `charts/01-funnel.png` ... `04-value-per-session-by-traffic-type.png` | The four static charts |
| `dashboard.html` | Self-contained interactive dashboard (Chart.js embedded, works offline) |
| `outputs/metrics.json` | Every number in this README, machine-readable |
| `explainer.md` | 150-word spoken walkthrough for an interview |

## Reproduce

```bash
python fetch_data.py
python analysis.py
```

Python 3.10+ with pandas, numpy and matplotlib. `analysis.py` stops with an assertion error if the SQL and pandas numbers disagree.

## Dashboard

`dashboard.html` embeds Chart.js and opens with no network. The channel and visitor-type filters recompute the tiles and charts from the same aggregates as `outputs/metrics.json`.
"""
(ROOT / "README.md").write_text(readme)

explainer_body = (
    f"This is a public e-commerce dataset with {sessions:,} browsing sessions and {purchases:,} purchases, a {pct(conv_rate)} conversion rate. "
    f"I built the funnel in three steps: session, product page, high intent, purchase.\n\n"
    f"The interesting part is where it leaks. Almost every session reaches a product page, {funnel['reached_product_page']:,} of them, but only "
    f"{funnel['high_intent']:,} show real intent, and {funnel['purchased']:,} buy. So the problem is not closing, it is getting people to look properly.\n\n"
    f"Channel matters too. The biggest channel brings {int(traffic.loc[t_top, 'sessions']):,} sessions at {traffic.loc[t_top, 'conversion_pct']:.1f}%, "
    f"while the best channel over 100 sessions converts at {best_row['conversion_pct']:.1f}%.\n\n"
    f"One thing I deliberately did not report: cost per acquisition. This dataset has no ad spend, so any CPA would be invented. I used page value per "
    f"session instead, {value_per_session:.2f}, and the README says it is a proxy, not revenue."
)
words = len(explainer_body.split())
assert 120 <= words <= 200, words
(ROOT / "explainer.md").write_text(
    "# Explainer: marketing funnel and channel value\n\n"
    f"*Spoken walkthrough, {words} words.*\n\n" + explainer_body + "\n")

print(json.dumps({
    "sessions": sessions, "purchases": purchases, "conversion_pct": round(conv_rate, 2),
    "funnel": funnel,
    "top_channel": [int(t_top), int(traffic.loc[t_top, "sessions"]), float(traffic.loc[t_top, "conversion_pct"])],
    "best_channel": [int(best_name), float(best_row["conversion_pct"]), int(best_row["sessions"])],
    "month_best": [str(m_top), float(month.loc[m_top, "conversion_pct"])],
    "month_worst": [str(m_low), float(month.loc[m_low, "conversion_pct"])],
    "visitor": {"new": float(v_new["conversion_pct"]), "returning": float(v_ret["conversion_pct"])},
    "weekend": {"weekend": float(wk_true["conversion_pct"]), "weekday": float(wk_false["conversion_pct"])},
    "value_per_session": round(value_per_session, 2),
    "explainer_words": words, "dashboard_bytes": size, "sql_checks": checks,
}, indent=1))
