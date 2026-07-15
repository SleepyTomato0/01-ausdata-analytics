"""
Publication-quality visualization module.

Each plotter class produces figures focused on a specific dataset
and saves them to the reports/ directory.
"""

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for script usage
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np

sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"

_REPORT_DIR = Path(__file__).resolve().parent.parent.parent / "reports"


class BasePlotter:
    """Shared plot utilities."""

    def __init__(self):
        _REPORT_DIR.mkdir(parents=True, exist_ok=True)

    def save(self, fig, filename: str):
        path = _REPORT_DIR / filename
        fig.savefig(path)
        plt.close(fig)
        print(f"  Saved plot -> {path}")
        return path


# ---------------------------------------------------------------------------
# University / Education plots
# ---------------------------------------------------------------------------


class UniversityPlotter(BasePlotter):
    """Plots for Australian university enrollment and ranking data."""

    def enrollment_trend(self, df: pd.DataFrame, universities: list[str] = None):
        """Total enrollment trend over time for selected universities."""
        if universities:
            df = df[df["university"].isin(universities)]
        yearly = df.groupby(["year", "university"], as_index=False)["total_enrolled"].sum()

        fig, ax = plt.subplots(figsize=(12, 6))
        for uni in yearly["university"].unique():
            data = yearly[yearly["university"] == uni]
            ax.plot(data["year"], data["total_enrolled"] / 1000, label=uni, linewidth=2)

        ax.set_title("University Enrollment Trends (2010–2024)", fontsize=14, fontweight="bold")
        ax.set_xlabel("Year")
        ax.set_ylabel("Total Enrolled Students (thousands)")
        ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=9)
        ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f"))
        fig.tight_layout()
        return self.save(fig, "enrollment_trend.png")

    def international_ratio_comparison(self, df: pd.DataFrame):
        """Bar chart of international student percentage by university."""
        latest_year = df["year"].max()
        latest = df[df["year"] == latest_year].drop_duplicates(subset=["university", "international_pct"])
        latest = latest.sort_values("international_pct")

        fig, ax = plt.subplots(figsize=(10, 7))
        bars = ax.barh(latest["university"], latest["international_pct"], height=0.7)
        ax.set_title(f"International Student Ratio by University ({latest_year})", fontsize=13, fontweight="bold")
        ax.set_xlabel("International Students (%)")

        # Color the bar for university differently
        for i, uni in enumerate(latest["university"]):
            if "university" in uni:
                bars[i].set_color("#1a5276")
                bars[i].set_edgecolor("black")
                bars[i].set_linewidth(1.5)

        fig.tight_layout()
        return self.save(fig, "international_ratio.png")

    def qs_rank_heatmap(self, df: pd.DataFrame):
        """Heatmap of QS world rankings over time."""
        rank_df = df[["university", "year", "qs_world_rank"]].drop_duplicates()
        pivot = rank_df.pivot_table(
            index="university", columns="year", values="qs_world_rank", aggfunc="first"
        )
        # Show every 2 years for readability
        cols = [c for c in pivot.columns if (c - 2010) % 2 == 0]
        pivot = pivot[cols]

        fig, ax = plt.subplots(figsize=(14, 8))
        sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlGnBu_r", linewidths=0.5,
                    ax=ax, cbar_kws={"label": "QS World Rank (lower is better)"})
        ax.set_title("QS World University Ranking Evolution (2010–2024)", fontsize=13, fontweight="bold")
        ax.set_ylabel("")
        fig.tight_layout()
        return self.save(fig, "qs_rank_heatmap.png")

    def field_distribution(self, df: pd.DataFrame, universities: list[str] = None):
        """Stacked bar of field-of-study distribution."""
        if universities:
            df = df[df["university"].isin(universities)]
        latest_year = df["year"].max()
        fields = df[df["year"] == latest_year].groupby(["university", "field_of_study"])["total_enrolled"].sum().reset_index()
        pivot = fields.pivot_table(index="university", columns="field_of_study", values="total_enrolled", aggfunc="sum")
        pivot_pct = pivot.div(pivot.sum(axis=1), axis=0) * 100

        fig, ax = plt.subplots(figsize=(12, 6))
        pivot_pct.plot.bar(stacked=True, ax=ax, colormap="viridis", width=0.7)
        ax.set_title(f"Field of Study Distribution ({latest_year})", fontsize=13, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Percentage (%)")
        ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=9)
        fig.tight_layout()
        return self.save(fig, "field_distribution.png")


# ---------------------------------------------------------------------------
# Climate plots
# ---------------------------------------------------------------------------


