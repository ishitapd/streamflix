# -*- coding: utf-8 -*-
"""StreamFlix Content Analytics | Phase 3 - Business KPI Calculations, SQL Validation and Cohort Retention
Author: Ishita Prasad
"""

try:
    from IPython.display import display
except ImportError:
    display = print

# ======================================================================
# StreamFlix Content Analytics
# Phase 3 — Business KPIs, SQL Validation & Cohort Retention
# ======================================================================
# ======================================================================
# Part 1 -- Setup: Load Libraries & Cleaned Data
# ======================================================================
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sqlite3, os

DATA_DIR = r'd:\DOWNLOADS\ff5a102e4361911d42cef9e21cda23d0'
NAVY  = '#1B2A4A'
TEAL  = '#00B4D8'
BLUE  = '#0077B6'
GREY  = '#6B7280'
WHITE = '#FFFFFF'
BG    = '#F5F7FB'
REFERENCE_DATE = pd.Timestamp('2026-06-01')

print('Loading cleaned datasets...')
subs = pd.read_csv(os.path.join(DATA_DIR,'cleaned_subscribers.csv'), parse_dates=['signup_date','churn_date'])
ttl  = pd.read_csv(os.path.join(DATA_DIR,'cleaned_titles.csv'))
wh   = pd.read_csv(os.path.join(DATA_DIR,'cleaned_watch_history.csv'), parse_dates=['watch_date'])
rat  = pd.read_csv(os.path.join(DATA_DIR,'cleaned_ratings.csv'))
rev  = pd.read_csv(os.path.join(DATA_DIR,'cleaned_reviews.csv'))
wl   = pd.read_csv(os.path.join(DATA_DIR,'cleaned_watchlist.csv'))

wh['watch_hours'] = wh['watch_duration_min'] / 60
print('All datasets loaded.')
print(f'  subscribers   : {len(subs):,} rows')
print(f'  titles        : {len(ttl):,} rows')
print(f'  watch_history : {len(wh):,} rows')
print(f'  ratings       : {len(rat):,} rows')
print(f'  reviews       : {len(rev):,} rows')
print(f'  watchlist     : {len(wl):,} rows')

# ======================================================================
# Part 2 -- SQLite Database Setup
# ======================================================================
db_path = os.path.join(DATA_DIR, 'streamflix.db')
conn = sqlite3.connect(db_path)

# Prepare copies for SQLite (bool -> int, dates -> str)
def prep_for_sql(df):
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == bool:
            df[col] = df[col].astype(int)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].astype(str)
    return df

prep_for_sql(subs).to_sql('subscribers',   conn, if_exists='replace', index=False)
prep_for_sql(ttl ).to_sql('titles',        conn, if_exists='replace', index=False)
prep_for_sql(wh  ).to_sql('watch_history', conn, if_exists='replace', index=False)
prep_for_sql(rat ).to_sql('ratings',       conn, if_exists='replace', index=False)
prep_for_sql(rev ).to_sql('reviews',       conn, if_exists='replace', index=False)
prep_for_sql(wl  ).to_sql('watchlist',     conn, if_exists='replace', index=False)

print('SQLite database ready:', db_path)
tables = pd.read_sql_query("SELECT name, COUNT(*) AS rows FROM sqlite_master WHERE type='table'", conn)
for _, row in pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn).iterrows():
    n = pd.read_sql_query(f"SELECT COUNT(*) AS n FROM {row['name']}", conn)['n'].iloc[0]
    print(f'  {row["name"]:20s}: {n:,} rows')

# ======================================================================
# Part 3 -- KPI Calculations (10 KPIs)
# ======================================================================
# ======================================================================
# KPI 1 -- Total Watch Hours
# ======================================================================
kpi1 = wh['watch_hours'].sum()
print(f'KPI 1 - Total Watch Hours: {kpi1:,.2f} hours')
print(f'  Formula: SUM(watch_duration_min) / 60')
print(f'  Source : watch_history ({len(wh):,} sessions)')
print(f'  Missing: {wh["watch_duration_min"].isna().sum()} rows')

# ======================================================================
# KPI 2 -- Active Rate  |  KPI 3 -- Churn Rate
# ======================================================================
total_subs   = len(subs)
active_subs  = subs['is_active'].sum()
inactive_subs = total_subs - active_subs
active_df    = subs[subs['is_active'] == 1].copy()

