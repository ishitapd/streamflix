# StreamFlix — Phase 1 Data Quality Report

**Author:** Ishita Prasad &nbsp;|&nbsp; **Reference Date:** 2026-06-01

---

## 1. Scope & Checks Performed
- **Volume & Schema Profiling:** Row counts, column data types, sample inspection, and numeric summaries across all six source CSV datasets (`subscribers.csv`, `titles.csv`, `watch_history.csv`, `ratings.csv`, `reviews.csv`, `watchlist.csv`).
- **Completeness & Uniqueness:** Missing-value and empty-string audits per column, exact duplicate row checks, and primary-key uniqueness verification.
- **Type Parsing & Referential Integrity:** Explicit datetime/boolean/numeric type coercion and validation of all 8 foreign-key relationships across child tables (`watch_history`, `ratings`, `reviews`, `watchlist`).
- **Domain & Business Rules:** Active/churn date consistency, age range (`13–85`), subscription tier pricing, tenure reconciliation, viewing session duration & completion cross-validation, rating scale (`1–5`), sentiment categories, and licence expiry rules.

---

## 2. Dataset Audit Summary

| Dataset | Expected Rows | Actual Rows | Columns | Primary Key Status | Missing Values |
|---|---:|---:|---:|---|---|
| `subscribers.csv` | 15,000 | 15,000 | 14 | `subscriber_id` (100% unique) | `churn_date` only for active users (~74.7%) |
| `titles.csv` | 9,000 | 9,000 | 21 | `title_id` (100% unique) | `license_expiry` only for Originals (`1,966` rows, `21.84%`) |
| `watch_history.csv` | 650,000 | 650,000 | 10 | `watch_id` (100% unique) | None (`0`) |
| `ratings.csv` | 130,000 | 130,000 | 5 | `rating_id` (100% unique) | None (`0`) |
| `reviews.csv` | 110,000 | 110,000 | 7 | `review_id` (100% unique) | None (`0`) |
| `watchlist.csv` | 65,000 | 65,000 | 5 | `watchlist_id` (100% unique) | None (`0`) |

### Key Validation Results
- **Duplicates & Integrity:** `0` exact duplicate rows, `0` duplicate primary keys, and `0` orphaned foreign keys across all 8 ERD relationships.
- **Subscribers:** `0` active subscribers with a `churn_date`, `0` inactive subscribers missing a `churn_date`, `0` `churn_date < signup_date`, `0` ages outside `13–85`, and `0` tier pricing mismatches (`$6.99`, `$15.49`, `$22.99`).
- **Watch History:** `0` parse errors (`2017-03-10` to `2026-05-31`), `0` sessions exceeding content duration, `0` out-of-range completion percentages, and `0` mismatches above `1.0 pp` vs. calculated completion.
- **Titles, Ratings, Reviews & Watchlist:** `0` Movies with non-zero seasons, `0` TV Shows with zero seasons, `0` Originals with a `license_expiry`, `0` ratings outside `1–5`, `0` invalid sentiments (`Positive` / `Neutral` / `Negative`), and `46.2%` (`30,048 / 65,000`) watchlist conversion.

---

## 3. Documented Discrepancy: `popularity_score`
- The data dictionary specifies `popularity_score` on a `0–1` scale (`DECIMAL(5,4)`), whereas actual `titles.csv` values range from **`0.00` to `100.00`** (`1,285` rows exceed `1.0`).
- **Resolution:** Retained values untouched on their actual `0–100` index scale and flagged affected records with `flag_pop_score_not_normalized = True` so downstream charts label the `0–100` scale accurately.

---

## 4. Cleaning Transformations Applied
- Cast all 8 date columns to `datetime64` (`0` NaT parse errors), enforced boolean types (`is_active`, `is_original`, `completed`, `watched`), and validated numeric types.
- Trimmed string whitespace across categorical fields and added `sentiment_clean`, `calc_tenure_months`, `calc_completion_pct`, and non-destructive boolean quality flags across exported `cleaned_*.csv` datasets while preserving raw files unchanged.
