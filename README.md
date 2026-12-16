# StreamFlix — End-to-End Content Analytics Project

[![Live Interactive Dashboard](https://img.shields.io/badge/Live_Dashboard-GitHub_Pages-5EEAD4?style=for-the-badge&logo=github)](https://ishitapd.github.io/streamflix/)
[![Executive Report](https://img.shields.io/badge/Management_Report-PDF-A78BFA?style=for-the-badge)](https://ishitapd.github.io/streamflix/Phase4_Report_Ishita.pdf)
[![Power BI](https://img.shields.io/badge/Power_BI-5_Pages-FCD34D?style=for-the-badge&logo=powerbi)](Phase4_Dashboard_Ishita.pbix)

End-to-end subscription video-on-demand (SVOD) analytics project built across **979,000+ records** (650,000 viewing sessions, 15,000 subscriber profiles, 9,000 titles, 130,000 ratings, 110,000 reviews, and 65,000 watchlist saves) spanning **Mar 2017 – May 2026**.

**[Open Live Interactive 5-Page Dashboard](https://ishitapd.github.io/streamflix/)**

---

## Executive KPI Summary (Verified Python & SQL Match)

| KPI | Actual Value | Target | Status |
|---|---|---|---|
| **Total Watch Hours** | 3,333,467.73 hrs | — | Verified |
| **Active Rate** | 74.66% | > 70% | PASS |
| **Churn Rate** | 25.34% | < 30% | PASS |
| **Avg Completion Rate** | 65.31% | > 60% | PASS |
| **Monthly Recurring Revenue (MRR)** | $175,868.51 | — | Verified |
| **ARPU** | $15.70 / active sub / mo | — | Verified |
| **Avg Watch Time / Active Sub** | 297.66 hrs (cumulative) | — | Verified |
| **Watchlist Conversion Rate** | 46.23% | > 40% | PASS |
| **Hit Concentration (Top 10% Titles)** | 30.99% of plays | — | Report only |
| **Originals Share of Hours** | 27.17% | — | Verified |

---

## Project Architecture & Deliverables

| Phase | Deliverable | Key Highlights |
|---|---|---|
| **Phase 1 — Data Cleaning & QC** | [`Phase1_DataCleaning_Ishita.ipynb`](Phase1_DataCleaning_Ishita.ipynb) & [`phase1_quality_report.md`](phase1_quality_report.md) | Audited 6 tables (~979K rows); verified zero duplicate IDs, full referential integrity, and documented `popularity_score` 0–100 index flag (`flag_pop_score_not_normalized`). |
| **Phase 2 — Exploratory Data Analysis** | [`Phase2_EDA_Ishita.ipynb`](Phase2_EDA_Ishita.ipynb) & [`charts/`](charts/) | 10+ publication-quality Matplotlib & Seaborn charts (KDE age curve, 95% CI completion barplot, seasonal viewing pattern). |
| **Phase 3 — Business KPIs & SQL** | [`Phase3_KPIs_Ishita.ipynb`](Phase3_KPIs_Ishita.ipynb), [`StreamFlix_SQL_Corrected_Ishita.sql`](StreamFlix_SQL_Corrected_Ishita.sql) & [`cohort_retention.csv`](cohort_retention.csv) | All 10 KPIs computed & cross-validated **7/7 exact match** between Python & SQLite; documented 5 SQL corrections; **Cohort Retention Bonus** (3m `98.1%`, 6m `96.2%`, 12m `93.2%`, recent 2026 cohorts marked `Pending`). |
| **Phase 4A — Power BI Dashboard** | [`Phase4_Dashboard_Ishita.pbix`](Phase4_Dashboard_Ishita.pbix), [`StreamFlix_DAX_Measures_Ishita.txt`](StreamFlix_DAX_Measures_Ishita.txt), [`StreamFlix_Theme_Ishita.json`](StreamFlix_Theme_Ishita.json) | 5-page enterprise Midnight-Navy Power BI dashboard (`Engagement Overview`, `Content Performance`, `Subscriber Insights`, `Experience`, `Catalogue & Investment`) with custom navigation, slicers & report-page tooltips. |
| **Phase 4B — Management Report** | [`Phase4_Report_Ishita.docx`](Phase4_Report_Ishita.docx) & [`Phase4_Report_Ishita.pdf`](docs/Phase4_Report_Ishita.pdf) | Plain-English CEO report with 6 strategic recommendations and a 20-metric full Data Traceability Table. |
| **Live Web Deployment** | [`docs/index.html`](docs/index.html) | Interactive 5-page web dashboard + Cohort & EDA Gallery deployed via **GitHub Pages** directly from real pre-aggregated data (`docs/data.js`). |

---

## Key Business Insights

1. **TV Shows Power Engagement:** TV Shows drive **86.5%** of total watch hours while representing only **40.7%** of the 9,000-title catalogue.
2. **Revenue Concentration & Churn by Tier:** **Premium** generates **47.6% of MRR** ($83,660.61) from 32.5% of active users with the lowest churn (**18.1%** vs **34.3%** on Basic with Ads).
3. **International Content Surge (2023–2024):** While English leads overall volume (~1.35M hrs), **Korean (+181.2%)**, **Japanese (+167.7%)**, and **Hindi (+143.0%)** show the fastest year-over-year growth.
4. **Content Investment Efficiency:** **Animation** leads viewing efficiency (**0.207 hrs per $1K spent**), whereas **Horror** lags (**0.130 hrs/$1K**).
5. **Licensing Renewal Pipeline:** **1,531 licensed titles** expire within the rolling 12-month window (`Jun 2026 – May 2027`), while StreamFlix Originals (**27.17%** of watch hours) carry zero expiry risk.

---

## Author

**Ishita Prasad**  
GitHub: [@ishitapd](https://github.com/ishitapd)