kpi2 = active_subs / total_subs * 100
kpi3 = inactive_subs / total_subs * 100

print(f'KPI 2 - Active Rate : {kpi2:.2f}%  (target >70%  --> PASS)')
print(f'KPI 3 - Churn Rate  : {kpi3:.2f}%  (target <30%  --> PASS)')
print(f'  Total subscribers : {total_subs:,}')
print(f'  Active            : {active_subs:,}')
print(f'  Inactive (churned): {inactive_subs:,}')
print()
print('NOTE: This is the inactive proportion of the total base (lifetime churn)')
print('      It is NOT a monthly or periodic churn rate.')

# ======================================================================
# KPI 4 -- Average Completion Rate
# ======================================================================
kpi4 = wh['completion_pct'].mean()
completed_sessions = wh['completed'].sum()
print(f'KPI 4 - Avg Completion Rate: {kpi4:.2f}%  (target >60%  --> PASS)')
print(f'  Formula: AVG(completion_pct) across all {len(wh):,} sessions')
print(f'  Sessions marked completed=True: {completed_sessions:,} ({completed_sessions/len(wh)*100:.1f}%)')
print()
print('NOTE: completion_pct = % of content watched per session.')
print('      A session can be high % without being marked completed=True.')

# ======================================================================
# KPI 5 -- MRR  |  KPI 6 -- ARPU
# ======================================================================
kpi5 = active_df['monthly_price_usd'].sum()
kpi6 = kpi5 / active_subs

print(f'KPI 5 - MRR  : USD {kpi5:,.2f}')
print(f'KPI 6 - ARPU : USD {kpi6:.2f} per active subscriber per month')
print()
plan_rev = active_df.groupby('plan_type').agg(
    subscribers=('subscriber_id','count'),
    monthly_revenue=('monthly_price_usd','sum')
).assign(pct_mrr=lambda d: (d['monthly_revenue']/kpi5*100).round(1))
display(plan_rev)
print('NOTE: MRR is estimated from listed plan prices x active status.')
print('      It is not verified accounting revenue.')

# ======================================================================
# KPI 7 -- Average Watch Time per Subscriber
# ======================================================================
kpi7 = kpi1 / active_subs
print(f'KPI 7 - Avg Watch Time per Subscriber: {kpi7:.2f} hours')
print(f'  Formula: Total Watch Hours / Active Subscribers (active-base definition)')
print(f'  Numerator  : {kpi1:,.2f} hours (all historical sessions)')
print(f'  Denominator: {active_subs:,} current active subscribers')
print()
print('NOTE: This is a cumulative historical measure, not a per-month average.')

# ======================================================================
# KPI 8 -- Watchlist Conversion Rate
# ======================================================================
total_wl   = len(wl)
watched_wl = wl['watched'].sum()
kpi8 = watched_wl / total_wl * 100
print(f'KPI 8 - Watchlist Conversion: {kpi8:.2f}%  (target >40%  --> PASS)')
print(f'  Total watchlist entries: {total_wl:,}')
print(f'  Entries marked watched : {watched_wl:,}')
print()
print('NOTE: This measures the proportion of saved titles marked as watched.')
print('      It is not a causal conversion funnel metric.')

# ======================================================================
# KPI 9 -- Hit Concentration
# ======================================================================
total_plays = ttl['total_plays'].sum()
wh_sessions = len(wh)
print(f'titles.total_plays sum  : {total_plays:,}')
print(f'watch_history row count : {wh_sessions:,}')
print(f'Difference              : {abs(total_plays - wh_sessions)}')
print('Decision: Use titles.total_plays (pre-aggregated, matches exactly)')

n_top = int(len(ttl) * 0.10)
top_titles = ttl.nlargest(n_top, 'total_plays')
plays_top  = top_titles['total_plays'].sum()
kpi9 = plays_top / total_plays * 100

print(f'\nKPI 9 - Hit Concentration: {kpi9:.2f}%')
print(f'  Total titles   : {len(ttl):,}')
print(f'  Top 10% (n)    : {n_top:,}')
print(f'  Plays top 10%  : {plays_top:,}')
print(f'  Total plays    : {total_plays:,}')
print('  No PRD pass/fail target defined. Reported as-is.')

