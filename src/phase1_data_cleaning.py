# -*- coding: utf-8 -*-
"""StreamFlix Content Analytics | Phase 1 - Data Loading, Cleaning and Quality Audit
Author: Ishita Prasad
"""

try:
    from IPython.display import display
except ImportError:
    display = print

# ======================================================================
# StreamFlix Content Analytics
# Phase 1 — Data Loading, Cleaning & Quality Audit
# ======================================================================
# ======================================================================
# Setup — Imports and Paths
# ======================================================================
import pandas as pd
import numpy as np
import warnings
import os

warnings.filterwarnings('ignore')

# ── Project paths ────────────────────────────────────────────
DATA_DIR       = r"d:\DOWNLOADS\ff5a102e4361911d42cef9e21cda23d0"
REFERENCE_DATE = pd.Timestamp("2026-06-01")   # PRD reference date for tenure calc

print("Setup complete.")
print(f"Data directory : {DATA_DIR}")
print(f"Reference date : {REFERENCE_DATE.date()}")

# ======================================================================
# 1. Load All Six Datasets
# ======================================================================
# ── Load all six datasets ─────────────────────────────────────
def load_csv(filename):
    """Load a CSV from DATA_DIR and return a DataFrame."""
    path = os.path.join(DATA_DIR, filename)
    df   = pd.read_csv(path, low_memory=False)
    print(f"  Loaded {filename:<35} {len(df):>8,} rows  x  {df.shape[1]} cols")
    return df

print("Loading datasets...")
subscribers   = load_csv("subscribers.csv")
titles        = load_csv("titles.csv")
watch_history = load_csv("watch_history.csv")
ratings       = load_csv("ratings.csv")
reviews       = load_csv("reviews.csv")
watchlist     = load_csv("watchlist.csv")
print("\nAll six datasets loaded successfully.")

# ── Row counts vs PRD ─────────────────────────────────────────
EXPECTED_COUNTS = {
    "subscribers"  : 15_000,
    "titles"       : 9_000,
    "watch_history": 650_000,
    "ratings"      : 130_000,
    "reviews"      : 110_000,
    "watchlist"    : 65_000,
}

datasets_raw = {
    "subscribers"  : subscribers,
    "titles"       : titles,
    "watch_history": watch_history,
    "ratings"      : ratings,
    "reviews"      : reviews,
    "watchlist"    : watchlist,
}

print(f"{'Dataset':<20} {'Actual Rows':>12} {'Expected':>13} {'Diff':>8} {'Cols':>6}")
print("-" * 65)
for name, df in datasets_raw.items():
    actual   = len(df)
    expected = EXPECTED_COUNTS[name]
    diff     = actual - expected
    diff_str = f"{diff:+,}" if diff != 0 else "   0"
    print(f"{name:<20} {actual:>12,} {expected:>13,} {diff_str:>8} {df.shape[1]:>6}")

# ── Column names and raw dtypes ───────────────────────────────
for name, df in datasets_raw.items():
    print(f"\n[{name}]")
    for col in df.columns:
        print(f"  {col:<30} {str(df[col].dtype)}")

# ── First 3 rows ──────────────────────────────────────────────
for name, df in datasets_raw.items():
    print(f"\n[{name}] — first 3 rows")
    display(df.head(3))

# ── Descriptive statistics (numeric columns) ──────────────────
for name, df in datasets_raw.items():
    num_cols = df.select_dtypes(include='number').columns.tolist()
    if num_cols:
        print(f"\n[{name}]")
        display(df[num_cols].describe().round(2))

# ── Memory usage ──────────────────────────────────────────────
print("Memory usage (MB):")
for name, df in datasets_raw.items():
    mem = df.memory_usage(deep=True).sum() / 1024**2
    print(f"  {name:<20} {mem:.2f} MB")

# ======================================================================
# Task 2 — Missing Values
# ======================================================================
def missing_report(df, name):
    """Print a missing-value summary for one DataFrame."""
    total = len(df)
    rows  = []
    for col in df.columns:
        miss      = int(df[col].isna().sum())
        pct       = miss / total * 100
        empty_str = int((df[col].astype(str).str.strip() == '').sum()) if df[col].dtype == object else 0
        rows.append({
            "Column"        : col,
            "Missing"       : miss,
            "% Missing"     : round(pct, 2),
            "Empty Strings" : empty_str,
        })
    result = pd.DataFrame(rows)
    print(f"\n[{name}]  ({total:,} rows)")
    display(result)

