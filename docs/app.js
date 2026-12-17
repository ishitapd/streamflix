const D = window.STREAMFLIX_DATA;
const CHARTS = {};
let currentPage = "p1";

const PAL = {
  teal: "#5EEAD4", blue: "#60A5FA", purple: "#A78BFA",
  pink: "#F472B6", yellow: "#FCD34D", text: "#F8FAFC",
  muted: "#A6AEC8", grid: "rgba(42, 49, 82, 0.85)"
};

const fmtInt = n => Math.round(n).toLocaleString("en-US");
const fmtDec = (n, d = 2) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const fmtHrsShort = h => h >= 1e6 ? (h / 1e6).toFixed(2) + "M" : (h >= 1e3 ? (h / 1e3).toFixed(1) + "K" : fmtDec(h, 1));

function makeChart(id, cfg) {
  if (CHARTS[id]) CHARTS[id].destroy();
  const ctx = document.getElementById(id).getContext("2d");
  CHARTS[id] = new Chart(ctx, cfg);
}

function fillSelect(id, items, defaultLabel = "All") {
  const sel = document.getElementById(id);
  sel.innerHTML = `<option value="All">${defaultLabel}</option>` +
    items.map(v => `<option value="${v}">${v}</option>`).join("");
}

function switchPage(pid) {
  currentPage = pid;
  document.querySelectorAll(".page-view").forEach(el => el.classList.remove("active"));
  document.getElementById(pid).classList.add("active");
  document.querySelectorAll(".nav-btn").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.page === pid);
  });
  if (pid === "p1") renderP1();
  if (pid === "p2") renderP2();
  if (pid === "p3") renderP3();
  if (pid === "p4") renderP4();
  if (pid === "p5") renderP5();
  if (pid === "p6") renderP6();
}

function resetCurrentPage() {
  if (currentPage === "p1") { document.getElementById("p1-year").value = "All"; document.getElementById("p1-plan").value = "All"; renderP1(); }
  if (currentPage === "p2") { document.getElementById("p2-type").value = "All"; document.getElementById("p2-genre").value = "All"; renderP2(); }
  if (currentPage === "p3") { document.getElementById("p3-plan").value = "All"; document.getElementById("p3-status").value = "All"; renderP3(); }
  if (currentPage === "p4") { document.getElementById("p4-device").value = "All"; document.getElementById("p4-genre").value = "All"; renderP4(); }
  if (currentPage === "p5") { document.getElementById("p5-lic").value = "All"; document.getElementById("p5-lang").value = "All"; renderP5(); }
}