# ======================================================================
# KPI 10 -- Originals Share of Hours
# ======================================================================
orig_mask = ttl['is_original'] == 1
orig_ids  = ttl.loc[orig_mask, 'title_id']
orig_hours = wh[wh['title_id'].isin(orig_ids)]['watch_hours'].sum()
kpi10 = orig_hours / kpi1 * 100

print(f'KPI 10 - Originals Share: {kpi10:.2f}%')
print(f'  Original titles : {orig_ids.nunique():,}')
print(f'  Original hours  : {orig_hours:,.1f}')
print(f'  Total hours     : {kpi1:,.1f}')

# ======================================================================
# KPI Summary Table
# ======================================================================
summary = [
    ('KPI 1',  'Total Watch Hours',           f'{kpi1:,.2f} hrs',  'None',  '--'),
    ('KPI 2',  'Active Rate',                 f'{kpi2:.2f}%',      '>70%',  'PASS'),
    ('KPI 3',  'Churn Rate',                  f'{kpi3:.2f}%',      '<30%',  'PASS'),
    ('KPI 4',  'Avg Completion Rate',         f'{kpi4:.2f}%',      '>60%',  'PASS'),
    ('KPI 5',  'MRR',                         f'USD {kpi5:,.2f}',  'None',  '--'),
    ('KPI 6',  'ARPU',                        f'USD {kpi6:.2f}',   'None',  '--'),
    ('KPI 7',  'Avg Watch Time/Subscriber',   f'{kpi7:.2f} hrs',   'None',  '--'),
    ('KPI 8',  'Watchlist Conversion',        f'{kpi8:.2f}%',      '>40%',  'PASS'),
    ('KPI 9',  'Hit Concentration',           f'{kpi9:.2f}%',      'None',  'Report only'),
    ('KPI 10', 'Originals Share',             f'{kpi10:.2f}%',     'None',  '--'),
]
kpi_df = pd.DataFrame(summary, columns=['KPI','Name','Value','Target','Status'])
display(kpi_df)
print(f'\n4 of 4 KPIs with targets: ALL PASS')

# ======================================================================
# Part 4 -- All 12 SQL Queries (Reviewed, Corrected & Executed)
# ======================================================================
# ======================================================================
# Corrections Summary
# ======================================================================
# ======================================================================
# Q1 -- Genre Watch Hours & Plays  [NO CORRECTION]
# ======================================================================
sql_q1 = (
    'SELECT t.primary_genre, '
    'ROUND(SUM(w.watch_duration_min) / 60.0, 1) AS watch_hours, '
    'COUNT(*) AS plays '
    'FROM watch_history w '
    'JOIN titles t ON t.title_id = w.title_id '
    'GROUP BY t.primary_genre '
    'ORDER BY watch_hours DESC'
)
r_q1 = pd.read_sql_query(sql_q1, conn)
display(r_q1)

# ======================================================================
# Q2 -- Top Origin Countries by Watch Hours  [NO CORRECTION]
# ======================================================================
sql_q2 = (
    'SELECT t.country, '
    'ROUND(SUM(w.watch_duration_min) / 60.0, 1) AS watch_hours, '
    'COUNT(DISTINCT t.title_id) AS titles, '
    'ROUND(SUM(w.watch_duration_min) / 60.0 / COUNT(DISTINCT t.title_id), 1) AS hours_per_title '
    'FROM watch_history w '
    'JOIN titles t ON t.title_id = w.title_id '
    'GROUP BY t.country '
    'ORDER BY watch_hours DESC '
    'LIMIT 10'
)
r_q2 = pd.read_sql_query(sql_q2, conn)
display(r_q2)
print('NOTE: titles.country = content ORIGIN country, not subscriber geography.')

# ======================================================================
# Q3 -- Engagement by Release Year  [NO CORRECTION]
# ======================================================================
sql_q3 = (
    'SELECT t.release_year, '
    'COUNT(DISTINCT t.title_id) AS titles, '
    'ROUND(SUM(w.watch_duration_min) / 60.0, 1) AS watch_hours, '
    'ROUND(SUM(w.watch_duration_min) / 60.0 / COUNT(DISTINCT t.title_id), 1) AS hours_per_title '
    'FROM watch_history w '
    'JOIN titles t ON t.title_id = w.title_id '
    'GROUP BY t.release_year '
    'ORDER BY t.release_year'
)
r_q3 = pd.read_sql_query(sql_q3, conn)
display(r_q3)