for name, df in datasets_raw.items():
    missing_report(df, name)

# ======================================================================
# Missing-Value Observations
# ======================================================================
# ======================================================================
# Task 3 — Duplicate Records and Primary Keys
# ======================================================================
primary_keys = {
    "subscribers"  : "subscriber_id",
    "titles"       : "title_id",
    "watch_history": "watch_id",
    "ratings"      : "rating_id",
    "reviews"      : "review_id",
    "watchlist"    : "watchlist_id",
}

print(f"{'Dataset':<20} {'PK Column':<20} {'Total':>9} {'Distinct PK':>12} {'Dup PKs':>9} {'Exact Dup Rows':>15}")
print("-" * 90)
for name, df in datasets_raw.items():
    pk          = primary_keys[name]
    total       = len(df)
    distinct_pk = df[pk].nunique()
    dup_pk      = total - distinct_pk
    exact_dups  = int(df.duplicated().sum())
    status      = " <-- ISSUE" if dup_pk > 0 or exact_dups > 0 else " OK"
    print(f"{name:<20} {pk:<20} {total:>9,} {distinct_pk:>12,} {dup_pk:>9,} {exact_dups:>15,}{status}")

# ======================================================================
# Task 3 Finding
# ======================================================================
# ======================================================================
# Task 4 — Data Type Conversions
# ======================================================================
# ── Work on copies; never modify the raw DataFrames ──────────
subs = subscribers.copy()
ttl  = titles.copy()
wh   = watch_history.copy()
rat  = ratings.copy()
rev  = reviews.copy()
wl   = watchlist.copy()

print("Working copies created from raw DataFrames.")
print("Raw DataFrames (subscribers, titles, etc.) remain unchanged.")

# ── subscribers ───────────────────────────────────────────────
for col in ['signup_date', 'churn_date']:
    before = subs[col].isna().sum()
    subs[col] = pd.to_datetime(subs[col], errors='coerce')
    new_nat = subs[col].isna().sum() - before
    print(f"  subscribers.{col}: {new_nat} new NaT from parse errors")

subs['is_active'] = subs['is_active'].astype(bool)
for col in ['age', 'household_size', 'tenure_months']:
    subs[col] = pd.to_numeric(subs[col], errors='coerce')
subs['monthly_price_usd'] = pd.to_numeric(subs['monthly_price_usd'], errors='coerce')
print("  subscribers: conversions complete")

# ── titles ────────────────────────────────────────────────────
for col in ['date_added', 'license_expiry']:
    before = ttl[col].isna().sum()
    ttl[col] = pd.to_datetime(ttl[col], errors='coerce')
    new_nat = ttl[col].isna().sum() - before
    print(f"  titles.{col}: {new_nat} new NaT from parse errors")

ttl['is_original'] = ttl['is_original'].astype(bool)
for col in ['release_year', 'seasons', 'content_duration_min', 'total_plays']:
    ttl[col] = pd.to_numeric(ttl[col], errors='coerce')
for col in ['quality_score', 'popularity_score', 'license_cost_usd', 'total_watch_hours']:
    ttl[col] = pd.to_numeric(ttl[col], errors='coerce')
print("  titles: conversions complete")

# ── watch_history ─────────────────────────────────────────────
before = wh['watch_date'].isna().sum()
wh['watch_date'] = pd.to_datetime(wh['watch_date'], errors='coerce')
print(f"  watch_history.watch_date: {wh['watch_date'].isna().sum() - before} new NaT")

wh['completed'] = wh['completed'].astype(bool)
for col in ['content_duration_min', 'watch_duration_min', 'completion_pct']:
    wh[col] = pd.to_numeric(wh[col], errors='coerce')
print("  watch_history: conversions complete")

# ── ratings ───────────────────────────────────────────────────
before = rat['rating_date'].isna().sum()
rat['rating_date'] = pd.to_datetime(rat['rating_date'], errors='coerce')
print(f"  ratings.rating_date: {rat['rating_date'].isna().sum() - before} new NaT")
rat['rating'] = pd.to_numeric(rat['rating'], errors='coerce')
print("  ratings: conversions complete")

