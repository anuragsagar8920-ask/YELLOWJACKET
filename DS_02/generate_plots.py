import json
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Clean styling for dashboard-ready charts
sns.set_theme(style="darkgrid")

def generate_case_plots():
    base_dir = os.path.dirname(__file__)
    json_path = os.path.join(base_dir, "demo_cases_summary.json")
    plots_dir = os.path.join(base_dir, "plots")
    os.makedirs(plots_dir, exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Timeline array extract karna (e.g., "2015-2024" -> [2015..2024])
    start_year, end_year = map(int, data["timeline"].split("-"))
    years = np.arange(start_year, end_year + 1)

    for case in data["case_studies"]:
        case_id = case["id"]
        title = case["title"]
        regions = case["regions"]
        region_names = list(regions.keys())

        # Side-by-side Dual Region Comparison Plot
        fig, axes = plt.subplots(1, len(region_names), figsize=(12, 5), sharey=False)
        fig.suptitle(f"{title} ({data['timeline']})", fontsize=14, fontweight="bold")

        if len(region_names) == 1:
            axes = [axes]

        for ax, reg_name in zip(axes, region_names):
            reg_data = np.array(regions[reg_name]["data"])
            stats_info = regions[reg_name]["stats"]
            mk_stats = stats_info["mann_kendall"]
            lr_stats = stats_info["linear_regression"]

            # 1. Actual Data Line + Points
            sns.lineplot(x=years, y=reg_data, marker="o", linewidth=2, ax=ax, label="Observed Data")

            # 2. Linear Regression Trendline
            z = np.polyfit(years, reg_data, 1)
            trend_line = np.polyval(z, years)
            ax.plot(years, trend_line, linestyle="--", color="crimson", linewidth=1.8, label="Linear Trend")

            # 3. Formatting & Statistical Annotation Box
            ax.set_title(reg_name.replace("_", " "), fontsize=11, fontweight="semibold")
            ax.set_xlabel("Year")
            ax.set_ylabel("Value")

            badge_text = (
                f"Trend: {mk_stats['trend'].title()}\n"
                f"MK p-value: {mk_stats['p_value']}\n"
                f"LR p-value: {lr_stats['p_value']}\n"
                f"R²: {lr_stats['r_squared']}"
            )
            ax.text(
                0.04, 0.94, badge_text,
                transform=ax.transAxes,
                fontsize=8.5,
                verticalalignment="top",
                bbox=dict(boxstyle="round,pad=0.4", facecolor="white", alpha=0.85, edgecolor="gray")
            )
            ax.legend(loc="lower right", fontsize=8)

        plt.tight_layout(rect=[0, 0.03, 1, 0.93])
        output_file = os.path.join(plots_dir, f"{case_id}.png")
        plt.savefig(output_file, dpi=150)
        plt.close()
        print(f"Saved plot: {output_file}")

if __name__ == "__main__":
    generate_case_plots()
    print("\n=== All Dashboard Visual Plots Generated Successfully ===")