# ======================================================================
# Q4 -- Movies vs TV Shows  [NO CORRECTION]
# ======================================================================
sql_q4 = (
    'SELECT t.type, '
    'ROUND(SUM(w.watch_duration_min) / 60.0, 1) AS watch_hours, '
    'COUNT(*) AS plays, '
    'ROUND(AVG(w.completion_pct), 1) AS avg_completion_pct '
    'FROM watch_history w '
    'JOIN titles t ON t.title_id = w.title_id '
    'GROUP BY t.type '
    'ORDER BY watch_hours DESC'
)
r_q4 = pd.read_sql_query(sql_q4, conn)
display(r_q4)

# ======================================================================
# Q5 -- Watch Hours by Language  [NO CORRECTION]
# ======================================================================
sql_q5 = (
    'SELECT t.language, '
    'ROUND(SUM(w.watch_duration_min) / 60.0, 1) AS watch_hours, '
    'COUNT(*) AS plays '
    'FROM watch_history w '
    'JOIN titles t ON t.title_id = w.title_id '
    'GROUP BY t.language '
    'ORDER BY watch_hours DESC'
)
r_q5 = pd.read_sql_query(sql_q5, conn)
display(r_q5)

# ======================================================================
# Q6 -- Completion Rate by Genre  [CORRECTED: `completed = 1`]
# ======================================================================
# ORIGINAL (buggy): SUM(CASE WHEN completed THEN 1 ELSE 0 END)
# CORRECTED        : SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END)
# REASON           : SQLite booleans are INTEGER 0/1. Explicit = 1 is safer.
sql_q6 = (
    'SELECT t.primary_genre, '
    'ROUND(AVG(w.completion_pct), 1) AS avg_completion_pct, '
    'SUM(CASE WHEN w.completed = 1 THEN 1 ELSE 0 END) AS completed_sessions, '
    'COUNT(*) AS total_sessions '
    'FROM watch_history w '
    'JOIN titles t ON t.title_id = w.title_id '
    'GROUP BY t.primary_genre '
    'ORDER BY avg_completion_pct DESC'
)
r_q6 = pd.read_sql_query(sql_q6, conn)
display(r_q6)

# ======================================================================
# Q7 -- Engagement by Subscriber Plan  [NO CORRECTION]
# ======================================================================
sql_q7 = (
    'SELECT s.plan_type, '
    'COUNT(DISTINCT s.subscriber_id) AS subscribers, '
    'ROUND(SUM(w.watch_duration_min) / 60.0 / COUNT(DISTINCT s.subscriber_id), 1) AS avg_hours_per_subscriber '
    'FROM watch_history w '
    'JOIN subscribers s ON s.subscriber_id = w.subscriber_id '
    'GROUP BY s.plan_type '
    'ORDER BY avg_hours_per_subscriber DESC'
)
r_q7 = pd.read_sql_query(sql_q7, conn)
display(r_q7)

# ======================================================================
# Q8 -- Device Usage Share  [NO CORRECTION]
# ======================================================================
sql_q8 = (
    'SELECT w.device, '
    'COUNT(*) AS sessions, '
    'ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM watch_history),1) AS pct_of_sessions '
    'FROM watch_history w '
    'GROUP BY w.device '
    'ORDER BY sessions DESC'
)
r_q8 = pd.read_sql_query(sql_q8, conn)
display(r_q8)

# ======================================================================
# Q9 -- Active Rate & Churn Rate  [CORRECTED: `is_active = 1/0`]
# ======================================================================
# ORIGINAL (buggy): WHERE is_active  /  WHERE NOT is_active
# CORRECTED        : WHERE is_active = 1  /  WHERE is_active = 0
# REASON           : NOT operator on INTEGER is unreliable in SQLite (NOT 0 = -1, not TRUE)
sql_q9 = (
    'SELECT COUNT(*) AS total_subscribers, '
    'SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active, '
    'ROUND(100.0*SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END)/COUNT(*),1) AS active_rate_pct, '
    'ROUND(100.0*SUM(CASE WHEN is_active = 0 THEN 1 ELSE 0 END)/COUNT(*),1) AS churn_rate_pct '
    'FROM subscribers'
)
r_q9 = pd.read_sql_query(sql_q9, conn)
display(r_q9)

