# -*- coding: utf-8 -*-
"""StreamFlix Content Analytics | Phase 2 - Exploratory Data Analysis and Chart Generation
Author: Ishita Prasad
"""

try:
    from IPython.display import display
except ImportError:
    display = print

# ======================================================================
# StreamFlix Content Analytics
# Phase 2 — Exploratory Data Analysis (EDA)
# ======================================================================
# ======================================================================
# Setup — Imports, Paths & Colour Palette
# ======================================================================
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import warnings
import os

warnings.filterwarnings('ignore')

DATA_DIR  = r"d:\DOWNLOADS\ff5a102e4361911d42cef9e21cda23d0"
CHART_DIR = os.path.join(DATA_DIR, "outputs", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# StreamFlix colour palette
NAVY  = "#17365D"
BLUE  = "#2563EB"
TEAL  = "#14B8A6"
BG    = "#F5F7FB"
WHITE = "#FFFFFF"
GREY  = "#6B7280"
RED   = "#EF4444"
AMBER = "#F59E0B"

PALETTE = [BLUE, TEAL, NAVY, AMBER, "#8B5CF6", "#EC4899", "#10B981",
           "#F97316", "#06B6D4", "#6366F1", "#84CC16", "#EF4444",
           "#A78BFA", "#FB923C", "#34D399", "#FBBF24"]

def style_axis(ax, title, xlabel="", ylabel="", title_size=13):
    ax.set_facecolor(WHITE)
    ax.set_title(title, fontsize=title_size, fontweight='bold', color=NAVY, pad=12)
    ax.set_xlabel(xlabel, fontsize=10, color=GREY)
    ax.set_ylabel(ylabel, fontsize=10, color=GREY)
    ax.tick_params(colors=GREY, labelsize=9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#E5E7EB')
    ax.spines['bottom'].set_color('#E5E7EB')
    ax.yaxis.grid(True, color='#E5E7EB', linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)

print("Setup complete. Chart directory:", CHART_DIR)

# ======================================================================
# Load Cleaned Datasets
# ======================================================================
subs = pd.read_csv(os.path.join(DATA_DIR, "cleaned_subscribers.csv"),
                   parse_dates=['signup_date', 'churn_date'])
ttl  = pd.read_csv(os.path.join(DATA_DIR, "cleaned_titles.csv"),
                   parse_dates=['date_added', 'license_expiry'])
wh   = pd.read_csv(os.path.join(DATA_DIR, "cleaned_watch_history.csv"),
                   parse_dates=['watch_date'])
rat  = pd.read_csv(os.path.join(DATA_DIR, "cleaned_ratings.csv"),
                   parse_dates=['rating_date'])
rev  = pd.read_csv(os.path.join(DATA_DIR, "cleaned_reviews.csv"),
                   parse_dates=['review_date'])
wl   = pd.read_csv(os.path.join(DATA_DIR, "cleaned_watchlist.csv"),
                   parse_dates=['added_date'])

# Pre-compute watch_hours (used in multiple charts)
wh['watch_hours'] = wh['watch_duration_min'] / 60

print("Datasets loaded:")
for name, df in [('subscribers',subs),('titles',ttl),('watch_history',wh),
                  ('ratings',rat),('reviews',rev),('watchlist',wl)]:
    print(f"  {name:<20} {len(df):>8,} rows")

# ======================================================================
# Chart 1 — Monthly Viewing Volume
# ======================================================================
wh['year_month'] = wh['watch_date'].dt.to_period('M')
monthly_sessions = wh.groupby('year_month').size().reset_index(name='sessions')
monthly_sessions['dt'] = monthly_sessions['year_month'].dt.to_timestamp()

fig, ax = plt.subplots(figsize=(14, 5), facecolor=BG)
ax.set_facecolor(WHITE)
ax.fill_between(monthly_sessions['dt'], monthly_sessions['sessions'],
                alpha=0.15, color=BLUE)
ax.plot(monthly_sessions['dt'], monthly_sessions['sessions'],
        color=BLUE, linewidth=2, zorder=5)

peak_idx = monthly_sessions['sessions'].idxmax()
peak_row = monthly_sessions.loc[peak_idx]
ax.scatter(peak_row['dt'], peak_row['sessions'], color=TEAL, s=80, zorder=6)
ax.annotate(f"Peak: {peak_row['year_month']}\n{int(peak_row['sessions']):,} sessions",
            xy=(peak_row['dt'], peak_row['sessions']),
            xytext=(30, 12), textcoords='offset points', fontsize=8, color=NAVY,
            arrowprops=dict(arrowstyle='->', color=GREY, lw=1))

style_axis(ax, "Monthly Viewing Volume — Sessions per Month",
           xlabel="Month", ylabel="Number of Sessions")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "01_monthly_viewing_volume.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 01_monthly_viewing_volume.png")

# Key values
print(f"Peak month   : {peak_row['year_month']}  ({int(peak_row['sessions']):,} sessions)")
print(f"Lowest month : {monthly_sessions.loc[monthly_sessions['sessions'].idxmin(), 'year_month']}")
print(f"Total months : {len(monthly_sessions)}")

# ======================================================================
# Observations — Chart 1
# ======================================================================
# ======================================================================
# Chart 2 — Monthly Watch-Hours Trend
# ======================================================================
monthly_hours = wh.groupby('year_month')['watch_hours'].sum().reset_index()
monthly_hours['dt']   = monthly_hours['year_month'].dt.to_timestamp()
monthly_hours['year'] = monthly_hours['year_month'].dt.year
yearly = monthly_hours.groupby('year')['watch_hours'].sum()
complete_years = yearly[(yearly.index >= 2018) & (yearly.index <= 2025)]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 5), facecolor=BG,
                                gridspec_kw={'width_ratios': [3, 1]})

