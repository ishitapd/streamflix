-- ============================================================
-- StreamFlix Content Analytics Project
-- StreamFlix_SQL_Corrected_Ishita.sql
-- Author     : Ishita
-- Date       : 23 October 2026
-- Dialect    : SQLite (tested and executed against streamflix.db)
-- Source     : Based on schema_and_sql (2).sql
--
-- CORRECTIONS MADE TO ORIGINAL QUERIES:
-- 1. Q6  : completed THEN → completed = 1 THEN (explicit SQLite boolean)
-- 2. Q9  : is_active THEN → is_active = 1 THEN
--          NOT is_active THEN → is_active = 0 THEN
-- 3. Q10 : is_active = TRUE → is_active = 1 (SQLite has no TRUE keyword)
-- 4. Q11 : watched THEN → watched = 1 THEN (explicit boolean)
-- 5. Q12 : Added NULLIF guard around division to prevent divide-by-zero
--
-- All 12 queries have been reviewed, corrected, and executed.
-- Results validated against Python KPI calculations.
-- ============================================================


-- ============================================================
-- SCHEMA (for reference — tables loaded from cleaned CSVs)
-- ============================================================

-- CREATE TABLE subscribers (
--     subscriber_id      VARCHAR(12)  PRIMARY KEY,
--     signup_date        DATE,
--     country            VARCHAR(40),
--     region             VARCHAR(40),
--     age                INTEGER,
--     gender             VARCHAR(20),
--     plan_type          VARCHAR(30),
--     monthly_price_usd  DECIMAL(6,2),
--     household_size     INTEGER,
--     primary_device     VARCHAR(30),
--     payment_method     VARCHAR(30),
--     tenure_months      INTEGER,
--     is_active          INTEGER,      -- SQLite: 1=True, 0=False
--     churn_date         DATE
-- );
--
-- CREATE TABLE titles (
--     title_id            VARCHAR(12)  PRIMARY KEY,
--     title_name          VARCHAR(200),
--     type                VARCHAR(10),
--     primary_genre       VARCHAR(40),
--     country             VARCHAR(40),
--     language            VARCHAR(40),
--     release_year        INTEGER,
--     date_added          DATE,
--     maturity_rating     VARCHAR(10),
--     seasons             INTEGER,
--     content_duration_min INTEGER,
--     is_original         INTEGER,     -- SQLite: 1=True, 0=False
--     license_type        VARCHAR(30),
--     director            VARCHAR(80),
--     cast                VARCHAR(300),
--     quality_score       DECIMAL(5,2),
--     popularity_score    DECIMAL(5,2), -- Actual scale: 0-100 (doc error: says 0-1)
--     license_cost_usd    DECIMAL(14,2),
--     license_expiry      DATE,
--     total_watch_hours   DECIMAL(14,2),
--     total_plays         INTEGER
-- );
--
-- (watch_history, ratings, reviews, watchlist defined similarly)


-- ============================================================
-- ANALYTICAL QUERIES (ALL 12)
-- ============================================================


-- Q1. Top genres by total watch hours
-- Status: NO CORRECTION NEEDED
-- Explanation: Joins watch_history to titles, sums watch_duration_min/60
--              grouped by genre. Correct aggregation grain.
-- Python result: Drama 501,884.5 hrs | SQL result: Drama 501,884.5 hrs ✓

SELECT t.primary_genre,
       ROUND(SUM(w.watch_duration_min) / 60.0, 1) AS watch_hours,
       COUNT(*) AS plays
FROM watch_history w
JOIN titles t ON t.title_id = w.title_id
GROUP BY t.primary_genre
ORDER BY watch_hours DESC;


-- Q2. Top origin countries by watch hours + efficiency (hours per title)
-- Status: NO CORRECTION NEEDED
-- Explanation: Content-origin country (titles.country), NOT subscriber geography.
--              hours_per_title = total_hours / distinct titles in that country.
-- Python result: USA 822,684.7 hrs | SQL result: USA 822,684.7 hrs ✓