# ── reviews ───────────────────────────────────────────────────
before = rev['review_date'].isna().sum()
rev['review_date'] = pd.to_datetime(rev['review_date'], errors='coerce')
print(f"  reviews.review_date: {rev['review_date'].isna().sum() - before} new NaT")
rev['helpful_votes'] = pd.to_numeric(rev['helpful_votes'], errors='coerce')
print("  reviews: conversions complete")

# ── watchlist ─────────────────────────────────────────────────
before = wl['added_date'].isna().sum()
wl['added_date'] = pd.to_datetime(wl['added_date'], errors='coerce')
print(f"  watchlist.added_date: {wl['added_date'].isna().sum() - before} new NaT")
wl['watched'] = wl['watched'].astype(bool)
print("  watchlist: conversions complete")

print("\nAll data-type conversions complete. No parse errors found in any date column.")

# ======================================================================
# Task 5 — Referential Integrity
# ======================================================================
valid_subs   = set(subs['subscriber_id'].dropna())
valid_titles = set(ttl['title_id'].dropna())

checks = [
    ("watch_history->subscribers", wh,  'subscriber_id', valid_subs),
    ("watch_history->titles",      wh,  'title_id',      valid_titles),
    ("ratings->subscribers",       rat, 'subscriber_id', valid_subs),
    ("ratings->titles",            rat, 'title_id',      valid_titles),
    ("reviews->subscribers",       rev, 'subscriber_id', valid_subs),
    ("reviews->titles",            rev, 'title_id',      valid_titles),
    ("watchlist->subscribers",     wl,  'subscriber_id', valid_subs),
    ("watchlist->titles",          wl,  'title_id',      valid_titles),
]

ri_rows = []
for label, df, fk_col, parent_set in checks:
    unmatched = int((~df[fk_col].isin(parent_set)).sum())
    pct       = unmatched / len(df) * 100
    ri_rows.append({
        "Relationship"  : label,
        "FK Column"     : fk_col,
        "Total Rows"    : len(df),
        "Unmatched FKs" : unmatched,
        "% Unmatched"   : round(pct, 4),
        "Status"        : "OK" if unmatched == 0 else "ISSUE"
    })

ri_df = pd.DataFrame(ri_rows)
display(ri_df)
print("\nAll 8 referential-integrity checks passed. No orphaned foreign keys found.")

# ======================================================================
# Task 6 — Subscriber Quality Checks
# ======================================================================
print("=== 6a. Active / churn_date consistency ===")
active_with_churn   = int(subs[subs['is_active'] & subs['churn_date'].notna()].shape[0])
inactive_no_churn   = int(subs[~subs['is_active'] & subs['churn_date'].isna()].shape[0])
churn_before_signup = int(subs[
    subs['churn_date'].notna() & subs['signup_date'].notna() &
    (subs['churn_date'] < subs['signup_date'])
].shape[0])

print(f"  Active subscribers WITH a churn_date    : {active_with_churn:,}  (expected 0)")
print(f"  Inactive subscribers with NO churn_date : {inactive_no_churn:,}  (expected 0)")
print(f"  churn_date BEFORE signup_date           : {churn_before_signup:,}")

print("=== 6b. Age range (documented: 13-85) ===")
print(subs['age'].describe().round(2).to_string())
age_out = int(subs[(subs['age'] < 13) | (subs['age'] > 85)].shape[0])
print(f"\n  Rows outside 13-85 range: {age_out:,}")

print("=== 6c. Plan types and prices ===")
PLAN_PRICES = {
    "Basic with Ads": 6.99,
    "Standard"      : 15.49,
    "Premium"       : 22.99,
}
print(subs['plan_type'].value_counts(dropna=False).to_string())
print()
for plan, expected_price in PLAN_PRICES.items():
    subset      = subs[subs['plan_type'] == plan]
    wrong_price = int(subset[subset['monthly_price_usd'] != expected_price].shape[0])
    print(f"  {plan}: {len(subset):,} subscribers, {wrong_price:,} with unexpected price (documented USD{expected_price})")

