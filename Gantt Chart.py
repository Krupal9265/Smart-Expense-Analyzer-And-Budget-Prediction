import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ── Data ──────────────────────────────────────────────────────────────
tasks = [
    "Problem Identification\n& Requirement Analysis",
    "Dataset Search\nfrom Kaggle",
    "Data Cleaning\n& Modification",
    "ML Model\nGeneration",
    "UI Design\n& Login Page",
    "Dashboard, Prediction\n& Monthly Charts",
    "Screenshots\n& Documentation",
    "Any Improvements\n"
]

# [start_week, end_week] (1-indexed, end is inclusive)
schedule = [
    [1, 1],   # Task 1 – Week 1
    [2, 2],   # Task 2 – Week 2
    [3, 3],   # Task 3 – Week 3
    [4, 4],   # Task 4 – Week 4
    [5, 5],   # Task 5 – Week 5
    [6, 6],   # Task 6 – Week 6
    [7, 7],   # Task 7 – Week 7
    [8, 8],   # Task 8 – Week 8
]

# Status
status = [
    "Completed",    # Week 1
    "Completed",    # Week 2
    "Completed",    # Week 3
    "Completed",    # Week 4
    "Completed",    # Week 5 – UI Design & Login Page
    "Completed",  # Week 6 – Dashboard, Prediction & Monthly Charts
    "Completed",    # Week 7
    "In Progress",  # Week 8 – Any Improvements
]

colors = {
    "Completed"   : "#4CAF50",   # Green
    "In Progress" : "#FF9800",   # Orange
}

weeks       = 8
week_labels = [f"Week {i}" for i in range(1, weeks + 1)]

# ── Figure Setup ──────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 7))
fig.patch.set_facecolor("#1e1e2e")
ax.set_facecolor("#1e1e2e")

y_positions = list(range(len(tasks)))

# ── Draw Bars ─────────────────────────────────────────────────────────
for i, (task, (start, end), stat) in enumerate(
        zip(tasks, schedule, status)):

    duration = end - start + 1

    ax.barh(
        i,
        duration,
        left=start - 1,
        height=0.5,
        color=colors[stat],
        edgecolor="white",
        linewidth=0.8,
        alpha=0.9
    )

    # ── Label inside bar based on status ──────────────────────────────
    if stat == "In Progress":
        bar_label = "  ⏳  In Progress"
    else:
        bar_label = "  ✔  Completed"

    ax.text(
        start - 1 + duration / 2,
        i,
        bar_label,
        va="center", ha="center",
        color="white",
        fontsize=9,
        fontweight="bold"
    )

# ── Week Grid Lines ───────────────────────────────────────────────────
for w in range(weeks + 1):
    ax.axvline(w, color="#444466", linewidth=0.7, linestyle="--")

# ── Axes Formatting ───────────────────────────────────────────────────
ax.set_yticks(y_positions)
ax.set_yticklabels(tasks, color="white", fontsize=10)

# ── Bottom x-axis: Week 1 to Week 8 ──────────────────────────────────
ax.set_xticks([w + 0.5 for w in range(weeks)])
ax.set_xticklabels(week_labels, color="white", fontsize=10)

ax.set_xlim(0, weeks)
ax.set_ylim(-1.0, len(tasks) - 0.5)
ax.invert_yaxis()

# ── Title & Labels ────────────────────────────────────────────────────
ax.set_title(
    "📊  Smart Expense Analyzer – Project Gantt Chart\n"
    "Project Duration: 8 Weeks  |  Completed: 05-03-2026",
    color="white", fontsize=14, fontweight="bold", pad=20
)
ax.set_xlabel("Week Number", color="white", fontsize=11)
ax.set_ylabel("Project Tasks", color="white", fontsize=11)

# ── Tick Colors ───────────────────────────────────────────────────────
ax.tick_params(colors="white")
for spine in ax.spines.values():
    spine.set_edgecolor("#444466")

# ── Legend ────────────────────────────────────────────────────────────
legend_patches = [
    mpatches.Patch(color="#4CAF50", label="✔  Completed"),
    mpatches.Patch(color="#FF9800", label="⏳  In Progress"),
]
ax.legend(
    handles=legend_patches,
    loc="upper right",
    facecolor="#2e2e3e",
    edgecolor="white",
    labelcolor="white",
    fontsize=10
)

# ── W1 to W8 Annotations on TOP of chart ─────────────────────────────
for w in range(weeks):
    ax.text(
        w + 0.5, -0.6,          # ← fixed y position so all W labels show
        f"W{w+1}",
        ha="center", va="center",
        color="white",
        fontsize=10,
        fontweight="bold",
        bbox=dict(
            boxstyle="round,pad=0.3",
            facecolor="#444466",
            edgecolor="white",
            linewidth=0.8
        )
    )

plt.tight_layout()
plt.savefig("gantt_chart.png", dpi=150,
            bbox_inches="tight", facecolor="#1e1e2e")
plt.show()
print("✅ Gantt Chart saved as gantt_chart.png")