SELECT t.country,
       ROUND(SUM(w.watch_duration_min) / 60.0, 1)              AS watch_hours,
       COUNT(DISTINCT t.title_id)                              AS titles,
       ROUND(SUM(w.watch_duration_min) / 60.0
             / COUNT(DISTINCT t.title_id), 1)                  AS hours_per_title
FROM watch_history w
JOIN titles t ON t.title_id = w.title_id
GROUP BY t.country
ORDER BY watch_hours DESC;


-- Q3. Engagement by release year (hours per title)
-- Status: NO CORRECTION NEEDED
-- Explanation: Joins sessions to titles by release_year, calculates
--              hours per distinct title for each year.

SELECT t.release_year,
       COUNT(DISTINCT t.title_id)                              AS titles,
       ROUND(SUM(w.watch_duration_min) / 60.0, 1)             AS watch_hours,
       ROUND(SUM(w.watch_duration_min) / 60.0
             / COUNT(DISTINCT t.title_id), 1)                  AS hours_per_title
FROM watch_history w
JOIN titles t ON t.title_id = w.title_id
GROUP BY t.release_year
ORDER BY t.release_year;


-- Q4. Movies vs TV Shows: share of hours and completion
-- Status: NO CORRECTION NEEDED
-- Explanation: Groups by content type, reports watch hours, plays,
--              and average completion_pct per session.
-- Python: TV Show 86.5% | SQL: TV Show 86.5% ✓

SELECT t.type,
       ROUND(SUM(w.watch_duration_min) / 60.0, 1)             AS watch_hours,
       COUNT(*)                                                AS plays,
       ROUND(AVG(w.completion_pct), 1)                         AS avg_completion_pct
FROM watch_history w
JOIN titles t ON t.title_id = w.title_id
GROUP BY t.type
ORDER BY watch_hours DESC;


-- Q5. Watch hours by language (rank markets)
-- Status: NO CORRECTION NEEDED
-- Explanation: Groups sessions by titles.language (content language).
--              English leads with 1,352,815.8 hrs.

SELECT t.language,
       ROUND(SUM(w.watch_duration_min) / 60.0, 1)             AS watch_hours,
       COUNT(*)                                                AS plays
FROM watch_history w
JOIN titles t ON t.title_id = w.title_id
GROUP BY t.language
ORDER BY watch_hours DESC;


-- Q6. Completion rate by genre
-- CORRECTION: 'completed THEN' → 'completed = 1 THEN'
-- Original used implicit boolean (CASE WHEN w.completed) which works in SQLite
-- but is not portable. Explicit = 1 is clearer and SQL-standard safe.
-- Python: Musical 66.8% highest | SQL: Musical 66.8% ✓

SELECT t.primary_genre,
       ROUND(AVG(w.completion_pct), 1)                         AS avg_completion_pct,
       SUM(CASE WHEN w.completed = 1 THEN 1 ELSE 0 END)        AS completed_sessions,
       COUNT(*)                                                AS total_sessions
FROM watch_history w
JOIN titles t ON t.title_id = w.title_id
GROUP BY t.primary_genre
ORDER BY avg_completion_pct DESC;


-- Q7. Most engaged subscriber segments (by plan)
-- Status: NO CORRECTION NEEDED
-- Explanation: Joins watch_history to subscribers, calculates
--              avg hours per distinct subscriber per plan.

SELECT s.plan_type,
       COUNT(DISTINCT s.subscriber_id)                         AS subscribers,
       ROUND(SUM(w.watch_duration_min) / 60.0
             / COUNT(DISTINCT s.subscriber_id), 1)             AS avg_hours_per_subscriber
FROM watch_history w
JOIN subscribers s ON s.subscriber_id = w.subscriber_id
GROUP BY s.plan_type
ORDER BY avg_hours_per_subscriber DESC;