ax1.set_facecolor(WHITE)
ax1.fill_between(monthly_hours['dt'], monthly_hours['watch_hours'], alpha=0.12, color=TEAL)
ax1.plot(monthly_hours['dt'], monthly_hours['watch_hours'], color=TEAL, linewidth=2)
ax1.axvline(pd.Timestamp('2017-01-01'), color=AMBER, linewidth=1, linestyle='--', alpha=0.6)
ax1.axvline(pd.Timestamp('2026-01-01'), color=AMBER, linewidth=1, linestyle='--', alpha=0.6)
ax1.text(pd.Timestamp('2017-03-01'), monthly_hours['watch_hours'].max()*0.95,
         'Partial\n2017', fontsize=7, color=AMBER)
ax1.text(pd.Timestamp('2026-01-15'), monthly_hours['watch_hours'].max()*0.85,
         'Partial\n2026', fontsize=7, color=AMBER)
style_axis(ax1, "Monthly Watch Hours (Full Timeline)", xlabel="Month", ylabel="Watch Hours")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x/1000:.0f}K'))

ax2.set_facecolor(WHITE)
bar_colors_yr = [TEAL if y in complete_years.index else AMBER for y in yearly.index]
bars = ax2.bar(yearly.index.astype(str), yearly.values/1000,
               color=bar_colors_yr, width=0.6, zorder=3)
for bar in bars:
    ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
             f'{bar.get_height():.0f}K', ha='center', va='bottom', fontsize=7, color=NAVY)
style_axis(ax2, "Annual Watch Hours\n(complete years in teal)",
           xlabel="Year", ylabel="Watch Hours (K)")
ax2.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "02_monthly_watch_hours.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 02_monthly_watch_hours.png")

top_yr = complete_years.idxmax()
print(f"Strongest complete year: {top_yr}  ({complete_years[top_yr]/1000:,.0f}K hours)")
print(f"Total platform watch hours (all time): {wh['watch_hours'].sum()/1000:,.1f}K hours")

# ======================================================================
# Observations — Chart 2
# ======================================================================
# ======================================================================
# Chart 3 — Genre-wise Watch-Hours Share
# ======================================================================
wh_ttl    = wh.merge(ttl[['title_id','primary_genre']], on='title_id', how='left')
genre_hours = wh_ttl.groupby('primary_genre')['watch_hours'].sum().sort_values(ascending=True)
genre_counts = ttl.groupby('primary_genre').size().rename('title_count')
genre_hpt    = (genre_hours / genre_counts).sort_values(ascending=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), facecolor=BG)

colors_g = [TEAL if i >= len(genre_hours)-3 else BLUE for i in range(len(genre_hours))]
bars1 = ax1.barh(genre_hours.index, genre_hours.values/1000, color=colors_g, height=0.65, zorder=3)
for bar in bars1:
    ax1.text(bar.get_width()+0.3, bar.get_y()+bar.get_height()/2,
             f'{bar.get_width():.1f}K', va='center', fontsize=8, color=NAVY)
