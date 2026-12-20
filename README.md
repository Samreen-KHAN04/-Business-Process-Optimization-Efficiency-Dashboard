# 📊 Business Process Optimization & Efficiency Dashboard

An interactive, AI-assisted **Power BI** and **Python** analytics solution built to uncover operational bottlenecks, high-cost workflow stages, redundant tasks, and statistical anomalies across business operations.

---

## 📌 Project Overview
Organizations lose significant time and budget due to hidden delays in multi-step workflows. This dashboard transforms granular process execution logs into an executive decision-making system across **three interactive pages**:

1. **Overview (`Business Process Optimization & Efficiency`):** Tracks high-level KPIs, step-level lead times, owner-level costs, hourly cost trends, task status distribution, and a *Process Priority Matrix*.
2. **AI Anomaly Detection & Risk Scoring:** Integrates a custom **Python (`pandas`, `numpy`, `matplotlib`)** visual inside Power BI to score every task (0–100) using standardized Z-scores and delay penalties, separating **Normal**, **Watchlist**, and **Anomaly (Bottleneck)** tasks.
3. **Task Table & Recommendations:** Provides granular task-level drill-down (`Cost_Per_Min`, `Bottleneck_Flag`, `Redundancy_Flag`) paired with four concrete operational optimization recommendations.

---

## 📈 Executive KPIs & Key Findings (50 Tasks Analyzed)
* **Total Tasks:** `50` across core workflows (*Order Fulfillment, Inventory Check, Invoice Processing, Customer Onboarding, Procurement, IT Support*)
* **Average Lead Time:** `35.30 min` per task
* **Total Operational Cost:** `$2,026` (`$2K`) across `1,765` total processing minutes
* **Cost per Task:** `$40.52` average expenditure
* **Completion Rate:** `64%` (`32 Completed`, `8 In Progress`, `6 Pending`, `4 Delayed`)
* **AI Anomaly Detection Results:** `8 Anomalies Flagged` (`Score ≥ 55`) and `4 Watchlist` tasks out of `50` analyzed, with a strong linear correlation between duration and cost (`R² = 0.95`).

---

## 💡 Actionable Optimization Recommendations
1. **Automate Approvals:** *Budget Approval* (`75m, $92`), *Approval* (`65m, $80`), and *Reorder Approval* (`50m, $75`) are the top bottlenecks—implement rule-based auto-approval workflows.
2. **Streamline Inventory Check:** Drives **7 of 16 bottlenecks** (`avg 51.9 min`, `$60.50/task`). Replace manual counts with barcode scanning and real-time sync.
3. **Remove Redundant Work:** **9 tasks (`18%`)** are flagged for redundancy (*Verification, Re-Verification, Manual Entry, Update*). Introduce OCR and single-pass validation checks.
4. **Rebalance Workload:** Cross-train backup staff for **Priya** and **David**, who currently own the highest-cost and heaviest bottleneck tasks.

---

## 🛠️ Tech Stack & Architecture
* **BI & Visualization:** Microsoft Power BI Desktop (`Fluent2` theme, custom Bookmarks for one-click **Reset Filters**, multi-dimensional slicers for *Process, Status, Owner, Bottleneck Flag*)
* **Statistical Modeling & Visuals:** Python (`pandas`, `numpy`, `matplotlib`) embedded directly via Power BI's Python visual engine
* **Data Preparation:** Structured operational logs with calculated `Duration_Min`, `Cost_Per_Min`, `Bottleneck_Flag`, and `Redundancy_Flag`

---

## 📂 Repository Structure
```text
├── BA_1_-_Business_Process_optimization.pbix   # Main Power BI Desktop report (3 pages)
├── scripts/
│   └── anomaly_detection.py                    # Python Z-score & risk-scoring visual script
├── screenshots/
│   ├── 01_overview.png                         # Page 1: Executive Overview & Priority Matrix
│   ├── 02_ai_anomaly_detection.png             # Page 2: Python Anomaly Scatter & Top 8 Risk Ranking
│   └── 03_task_table_recommendations.png       # Page 3: Detailed Task Logs & Action Plan
└── README.md
```

---

## 🚀 How to Run Locally
1. Clone or download this repository and open `BA_1_-_Business_Process_optimization.pbix` in **Power BI Desktop**.
2. To render the **AI Anomaly Detection & Risk Scoring** page, ensure Python is enabled in Power BI (**File > Options and settings > Options > Python scripting**) with `pandas`, `numpy`, and `matplotlib` installed.
3. Use the top slicer bar on the **Overview** page to slice by *Process*, *Status*, *Owner*, or *Bottleneck Flag*, and click the top-right **Reset** button (`Ctrl + Click` in Desktop) to clear all filters.
