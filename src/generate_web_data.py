# -*- coding: utf-8 -*-
"""Generate verified docs/data.js from cleaned StreamFlix CSVs (zero fabricated data)."""
import json, os
import pandas as pd

D = r"d:\DOWNLOADS\ff5a102e4361911d42cef9e21cda23d0"
OUT = os.path.join(D, "docs", "data.js")

print("Loading cleaned datasets...")
subs = pd.read_csv(f"{D}/cleaned_subscribers.csv", parse_dates=["signup_date"])
ttl  = pd.read_csv(f"{D}/cleaned_titles.csv")
wh   = pd.read_csv(f"{D}/cleaned_watch_history.csv", parse_dates=["watch_date"],
                   usecols=["subscriber_id", "title_id", "watch_date", "device", "watch_duration_min", "completion_pct"])
rat  = pd.read_csv(f"{D}/cleaned_ratings.csv", usecols=["title_id", "rating"])
rev  = pd.read_csv(f"{D}/cleaned_reviews.csv", usecols=["title_id", "sentiment"])
wl   = pd.read_csv(f"{D}/cleaned_watchlist.csv", usecols=["title_id", "watched"])
coh  = pd.read_csv(os.path.join(D, "outputs", "cohort_retention.csv"))

wh["year"] = wh["watch_date"].dt.year.astype(int)
wh["ym"]   = wh["watch_date"].dt.strftime("%Y-%m")
wh["hrs"]  = wh["watch_duration_min"] / 60.0

wh = wh.merge(subs[["subscriber_id", "plan_type", "is_active"]], on="subscriber_id", how="left")
wh = wh.merge(ttl[["title_id", "primary_genre", "type", "is_original"]], on="title_id", how="left")

# ── Page 1 ────────────────────────────────────────────────────
p1_wh = (wh.groupby(["ym", "year", "plan_type"], as_index=False)
           .agg(hrs=("hrs", "sum"), sessions=("hrs", "count"), comp_sum=("completion_pct", "sum")))
p1_wh["hrs"] = p1_wh["hrs"].round(2)
p1_wh["comp_sum"] = p1_wh["comp_sum"].round(2)

p1_subs = (subs.groupby(["plan_type", "is_active"], as_index=False)
               .agg(cnt=("subscriber_id", "count"), mrr=("monthly_price_usd", "sum")))
p1_subs["is_active"] = p1_subs["is_active"].astype(bool)
p1_subs["mrr"] = p1_subs["mrr"].round(2)

# ── Page 2 ────────────────────────────────────────────────────
p2_wh = (wh.groupby(["primary_genre", "type", "is_original"], as_index=False)
           .agg(hrs=("hrs", "sum"), sessions=("hrs", "count"), comp_sum=("completion_pct", "sum")))
p2_wh["hrs"] = p2_wh["hrs"].round(2)
p2_wh["comp_sum"] = p2_wh["comp_sum"].round(2)
p2_wh["is_original"] = p2_wh["is_original"].astype(bool)

# Exact per-(type, genre) Top 10 & Hit Concentration stats
wh_by_title = wh.groupby("title_id", as_index=False)["hrs"].sum()
ttl_m = ttl.merge(wh_by_title, on="title_id", how="left")
ttl_m["hrs"] = ttl_m["hrs"].fillna(0.0)

p2_slice_stats = {}
p2_top10 = {}
types_list = ["All"] + sorted(ttl["type"].unique().tolist())
genres_list = ["All"] + sorted(ttl["primary_genre"].unique().tolist())