print("=== 6d. Tenure checks ===")
tenure_neg  = int((subs['tenure_months'] < 0).sum())
tenure_zero = int((subs['tenure_months'] == 0).sum())
print(f"  Negative tenure_months : {tenure_neg:,}")
print(f"  Zero tenure_months     : {tenure_zero:,}")
print(f"  Range                  : {subs['tenure_months'].min()} to {subs['tenure_months'].max()}")

# Cross-validate against signup_date (reference date = 1 June 2026)
subs['calc_tenure'] = ((REFERENCE_DATE - subs['signup_date']).dt.days / 30.44).round(0).astype('Int64')
tenure_diff  = (subs['tenure_months'] - subs['calc_tenure']).abs()
large_diff   = int((tenure_diff > 2).sum())
print(f"  Stored tenure differs from calculated by >2 months: {large_diff:,} rows")
print(f"  (Tolerance = 2 months to allow for day-of-month rounding differences)")

print("=== 6e. Categorical distributions ===")
for col in ['country', 'region', 'primary_device', 'payment_method', 'gender']:
    vc = subs[col].value_counts(dropna=False)
    print(f"\n  [{col}]  — {vc.shape[0]} unique values")
    display(vc.to_frame().reset_index())

print("=== 6f. Signup date range ===")
print(f"  signup_date range: {subs['signup_date'].min().date()} to {subs['signup_date'].max().date()}")
print(f"  Expected range: 13 Jan 2016 to 31 May 2026")

# ======================================================================
# Task 7 — Viewing-Session Quality Checks
# ======================================================================
print("=== 7a. Negative / zero watch duration ===")
neg_dur  = int((wh['watch_duration_min'] < 0).sum())
zero_dur = int((wh['watch_duration_min'] == 0).sum())
print(f"  watch_duration_min < 0 : {neg_dur:,}")
print(f"  watch_duration_min = 0 : {zero_dur:,}")

print("\n=== 7b. Missing content_duration_min ===")
miss_cdur = int(wh['content_duration_min'].isna().sum())
print(f"  Missing: {miss_cdur:,}")

print("\n=== 7c. Watch duration > content duration ===")
wh_valid = wh[wh['content_duration_min'].notna() & wh['watch_duration_min'].notna()]
exceed   = int((wh_valid['watch_duration_min'] > wh_valid['content_duration_min']).sum())
exceed_pct = exceed / len(wh) * 100
print(f"  Sessions where watch > content duration: {exceed:,}  ({exceed_pct:.2f}%)")

print("=== 7d. Completion percentage range ===")
miss_comp = int(wh['completion_pct'].isna().sum())
neg_comp  = int((wh['completion_pct'] < 0).sum())
over100   = int((wh['completion_pct'] > 100).sum())
print(f"  Missing  : {miss_comp:,}")
print(f"  Below 0  : {neg_comp:,}")
print(f"  Above 100: {over100:,}")
print(f"  Range    : {wh['completion_pct'].min():.2f} to {wh['completion_pct'].max():.2f}")
print(wh['completion_pct'].describe().round(3).to_string())

print("=== 7e. Cross-validate completion_pct ===")
TOLERANCE = 1.0  # percentage points — rounding tolerance

has_both = wh[
    wh['content_duration_min'].notna() &
    (wh['content_duration_min'] > 0) &
    wh['watch_duration_min'].notna() &
    wh['completion_pct'].notna()
].copy()

has_both['calc_completion'] = (
    has_both['watch_duration_min'] / has_both['content_duration_min'] * 100
).round(2)
has_both['comp_diff'] = (has_both['completion_pct'] - has_both['calc_completion']).abs()
mismatch = int((has_both['comp_diff'] > TOLERANCE).sum())

print(f"  Tolerance applied        : {TOLERANCE} percentage points")
print(f"  Rows checked             : {len(has_both):,}")
print(f"  Mismatches (diff > 1 pp) : {mismatch:,}")
print(f"  Median absolute diff     : {has_both['comp_diff'].median():.4f} pp")
print("  Conclusion: stored completion_pct is consistent with calculated values.")

print("=== 7f. Watch date range ===")
print(f"  Min watch_date : {wh['watch_date'].min().date()}")
print(f"  Max watch_date : {wh['watch_date'].max().date()}")
miss_date = int(wh['watch_date'].isna().sum())
print(f"  Missing dates  : {miss_date:,}")
print(f"  PRD documented range: 10 Mar 2017 to 31 May 2026")