style_axis(ax1, "Total Watch Hours by Genre", xlabel="Watch Hours (thousands)", ylabel="Genre")
ax1.set_facecolor(WHITE)

colors_g2 = [TEAL if i >= len(genre_hpt)-3 else BLUE for i in range(len(genre_hpt))]
bars2 = ax2.barh(genre_hpt.index, genre_hpt.values, color=colors_g2, height=0.65, zorder=3)
for bar in bars2:
    ax2.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
             f'{bar.get_width():.0f}h', va='center', fontsize=8, color=NAVY)
style_axis(ax2, "Watch Hours per Title by Genre", xlabel="Avg Hours per Title", ylabel="")
ax2.set_facecolor(WHITE)

fig.suptitle("Genre Watch-Hour Analysis — Total vs Per-Title Engagement",
             fontsize=13, fontweight='bold', color=NAVY, y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "03_genre_watch_hours.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 03_genre_watch_hours.png")

print("\nTop 5 genres by total watch hours:")
print(genre_hours.sort_values(ascending=False).head(5).apply(lambda x: f'{x/1000:.1f}K hrs').to_string())
print("\nTop 5 genres by hours per title:")
print(genre_hpt.sort_values(ascending=False).head(5).apply(lambda x: f'{x:.0f} hrs/title').to_string())

# ======================================================================
# Observations — Chart 3
# ======================================================================
# ======================================================================
# Chart 4 — Movie vs TV Show Engagement (Donut)
# ======================================================================
type_data = wh.merge(ttl[['title_id','type']], on='title_id', how='left')
type_hours = type_data.groupby('type')['watch_hours'].sum()
type_comp  = type_data.groupby('type')['completion_pct'].mean()
type_pct   = type_hours / type_hours.sum() * 100

fig, (ax_d, ax_b) = plt.subplots(1, 2, figsize=(13, 6), facecolor=BG)

wedges, texts, autotexts = ax_d.pie(
    type_hours.values,
    labels=type_hours.index,
    autopct='%1.1f%%',
    startangle=90,
    colors=[BLUE, TEAL],
    wedgeprops=dict(width=0.45, edgecolor=WHITE, linewidth=2),
    pctdistance=0.75,
    textprops=dict(fontsize=11, color=NAVY)
)
for at in autotexts:
    at.set_fontsize(12); at.set_fontweight('bold'); at.set_color(WHITE)
ax_d.set_title("Share of Watch Hours\n(Movie vs TV Show)",
               fontsize=13, fontweight='bold', color=NAVY, pad=15)

type_stats = type_data.groupby('type').agg(
    sessions=('watch_id','count'),
    avg_completion=('completion_pct','mean')
).reset_index()

ax_b.set_facecolor(WHITE)
bars = ax_b.bar(type_stats['type'], type_stats['avg_completion'],
                color=[BLUE, TEAL], width=0.4, zorder=3)
for bar, val in zip(bars, type_stats['avg_completion']):
    ax_b.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
              f'{val:.1f}%', ha='center', fontsize=11, fontweight='bold', color=NAVY)
style_axis(ax_b, "Average Completion Rate\nby Content Type",
           xlabel="Content Type", ylabel="Avg Completion %")
ax_b.set_ylim(0, type_stats['avg_completion'].max()*1.2)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "04_content_type_split.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 04_content_type_split.png")

for t in type_hours.index:
    print(f"  {t}: {type_pct[t]:.1f}% of watch hours | Avg completion: {type_comp[t]:.1f}%")

# ======================================================================
# Observations — Chart 4
# ======================================================================
# ======================================================================
# Chart 5 — Top 10 Content-Origin Countries by Watch Hours
# ======================================================================
country_data = (wh.merge(ttl[['title_id','country']], on='title_id', how='left')
                  .groupby('country')
                  .agg(watch_hours=('watch_hours','sum'),
                       title_count=('title_id', pd.Series.nunique))
                  .reset_index())
country_data['hours_per_title'] = country_data['watch_hours'] / country_data['title_count']
top10_c = country_data.nlargest(10, 'watch_hours').sort_values('watch_hours')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), facecolor=BG)

bar_colors = [TEAL if i == len(top10_c)-1 else BLUE for i in range(len(top10_c))]
bars1 = ax1.barh(top10_c['country'], top10_c['watch_hours']/1000,
                 color=bar_colors, height=0.65, zorder=3)