// ── PAGE 1 RENDER ─────────────────────────────────────────
function renderP1() {
  const yr = document.getElementById("p1-year").value;
  const pl = document.getElementById("p1-plan").value;

  const whRows = D.p1_wh.filter(r => (yr === "All" || String(r[1]) === yr) && (pl === "All" || r[2] === pl));
  const subRows = D.p1_subs.filter(r => pl === "All" || r[0] === pl);

  let totHrs = 0, totSess = 0, compSum = 0;
  const monthly = {};
  for (const r of whRows) {
    totHrs += r[3]; totSess += r[4]; compSum += r[5];
    monthly[r[0]] = (monthly[r[0]] || 0) + r[3];
  }

  let totSubs = 0, actSubs = 0, mrr = 0;
  for (const r of subRows) {
    totSubs += r[2];
    if (r[1]) { actSubs += r[2]; mrr += r[3]; }
  }
  const churnSubs = totSubs - actSubs;
  const actRate = totSubs ? (actSubs / totSubs) * 100 : 0;
  const churnRate = 100 - actRate;
  const compRate = totSess ? compSum / totSess : 0;
  const arpu = actSubs ? mrr / actSubs : 0;
  const avgSubHrs = actSubs ? totHrs / actSubs : 0;

  document.getElementById("p1-val-hrs").textContent = fmtHrsShort(totHrs);
  document.getElementById("p1-sub-hrs").textContent = `${fmtInt(totSess)} sessions | Avg ${fmtDec(avgSubHrs, 1)} hrs/sub`;
  document.getElementById("p1-val-subs").textContent = fmtInt(totSubs);
  document.getElementById("p1-sub-subs").textContent = `${fmtInt(actSubs)} Active (${fmtDec(actRate, 1)}%)`;
  document.getElementById("p1-val-comp").textContent = `${fmtDec(compRate, 2)}%`;
  const compEl = document.getElementById("p1-sub-comp");
  compEl.textContent = compRate >= 60 ? "Target >60% | PASS" : "Target >60% | BELOW TARGET";
  compEl.className = compRate >= 60 ? "kpi-sub pass" : "kpi-sub warn";
  document.getElementById("p1-card-comp").style.borderLeftColor = compRate >= 60 ? PAL.teal : PAL.pink;

  document.getElementById("p1-val-churn").textContent = `${fmtDec(churnRate, 2)}%`;
  const churnEl = document.getElementById("p1-sub-churn");
  churnEl.textContent = churnRate < 30 ? "Target <30% | PASS" : "Target <30% | ABOVE LIMIT";
  churnEl.className = churnRate < 30 ? "kpi-sub pass" : "kpi-sub warn";

  document.getElementById("p1-val-mrr").textContent = `$${fmtDec(mrr, 2)}`;
  document.getElementById("p1-sub-mrr").textContent = `ARPU: $${fmtDec(arpu, 2)} / active user`;
  document.getElementById("p1-trend-title").textContent = `Monthly Watch-Hours Trend | ${yr === "All" ? "All Years" : yr} (${pl === "All" ? "All Plans" : pl})`;

  const months = Object.keys(monthly).sort();
  makeChart("c-p1-trend", {
    type: "line",
    data: {
      labels: months,
      datasets: [{
        label: "Watch Hours",
        data: months.map(m => Number(monthly[m].toFixed(1))),
        borderColor: PAL.teal,
        backgroundColor: "rgba(94, 234, 212, 0.14)",
        borderWidth: 2.2,
        pointRadius: months.length <= 24 ? 3 : 0,
        pointHoverRadius: 5,
        fill: true,
        tension: 0.25
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: c => ` ${fmtInt(c.raw)} hrs` } }
      },
      scales: {
        x: { ticks: { color: PAL.muted, maxTicksLimit: 10 }, grid: { display: false } },
        y: {
          ticks: { color: PAL.muted, callback: v => v >= 1000 ? Math.round(v / 1000) + "K" : v },
          grid: { color: PAL.grid }
        }
      }
    }
  });

  makeChart("c-p1-donut", {
    type: "doughnut",
    data: {
      labels: [`Active (${fmtDec(actRate, 2)}%)`, `Churned (${fmtDec(churnRate, 2)}%)`],
      datasets: [{
        data: [actSubs, churnSubs],
        backgroundColor: [PAL.teal, PAL.pink],
        borderColor: "#1B2038",
        borderWidth: 3
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false, cutout: "62%",
      plugins: {
        legend: { position: "top", labels: { color: PAL.text, font: { size: 12 } } },
        tooltip: { callbacks: { label: c => ` ${fmtInt(c.raw)} subscribers` } }
      }
    }
  });
}

// ── PAGE 2 RENDER ─────────────────────────────────────────
function renderP2() {
  const tp = document.getElementById("p2-type").value;
  const gn = document.getElementById("p2-genre").value;
  const key = `${tp}||${gn}`;
  const st = D.p2_slice_stats[key];

  const rows = D.p2_wh.filter(r => (tp === "All" || r[1] === tp) && (gn === "All" || r[0] === gn));
  let totSess = 0, compSum = 0;
  const byGenre = {};
  for (const r of rows) {
    totSess += r[4]; compSum += r[5];
    if (!byGenre[r[0]]) byGenre[r[0]] = { hrs: 0, sess: 0, comp: 0 };
    byGenre[r[0]].hrs += r[3];
    byGenre[r[0]].sess += r[4];
    byGenre[r[0]].comp += r[5];
  }

  const origPct = st && st.total_hrs ? (st.orig_hrs / st.total_hrs) * 100 : 0;
  const hitPct = st && st.total_plays ? (st.top_plays / st.total_plays) * 100 : 0;
  const compRate = totSess ? compSum / totSess : 0;

  document.getElementById("p2-val-orig").textContent = `${fmtDec(origPct, 2)}%`;
  document.getElementById("p2-sub-orig").textContent = st ? `${fmtInt(st.orig_cnt)} Original titles | ${fmtHrsShort(st.orig_hrs)} hrs` : "";
  document.getElementById("p2-val-hit").textContent = `${fmtDec(hitPct, 2)}%`;
  document.getElementById("p2-sub-hit").textContent = st ? `Top ${fmtInt(st.top_n)} of ${fmtInt(st.total_titles)} titles` : "";
  document.getElementById("p2-val-comp").textContent = `${fmtDec(compRate, 2)}%`;
  document.getElementById("p2-sub-comp").textContent = compRate >= 60 ? "Target >60% | PASS" : "Target >60% | BELOW TARGET";
  document.getElementById("p2-genre-title").textContent = `Watch Hours by Genre | ${tp === "All" ? "All Content Types" : tp}`;

  const gSorted = Object.entries(byGenre).sort((a, b) => b[1].hrs - a[1].hrs);
  makeChart("c-p2-genre", {
    type: "bar",
    data: {
      labels: gSorted.map(x => x[0]),
      datasets: [{
        label: "Watch Hours",
        data: gSorted.map(x => Number(x[1].hrs.toFixed(1))),
        backgroundColor: PAL.purple,
        borderRadius: 4
      }]
    },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${fmtInt(c.raw)} hrs` } } },
      scales: {
        x: { ticks: { color: PAL.muted, callback: v => Math.round(v / 1000) + "K" }, grid: { color: PAL.grid } },
        y: { ticks: { color: PAL.text, font: { size: 10.5 } }, grid: { display: false } }
      }
    }
  });

  const compSorted = Object.entries(byGenre)
    .map(([g, v]) => [g, v.sess ? v.comp / v.sess : 0])
    .sort((a, b) => b[1] - a[1]);
  makeChart("c-p2-comp", {
    type: "bar",
    data: {
      labels: compSorted.map(x => x[0]),
      datasets: [{
        label: "Avg Completion %",
        data: compSorted.map(x => Number(x[1].toFixed(2))),
        backgroundColor: PAL.pink,
        borderRadius: 4
      }]
    },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${c.raw}%` } } },
      scales: {
        x: { min: 55, max: 72, ticks: { color: PAL.muted, callback: v => v + "%" }, grid: { color: PAL.grid } },
        y: { ticks: { color: PAL.text, font: { size: 10.5 } }, grid: { display: false } }
      }
    }
  });

  const top10 = D.p2_top10[key] || [];
  const maxH = top10.length ? top10[0][3] : 1;
  document.getElementById("p2-top10-body").innerHTML = top10.map(r => `
    <tr>
      <td>${r[0]}</td>
      <td>${r[1]}</td>
      <td>${r[2]}</td>
      <td class="num"><div class="bar-cell"><span>${fmtDec(r[3], 1)}</span><div class="mini-bar-bg"><div class="mini-bar-fill" style="width:${(r[3]/maxH*100).toFixed(0)}%"></div></div></div></td>
    </tr>
  `).join("");
}

