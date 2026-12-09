# Marketing Funnel and Channel Value Analysis

Personal practice project on public data. Not client work, not employment.

Start with the thing this dataset can't do, because it decides what the rest of the page is worth: there is no advertising spend in it. No cost per channel, so no CPA and no return on ad spend. I could have bolted a cost column onto it and produced a tidy ROI number, and it would have been invented. So this is conversion and page value, nothing about cost.

## The funnel

12,330 sessions, 1,908 purchases, 15.5% conversion.

Almost every session reaches a product page: 12,292 of them, 99.7%. That step is not where the loss is. Only 2,730 sessions carried any page value at all (22.1%), and 1,908 of those converted (15.5%). From intent to purchase the drop is 30.1%. Getting a session to look seriously is the hard part; closing it is the easier part.

## Channels, months, visitors

Channel matters, though the labels don't help. The largest, type 2, brings 3,913 sessions at 21.6%. Among channels with 100+ sessions, type 8 converts best at 27.7% (95 of 343) and type 13 worst at 5.8% (43 of 738). I kept the small channels in the data but left them out of the "best channel" call, because a channel with a few dozen sessions swings wildly on a handful of purchases.

Nov is the strongest month at 25.4% on 2,998 sessions. Feb is the weakest at 1.6% on 184.

New visitors convert at 24.9% (422 of 1,694); returning visitors at 13.9% (1470 of 10,551). Weekends come in at 17.4% against 14.9% on weekdays.

Value across the file is 72,615 in page value, 5.89 per session.

## What the columns are

Online Shoppers Purchasing Intention, dataset 468 from UCI: 12,330 rows, 18 columns, one row per session, CC BY 4.0 (<https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset>).

I used the page counts and durations by page type, bounce and exit rates, `PageValues`, month, `TrafficType`, `VisitorType`, the weekend flag, and `Revenue` as the purchase flag. `PageValues` is the value Google Analytics assigned to the pages a session touched before a transaction. It's the closest thing to money in the file and it isn't revenue.

## Method

Loaded the file, checked the month labels, turned `Revenue` into a 0/1 purchase flag. Defined the funnel in three steps the columns actually support: session, reached a product page (`ProductRelated > 0`), high intent (`PageValues > 0`), purchase. Computed conversion and value per session by channel, month, visitor type and weekend flag.

Then the same aggregations in SQL (`queries.sql`), compared against pandas. The script fails if they disagree. All 6 checks pass.

```bash
python fetch_data.py
python analysis.py
```

Python 3.10+ with pandas, numpy and matplotlib. `fetch_data.py` downloads the UCI zip and prints the CSV's SHA-256; the data isn't committed. `analysis.py` writes the four charts, the dashboard and this README from `outputs/metrics.json`. `dashboard.html` embeds Chart.js and opens offline; the channel and visitor-type filters recompute the tiles and charts. `explainer.md` is a 150-word walkthrough.

## Limits

No spend means no CPA, no ROAS, no payback. That's the dataset's limit, not a choice about scope.

`PageValues` is a proxy. It ranks channels sensibly; it isn't a P&L line.

Channels are anonymised. `TrafficType` is an integer with no name on it, so nothing here can say email beats paid search. Anyone reading a "type 8 wins" line as a channel recommendation is reading more than the file says.

One site, and no year. Months appear in calendar order with no year attached, and sessions aren't linked across visits, so there's no real cohort and no repeat-purchase view.

All of this is observation, not experiment. A channel that converts well may simply be getting visitors who already intended to buy.