for bar in bars1:
    ax1.text(bar.get_width()+0.3, bar.get_y()+bar.get_height()/2,
             f'{bar.get_width():.1f}K', va='center', fontsize=8.5, color=NAVY)
style_axis(ax1, "Top 10 Content-Origin Countries\nby Total Watch Hours",
           xlabel="Watch Hours (thousands)", ylabel="Country of Origin")
ax1.set_facecolor(WHITE)

top10_hpt = top10_c.sort_values('hours_per_title')
bar_colors2 = [TEAL if i == len(top10_hpt)-1 else NAVY for i in range(len(top10_hpt))]
bars2 = ax2.barh(top10_hpt['country'], top10_hpt['hours_per_title'],
                 color=bar_colors2, height=0.65, zorder=3)
for bar in bars2:
    ax2.text(bar.get_width()+1, bar.get_y()+bar.get_height()/2,
             f'{bar.get_width():.0f}h', va='center', fontsize=8.5, color=NAVY)
style_axis(ax2, "Watch Hours per Title\n(same top-10 countries)",
           xlabel="Hours per Title", ylabel="")
ax2.set_facecolor(WHITE)

fig.suptitle("Note: Content-origin countries only — NOT subscriber viewer geography",
             fontsize=9, color=AMBER, style='italic', y=-0.01)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "05_top_origin_countries.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 05_top_origin_countries.png")
print("\nTop 10 origin countries:")
display(top10_c[['country','watch_hours','title_count','hours_per_title']]
        .sort_values('watch_hours', ascending=False)
        .assign(watch_hours=lambda d: d['watch_hours'].apply(lambda x: f'{x/1000:.1f}K'),
                hours_per_title=lambda d: d['hours_per_title'].round(1))
        .reset_index(drop=True))

# ======================================================================
# Observations — Chart 5
# ======================================================================
# ======================================================================
# Chart 6 — Subscriber Plan Distribution
# ======================================================================
plan_order   = ['Basic with Ads', 'Standard', 'Premium']
plan_all     = subs['plan_type'].value_counts()
plan_active  = subs[subs['is_active']==True]['plan_type'].value_counts()
plan_inactive= subs[subs['is_active']==False]['plan_type'].value_counts()
pie_colors   = [BLUE, TEAL, NAVY]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)

vals = [plan_all.get(p, 0) for p in plan_order]
wedges, texts, autotexts = ax1.pie(
    vals, labels=plan_order, autopct='%1.1f%%', startangle=90,
    colors=pie_colors, wedgeprops=dict(edgecolor=WHITE, linewidth=2),
    pctdistance=0.75, textprops=dict(fontsize=10, color=NAVY))
for at in autotexts:
    at.set_fontsize(11); at.set_fontweight('bold'); at.set_color(WHITE)
ax1.set_title("All Subscribers by Plan", fontsize=13, fontweight='bold', color=NAVY)

x = np.arange(len(plan_order))
w = 0.35
ax2.set_facecolor(WHITE)
b1 = ax2.bar(x - w/2, [plan_active.get(p,0) for p in plan_order],
             w, label='Active', color=TEAL, zorder=3)
b2 = ax2.bar(x + w/2, [plan_inactive.get(p,0) for p in plan_order],
             w, label='Inactive', color=BLUE, alpha=0.7, zorder=3)
for bar in list(b1)+list(b2):
    ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+15,
             f'{int(bar.get_height()):,}', ha='center', fontsize=8, color=NAVY)
ax2.set_xticks(x); ax2.set_xticklabels(plan_order, fontsize=9)
ax2.legend(fontsize=9)
style_axis(ax2, "Active vs Inactive Subscribers by Plan",
           xlabel="Plan", ylabel="Subscriber Count")
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "06_subscriber_plan_distribution.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 06_subscriber_plan_distribution.png")
print("\nPlan breakdown:")
for p in plan_order:
    a = plan_active.get(p,0); i = plan_inactive.get(p,0); total = a+i
    print(f"  {p:<20}: {total:,} total | {a:,} active ({a/total*100:.1f}%) | {i:,} inactive")