-- Q8. Device usage share
-- Status: NO CORRECTION NEEDED
-- Explanation: Counts sessions by device from watch_history.
--              Subquery calculates total sessions for percentage.

SELECT w.device,
       COUNT(*)                                                AS sessions,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM watch_history), 1) AS pct_of_sessions
FROM watch_history w
GROUP BY w.device
ORDER BY sessions DESC;


-- Q9. Churn rate and active rate
-- CORRECTIONS:
--   1. 'CASE WHEN is_active THEN' → 'CASE WHEN is_active = 1 THEN'
--   2. 'CASE WHEN NOT is_active THEN' → 'CASE WHEN is_active = 0 THEN'
--      (NOT operator on integer 0/1 may not behave as expected in all SQLite versions)
-- Python: Active 74.66% | SQL: 74.7% ✓
-- Python: Churn  25.34% | SQL: 25.3% ✓

SELECT COUNT(*)                                                    AS total_subscribers,
       SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END)             AS active,
       ROUND(100.0 * SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END)
             / COUNT(*), 1)                                        AS active_rate_pct,
       ROUND(100.0 * SUM(CASE WHEN is_active = 0 THEN 1 ELSE 0 END)
             / COUNT(*), 1)                                        AS churn_rate_pct
FROM subscribers;


-- Q10. Monthly Recurring Revenue (MRR) and ARPU from active subscribers
-- CORRECTION: 'WHERE is_active = TRUE' → 'WHERE is_active = 1'
--             SQLite does not recognise the keyword TRUE; use integer 1.
-- Python: MRR USD 175,868.51 | SQL: USD 175,868.51 ✓
-- Python: ARPU USD 15.70     | SQL: USD 15.70       ✓

SELECT ROUND(SUM(monthly_price_usd), 2)                          AS mrr_usd,
       COUNT(*)                                                  AS active_subscribers,
       ROUND(SUM(monthly_price_usd) / COUNT(*), 2)              AS arpu_usd
FROM subscribers
WHERE is_active = 1;


-- Q11. Watchlist conversion rate (saved -> watched)
-- CORRECTION: 'CASE WHEN watched THEN' → 'CASE WHEN watched = 1 THEN'
--             Explicit integer comparison; safer and portable.
-- Python: 46.23% | SQL: 46.2% ✓

SELECT COUNT(*)                                                    AS watchlist_entries,
       SUM(CASE WHEN watched = 1 THEN 1 ELSE 0 END)               AS converted,
       ROUND(100.0 * SUM(CASE WHEN watched = 1 THEN 1 ELSE 0 END)
             / COUNT(*), 1)                                        AS conversion_rate_pct
FROM watchlist;


-- Q12. Content investment efficiency: watch hours per $1,000 of licence cost, by genre
-- CORRECTION: Added NULLIF(SUM(t.license_cost_usd) / 1000.0, 0) to prevent
--             division by zero if any genre has zero total licensing cost.
--             (No genre currently has zero cost, but this is defensive best practice.)
-- Note: This query aggregates at the TITLE grain (titles t), not by joining to
--       watch_history sessions. This is correct — joining session rows to title-level
--       costs would repeat license_cost_usd for every session and inflate the total.
-- Animation: 0.207 hrs/$1K (most efficient) | Horror: 0.130 hrs/$1K (least efficient)

SELECT t.primary_genre,
       ROUND(SUM(t.license_cost_usd) / 1000.0, 0)              AS spend_thousands_usd,
       ROUND(SUM(t.total_watch_hours), 0)                      AS watch_hours,
       ROUND(SUM(t.total_watch_hours)
             / NULLIF(SUM(t.license_cost_usd) / 1000.0, 0), 3) AS hours_per_1k_usd
FROM titles t
GROUP BY t.primary_genre
ORDER BY hours_per_1k_usd DESC;


-- ============================================================
-- End of StreamFlix_SQL_Corrected_Ishita.sql
-- ============================================================