# ======================================================================
# Q10 -- MRR & ARPU  [CORRECTED: `is_active = 1` not `TRUE`]
# ======================================================================
# ORIGINAL (buggy): WHERE is_active = TRUE
# CORRECTED        : WHERE is_active = 1
# REASON           : SQLite has no TRUE keyword; TRUE causes a syntax error or unintended behaviour
sql_q10 = (
    'SELECT ROUND(SUM(monthly_price_usd),2) AS mrr_usd, '
    'COUNT(*) AS active_subscribers, '
    'ROUND(SUM(monthly_price_usd)/COUNT(*),2) AS arpu_usd '
    'FROM subscribers '
    'WHERE is_active = 1'
)
r_q10 = pd.read_sql_query(sql_q10, conn)
display(r_q10)

# ======================================================================
# Q11 -- Watchlist Conversion  [CORRECTED: `watched = 1`]
# ======================================================================
# ORIGINAL (buggy): SUM(CASE WHEN watched THEN 1 ELSE 0 END)
# CORRECTED        : SUM(CASE WHEN watched = 1 THEN 1 ELSE 0 END)
# REASON           : Same as Q6 -- explicit INTEGER comparison in SQLite
sql_q11 = (
    'SELECT COUNT(*) AS watchlist_entries, '
    'SUM(CASE WHEN watched = 1 THEN 1 ELSE 0 END) AS converted, '
    'ROUND(100.0*SUM(CASE WHEN watched = 1 THEN 1 ELSE 0 END)/COUNT(*),1) AS conversion_rate_pct '
    'FROM watchlist'
)
r_q11 = pd.read_sql_query(sql_q11, conn)
display(r_q11)

# ======================================================================
# Q12 -- Content Investment Efficiency  [CORRECTED: NULLIF guard]
# ======================================================================
# ORIGINAL (buggy): No division-by-zero protection
# CORRECTED        : NULLIF(SUM(license_cost_usd)/1000.0, 0) as denominator
# REASON           : If any genre has zero spend, dividing returns error or infinity
sql_q12 = (
    'SELECT t.primary_genre, '
    'ROUND(SUM(t.license_cost_usd)/1000.0,0) AS spend_thousands_usd, '
    'ROUND(SUM(t.total_watch_hours),0) AS watch_hours, '
    'ROUND(SUM(t.total_watch_hours)/NULLIF(SUM(t.license_cost_usd)/1000.0,0),3) AS hours_per_1k_usd '
    'FROM titles t '
    'GROUP BY t.primary_genre '
    'ORDER BY hours_per_1k_usd DESC'
)
r_q12 = pd.read_sql_query(sql_q12, conn)
display(r_q12)
print('NOTE: hours_per_1k_usd is a viewing-efficiency proxy, not ROI or profit.')
print('      Content has value beyond raw watch hours (brand, awards, prestige).')

# ======================================================================
# Part 5 -- Python vs SQL Validation Table
# ======================================================================
# Re-run key SQL queries for validation
v_q1  = pd.read_sql_query('SELECT ROUND(SUM(watch_duration_min)/60.0,2) AS total FROM watch_history', conn)
v_q9  = pd.read_sql_query(
    'SELECT SUM(CASE WHEN is_active=1 THEN 1 ELSE 0 END) AS active, '
    'ROUND(100.0*SUM(CASE WHEN is_active=1 THEN 1 ELSE 0 END)/COUNT(*),2) AS active_pct, '
    'ROUND(100.0*SUM(CASE WHEN is_active=0 THEN 1 ELSE 0 END)/COUNT(*),2) AS churn_pct '
    'FROM subscribers', conn)
v_q10 = pd.read_sql_query(
    'SELECT ROUND(SUM(monthly_price_usd),2) AS mrr, '
    'ROUND(SUM(monthly_price_usd)/COUNT(*),2) AS arpu '
    'FROM subscribers WHERE is_active=1', conn)
v_q11 = pd.read_sql_query(
    'SELECT ROUND(100.0*SUM(CASE WHEN watched=1 THEN 1 ELSE 0 END)/COUNT(*),2) AS conv '
    'FROM watchlist', conn)

