-- Marketing funnel: the queries behind every figure in the README.
-- Run by analysis.py against a SQLite copy of the raw CSV; results are checked
-- against the pandas output in the same script.
-- SQLite stores the boolean Revenue column as 1/0, hence "Revenue" = 1.

-- @query: overall
SELECT COUNT(*) AS sessions,
       SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) AS purchases,
       ROUND(100.0 * SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS conversion_pct,
       ROUND(AVG("PageValues"), 2) AS avg_page_value
FROM sessions;

-- @query: funnel
SELECT COUNT(*) AS sessions,
       SUM(CASE WHEN "ProductRelated" > 0 THEN 1 ELSE 0 END) AS reached_product_page,
       SUM(CASE WHEN "PageValues" > 0 THEN 1 ELSE 0 END) AS high_intent,
       SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) AS purchased
FROM sessions;

-- @query: by_traffic_type
SELECT "TrafficType" AS traffic_type,
       COUNT(*) AS sessions,
       SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) AS purchases,
       ROUND(100.0 * SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS conversion_pct,
       ROUND(AVG("PageValues"), 2) AS avg_page_value
FROM sessions
GROUP BY "TrafficType"
ORDER BY sessions DESC;

-- @query: by_month
SELECT "Month" AS month,
       COUNT(*) AS sessions,
       SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) AS purchases,
       ROUND(100.0 * SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS conversion_pct
FROM sessions
GROUP BY "Month";

-- @query: by_visitor_type
SELECT "VisitorType" AS visitor_type,
       COUNT(*) AS sessions,
       SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) AS purchases,
       ROUND(100.0 * SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS conversion_pct
FROM sessions
GROUP BY "VisitorType"
ORDER BY sessions DESC;

-- @query: weekend_split
SELECT "Weekend" AS weekend,
       COUNT(*) AS sessions,
       SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) AS purchases,
       ROUND(100.0 * SUM(CASE WHEN "Revenue" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS conversion_pct
FROM sessions
GROUP BY "Weekend";