# ======================================================================
# Observations — Chart 6
# ======================================================================
# ======================================================================
# Chart 7 — Device Usage
# ======================================================================
device_sessions = wh['device'].value_counts().sort_values(ascending=True)
device_hours    = wh.groupby('device')['watch_hours'].sum().reindex(device_sessions.index)
device_pct      = device_sessions / device_sessions.sum() * 100

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5), facecolor=BG)

bar_colors_d = [TEAL if i == len(device_sessions)-1 else BLUE
                for i in range(len(device_sessions))]

bars1 = ax1.barh(device_sessions.index, device_sessions.values,
                 color=bar_colors_d, height=0.6, zorder=3)
for bar, dev in zip(bars1, device_sessions.index):
    pct = device_pct[dev]
    ax1.text(bar.get_width()+300, bar.get_y()+bar.get_height()/2,
             f'{bar.get_width():,}  ({pct:.1f}%)', va='center', fontsize=9, color=NAVY)
style_axis(ax1, "Viewing Sessions by Device\n(source: watch_history)",
           xlabel="Number of Sessions", ylabel="Device")
ax1.set_facecolor(WHITE)
ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))

bars2 = ax2.barh(device_hours.index, device_hours.values/1000,
                 color=bar_colors_d, height=0.6, zorder=3)
for bar in bars2:
    ax2.text(bar.get_width()+0.2, bar.get_y()+bar.get_height()/2,
             f'{bar.get_width():.1f}K', va='center', fontsize=9, color=NAVY)
style_axis(ax2, "Watch Hours by Device",
           xlabel="Watch Hours (thousands)", ylabel="")
ax2.set_facecolor(WHITE)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "07_device_usage.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 07_device_usage.png")
print("\nDevice breakdown (sessions):")
for dev in device_sessions.index[::-1]:
    print(f"  {dev:<20}: {device_sessions[dev]:,} sessions ({device_pct[dev]:.1f}%)")

# ======================================================================
# Observations — Chart 7
# ======================================================================
# ======================================================================
# Chart 8 — Subscriber Age Distribution
# ======================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5), facecolor=BG)

ax1.set_facecolor(WHITE)
n, bins, patches = ax1.hist(subs['age'].dropna(), bins=range(13, 87, 5),
                             color=BLUE, edgecolor=WHITE, linewidth=0.5, zorder=3, alpha=0.85)
peak_bin_idx = np.argmax(n)
patches[peak_bin_idx].set_facecolor(TEAL)
style_axis(ax1, "Subscriber Age Distribution\n(teal = largest age bin)",
           xlabel="Age", ylabel="Number of Subscribers")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))

wh_subs  = wh.merge(subs[['subscriber_id','age']], on='subscriber_id', how='left')
bins_age = [13, 25, 35, 45, 55, 65, 86]
labels_age = ['13-24', '25-34', '35-44', '45-54', '55-64', '65-85']
wh_subs['age_group'] = pd.cut(wh_subs['age'], bins=bins_age,
                               labels=labels_age, right=False)
age_hours = wh_subs.groupby('age_group', observed=True)['watch_hours'].sum()

ax2.set_facecolor(WHITE)
bar_colors_a = [TEAL if v == age_hours.max() else BLUE for v in age_hours.values]
bars = ax2.bar(age_hours.index.astype(str), age_hours.values/1000,
               color=bar_colors_a, width=0.6, zorder=3)
for bar in bars:
    ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.2,
             f'{bar.get_height():.0f}K', ha='center', fontsize=9, color=NAVY)
style_axis(ax2, "Watch Hours by Age Group\n(engagement — not subscriber count)",
           xlabel="Age Group", ylabel="Watch Hours (thousands)")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "08_subscriber_age_distribution.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 08_subscriber_age_distribution.png")

print("\nSubscriber count by age group:")
subs['age_group'] = pd.cut(subs['age'], bins=bins_age, labels=labels_age, right=False)
print(subs['age_group'].value_counts().sort_index().to_string())
print("\nWatch hours by age group:")
print(age_hours.apply(lambda x: f'{x/1000:.1f}K hrs').to_string())

# ======================================================================
# Observations — Chart 8
# ======================================================================
# ======================================================================
# Chart 9 — Completion Rate by Genre
# ======================================================================
genre_comp = (wh.merge(ttl[['title_id','primary_genre']], on='title_id', how='left')
                .groupby('primary_genre')['completion_pct']
                .mean()
                .sort_values(ascending=True))