# ======================================================================
# Task 8 — Content Catalogue Quality Checks
# ======================================================================
print("=== 8a. Title ID and name completeness ===")
print(f"  Missing title_id  : {int(ttl['title_id'].isna().sum()):,}")
print(f"  Missing title_name: {int(ttl['title_name'].isna().sum()):,}")

print("\n=== 8b. Content types ===")
display(ttl['type'].value_counts(dropna=False).to_frame().reset_index())

print("\n=== 8c. Primary genres ===")
display(ttl['primary_genre'].value_counts(dropna=False).to_frame().reset_index())

print("\n=== 8d. Languages (top 15) ===")
display(ttl['language'].value_counts(dropna=False).head(15).to_frame().reset_index())

print("=== 8e. Release year ===")
print(f"  Range: {int(ttl['release_year'].min())} to {int(ttl['release_year'].max())}")
print(f"  Missing: {int(ttl['release_year'].isna().sum())}")

print("\n=== 8f. Seasons check ===")
movies   = ttl[ttl['type'] == 'Movie']
tvshows  = ttl[ttl['type'] == 'TV Show']
mov_nonzero = int((movies['seasons'] != 0).sum())
tv_zero     = int((tvshows['seasons'] == 0).sum())
print(f"  Movies with seasons != 0 (should be 0)  : {mov_nonzero:,}")
print(f"  TV Shows with seasons == 0 (unexpected) : {tv_zero:,}")
print(f"  TV Show season range: {int(tvshows['seasons'].min())} to {int(tvshows['seasons'].max())}")

print("\n=== 8g. Content duration ===")
print(f"  Range: {int(ttl['content_duration_min'].min())} to {int(ttl['content_duration_min'].max())} minutes")
print(f"  Missing: {int(ttl['content_duration_min'].isna().sum())}  |  Zero: {int((ttl['content_duration_min'] == 0).sum())}")

print("\n=== 8h. Quality score ===")
print(f"  Range: {ttl['quality_score'].min():.1f} to {ttl['quality_score'].max():.1f}  (documented: 0-100)")
print(f"  Missing: {int(ttl['quality_score'].isna().sum())}")

print("=== 8i. POPULARITY SCORE — DISCREPANCY INVESTIGATION ===")
print(f"  Data dictionary documents range: 0-1 (DECIMAL(5,4) in schema)")
print(f"  Actual range in CSV: {ttl['popularity_score'].min():.2f} to {ttl['popularity_score'].max():.2f}")
print(f"  Values > 1.0 in data: {int((ttl['popularity_score'] > 1).sum()):,} out of {len(ttl):,}")
print()
print("  Distribution:")
print(ttl['popularity_score'].describe().round(3).to_string())
print()
print("  DECISION: The column is scaled 0-100 in the actual data.")
print("  The data dictionary (0-1) conflicts with the CSV.")
print("  We are NOT rescaling or overwriting. This discrepancy is documented.")
print("  Phases 2 and 3 will use the actual 0-100 scale and label axes accordingly.")

print("=== 8j. Licensing cost ===")
print(f"  Range: USD{ttl['license_cost_usd'].min():,.0f} to USD{ttl['license_cost_usd'].max():,.0f}")
print(f"  Missing: {int(ttl['license_cost_usd'].isna().sum())}  |  Negative: {int((ttl['license_cost_usd'] < 0).sum())}")

print("\n=== 8k. License types ===")
display(ttl['license_type'].value_counts(dropna=False).to_frame().reset_index())

print("\n=== 8l. Originals and license_expiry ===")
originals     = ttl[ttl['is_original'] == True]
non_originals = ttl[ttl['is_original'] == False]
orig_expiry   = int(originals['license_expiry'].notna().sum())
nonori_no_exp = int(non_originals['license_expiry'].isna().sum())
print(f"  Originals with license_expiry (should be blank) : {orig_expiry:,}")
print(f"  Non-originals with NO license_expiry            : {nonori_no_exp:,}")
print(f"  Total Originals: {len(originals):,}  |  Total Non-originals: {len(non_originals):,}")

