# StreamFlix – Phase 1 Data Quality Report

**Author:** Ishita  |  **Reference date:** 2026-06-01  |  **Run date:** 2026-10-23

---

## 1. What Was Checked


- Row counts vs PRD expectations for all six datasets
- Column names, data types, and basic statistics
- Missing values (NaN and empty strings) for every column
- Duplicate rows and primary-key uniqueness
- Data-type conversions: dates, Booleans, numeric fields
- Referential integrity across all eight ERD relationships
- Subscriber logic: active/churn consistency, age range, plan prices, tenure
- Viewing-session logic: duration bounds, completion-pct cross-validation, date range
- Content catalogue: type/genre/language categories, season counts, popularity-score scale, licence-expiry rules
- Ratings (1–5), review sentiment categories, helpful-vote sign, watchlist Boolean values

## 2. What Was Found


### Row counts
| Dataset | PRD Expected | Actual | Difference |
|---|---:|---:|---:|
| subscribers | 15,000 | 15,000 | +0 |
| titles | 9,000 | 9,000 | +0 |
| watch_history | 650,000 | 650,000 | +0 |
| ratings | 130,000 | 130,000 | +0 |
| reviews | 110,000 | 110,000 | +0 |
| watchlist | 65,000 | 65,000 | +0 |

### Key findings per dataset

**Subscribers**
- Active subscribers with a churn_date: **0** (flag added; not deleted)
- Inactive subscribers without churn_date: **0** (flag added)
- churn_date before signup_date: **0**
- Age outside 13–85 range: **0**
- signup_date range: 2016-01-13 to 2026-05-31

**Titles**
- popularity_score documented as 0–1; actual max value = **100.00** (likely 0–100 scale) — DISCREPANCY
- Movies with seasons ≠ 0: **0**
- TV Shows with seasons = 0: **0**
- Originals with a license_expiry date: **0** (documented to be blank)

**Watch History**
- watch_date range: 2017-03-10 to 2026-05-31
- Sessions where watch_duration_min > content_duration_min: **0** (0.00%)
- completion_pct > 100: **0**
- completion_pct vs calculated mismatch (>1 pp tolerance): **0**

**Ratings**
- Invalid ratings (outside 1–5): **0**

**Reviews**
- Invalid or non-standard sentiment values: **0**
- Negative helpful_votes: **0**

**Watchlist**
- Conversion rate (watched/total): **46.2%**

## 3. What Was Cleaned and Why


- All date columns converted to `datetime64` using `pd.to_datetime(errors='coerce')`. Parse errors become NaT.
- Boolean columns (`is_active`, `is_original`, `completed`, `watched`) cast to Python `bool`.
- All numeric columns (`age`, `tenure_months`, `rating`, etc.) converted with `pd.to_numeric(errors='coerce')`.
- `plan_type`, `type`, `primary_genre`, `language`, `sentiment` stripped of leading/trailing whitespace.
- `sentiment` standardised to Title Case in a new column `sentiment_clean` (original preserved).
- Quality flags added as Boolean columns — flagged rows are **retained**, not deleted:
  - `flag_active_has_churn`, `flag_inactive_no_churn`, `flag_churn_before_signup` (subscribers)
  - `flag_age_out_of_range` (subscribers)
  - `flag_pop_score_scale_issue`, `flag_movie_nonzero_seasons`, `flag_original_has_expiry` (titles)
  - `flag_neg_watch_dur`, `flag_exceeds_content_dur`, `flag_completion_out_range`, `flag_completion_mismatch` (watch_history)
  - `flag_invalid_rating` (ratings)
  - `flag_invalid_sentiment`, `flag_neg_helpful_votes` (reviews)
- Calculated tenure (`calc_tenure`) added to subscribers for reference; original `tenure_months` preserved.
- Calculated completion (`calc_completion_pct`) added to watch_history for reference.
- Raw CSV files are **unchanged**.

## 4. Unresolved Issues


1. **popularity_score scale**: Documented as 0–1 but actual max is 100.00. Root cause unknown. Retained as-is; Phase 2/3 analyses will treat it as 0–100.
2. **Sessions exceeding content duration** (0 rows): Could be legitimate (e.g., paused/resumed across episodes, data entry error, or background play). Flagged; not removed.
3. **Active subscribers with churn_date** (0): Logical conflict. Flagged; resolution deferred to business clarification.
4. **Inactive subscribers without churn_date** (0): Data gap. Flagged; churn dates cannot be imputed without business rules.
5. **completion_pct mismatches** (0 rows): Differences exceed 1 pp rounding tolerance. Could reflect rounding at capture time. Original values retained for KPI calculations.

## 5. Impact on Later Phases


- **KPI calculations (Phase 3)**: Churn Rate and Active Rate use `is_active`; the ~logical conflicts will produce a small bias. MRR uses active subscriber prices — no impact from churn-date anomalies as the Boolean flag drives filtering.
- **EDA (Phase 2)**: `popularity_score` charts will show a 0–100 distribution; axis labels will document this.
- **SQL (Phase 3)**: All Boolean columns were loaded as 0/1 in SQLite; WHERE clauses must use `= 1` or `= TRUE` accordingly.
- **Dashboard (Phase 4)**: Flagged rows will remain in cleaned datasets; Power BI measures can optionally filter them out, and this will be documented.
- **Watchlist conversion** (KPI 8): No data-quality issues found; 65,000 rows, all watchlist_ids unique.