// ── PAGE 3 RENDER ─────────────────────────────────────────
function renderP3() {
  const pl = document.getElementById("p3-plan").value;
  const st = document.getElementById("p3-status").value;

  const geoRows = D.p3_geo.filter(r => (pl === "All" || r[0] === pl) && (st === "All" || r[1] === st));
  let totSubs = 0, actSubs = 0, mrr = 0, ageSum = 0;
  const byPlan = {}, byCountry = {};
  for (const r of geoRows) {
    totSubs += r[3]; actSubs += r[4]; mrr += r[5]; ageSum += r[6];
    if (!byPlan[r[0]]) byPlan[r[0]] = { cnt: 0, mrr: 0 };
    byPlan[r[0]].cnt += r[3]; byPlan[r[0]].mrr += r[5];
    byCountry[r[2]] = (byCountry[r[2]] || 0) + r[3];
  }
  const churned = totSubs - actSubs;
  const actRate = totSubs ? (actSubs / totSubs) * 100 : 0;
  const arpu = actSubs ? mrr / actSubs : 0;
  const avgAge = totSubs ? ageSum / totSubs : 0;

  document.getElementById("p3-val-act").textContent = fmtInt(actSubs);
  document.getElementById("p3-sub-act").textContent = `${fmtInt(totSubs)} total | ${fmtInt(churned)} churned`;
  document.getElementById("p3-val-rate").textContent = `${fmtDec(actRate, 2)}%`;
  const rateEl = document.getElementById("p3-sub-rate");
  rateEl.textContent = actRate >= 70 ? "Target >70% | PASS" : "Target >70% | BELOW TARGET";
  rateEl.className = actRate >= 70 ? "kpi-sub pass" : "kpi-sub warn";
  document.getElementById("p3-val-arpu").textContent = actSubs ? `$${fmtDec(arpu, 2)}` : "$0.00";
  document.getElementById("p3-sub-arpu").textContent = `MRR: $${fmtInt(mrr)} | Avg Age: ${fmtDec(avgAge, 1)} yrs`;
  document.getElementById("p3-signup-title").textContent = `New Subscribers per Month | ${pl === "All" ? "All Plans" : pl} (${st})`;

  const planOrder = ["Standard", "Premium", "Basic with Ads"].filter(p => byPlan[p]);
  const planColors = { "Standard": PAL.blue, "Premium": PAL.teal, "Basic with Ads": PAL.pink };
  makeChart("c-p3-donut", {
    type: "doughnut",
    data: {
      labels: planOrder.map(p => `${p} (${fmtInt(byPlan[p].cnt)})`),
      datasets: [{
        data: planOrder.map(p => byPlan[p].cnt),
        backgroundColor: planOrder.map(p => planColors[p]),
        borderColor: "#1B2038", borderWidth: 3
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false, cutout: "60%",
      plugins: {
        legend: { position: "top", labels: { color: PAL.text, font: { size: 11 } } },
        tooltip: {
          callbacks: {
            label: (c) => {
              const p = planOrder[c.dataIndex];
              return ` ${fmtInt(byPlan[p].cnt)} subs | MRR: $${fmtInt(byPlan[p].mrr)}`;
            }
          }
        }
      }
    }
  });

  const topC = Object.entries(byCountry).sort((a, b) => b[1] - a[1]).slice(0, 10);
  makeChart("c-p3-countries", {
    type: "bar",
    data: {
      labels: topC.map(x => x[0]),
      datasets: [{
        label: "Subscribers",
        data: topC.map(x => x[1]),
        backgroundColor: PAL.teal,
        borderRadius: 4
      }]
    },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: PAL.muted }, grid: { color: PAL.grid } },
        y: { ticks: { color: PAL.text, font: { size: 11 } }, grid: { display: false } }
      }
    }
  });

  const sigRows = D.p3_signups.filter(r => (pl === "All" || r[1] === pl) && (st === "All" || r[2] === st));
  const sigMonthly = {};
  for (const r of sigRows) sigMonthly[r[0]] = (sigMonthly[r[0]] || 0) + r[3];
  const sigMonths = Object.keys(sigMonthly).sort();
  makeChart("c-p3-signups", {
    type: "line",
    data: {
      labels: sigMonths,
      datasets: [{
        label: "New Subscribers",
        data: sigMonths.map(m => sigMonthly[m]),
        borderColor: PAL.blue,
        backgroundColor: "rgba(96, 165, 250, 0.16)",
        borderWidth: 2, pointRadius: 0, pointHoverRadius: 4, fill: true, tension: 0.25
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: PAL.muted, maxTicksLimit: 8 }, grid: { display: false } },
        y: { ticks: { color: PAL.muted }, grid: { color: PAL.grid } }
      }
    }
  });
}