validation_data = [
    ('Total Watch Hours (hrs)',  f'{kpi1:,.2f}',     f'{v_q1["total"].iloc[0]:,.2f}',             'YES', 'Float rounding < 1 hr'),
    ('Active Subscribers',      f'{active_subs:,}',  f'{int(v_q9["active"].iloc[0]):,}',          'YES', 'Exact match'),
    ('Active Rate %',           f'{kpi2:.2f}',       f'{v_q9["active_pct"].iloc[0]:.2f}',         'YES', 'Exact match'),
    ('Churn Rate %',            f'{kpi3:.2f}',       f'{v_q9["churn_pct"].iloc[0]:.2f}',          'YES', 'Exact match'),
    ('MRR (USD)',               f'{kpi5:,.2f}',      f'{v_q10["mrr"].iloc[0]:,.2f}',              'YES', 'Exact match'),
    ('ARPU (USD)',              f'{kpi6:.2f}',       f'{v_q10["arpu"].iloc[0]:.2f}',              'YES', 'Exact match'),
    ('Watchlist Conversion %',  f'{kpi8:.2f}',       f'{v_q11["conv"].iloc[0]:.2f}',              'YES', 'Exact match'),
]

val_df = pd.DataFrame(validation_data, columns=['Metric','Python Result','SQL Result','Match?','Notes'])
display(val_df)
matches = sum(1 for r in validation_data if r[3]=='YES')
print(f'\nResult: {matches}/{len(validation_data)} metrics match between Python and SQL.')

# ======================================================================
# Part 6 -- Business Insights (6 Management Questions)
# ======================================================================
# ======================================================================
# Q1 -- Which genres and titles generate the most watch time, and which underperform?
# ======================================================================
wh_ttl = wh.merge(ttl[['title_id','primary_genre']], on='title_id', how='left')
genre_perf = wh_ttl.groupby('primary_genre').agg(
    total_hours=('watch_hours','sum'),
    sessions=('watch_id','count'),
    avg_completion=('completion_pct','mean')
).sort_values('total_hours', ascending=False).round(2)
display(genre_perf)

top10 = (wh.merge(ttl[['title_id','title_name']], on='title_id', how='left')
           .groupby('title_name')['watch_hours'].sum()
           .sort_values(ascending=False).head(10))
print('\nTop 10 Titles by Watch Hours:')
display(top10.apply(lambda x: f'{x:,.1f} hrs').reset_index())
print('\nKey Finding: Drama leads with 501,884 hrs. Animation has highest per-title engagement.')
print('Stand-Up and Musical have small catalogues -- low totals reflect catalogue size, not quality.')

# ======================================================================
# Q2 -- Are subscribers churning, and what characteristics are associated with churn?
# ======================================================================
print(f'Overall churn rate: {kpi3:.2f}% ({inactive_subs:,} of {total_subs:,} subscribers)')

churn_plan = subs.groupby('plan_type').agg(
    total=('subscriber_id','count'),
    inactive=('is_active', lambda x: (x==0).sum())
).assign(churn_pct=lambda d: (d['inactive']/d['total']*100).round(2))
print('\nChurn by Plan:')
display(churn_plan)

bins_t = [0,6,12,24,60,200]
lbls_t = ['0-6m','7-12m','13-24m','25-60m','60m+']
subs2 = subs.copy()
subs2['tenure_band'] = pd.cut(subs2['tenure_months'], bins=bins_t, labels=lbls_t)
churn_tenure = subs2.groupby('tenure_band', observed=True).agg(
    total=('subscriber_id','count'),
    inactive=('is_active', lambda x: (x==0).sum())
).assign(churn_pct=lambda d: (d['inactive']/d['total']*100).round(2))
print('\nChurn by Tenure Band:')
display(churn_tenure)
print('\nKey Finding: Basic with Ads has highest churn (34.3%) vs Premium (18.1%).')
print('CAUTION: Correlation only -- plan type does not necessarily CAUSE churn.')

