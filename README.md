# StreamFlix — End-to-End Content Analytics Project

[![Live Interactive Dashboard](https://img.shields.io/badge/Live_Dashboard-GitHub_Pages-5EEAD4?style=for-the-badge&logo=github)](https://ishitapd.github.io/streamflix/)
[![CEO Report PDF](https://img.shields.io/badge/CEO_Summary_Report-3_Pages_PDF-A78BFA?style=for-the-badge&logo=adobeacrobatreader)](reports/Phase4_Report_Ishita.pdf)
[![Power BI](https://img.shields.io/badge/Power_BI-5--Page_Dashboard-FCD34D?style=for-the-badge&logo=powerbi)](dashboard/Phase4_Dashboard_Ishita.pbix)
[![Python](https://img.shields.io/badge/Python-Pandas_%7C_Seaborn-60A5FA?style=for-the-badge&logo=python)](src/phase1_data_cleaning.py)
[![SQL](https://img.shields.io/badge/SQL-SQLite_Analytics-F472B6?style=for-the-badge&logo=sqlite)](sql/StreamFlix_SQL_Corrected_Ishita.sql)

An end-to-end subscription video-on-demand (SVOD) analytics solution built across **979,000+ records** spanning **March 2017 – May 2026** (650,000 viewing sessions, 15,000 subscriber accounts, 9,000 titles, 130,000 star ratings, 110,000 written reviews, and 65,000 watchlist saves). Designed to answer executive questions around content engagement, churn risk, plan economics, international market growth, and licensing spend efficiency.

**Core Skills & Stack:** `Python (Pandas, NumPy, Matplotlib, Seaborn)` · `SQL (SQLite)` · `Power BI & DAX` · `HTML / CSS / JavaScript (Chart.js)` · `Executive Reporting`

- **Live Web Dashboard:** [https://ishitapd.github.io/streamflix/](https://ishitapd.github.io/streamflix/)
- **Executive Summary Report (3-Page PDF):** [`reports/Phase4_Report_Ishita.pdf`](reports/Phase4_Report_Ishita.pdf)
- **Power BI Workbook:** [`dashboard/Phase4_Dashboard_Ishita.pbix`](dashboard/Phase4_Dashboard_Ishita.pbix)

---

## Live Dashboard Visual Walkthrough (5 Pages)

These screenshots were captured directly from the deployed live dashboard at [https://ishitapd.github.io/streamflix/](https://ishitapd.github.io/streamflix/) and provide a visual overview of the interactive 5-page Midnight-Navy analytics suite (mirrored in [`Phase4_Dashboard_Ishita.pbix`](dashboard/Phase4_Dashboard_Ishita.pbix)):

### Page 1 — Engagement Overview
Tracks top-level platform health across Watch Hours (`3.33M hrs`), Subscriber Base (`15,000`), Completion Rate (`65.31%` — PASS), Churn Rate (`25.34%` — PASS), and Monthly Recurring Revenue (`$175,868.51`), paired with the monthly watch-hours trajectory and Active vs. Churned split.

![Engagement Overview](outputs/screenshots/01_engagement_overview.png)

### Page 2 — Content Performance
Evaluates catalogue productivity via Originals Share (`27.17%`), Hit Concentration (`30.99%` from the top 10% of titles), Genre Watch Hours (`Drama` leads at `501.9K hrs`), Top 10 Ranked Titles, and Completion Rate by Genre (`Musical` `66.8%`, `Animation` `66.4%`).

![Content Performance](outputs/screenshots/02_content_performance.png)

### Page 3 — Subscriber Insights
Analyses active base health (`11,199` active / `74.66%` Active Rate — PASS), ARPU (`$15.70/mo`), Revenue & Subscriber Mix by Tier (`Premium` generates `47.6%` of MRR), Top 10 Subscriber Markets (`US`, `India`, `UK`), and monthly subscriber acquisition growth.

![Subscriber Insights](outputs/screenshots/03_subscriber_insights.png)

### Page 4 — Experience
Monitors playback quality and audience satisfaction across Device Mix (`Smart TV` `34.1%` and `Mobile` `27.0%`), Star Rating Distribution (`3.55 / 5.0` average across `130,000` ratings), Written Review Sentiment (`68.2%` Positive across `110,000` reviews), and Watchlist Conversion (`46.23%` — PASS).

![Experience](outputs/screenshots/04_experience.png)

### Page 5 — Catalogue & Investment
Audits portfolio economics across `9,000` titles (`1,966` Originals vs. `7,034` Licensed), Spend Efficiency (`hrs / $1K spend` led by `Animation` at `0.207` vs. `Horror` at `0.130`), and the upcoming 12-month renewal queue (`1,531` licensed titles expiring `Jun 2026 – May 2027`).

![Catalogue & Investment](outputs/screenshots/05_catalogue_investment.png)

---

## Repository Structure

```text
streamflix/
├── README.md                              # Project documentation & visual walkthrough
├── .gitattributes                         # GitHub Linguist breakdown (Python, HTML, JS, CSS, SQL)
├── .gitignore                             # Excludes raw/cleaned CSVs, SQLite DB & scratch files
│
├── src/                                   # Modular Python pipeline scripts
│   ├── phase1_data_cleaning.py            # Standalone Phase 1 ingestion & QC flag pipeline
│   ├── phase2_eda.py                      # Standalone Phase 2 Matplotlib/Seaborn chart suite
│   ├── phase3_kpis.py                     # Standalone Phase 3 KPI, SQLite & cohort engine
│   └── generate_web_data.py               # Pre-aggregates cleaned data into docs/data.js
│
├── notebooks/                             # Phase 1–3 executable Jupyter notebooks
│   ├── Phase1_DataCleaning_Ishita.ipynb   # Data ingestion, profiling, QC flags & integrity audit
│   ├── Phase2_EDA_Ishita.ipynb            # Exploratory data analysis (10 core charts + bonus)
│   └── Phase3_KPIs_Ishita.ipynb           # 10 business KPIs, Python-vs-SQL validation & cohorts
│
├── sql/                                   # Phase 3 SQL verification layer
│   └── StreamFlix_SQL_Corrected_Ishita.sql# Corrected 12-query SQLite analytics suite (5 fixes)
│
├── dashboard/                             # Phase 4A Power BI deliverables & assets
│   ├── Phase4_Dashboard_Ishita.pbix       # 5-page Power BI workbook with slicers & tooltips
│   ├── StreamFlix_Theme_Ishita.json       # Midnight-Navy custom enterprise JSON theme
│   ├── StreamFlix_DAX_Measures_Ishita.txt # Validated DAX measure definitions (incl. TREATAS)
│   ├── Phase4A_DataModel_Ishita.txt       # Star-schema relationships & DateTable specification
│   └── assets/                            # Custom transparent sidebar, KPI & brand PNG icons
│
├── reports/                               # Phase 1 QC summary & Phase 4B CEO deliverables
│   ├── Phase4_Report_Ishita.docx          # 3-page table-structured CEO report (Word source)
│   ├── Phase4_Report_Ishita.pdf           # Print-ready 3-page CEO Management Summary (PDF)
│   └── phase1_quality_report.md           # Table-level data profiling & quality sign-off report
│
├── outputs/                               # Static analytical artefacts & visuals
│   ├── cohort_retention.csv               # 3-, 6-, and 12-month signup cohort retention matrix
│   ├── StreamFlix_ERD.png                 # Entity-Relationship Diagram across 6 tables
│   ├── charts/                            # 12 Seaborn/Matplotlib EDA & Cohort PNG charts
│   └── screenshots/                       # 5 live web dashboard page previews (1440x900)
│
└── docs/                                  # GitHub Pages live web deployment
    ├── index.html                         # Interactive 5-page dashboard HTML structure
    ├── styles.css                         # Midnight-Navy enterprise responsive stylesheet
    ├── app.js                             # Chart.js rendering & dynamic slicer logic
    ├── data.js                            # Pre-aggregated JSON data bundle (zero raw PII)
    ├── Phase4_Report_Ishita.pdf           # Synced 3-page CEO report served on web
    ├── assets/                            # Web UI icons
    └── charts/                            # Embedded EDA & Cohort visuals for gallery view
```

> **Data Privacy Note:** Raw source datasets (`subscribers.csv`, `titles.csv`, `watch_history.csv`, `ratings.csv`, `reviews.csv`, `watchlist.csv`), cleaned CSVs, and the local SQLite database (`streamflix.db`) are intentionally excluded via `.gitignore` in compliance with project data-hygiene rules.

---

## Project Phases & Methodology (What Was Done)

| Phase | Scope & Focus | Key Work Completed | Primary Deliverables |
|---|---|---|---|
| **Phase 1 — Data Cleaning & QC** | ~979K rows across 6 CSV tables | Profiled shapes, nulls, duplicates (`0` duplicate IDs), data types, date consistency (`churn_date > signup_date`, active users have blank `churn_date`), referential integrity (`100%` valid keys), session completion mismatches, and documented the `popularity_score` `0–100` index flag (`flag_pop_score_not_normalized`). | [`Phase1_DataCleaning_Ishita.ipynb`](notebooks/Phase1_DataCleaning_Ishita.ipynb)<br>[`phase1_quality_report.md`](reports/phase1_quality_report.md) |
| **Phase 2 — Exploratory Data Analysis** | Visual pattern discovery | Built 10 labelled Matplotlib/Seaborn charts covering monthly volume, watch-hour YoY trends, genre shares, Movie vs. TV splits, top countries, plan tiers, devices, subscriber age distribution (KDE), completion rate by genre (`95% CI`), and review sentiment, plus seasonality analysis. | [`Phase2_EDA_Ishita.ipynb`](notebooks/Phase2_EDA_Ishita.ipynb)<br>[`outputs/charts/`](outputs/charts/) |
| **Phase 3 — KPIs, SQL Validation & Cohort Bonus** | Executive metric engineering | Computed all 10 platform KPIs in Python and cross-validated **7/7 exact match** against a local SQLite database after identifying and documenting **5 SQL corrections** (`StreamFlix_SQL_Corrected_Ishita.sql`). Completed the **Cohort Retention Bonus** (`3M: 98.1%`, `6M: 96.2%`, `12M: 93.2%`; open 2026 cohorts marked `Pending`). | [`Phase3_KPIs_Ishita.ipynb`](notebooks/Phase3_KPIs_Ishita.ipynb)<br>[`StreamFlix_SQL_Corrected_Ishita.sql`](sql/StreamFlix_SQL_Corrected_Ishita.sql)<br>[`cohort_retention.csv`](outputs/cohort_retention.csv) |
| **Phase 4A — Power BI Enterprise Dashboard** | 5-page interactive BI app | Designed a Midnight-Navy star schema (`DateTable` + `TREATAS` acquisition metrics + custom DAX measures), 5 interactive pages with slicers, Reset Filters bookmark, page navigation icons, and custom monthly tooltip page. | [`Phase4_Dashboard_Ishita.pbix`](dashboard/Phase4_Dashboard_Ishita.pbix)<br>[`StreamFlix_Theme_Ishita.json`](dashboard/StreamFlix_Theme_Ishita.json)<br>[`StreamFlix_DAX_Measures_Ishita.txt`](dashboard/StreamFlix_DAX_Measures_Ishita.txt) |
| **Phase 4B — CEO Management Report** | Executive storytelling | Authored a strict **3-page, plain-language CEO report** organized into 10 fixed-layout tables covering the KPI scorecard, top 3 findings, plan & genre economics, quantified risk register, growth opportunities, 6 prioritised actions, and governance audit. | [`Phase4_Report_Ishita.docx`](reports/Phase4_Report_Ishita.docx)<br>[`Phase4_Report_Ishita.pdf`](reports/Phase4_Report_Ishita.pdf) |
| **Live Web Deployment** | Public portfolio hosting | Pre-aggregated all metrics into `docs/data.js` and built a responsive Chart.js 5-page replica + Cohort/EDA gallery hosted seamlessly via GitHub Pages. | [`docs/index.html`](docs/index.html)<br>[Live URL](https://ishitapd.github.io/streamflix/) |

---

## Verified KPI Scorecard

| KPI Metric | Verified Actual | Target | Status | Executive Context |
|---|---:|:---:|:---:|---|
| **Total Watch Hours** | `3,333,467.73 hrs` | — | Verified | Cumulative hours across `650,000` viewing sessions |
| **Active Subscriber Rate** | `74.66%` | `> 70%` | **PASS** | `11,199` active out of `15,000` total subscribers |
| **Overall Churn Rate** | `25.34%` | `< 30%` | **PASS** | `3,801` inactive subscribers across full platform history |
| **Avg Completion Rate** | `65.31%` | `> 60%` | **PASS** | Healthy engagement across Movies & TV Series |
| **Monthly Recurring Revenue (MRR)** | `$175,868.51` | — | Verified | Active billing run-rate (`Premium` drives `47.6%`) |
| **ARPU (Monthly)** | `$15.70` | — | Verified | Monthly revenue per active subscriber |
| **Avg Watch Time / Active Sub** | `297.66 hrs` | — | Verified | Deep cumulative engagement per active user |
| **Watchlist Conversion Rate** | `46.23%` | `> 40%` | **PASS** | `30,048` of `65,000` saved items turned into plays |
| **Hit Concentration (Top 10%)** | `30.99%` | — | Report Only | Top `900` titles hold `31%` of plays; strong long-tail depth |
| **Originals Share of Hours** | `27.17%` | — | Verified | `905,661.8 hrs` from `1,966` StreamFlix Originals |

---

## Key Strategic Takeaways & Recommendations

1. **TV Shows Power Viewing:** Serialised shows generate **86.5%** of all watch hours (`2.88M hrs`) from just **40.7%** of catalogue titles.
2. **Protect Premium (`47.6%` of MRR) & Fix Basic Churn (`34.30%`):** Premium members represent **32.5%** of active accounts with only **18.08%** churn, whereas Basic with Ads churns nearly twice as fast (**34.30%**). Launch VIP retention perks and run targeted Basic-to-Standard upgrade campaigns.
3. **Scale High-Growth International Originals:** While English leads total hours (`40.6%`), **Korean (+181.2%)**, **Japanese (+167.7%)**, and **Hindi (+143.0%)** posted the fastest 2023–2024 expansion.
4. **Reallocate Licensing Spend Using Efficiency Data:** **Animation** yields the highest return (**0.207 hrs / $1K spent**), whereas **Horror** yields the lowest (**0.130 hrs / $1K**). Audit all **1,531 licensed titles** expiring between `Jun 2026 – May 2027` to cut low-yield renewals and expand high-efficiency Originals.
5. **Convert Dormant Watchlist Intent & Smooth Seasonality:** Trigger automated reminders on **34,952 unwatched watchlist saves** (`53.77%` unconverted) and schedule mid-year content drops (`Jun–Aug`) to offset summer softness following the **May peak (`37.0%` of hours)**.

---

## How to Reproduce & Run Locally

### 1. Prerequisites
- **Python 3.10+** with core libraries:
  ```bash
  pip install pandas numpy matplotlib seaborn openpyxl python-docx pypdf jupyter
  ```
- **Power BI Desktop** (Windows, free) to inspect or refresh [`dashboard/Phase4_Dashboard_Ishita.pbix`](dashboard/Phase4_Dashboard_Ishita.pbix).
- Place the 6 source dataset CSVs (`subscribers.csv`, `titles.csv`, `watch_history.csv`, `ratings.csv`, `reviews.csv`, `watchlist.csv`) in your project root working directory.

### 2. Execution Order
1. **Run Phase 1 Cleaning & QC:** Open and run all cells in [`notebooks/Phase1_DataCleaning_Ishita.ipynb`](notebooks/Phase1_DataCleaning_Ishita.ipynb) to audit records and generate `cleaned_*.csv` files + [`reports/phase1_quality_report.md`](reports/phase1_quality_report.md).
2. **Run Phase 2 EDA:** Execute [`notebooks/Phase2_EDA_Ishita.ipynb`](notebooks/Phase2_EDA_Ishita.ipynb) to generate all EDA charts into `outputs/charts/`.
3. **Run Phase 3 KPIs & SQL Validation:** Execute [`notebooks/Phase3_KPIs_Ishita.ipynb`](notebooks/Phase3_KPIs_Ishita.ipynb) to build the SQLite database, run queries from [`sql/StreamFlix_SQL_Corrected_Ishita.sql`](sql/StreamFlix_SQL_Corrected_Ishita.sql), verify the 7/7 Python-vs-SQL match, and export [`outputs/cohort_retention.csv`](outputs/cohort_retention.csv).
4. **Open Phase 4A Power BI Dashboard:** Open [`dashboard/Phase4_Dashboard_Ishita.pbix`](dashboard/Phase4_Dashboard_Ishita.pbix) in Power BI Desktop (update the local folder parameter if opening on another machine, and use [`dashboard/StreamFlix_Theme_Ishita.json`](dashboard/StreamFlix_Theme_Ishita.json) + [`dashboard/StreamFlix_DAX_Measures_Ishita.txt`](dashboard/StreamFlix_DAX_Measures_Ishita.txt) as reference).
5. **View Executive Report or Live Web App:** Open [`reports/Phase4_Report_Ishita.pdf`](reports/Phase4_Report_Ishita.pdf) or preview [`docs/index.html`](docs/index.html) via any static HTTP server / GitHub Pages.

---

## Author

**Ishita Prasad**  
GitHub: [@ishitapd](https://github.com/ishitapd)
