# Marketing Funnel and Channel Value Analysis

**Personal practice project on public data.** Not client work and not employment. The question is the one a growth or marketing analyst answers every week: where in the funnel do sessions drop off, which channels bring sessions that convert, and what is a session worth.

## Problem

Traffic is not the goal; converted sessions are. This project takes 12,330 e-commerce sessions and measures three things: the funnel from session to purchase, how conversion differs by channel, month and visitor type, and the value each session carries in `PageValues`.

## Data

- **Dataset:** Online Shoppers Purchasing Intention, 12,330 rows and 18 columns, one row per session, from UCI (dataset 468).
- **Source:** <https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset>
- **Licence:** CC BY 4.0.
- **Fields used:** page counts and durations by page type, bounce and exit rates, `PageValues`, month, `TrafficType`, `VisitorType`, weekend flag, and the purchase flag `Revenue`.
- **What is missing, and it matters:** there is **no advertising spend** in this file. Cost per acquisition cannot be computed honestly from it, so this project does not report one. The closest money-shaped field is `PageValues`, the value Google Analytics assigned to the pages a session touched before a transaction.

## Approach

1. Load the file, confirm the month labels, and turn `Revenue` into a 0/1 purchase flag.
2. Define the funnel in three steps the columns actually support: session, reached a product page (`ProductRelated > 0`), high intent (`PageValues > 0`), purchase.
3. Compute conversion and value per session by channel (`TrafficType`), month, visitor type and weekend flag. Channels with fewer than 100 sessions stay in the data but are excluded from the "best channel" call, because small samples swing wildly.
4. Run the same aggregations in SQL (`queries.sql`) and compare them with the pandas output; the script fails if they disagree. All 6 checks pass.

## Findings

- **1,908 purchases from 12,330 sessions: 15.5% conversion.**
- **The funnel loses most of its sessions at the intent step.** 12,292 sessions reached a product page (99.7% of sessions), but only 2,730 carried any page value (22.1%), and 1,908 converted (15.5%). Between intent and purchase the drop is 30.1%: the hard part is getting a session to look seriously, not closing it.
- **Channel matters.** The largest channel, type 2, brings 3,913 sessions at 21.6%. Among channels with 100+ sessions, type 8 converts best at 27.7% (95 of 343), type 13 worst at 5.8% (43 of 738).
- **Month:** Nov is the strongest month at 25.4% on 2,998 sessions; Feb the weakest at 1.6% on 184.
- **Visitor type:** new visitors convert at 24.9% (422 of 1,694), returning visitors at 13.9% (1470 of 10,551).
- **Weekend:** 17.4% on weekends against 14.9% on weekdays.
- **Value:** the sessions carry 72,615 of page value in total, 5.89 per session.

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