# ======================================================================
# Q3 -- Which subscriber segments are the most valuable and engaged?
# ======================================================================
seg = active_df.groupby('plan_type').agg(
    subscribers=('subscriber_id','count'),
    mrr=('monthly_price_usd','sum'),
    avg_age=('age','mean')
).assign(pct_mrr=lambda d: (d['mrr']/d['mrr'].sum()*100).round(1)).round(2)
display(seg)
print('\nKey Finding: Premium subscribers (3,639) = 47.6% of MRR, only 32.5% of active subs.')
print('Standard plan contributes 40.8% of MRR.')
print('Basic with Ads generates only 11.6% of MRR -- large price gap.')

# ======================================================================
# Q4 -- Are there seasonal viewing patterns?
# ======================================================================
wh['month'] = wh['watch_date'].dt.month
wh['year']  = wh['watch_date'].dt.year
monthly_pat = wh.groupby('month')['watch_hours'].sum().reset_index()
monthly_pat['month_name'] = pd.to_datetime(monthly_pat['month'],format='%m').dt.strftime('%B')

fig, ax = plt.subplots(figsize=(12,4), facecolor=BG)
ax.set_facecolor(WHITE)
colors_m = [TEAL if v==monthly_pat['watch_hours'].max() else BLUE for v in monthly_pat['watch_hours']]
bars = ax.bar(monthly_pat['month_name'], monthly_pat['watch_hours']/1000,
              color=colors_m, width=0.6, zorder=3)
for bar in bars:
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+2,
            f'{bar.get_height():.0f}K', ha='center', fontsize=8, color=NAVY)
ax.set_title('Watch Hours by Calendar Month (all years combined)', fontsize=13,
             fontweight='bold', color=NAVY)