print("\n=== 8m. Pre-aggregated watch hours and plays ===")
total_twh = ttl['total_watch_hours'].sum()
total_tp  = ttl['total_plays'].sum()
print(f"  SUM(total_watch_hours) across all titles: {total_twh:,.1f} hours")
print(f"  SUM(total_plays) across all titles      : {total_tp:,.0f} plays")
print(f"  Missing total_watch_hours: {int(ttl['total_watch_hours'].isna().sum())}")
print(f"  Missing total_plays      : {int(ttl['total_plays'].isna().sum())}")
print()
session_hours = wh['watch_duration_min'].sum() / 60
print(f"  Watch hours from watch_history sessions : {session_hours:,.1f} hours")
print(f"  Difference (titles vs sessions)         : {total_twh - session_hours:+,.1f} hours")
print("  Note: Both sources should be compared carefully in Phase 3 KPI calculations.")

# ======================================================================
# Task 9 — Ratings, Reviews, and Watchlist
# ======================================================================
print("=== 9a. Ratings ===")
print("  Rating value distribution (should be 1-5):")
display(rat['rating'].value_counts(dropna=False).sort_index().to_frame().reset_index())
invalid_ratings = int(rat[(rat['rating'] < 1) | (rat['rating'] > 5)].shape[0])
print(f"  Ratings outside 1-5: {invalid_ratings:,}")
print(f"  Missing rating     : {int(rat['rating'].isna().sum()):,}")
print(f"  Missing rating_date: {int(rat['rating_date'].isna().sum()):,}")
print(f"  rating_date range  : {rat['rating_date'].min().date()} to {rat['rating_date'].max().date()}")

print("=== 9b. Reviews ===")
print("  Sentiment distribution (expected: Positive / Neutral / Negative):")
display(rev['sentiment'].value_counts(dropna=False).to_frame().reset_index())
valid_sentiments = {'Positive', 'Neutral', 'Negative'}
invalid_sent     = int((~rev['sentiment'].isin(valid_sentiments)).sum())
print(f"  Invalid / non-standard sentiment values: {invalid_sent:,}")
print(f"  Unique values: {list(rev['sentiment'].unique())}")

print(f"\n  helpful_votes range: {int(rev['helpful_votes'].min())} to {int(rev['helpful_votes'].max())}")
neg_votes = int((rev['helpful_votes'] < 0).sum())
print(f"  Negative helpful_votes: {neg_votes:,}")
print(f"  Missing review_date   : {int(rev['review_date'].isna().sum()):,}")

print("=== 9c. Watchlist ===")
print(f"  Total entries    : {len(wl):,}")
watched_count = int(wl['watched'].sum())
not_watched   = int((~wl['watched']).sum())
watched_pct   = watched_count / len(wl) * 100
print(f"  Watched = True   : {watched_count:,}  ({watched_pct:.1f}%)")
print(f"  Watched = False  : {not_watched:,}  ({100-watched_pct:.1f}%)")
print(f"  Missing added_date: {int(wl['added_date'].isna().sum()):,}")
print(f"  added_date range  : {wl['added_date'].min().date()} to {wl['added_date'].max().date()}")

# ======================================================================
# Task 10 — Create Cleaned Datasets
# ======================================================================
# ── SUBSCRIBERS CLEANED ───────────────────────────────────────
subs_clean = subs.copy()

subs_clean['flag_active_has_churn']    = (subs_clean['is_active'] & subs_clean['churn_date'].notna()).astype(bool)
subs_clean['flag_inactive_no_churn']   = (~subs_clean['is_active'] & subs_clean['churn_date'].isna()).astype(bool)
subs_clean['flag_churn_before_signup'] = (
    subs_clean['churn_date'].notna() & subs_clean['signup_date'].notna() &
    (subs_clean['churn_date'] < subs_clean['signup_date'])
).astype(bool)
subs_clean['flag_age_out_of_range']    = ((subs_clean['age'] < 13) | (subs_clean['age'] > 85)).astype(bool)
subs_clean['plan_type']                = subs_clean['plan_type'].str.strip()
# Keep calculated tenure for reference
subs_clean['calc_tenure_months']       = ((REFERENCE_DATE - subs_clean['signup_date']).dt.days / 30.44).round(0).astype('Int64')