for t in types_list:
    for g in genres_list:
        sub = ttl_m
        if t != "All":
            sub = sub[sub["type"] == t]
        if g != "All":
            sub = sub[sub["primary_genre"] == g]
        if len(sub) == 0:
            continue
        key = f"{t}||{g}"
        n_top = max(1, int(round(len(sub) * 0.10)))
        top_plays = int(sub.nlargest(n_top, "total_plays")["total_plays"].sum())
        tot_plays = int(sub["total_plays"].sum())
        orig_cnt  = int(sub["is_original"].sum())
        orig_hrs  = float(sub.loc[sub["is_original"], "hrs"].sum())
        tot_hrs   = float(sub["hrs"].sum())
        p2_slice_stats[key] = {
            "total_titles": int(len(sub)),
            "top_n": n_top,
            "top_plays": top_plays,
            "total_plays": tot_plays,
            "orig_cnt": orig_cnt,
            "orig_hrs": round(orig_hrs, 2),
            "total_hrs": round(tot_hrs, 2),
        }
        top10 = sub.nlargest(10, "hrs")[["title_name", "primary_genre", "type", "hrs", "total_plays"]]
        p2_top10[key] = [
            [r.title_name, r.primary_genre, r.type, round(float(r.hrs), 1), int(r.total_plays)]
            for r in top10.itertuples(index=False)
        ]

# ── Page 3 ────────────────────────────────────────────────────
subs["status"] = subs["is_active"].map({True: "Active", False: "Churned"})
subs["signup_ym"] = subs["signup_date"].dt.strftime("%Y-%m")

p3_geo = (subs.groupby(["plan_type", "status", "country"], as_index=False)
              .agg(cnt=("subscriber_id", "count"),
                   active_cnt=("is_active", "sum"),
                   mrr=("monthly_price_usd", lambda s: s[subs.loc[s.index, "is_active"]].sum()),
                   age_sum=("age", "sum")))
p3_geo["active_cnt"] = p3_geo["active_cnt"].astype(int)
p3_geo["mrr"] = p3_geo["mrr"].round(2)
p3_geo["age_sum"] = p3_geo["age_sum"].round(1)

p3_signups = (subs.groupby(["signup_ym", "plan_type", "status"], as_index=False)
                  .agg(cnt=("subscriber_id", "count")))

# ── Page 4 ────────────────────────────────────────────────────
p4_dev = (wh.groupby(["device", "primary_genre"], as_index=False)
            .agg(sessions=("hrs", "count"), hrs=("hrs", "sum"), comp_sum=("completion_pct", "sum")))
p4_dev["hrs"] = p4_dev["hrs"].round(2)
p4_dev["comp_sum"] = p4_dev["comp_sum"].round(2)

rat_m = rat.merge(ttl[["title_id", "primary_genre"]], on="title_id", how="left")
p4_rat = rat_m.groupby(["primary_genre", "rating"], as_index=False).size().rename(columns={"size": "cnt"})

rev_m = rev.merge(ttl[["title_id", "primary_genre"]], on="title_id", how="left")
p4_rev = rev_m.groupby(["primary_genre", "sentiment"], as_index=False).size().rename(columns={"size": "cnt"})

wl_m = wl.merge(ttl[["title_id", "primary_genre"]], on="title_id", how="left")
p4_wl = wl_m.groupby(["primary_genre", "watched"], as_index=False).size().rename(columns={"size": "cnt"})
p4_wl["watched"] = p4_wl["watched"].astype(bool)

# ── Page 5 ────────────────────────────────────────────────────
ttl_m["exp_dt"] = pd.to_datetime(ttl_m["license_expiry"], errors="coerce")
ttl_m["exp_12m"] = (~ttl_m["is_original"]) & (ttl_m["exp_dt"] >= "2026-06-01") & (ttl_m["exp_dt"] <= "2027-05-31")
ttl_m["exp_fut"] = (~ttl_m["is_original"]) & (ttl_m["exp_dt"] >= "2026-06-01")

p5_cat = (ttl_m.groupby(["primary_genre", "license_type", "language", "is_original"], as_index=False)
               .agg(titles=("title_id", "count"),
                    wh_hrs=("hrs", "sum"),
                    ttl_hrs=("total_watch_hours", "sum"),
                    cost=("license_cost_usd", "sum"),
                    exp_12m=("exp_12m", "sum"),
                    exp_fut=("exp_fut", "sum")))