bar_colors_gc = []
for v in genre_comp.values:
    if v == genre_comp.max():   bar_colors_gc.append(TEAL)
    elif v == genre_comp.min(): bar_colors_gc.append(RED)
    else:                       bar_colors_gc.append(BLUE)

fig, ax = plt.subplots(figsize=(12, 7), facecolor=BG)
ax.set_facecolor(WHITE)
bars = ax.barh(genre_comp.index, genre_comp.values,
               color=bar_colors_gc, height=0.65, zorder=3)
for bar in bars:
    ax.text(bar.get_width()+0.2, bar.get_y()+bar.get_height()/2,
            f'{bar.get_width():.1f}%', va='center', fontsize=9, color=NAVY)

overall_avg = wh['completion_pct'].mean()
ax.axvline(overall_avg, color=AMBER, linestyle='--', linewidth=1.5, zorder=5)
ax.text(overall_avg+0.3, len(genre_comp)-0.5,
        f'Platform avg\n{overall_avg:.1f}%', fontsize=8, color=AMBER)

style_axis(ax, "Average Completion Rate by Genre\n(avg completion_pct per session | teal=highest | red=lowest)",
           xlabel="Average Completion % (per session)", ylabel="Genre")
ax.set_xlim(0, 100)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "09_completion_by_genre.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 09_completion_by_genre.png")
print(f"\nPlatform-wide average completion: {overall_avg:.2f}%")
print("\nCompletion rate by genre:")
print(genre_comp.sort_values(ascending=False).apply(lambda x: f'{x:.2f}%').to_string())

# ======================================================================
# Observations — Chart 9
# ======================================================================
# ======================================================================
# Chart 10 — Review Sentiment Breakdown
# ======================================================================
sent_order  = ['Positive', 'Neutral', 'Negative']
sent_counts = rev['sentiment_clean'].value_counts()
sent_vals   = [sent_counts.get(s, 0) for s in sent_order]
sent_pct    = [v/sum(sent_vals)*100 for v in sent_vals]
sent_colors = [TEAL, BLUE, RED]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), facecolor=BG)

ax1.set_facecolor(WHITE)
bars = ax1.bar(sent_order, sent_vals, color=sent_colors,
               width=0.5, edgecolor=WHITE, linewidth=1.5, zorder=3)
for bar, pct in zip(bars, sent_pct):
    ax1.text(bar.get_x()+bar.get_width()/2, bar.get_height()+300,
             f'{int(bar.get_height()):,}\n({pct:.1f}%)',
             ha='center', fontsize=11, fontweight='bold', color=NAVY)
style_axis(ax1, "Review Sentiment Breakdown",
           xlabel="Sentiment Category", ylabel="Number of Reviews")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))
ax1.set_ylim(0, max(sent_vals)*1.2)

ax2.set_facecolor(WHITE)
cumulative = 0
for s, v, c in zip(sent_order, sent_pct, sent_colors):
    ax2.barh(['Sentiment\nDistribution'], [v], left=cumulative,
             color=c, height=0.4, label=s)
    if v > 5:
        ax2.text(cumulative+v/2, 0, f'{v:.1f}%',
                 ha='center', va='center', fontsize=11,
                 fontweight='bold', color=WHITE)
    cumulative += v
ax2.set_xlim(0, 100)
ax2.set_xlabel("Percentage of Reviews (%)", fontsize=10, color=GREY)
ax2.set_title("Stacked Sentiment Share", fontsize=13, fontweight='bold', color=NAVY)
ax2.spines['top'].set_visible(False); ax2.spines['right'].set_visible(False)
ax2.legend(loc='upper right', fontsize=9)
ax2.tick_params(colors=GREY)

invalid = rev[~rev['sentiment_clean'].isin(['Positive','Neutral','Negative'])].shape[0]
if invalid > 0:
    fig.text(0.5, -0.03,
             f'Note: {invalid} reviews have invalid sentiment and are excluded.',
             ha='center', fontsize=8, color=RED)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "10_review_sentiment.png"),
            dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("Saved: 10_review_sentiment.png")
print("\nSentiment breakdown:")
for s, v, p in zip(sent_order, sent_vals, sent_pct):
    print(f"  {s:<10}: {v:,} reviews ({p:.1f}%)")
print(f"  Invalid  : {invalid}")
print(f"  Total    : {sum(sent_vals):,} reviews")

# ======================================================================
# Observations — Chart 10
# ======================================================================