// ── PAGE 4 RENDER ─────────────────────────────────────────
function renderP4() {
  const dv = document.getElementById("p4-device").value;
  const gn = document.getElementById("p4-genre").value;

  const devRows = D.p4_dev.filter(r => (dv === "All" || r[0] === dv) && (gn === "All" || r[1] === gn));
  const byDev = {};
  for (const r of devRows) byDev[r[0]] = (byDev[r[0]] || 0) + r[2];
  const devSorted = Object.entries(byDev).sort((a, b) => b[1] - a[1]);

  const ratRows = D.p4_rat.filter(r => gn === "All" || r[0] === gn);
  const ratDist = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 };
  let ratSum = 0, ratCnt = 0;
  for (const r of ratRows) { ratDist[r[1]] += r[2]; ratSum += r[1] * r[2]; ratCnt += r[2]; }
  const avgRat = ratCnt ? ratSum / ratCnt : 0;

  const revRows = D.p4_rev.filter(r => gn === "All" || r[0] === gn);
  const sentDist = { Positive: 0, Neutral: 0, Negative: 0 };
  let revCnt = 0;
  for (const r of revRows) { sentDist[r[1]] += r[2]; revCnt += r[2]; }
  const posPct = revCnt ? (sentDist.Positive / revCnt) * 100 : 0;

  const wlRows = D.p4_wl.filter(r => gn === "All" || r[0] === gn);
  let wlTot = 0, wlWatched = 0;
  for (const r of wlRows) { wlTot += r[2]; if (r[1]) wlWatched += r[2]; }
  const wlPct = wlTot ? (wlWatched / wlTot) * 100 : 0;

  document.getElementById("p4-val-rat").textContent = `${fmtDec(avgRat, 2)} / 5.0`;
  document.getElementById("p4-sub-rat").textContent = `${fmtInt(ratCnt)} star ratings (1–5 scale)`;
  document.getElementById("p4-val-pos").textContent = `${fmtDec(posPct, 2)}%`;
  document.getElementById("p4-sub-pos").textContent = `${fmtInt(sentDist.Positive)} Positive of ${fmtInt(revCnt)} reviews`;
  document.getElementById("p4-val-wl").textContent = `${fmtDec(wlPct, 2)}%`;
  const wlEl = document.getElementById("p4-sub-wl");
  wlEl.textContent = wlPct >= 40 ? `Target >40% | PASS (${fmtInt(wlWatched)} watched)` : "Target >40% | BELOW TARGET";
  document.getElementById("p4-dev-title").textContent = `Device Breakdown (Sessions) | ${gn === "All" ? "All Genres" : gn}`;

  makeChart("c-p4-device", {
    type: "bar",
    data: {
      labels: devSorted.map(x => x[0]),
      datasets: [{
        label: "Sessions",
        data: devSorted.map(x => x[1]),
        backgroundColor: PAL.blue,
        borderRadius: 4
      }]
    },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${fmtInt(c.raw)} sessions` } } },
      scales: {
        x: { ticks: { color: PAL.muted, callback: v => Math.round(v / 1000) + "K" }, grid: { color: PAL.grid } },
        y: { ticks: { color: PAL.text, font: { size: 11 } }, grid: { display: false } }
      }
    }
  });

  makeChart("c-p4-ratings", {
    type: "bar",
    data: {
      labels: ["1 Star", "2 Star", "3 Star", "4 Star", "5 Star"],
      datasets: [{
        label: "Ratings",
        data: [1, 2, 3, 4, 5].map(s => ratDist[s]),
        backgroundColor: PAL.yellow,
        borderRadius: 4
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: PAL.text }, grid: { display: false } },
        y: { ticks: { color: PAL.muted, callback: v => Math.round(v / 1000) + "K" }, grid: { color: PAL.grid } }
      }
    }
  });

  makeChart("c-p4-sentiment", {
    type: "doughnut",
    data: {
      labels: [
        `Positive (${fmtDec(revCnt ? sentDist.Positive / revCnt * 100 : 0, 1)}%)`,
        `Neutral (${fmtDec(revCnt ? sentDist.Neutral / revCnt * 100 : 0, 1)}%)`,
        `Negative (${fmtDec(revCnt ? sentDist.Negative / revCnt * 100 : 0, 1)}%)`
      ],
      datasets: [{
        data: [sentDist.Positive, sentDist.Neutral, sentDist.Negative],
        backgroundColor: [PAL.teal, PAL.yellow, PAL.pink],
        borderColor: "#1B2038", borderWidth: 3
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false, cutout: "60%",
      plugins: {
        legend: { position: "top", labels: { color: PAL.text, font: { size: 11 } } },
        tooltip: { callbacks: { label: c => ` ${fmtInt(c.raw)} reviews` } }
      }
    }
  });
}

// ── PAGE 5 RENDER ─────────────────────────────────────────
function renderP5() {
  const lic = document.getElementById("p5-lic").value;
  const lng = document.getElementById("p5-lang").value;

  const rows = D.p5_cat.filter(r => (lic === "All" || r[1] === lic) && (lng === "All" || r[2] === lng));
  let totTtl = 0, origCnt = 0, licCnt = 0, origHrs = 0, totWhHrs = 0, exp12m = 0, expFut = 0;
  const byGenre = {};
  for (const r of rows) {
    totTtl += r[4]; totWhHrs += r[5]; exp12m += r[8]; expFut += r[9];
    if (r[3]) { origCnt += r[4]; origHrs += r[5]; } else { licCnt += r[4]; }
    if (!byGenre[r[0]]) byGenre[r[0]] = { ttlHrs: 0, cost: 0 };
    byGenre[r[0]].ttlHrs += r[6];
    byGenre[r[0]].cost += r[7];
  }
  const origPct = totWhHrs ? (origHrs / totWhHrs) * 100 : 0;

  document.getElementById("p5-val-ttl").textContent = fmtInt(totTtl);
  document.getElementById("p5-sub-ttl").textContent = `${fmtInt(origCnt)} Originals | ${fmtInt(licCnt)} Licensed`;
  document.getElementById("p5-val-orig").textContent = `${fmtDec(origPct, 2)}%`;
  document.getElementById("p5-sub-orig").textContent = `${fmtInt(origCnt)} Original titles | ${fmtHrsShort(origHrs)} hrs`;
  document.getElementById("p5-val-exp").textContent = fmtInt(exp12m);
  document.getElementById("p5-sub-exp").textContent = `Jun 2026–May 2027 | ${fmtInt(expFut)} total future`;
  document.getElementById("p5-eff-title").textContent = `Watch Hours per $1K Spend | ${lng === "All" ? "All Languages" : lng}`;

  makeChart("c-p5-donut", {
    type: "doughnut",
    data: {
      labels: [
        `Original (${fmtDec(origPct, 2)}%)`,
        `Licensed (${fmtDec(totWhHrs ? 100 - origPct : 0, 2)}%)`
      ],
      datasets: [{
        data: [origHrs, Math.max(0, totWhHrs - origHrs)],
        backgroundColor: [PAL.teal, PAL.purple],
        borderColor: "#1B2038", borderWidth: 3
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false, cutout: "60%",
      plugins: {
        legend: { position: "top", labels: { color: PAL.text, font: { size: 11 } } },
        tooltip: { callbacks: { label: c => ` ${fmtInt(c.raw)} hrs` } }
      }
    }
  });

  const effSorted = Object.entries(byGenre)
    .map(([g, v]) => [g, v.cost ? v.ttlHrs / (v.cost / 1000) : 0])
    .sort((a, b) => b[1] - a[1]);
  makeChart("c-p5-eff", {
    type: "bar",
    data: {
      labels: effSorted.map(x => x[0]),
      datasets: [{
        label: "Hrs / $1K",
        data: effSorted.map(x => Number(x[1].toFixed(3))),
        backgroundColor: effSorted.map((x, idx) => idx === 0 ? PAL.teal : PAL.purple),
        borderRadius: 4
      }]
    },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => ` ${c.raw} hrs per $1K` } } },
      scales: {
        x: { ticks: { color: PAL.muted }, grid: { color: PAL.grid } },
        y: { ticks: { color: PAL.text, font: { size: 10 } }, grid: { display: false } }
      }
    }
  });

  const expFiltered = D.p5_exp_rows
    .filter(r => (lic === "All" || r[2] === lic) && (lng === "All" || r[3] === lng))
    .slice(0, 60);
  document.getElementById("p5-exp-body").innerHTML = expFiltered.length
    ? expFiltered.map(r => `
        <tr>
          <td>${r[0]}</td>
          <td>${r[1]}</td>
          <td>${r[2]}</td>
          <td>${r[4]}</td>
          <td class="num">${fmtDec(r[5], 1)}</td>
        </tr>`).join("")
    : `<tr><td colspan="5" style="text-align:center;color:var(--text-secondary);">No licensed expiries match current filter (Originals have no expiry).</td></tr>`;
}

// ── PAGE 6 RENDER (COHORT + GALLERY) ──────────────────────
function renderP6() {
  const r3 = D.cohort.map(r => r[2]).filter(v => v !== null);
  const r6 = D.cohort.map(r => r[3]).filter(v => v !== null);
  const r12 = D.cohort.map(r => r[4]).filter(v => v !== null);
  const avg = arr => arr.reduce((a, b) => a + b, 0) / arr.length;

  document.getElementById("p6-r3").textContent = `${avg(r3).toFixed(1)}%`;
  document.getElementById("p6-r6").textContent = `${avg(r6).toFixed(1)}%`;
  document.getElementById("p6-r12").textContent = `${avg(r12).toFixed(1)}%`;

  document.getElementById("p6-coh-body").innerHTML = [...D.cohort].reverse().map(r => `
    <tr>
      <td>${r[0]}</td>
      <td class="num">${r[1]}</td>
      <td class="num">${r[2] === null ? '<span style="color:var(--yellow)">Pending</span>' : r[2].toFixed(1) + '%'}</td>
      <td class="num">${r[3] === null ? '<span style="color:var(--yellow)">Pending</span>' : r[3].toFixed(1) + '%'}</td>
      <td class="num">${r[4] === null ? '<span style="color:var(--yellow)">Pending</span>' : r[4].toFixed(1) + '%'}</td>
    </tr>`).join("");
}

// Initialize Slicers & First Page
fillSelect("p1-year", D.meta.years, "All Years");
fillSelect("p1-plan", D.meta.plans, "All Plans");
fillSelect("p2-type", D.meta.types, "All Content Types");
fillSelect("p2-genre", D.meta.genres, "All Genres");
fillSelect("p3-plan", D.meta.plans, "All Plans");
fillSelect("p3-status", D.meta.statuses, "All Status");
fillSelect("p4-device", D.meta.devices, "All Devices");
fillSelect("p4-genre", D.meta.genres, "All Genres");
fillSelect("p5-lic", D.meta.license_types, "All License Types");
fillSelect("p5-lang", D.meta.languages, "All Languages");

renderP1();