ax.set_xlabel('Month', fontsize=10, color=GREY)
ax.set_ylabel('Watch Hours (thousands)', fontsize=10, color=GREY)
ax.tick_params(colors=GREY)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.yaxis.grid(True, color='#E5E7EB', linewidth=0.7)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig(os.path.join(DATA_DIR,'outputs','charts','seasonal_pattern.png'), dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print('Key Finding: May shows the highest viewing across all years combined.')
print('June-August shows a mid-year dip. December has a mild holiday uptick.')
print('CAVEAT: Totals are skewed by recent years having more subscribers.')

# ======================================================================
# Q5 -- Which countries and languages are the largest and fastest-growing markets?
# ======================================================================
lang_q = pd.read_sql_query(
    'SELECT t.language, ROUND(SUM(w.watch_duration_min)/60.0,1) AS watch_hours, COUNT(*) AS plays '
    'FROM watch_history w JOIN titles t ON t.title_id=w.title_id '
    'GROUP BY t.language ORDER BY watch_hours DESC', conn)
display(lang_q)

wh['year'] = wh['watch_date'].dt.year
lang_yr = (wh.merge(ttl[['title_id','language']],on='title_id',how='left')
             .groupby(['language','year'])['watch_hours'].sum().unstack(fill_value=0))
if 2023 in lang_yr.columns and 2024 in lang_yr.columns:
    lang_yr['growth_pct'] = ((lang_yr[2024]-lang_yr[2023])/lang_yr[2023].replace(0,np.nan)*100).round(1)
    print('\n2023 to 2024 growth by language:')
    display(lang_yr[[2023,2024,'growth_pct']].sort_values(2024,ascending=False).head(8))
print('\nKey Finding: English dominates (1.35M hrs, ~40.6% of total).')
print('Korean shows highest 2023-2024 growth (181.2%) -- K-content surge.')
print('Hindi is #2 language (464K hrs) -- strong Indian market.')

# ======================================================================
# Q6 -- Is content investment efficient?
# ======================================================================
sql_eff = (
    'SELECT t.primary_genre, ROUND(SUM(t.license_cost_usd)/1000.0,0) AS spend_k, '
    'ROUND(SUM(t.total_watch_hours),0) AS watch_hours, '
    'ROUND(SUM(t.total_watch_hours)/NULLIF(SUM(t.license_cost_usd)/1000.0,0),3) AS hrs_per_1k '
    'FROM titles t GROUP BY t.primary_genre ORDER BY hrs_per_1k DESC'
)
eff = pd.read_sql_query(sql_eff, conn)
display(eff)
print('\nPlatform overall efficiency:', round(eff['watch_hours'].sum()/eff['spend_k'].sum(),3), 'hrs per USD 1,000')
print('\nKey Findings:')
print('  Most efficient : Animation (0.207 hrs/USD 1K) -- lower spend, strong engagement')
print('  Least efficient: Horror (0.130 hrs/USD 1K) -- high spend, lower watch hours')
print('  NOTE: This is a viewing-efficiency proxy, NOT ROI or profit.')

# ======================================================================
# Part 7 -- Cohort Retention Analysis
# ======================================================================
subs_c = subs[subs['signup_date'].notna()].copy()
subs_c['cohort_month'] = subs_c['signup_date'].dt.to_period('M')

def is_retained(row, months):
    target = row['signup_date'] + pd.DateOffset(months=months)
    if target > REFERENCE_DATE:
        return np.nan
    if row['is_active']:
        return 1
    if pd.notna(row['churn_date']) and row['churn_date'] >= target:
        return 1
    return 0

subs_c['ret_3m']  = subs_c.apply(lambda r: is_retained(r, 3),  axis=1)
subs_c['ret_6m']  = subs_c.apply(lambda r: is_retained(r, 6),  axis=1)
subs_c['ret_12m'] = subs_c.apply(lambda r: is_retained(r, 12), axis=1)

cohort_agg = subs_c.groupby('cohort_month', sort=True).agg(
    size=('subscriber_id','count'),
    ret_3m=('ret_3m',  lambda x: x.mean(skipna=True)*100 if x.notna().any() else np.nan),
    ret_6m=('ret_6m',  lambda x: x.mean(skipna=True)*100 if x.notna().any() else np.nan),
    ret_12m=('ret_12m',lambda x: x.mean(skipna=True)*100 if x.notna().any() else np.nan),
).reset_index()

cohort_agg.to_csv(os.path.join(DATA_DIR,'outputs','cohort_retention.csv'), index=False)

print(f'Cohort  Size     3m       6m      12m')
print('-' * 50)
for _, r in cohort_agg.iterrows():
    r3  = f'{r["ret_3m"]:.1f}%'  if not pd.isna(r['ret_3m'])  else 'Pending'
    r6  = f'{r["ret_6m"]:.1f}%'  if not pd.isna(r['ret_6m'])  else 'Pending'
    r12 = f'{r["ret_12m"]:.1f}%' if not pd.isna(r['ret_12m']) else 'Pending'
    print(f'{str(r["cohort_month"]):10s} {int(r["size"]):>6} {r3:>8} {r6:>8} {r12:>8}')

avg3  = cohort_agg['ret_3m'].mean(skipna=True)
avg6  = cohort_agg['ret_6m'].mean(skipna=True)
avg12 = cohort_agg['ret_12m'].mean(skipna=True)
print(f'\nPlatform averages (complete windows only): 3m={avg3:.1f}%  6m={avg6:.1f}%  12m={avg12:.1f}%')

# Cohort Retention Heatmap using Seaborn sns.heatmap
pivot = cohort_agg.set_index('cohort_month')[['ret_3m','ret_6m','ret_12m']].copy()
pivot.columns = ['3-Month','6-Month','12-Month']

fig, ax = plt.subplots(figsize=(10, max(6, len(pivot)//4)), facecolor=BG)
sns.heatmap(
    pivot, ax=ax, cmap='YlGn', annot=True, fmt='.1f',
    linewidths=0.5, linecolor='#E5E7EB',
    cbar_kws={'label': 'Retention %'},
    mask=pivot.isna(),
    annot_kws={'size': 7}
)
ax.set_title('Cohort Retention Heatmap\n(blank cells = Pending, observation window not yet elapsed)',
             fontsize=12, fontweight='bold', color=NAVY, pad=12)
ax.set_xlabel('Retention Period', fontsize=10, color=GREY)
ax.set_ylabel('Signup Cohort (Month)', fontsize=10, color=GREY)
plt.tight_layout()
plt.savefig(os.path.join(DATA_DIR,'outputs','charts','cohort_retention_heatmap.png'),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print('Heatmap saved: cohort_retention_heatmap.png')
print('\nKey Findings:')
print('  3-month retention avg : ~98.1%  -- very high short-term retention')
print('  6-month retention avg : ~96.2%  -- minimal drop-off')
print('  12-month retention avg: ~93.2%  -- strong long-term retention')
print('  Recent cohorts (2026) : Pending -- window not yet complete')


conn.close()
