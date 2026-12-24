-- Year-on-year by state and month
CREATE VIEW state_yoy AS
SELECT substr(c.date, 1, 7) AS month, s.state, s.region, p.gst_crore AS last_year, c.gst_crore AS this_year,
       c.gst_crore - p.gst_crore AS change_crore,
       ROUND(100.0 * (c.gst_crore - p.gst_crore) / p.gst_crore, 1) AS growth_pct,
       RANK() OVER (PARTITION BY c.date ORDER BY c.gst_crore DESC) AS rank_in_month,
       ROUND(100.0 * c.gst_crore / SUM(c.gst_crore) OVER (PARTITION BY c.date), 2) AS share_pct
FROM fact_state_gst c
JOIN fact_state_gst p ON p.state_code = c.state_code AND p.date = date(c.date, '-1 year')
JOIN dim_state s ON s.state_code = c.state_code
ORDER BY month, rank_in_month;

-- Year-on-year for each national line
CREATE VIEW national_yoy AS
SELECT substr(c.date, 1, 7) AS month, c.metric, p.amount_crore AS last_year, c.amount_crore AS this_year,
       c.amount_crore - p.amount_crore AS change_crore,
       ROUND(100.0 * (c.amount_crore - p.amount_crore) / p.amount_crore, 1) AS growth_pct
FROM fact_national_gst c
JOIN fact_national_gst p ON p.metric = c.metric AND p.date = date(c.date, '-1 year')
ORDER BY month, c.metric;

-- Swings worth a question: growth of 30% or more either way on a base of at least 200 crore
CREATE VIEW review_list AS
SELECT month, state, last_year, this_year, change_crore, growth_pct
FROM state_yoy
WHERE ABS(growth_pct) >= 30 AND last_year >= 200
  AND state NOT IN ('Other Territory', 'Center Jurisdiction')
ORDER BY ABS(change_crore) DESC;

-- The numbers the Power BI measures must return for FY 2026-27
CREATE VIEW expected_results AS
SELECT 'State: ' || state AS item, SUM(last_year) AS last_year, SUM(this_year) AS this_year,
       SUM(this_year) - SUM(last_year) AS change_crore,
       ROUND(100.0 * (SUM(this_year) - SUM(last_year)) / SUM(last_year), 1) AS growth_pct
FROM state_yoy GROUP BY state
UNION ALL
SELECT 'National: ' || metric, SUM(last_year), SUM(this_year), SUM(this_year) - SUM(last_year),
       ROUND(100.0 * (SUM(this_year) - SUM(last_year)) / SUM(last_year), 1)
FROM national_yoy GROUP BY metric;