class ClimatePlotter(BasePlotter):
    """Plots for Australian climate data."""

    def temperature_trend(self, df: pd.DataFrame):
        """Annual average temperature trends across cities."""
        yearly = df.groupby(["year", "city"], as_index=False)["avg_temperature"].mean()

        fig, ax = plt.subplots(figsize=(12, 6))
        for city in yearly["city"].unique():
            data = yearly[yearly["city"] == city]
            ax.plot(data["year"], data["avg_temperature"], label=city, linewidth=1.5, alpha=0.8)

        ax.set_title("Annual Average Temperature Trends in Australian Cities", fontsize=13, fontweight="bold")
        ax.set_xlabel("Year")
        ax.set_ylabel("Temperature (°C)")
        ax.legend(fontsize=9)
        fig.tight_layout()
        return self.save(fig, "temperature_trend.png")

    def rainfall_comparison(self, df: pd.DataFrame):
        """Monthly rainfall patterns across cities."""
        monthly = df.groupby(["city", "month"], as_index=False)["rainfall_mm"].mean()

        fig, ax = plt.subplots(figsize=(12, 6))
        for city in monthly["city"].unique():
            data = monthly[monthly["city"] == city]
            ax.plot(data["month"], data["rainfall_mm"], marker="o", label=city, linewidth=2, markersize=4)

        ax.set_title("Average Monthly Rainfall Patterns", fontsize=13, fontweight="bold")
        ax.set_xlabel("Month")
        ax.set_ylabel("Rainfall (mm)")
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
        ax.legend(fontsize=9)
        fig.tight_layout()
        return self.save(fig, "rainfall_patterns.png")

    def temperature_seasonal_boxplot(self, df: pd.DataFrame):
        """Seasonal temperature distribution per city."""
        df = df.copy()
        df["season"] = df["month"].map({
            12: "Summer", 1: "Summer", 2: "Summer",
            3: "Autumn", 4: "Autumn", 5: "Autumn",
            6: "Winter", 7: "Winter", 8: "Winter",
            9: "Spring", 10: "Spring", 11: "Spring",
        })

        fig, ax = plt.subplots(figsize=(14, 6))
        sns.boxplot(data=df, x="city", y="avg_temperature_c", hue="season", ax=ax,
                    palette="Set2", linewidth=1)
        ax.set_title("Seasonal Temperature Distribution by City", fontsize=13, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Temperature (°C)")
        ax.legend(fontsize=9)
        fig.tight_layout()
        return self.save(fig, "seasonal_temperature_boxplot.png")


# ---------------------------------------------------------------------------
# Population plots
# ---------------------------------------------------------------------------


class PopulationPlotter(BasePlotter):
    """Plots for Australian population and demographics data."""

    def population_growth(self, df: pd.DataFrame):
        """Population growth over time by state."""
        fig, ax = plt.subplots(figsize=(12, 6))
        for state in df["state"].unique():
            data = df[df["state"] == state]
            ax.plot(data["year"], data["population"] / 1_000_000, label=state, linewidth=2)

        ax.set_title("Population Growth by State (2000–2024)", fontsize=13, fontweight="bold")
        ax.set_xlabel("Year")
        ax.set_ylabel("Population (millions)")
        ax.legend(fontsize=9)
        fig.tight_layout()
        return self.save(fig, "population_growth.png")

    def age_pyramid(self, df: pd.DataFrame, state: str = "NSW"):
        """Population age distribution as a horizontal bar chart."""
        latest_year = df["year"].max()
        data = df[(df["state"] == state) & (df["year"] == latest_year)].copy()
        data = data.sort_values("age_group")

        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.barh(data["age_group"], data["population"] / 1_000, height=0.6)
        ax.set_title(f"Age Distribution in {state} ({latest_year})", fontsize=13, fontweight="bold")
        ax.set_xlabel("Population (thousands)")

        # Add value labels
        for bar, val in zip(bars, data["population"]):
            ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2,
                    f"{val:,.0f}", va="center", fontsize=10)

        fig.tight_layout()
        return self.save(fig, f"age_pyramid_{state.lower()}.png")

    def state_comparison_bar(self, df: pd.DataFrame):
        """Bar chart comparing population across states for the latest year."""
        latest_year = df["year"].max()
        data = df[df["year"] == latest_year].drop_duplicates(subset=["state", "population"])
        data = data.sort_values("population")

        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.barh(data["state"], data["population"] / 1_000_000, height=0.6)
        ax.set_title(f"Population by State ({latest_year})", fontsize=13, fontweight="bold")
        ax.set_xlabel("Population (millions)")

        for bar, val in zip(bars, data["population"]):
            ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                    f"{val / 1_000_000:.2f}M", va="center", fontsize=9)

        fig.tight_layout()
        return self.save(fig, "state_population_comparison.png")
