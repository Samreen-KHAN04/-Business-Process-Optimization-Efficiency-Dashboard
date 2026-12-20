import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

df = dataset.copy()

# Normalize numeric columns safely (handles slicer filtering & blank values)
df["Duration_Min"] = pd.to_numeric(df["Duration_Min"], errors="coerce")
df["Cost"] = pd.to_numeric(df["Cost"], errors="coerce")
df = df.dropna(subset=["Duration_Min", "Cost"]).reset_index(drop=True)

# Handle edge case: too few rows after Power BI slicer filtering
if len(df) < 3:
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.axis("off")
    ax.text(
        0.5, 0.5,
        f"Select at least 3 tasks to run anomaly detection (currently {len(df)}).",
        ha="center", va="center", fontsize=12, color="#475569",
    )
    plt.tight_layout()
    plt.show()
else:
    # 1. Compute standardized Z-scores for Duration & Cost
    dur_mean, dur_std = df["Duration_Min"].mean(), df["Duration_Min"].std(ddof=0)
    cost_mean, cost_std = df["Cost"].mean(), df["Cost"].std(ddof=0)

    df["z_dur"] = (df["Duration_Min"] - dur_mean) / (dur_std if dur_std > 0 else 1.0)
    df["z_cost"] = (df["Cost"] - cost_mean) / (cost_std if cost_std > 0 else 1.0)

    # 2. One-sided Euclidean anomaly distance + small operational delay penalty
    delay_bonus = np.where(df["Status"].astype(str).str.lower() == "delayed", 0.25, 0.0)
    raw_score = np.sqrt(np.maximum(df["z_dur"], 0) ** 2 + np.maximum(df["z_cost"], 0) ** 2) + delay_bonus

    # Normalize risk score to 0-100 scale for executive readability
    max_s = raw_score.max() if raw_score.max() > 0 else 1.0
    df["Risk_Score"] = (raw_score / max_s) * 100.0

    # 3. Assign AI Risk Tiers (clear 3-tier separation)
    df["Risk_Tier"] = np.select(
        [
            df["Risk_Score"] >= 55,
            df["Risk_Score"] >= 22,
        ],
        ["Anomaly (Bottleneck)", "Watchlist"],
        default="Normal",
    )

    palette = {
        "Normal": "#2563EB",
        "Watchlist": "#D97706",
        "Anomaly (Bottleneck)": "#DC2626",
    }

    # --- Plot Styling ---
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.5, 5.2), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("#FFFFFF")

    # ---- Left Panel: Lead Time vs. Cost Anomaly Detection ----
    ax1.set_facecolor("#F8FAFC")
    ax1.grid(True, linestyle="--", linewidth=0.6, color="#CBD5E1", alpha=0.8, zorder=0)

    # Normal operating region ellipse (1.5 SD around mean)
    if dur_std > 0 and cost_std > 0:
        ellipse = Ellipse(
            (dur_mean, cost_mean),
            width=3.0 * dur_std,
            height=3.0 * cost_std,
            edgecolor="#64748B",
            facecolor="#E2E8F0",
            alpha=0.28,
            linestyle="--",
            linewidth=1.2,
            zorder=1,
            label="Normal Zone (±1.5 SD)",
        )
        ax1.add_patch(ellipse)

    # Linear regression trend line (Cost vs Duration)
    r2_text = ""
    if dur_std > 0:
        slope, intercept = np.polyfit(df["Duration_Min"], df["Cost"], 1)
        x_line = np.linspace(df["Duration_Min"].min(), df["Duration_Min"].max(), 50)
        y_line = slope * x_line + intercept
        y_pred = slope * df["Duration_Min"] + intercept
        ss_res = np.sum((df["Cost"] - y_pred) ** 2)
        ss_tot = np.sum((df["Cost"] - cost_mean) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        r2_text = f" (R² = {r2:.2f})"
        ax1.plot(
            x_line, y_line, color="#0F172A", linewidth=1.4, linestyle="-",
            alpha=0.75, zorder=2, label=f"Trend{r2_text}"
        )

    # Mean crosshair lines
    ax1.axvline(dur_mean, color="#94A3B8", linestyle=":", linewidth=1.0, zorder=1)
    ax1.axhline(cost_mean, color="#94A3B8", linestyle=":", linewidth=1.0, zorder=1)

    # Scatter points by tier
    for tier in ["Normal", "Watchlist", "Anomaly (Bottleneck)"]:
        sub = df[df["Risk_Tier"] == tier]
        if not sub.empty:
            size = 95 if tier == "Anomaly (Bottleneck)" else (70 if tier == "Watchlist" else 52)
            ax1.scatter(
                sub["Duration_Min"], sub["Cost"],
                c=palette[tier], s=size, alpha=0.88,
                edgecolors="#FFFFFF", linewidth=1.0, zorder=3,
                label=f"{tier} ({len(sub)})",
            )

    # Label top 5 highest-risk tasks with compact ID badges linked to the right panel
    top_label = df.nlargest(min(5, len(df)), "Risk_Score").reset_index(drop=True)
    badge_offsets = [(-22, 8), (14, -12), (-24, 10), (24, -10), (-26, 10)]
    for i, row in top_label.iterrows():
        dx, dy = badge_offsets[i % len(badge_offsets)]
        label = str(row["Task_ID"]) if "Task_ID" in df.columns else str(row["Step"])[:10]
        ax1.annotate(
            label,
            xy=(row["Duration_Min"], row["Cost"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.8,
            fontweight="bold",
            color="#0F172A",
            ha="center",
            va="center",
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.7, shrinkA=0, shrinkB=4),
            bbox=dict(boxstyle="round,pad=0.2", fc="#FFFFFF", ec="#DC2626", alpha=0.92, lw=0.7),
            zorder=4,
        )

    ax1.set_title("AI Anomaly Detection: Lead Time vs. Cost", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10, loc="left")
    ax1.set_xlabel("Duration (Minutes)", fontsize=9.5, fontweight="bold", color="#334155")
    ax1.set_ylabel("Cost ($)", fontsize=9.5, fontweight="bold", color="#334155")
    ax1.set_xlim(left=max(0, df["Duration_Min"].min() - 6), right=df["Duration_Min"].max() + 10)
    ax1.set_ylim(bottom=max(0, df["Cost"].min() - 6), top=df["Cost"].max() + 10)
    ax1.tick_params(colors="#475569", labelsize=8.5)
    ax1.legend(loc="upper left", fontsize=7.6, frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # ---- Right Panel: Top 8 Highest-Risk Tasks Ranked (unique y positions) ----
    top_n = df.nlargest(min(8, len(df)), "Risk_Score").iloc[::-1].reset_index(drop=True)
    y_pos = np.arange(len(top_n))
    labels = []
    for _, r in top_n.iterrows():
        p = str(r["Process"])
        p_short = f"{p[:11]}." if len(p) > 12 else p
        tid = f"{r['Task_ID']} · " if "Task_ID" in df.columns else ""
        labels.append(f"{tid}{p_short} — {r['Step']}")
    colors = [palette[t] for t in top_n["Risk_Tier"]]

    ax2.set_facecolor("#F8FAFC")
    ax2.grid(axis="x", linestyle="--", linewidth=0.6, color="#CBD5E1", alpha=0.8, zorder=0)
    bars = ax2.barh(y_pos, top_n["Risk_Score"], color=colors, height=0.62, edgecolor="#FFFFFF", linewidth=0.6, zorder=3)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=7.8, color="#1E293B")

    ax2.axvline(55, color="#DC2626", linestyle="--", linewidth=1.0, alpha=0.65, zorder=2)
    ax2.text(56.5, -0.62, "Anomaly ≥55", fontsize=7.4, color="#DC2626", fontweight="bold")

    for bar, score, st in zip(bars, top_n["Risk_Score"], top_n["Status"]):
        ax2.text(
            score + 1.8, bar.get_y() + bar.get_height() / 2,
            f"{score:.1f}  ({st})",
            va="center", ha="left", fontsize=7.6, color="#1E293B", fontweight="bold",
        )

    ax2.set_xlim(0, 134)
    ax2.set_ylim(-0.85, len(top_n) - 0.35)
    ax2.set_title("Top 8 High-Risk Tasks (Score 0–100)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10, loc="left")
    ax2.set_xlabel("Composite Anomaly Score (Z-score + Delay Weight)", fontsize=9, fontweight="bold", color="#334155")
    ax2.tick_params(axis="x", labelsize=8.5, colors="#475569")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    n_anom = int((df["Risk_Tier"] == "Anomaly (Bottleneck)").sum())
    n_watch = int((df["Risk_Tier"] == "Watchlist").sum())
    fig.suptitle(
        f"Process Intelligence Summary: {len(df)} Tasks Analyzed  |  {n_anom} Anomalies Flagged  |  {n_watch} Watchlist",
        fontsize=10.5, fontweight="bold", color="#334155", y=0.975,
    )

    plt.tight_layout(rect=[0, 0.01, 1, 0.935])
    plt.show()


# Epilog - Auto Generated #
os.chdir(u'C:/Users/Administrator/PythonEditorWrapper_54da36f4-17ed-4626-8316-96d468976017')