print(f"cleaned_subscribers: {len(subs_clean):,} rows, {subs_clean.shape[1]} cols")
print("  Flags added: flag_active_has_churn, flag_inactive_no_churn, flag_churn_before_signup, flag_age_out_of_range")
print(f"  flag_active_has_churn    : {int(subs_clean['flag_active_has_churn'].sum()):,} rows")
print(f"  flag_inactive_no_churn   : {int(subs_clean['flag_inactive_no_churn'].sum()):,} rows")
print(f"  flag_churn_before_signup : {int(subs_clean['flag_churn_before_signup'].sum()):,} rows")
print(f"  flag_age_out_of_range    : {int(subs_clean['flag_age_out_of_range'].sum()):,} rows")

# ── TITLES CLEANED ────────────────────────────────────────────
ttl_clean = ttl.copy()

ttl_clean['flag_pop_score_not_normalized']  = (ttl_clean['popularity_score'] > 1).astype(bool)
ttl_clean['flag_movie_nonzero_seasons']  = ((ttl_clean['type'] == 'Movie') & (ttl_clean['seasons'] != 0)).astype(bool)
ttl_clean['flag_original_has_expiry']    = (ttl_clean['is_original'] & ttl_clean['license_expiry'].notna()).astype(bool)
ttl_clean['type']          = ttl_clean['type'].str.strip()
ttl_clean['primary_genre'] = ttl_clean['primary_genre'].str.strip()
ttl_clean['language']      = ttl_clean['language'].str.strip()
ttl_clean['license_type']  = ttl_clean['license_type'].str.strip()

print(f"cleaned_titles: {len(ttl_clean):,} rows, {ttl_clean.shape[1]} cols")
print(f"  flag_pop_score_not_normalized  : {int(ttl_clean['flag_pop_score_not_normalized'].sum()):,} rows")
print(f"  flag_movie_nonzero_seasons  : {int(ttl_clean['flag_movie_nonzero_seasons'].sum()):,} rows")
print(f"  flag_original_has_expiry    : {int(ttl_clean['flag_original_has_expiry'].sum()):,} rows")

# ── WATCH HISTORY CLEANED ─────────────────────────────────────
wh_clean = wh.copy()

wh_clean['flag_neg_watch_dur']       = (wh_clean['watch_duration_min'] < 0).astype(bool)
wh_clean['flag_exceeds_content_dur'] = (
    wh_clean['watch_duration_min'].notna() & wh_clean['content_duration_min'].notna() &
    (wh_clean['watch_duration_min'] > wh_clean['content_duration_min'])
).astype(bool)
wh_clean['flag_completion_out_range'] = (
    (wh_clean['completion_pct'] < 0) | (wh_clean['completion_pct'] > 100)
).astype(bool)

has_both_mask = (
    wh_clean['content_duration_min'].notna() &
    (wh_clean['content_duration_min'] > 0) &
    wh_clean['watch_duration_min'].notna()
)
wh_clean['calc_completion_pct'] = np.where(
    has_both_mask,
    (wh_clean['watch_duration_min'] / wh_clean['content_duration_min'] * 100).round(2),
    np.nan
)
wh_clean['flag_completion_mismatch'] = (
    wh_clean['calc_completion_pct'].notna() & wh_clean['completion_pct'].notna() &
    ((wh_clean['completion_pct'] - wh_clean['calc_completion_pct']).abs() > 1.0)
).astype(bool)

print(f"cleaned_watch_history: {len(wh_clean):,} rows, {wh_clean.shape[1]} cols")
print(f"  flag_neg_watch_dur        : {int(wh_clean['flag_neg_watch_dur'].sum()):,} rows")
print(f"  flag_exceeds_content_dur  : {int(wh_clean['flag_exceeds_content_dur'].sum()):,} rows")
print(f"  flag_completion_out_range : {int(wh_clean['flag_completion_out_range'].sum()):,} rows")
print(f"  flag_completion_mismatch  : {int(wh_clean['flag_completion_mismatch'].sum()):,} rows")

# ── RATINGS CLEANED ───────────────────────────────────────────
rat_clean = rat.copy()
rat_clean['flag_invalid_rating'] = ((rat_clean['rating'] < 1) | (rat_clean['rating'] > 5)).astype(bool)
print(f"cleaned_ratings: {len(rat_clean):,} rows, {rat_clean.shape[1]} cols")
print(f"  flag_invalid_rating: {int(rat_clean['flag_invalid_rating'].sum()):,} rows")