p5_cat["is_original"] = p5_cat["is_original"].astype(bool)
p5_cat["wh_hrs"] = p5_cat["wh_hrs"].round(2)
p5_cat["ttl_hrs"] = p5_cat["ttl_hrs"].round(2)
p5_cat["cost"] = p5_cat["cost"].round(2)
p5_cat["exp_12m"] = p5_cat["exp_12m"].astype(int)
p5_cat["exp_fut"] = p5_cat["exp_fut"].astype(int)

# Expiries table (first 300 licensed titles >= 2026-06-01, plus yearly counts)
lic_fut = ttl_m[ttl_m["exp_fut"]].sort_values("exp_dt")
exp_by_year = (lic_fut.groupby(lic_fut["exp_dt"].dt.year)
                      .size().reset_index(name="cnt"))
exp_rows = [
    [r.title_name, r.primary_genre, r.license_type, r.language,
     str(r.license_expiry)[:10], round(float(r.total_watch_hours), 1)]
    for r in lic_fut.head(300).itertuples(index=False)
]

# Cohort retention (bonus)
coh_rows = [
    [str(r.cohort_month), int(r.size),
     None if pd.isna(r.ret_3m) else round(float(r.ret_3m), 1),
     None if pd.isna(r.ret_6m) else round(float(r.ret_6m), 1),
     None if pd.isna(r.ret_12m) else round(float(r.ret_12m), 1)]
    for r in coh.itertuples(index=False)
]

payload = {
    "meta": {
        "period": "Mar 2017 – May 2026 | Ref Date: 01 Jun 2026",
        "analyst": "Ishita Prasad",
        "years": sorted(wh["year"].unique().tolist()),
        "plans": sorted(subs["plan_type"].unique().tolist()),
        "types": sorted(ttl["type"].unique().tolist()),
        "genres": sorted(ttl["primary_genre"].unique().tolist()),
        "statuses": ["Active", "Churned"],
        "devices": sorted(wh["device"].unique().tolist()),
        "license_types": sorted(ttl["license_type"].unique().tolist()),
        "languages": sorted(ttl["language"].unique().tolist()),
    },
    "p1_wh": p1_wh.values.tolist(),
    "p1_subs": p1_subs.values.tolist(),
    "p2_wh": p2_wh.values.tolist(),
    "p2_slice_stats": p2_slice_stats,
    "p2_top10": p2_top10,
    "p3_geo": p3_geo.values.tolist(),
    "p3_signups": p3_signups.values.tolist(),
    "p4_dev": p4_dev.values.tolist(),
    "p4_rat": p4_rat.values.tolist(),
    "p4_rev": p4_rev.values.tolist(),
    "p4_wl": p4_wl.values.tolist(),
    "p5_cat": p5_cat.values.tolist(),
    "p5_exp_rows": exp_rows,
    "p5_exp_years": exp_by_year.values.tolist(),
    "cohort": coh_rows,
}

with open(OUT, "w", encoding="utf-8") as f:
    f.write("window.STREAMFLIX_DATA = ")
    json.dump(payload, f, separators=(",", ":"))
    f.write(";\n")

print("Wrote:", OUT, f"({os.path.getsize(OUT)/1024:.1f} KB)")
print("Verification:")
print("  Total Watch Hours:", round(sum(r[3] for r in payload["p1_wh"]), 2))
print("  Total Subs:", sum(r[2] for r in payload["p1_subs"]))
print("  Active Subs:", sum(r[2] for r in payload["p1_subs"] if r[1]))
print("  MRR:", round(sum(r[3] for r in payload["p1_subs"] if r[1]), 2))
print("  Upcoming Expiries 12M:", sum(r[7] for r in payload["p5_cat"]))