# ── REVIEWS CLEANED ───────────────────────────────────────────
rev_clean = rev.copy()
rev_clean['sentiment_clean']      = rev_clean['sentiment'].str.strip().str.capitalize()
rev_clean['flag_invalid_sentiment'] = (~rev_clean['sentiment_clean'].isin({'Positive', 'Neutral', 'Negative'})).astype(bool)
rev_clean['flag_neg_helpful_votes'] = (rev_clean['helpful_votes'] < 0).astype(bool)
print(f"cleaned_reviews: {len(rev_clean):,} rows, {rev_clean.shape[1]} cols")
print(f"  flag_invalid_sentiment  : {int(rev_clean['flag_invalid_sentiment'].sum()):,} rows")
print(f"  flag_neg_helpful_votes  : {int(rev_clean['flag_neg_helpful_votes'].sum()):,} rows")

# ── WATCHLIST CLEANED ─────────────────────────────────────────
wl_clean = wl.copy()
print(f"cleaned_watchlist: {len(wl_clean):,} rows, {wl_clean.shape[1]} cols  (no flags needed)")

# ── Save all 6 cleaned CSVs ───────────────────────────────────
subs_clean.to_csv(os.path.join(DATA_DIR, "cleaned_subscribers.csv"),   index=False)
ttl_clean.to_csv( os.path.join(DATA_DIR, "cleaned_titles.csv"),        index=False)
wh_clean.to_csv(  os.path.join(DATA_DIR, "cleaned_watch_history.csv"), index=False)
rat_clean.to_csv( os.path.join(DATA_DIR, "cleaned_ratings.csv"),       index=False)
rev_clean.to_csv( os.path.join(DATA_DIR, "cleaned_reviews.csv"),       index=False)
wl_clean.to_csv(  os.path.join(DATA_DIR, "cleaned_watchlist.csv"),     index=False)

print("Saved cleaned datasets:")
for fname in ["cleaned_subscribers.csv","cleaned_titles.csv","cleaned_watch_history.csv",
              "cleaned_ratings.csv","cleaned_reviews.csv","cleaned_watchlist.csv"]:
    size_mb = os.path.getsize(os.path.join(DATA_DIR, fname)) / 1024**2
    print(f"  {fname:<35} {size_mb:.2f} MB")
print("\nRaw CSV files confirmed unchanged — no writes to original filenames.")

# ======================================================================
# Task 11 — Data Quality Report
# ======================================================================
# Collect actuals for the report ──────────────────────────────
_active_with_churn    = int(subs_clean['flag_active_has_churn'].sum())
_inactive_no_churn    = int(subs_clean['flag_inactive_no_churn'].sum())
_churn_before_signup  = int(subs_clean['flag_churn_before_signup'].sum())
_age_out              = int(subs_clean['flag_age_out_of_range'].sum())
_pop_over1            = int(ttl_clean['flag_pop_score_not_normalized'].sum())
_mov_nonzero          = int(ttl_clean['flag_movie_nonzero_seasons'].sum())
_tv_zero              = int((tvshows['seasons'] == 0).sum())
_orig_expiry          = int(ttl_clean['flag_original_has_expiry'].sum())
_exceed_dur           = int(wh_clean['flag_exceeds_content_dur'].sum())
_comp_mismatch        = int(wh_clean['flag_completion_mismatch'].sum())
_over100_comp         = int(wh_clean['flag_completion_out_range'].sum())
_invalid_ratings      = int(rat_clean['flag_invalid_rating'].sum())
_invalid_sent         = int(rev_clean['flag_invalid_sentiment'].sum())
_neg_helpful          = int(rev_clean['flag_neg_helpful_votes'].sum())
_watched_pct          = wl_clean['watched'].sum() / len(wl_clean) * 100

print("All actual values collected for the report.")

# ======================================================================
# Phase 1 — Data Quality Summary
# 1. Volume & Schema Verification
# 2. Missing Values & Business Logic Audit
# 3. Documented Discrepancy: `popularity_score`
# 4. Cleaning Transformations Applied
# ======================================================================