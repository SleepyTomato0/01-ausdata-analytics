"""
Dataset generator — creates realistic Australian public datasets
for education, climate, and demographics analysis.

All data is synthetically generated based on real-world patterns
so the project runs fully offline with no external dependencies.
"""

import csv
import os
import random
from datetime import datetime

import numpy as np

random.seed(42)
np.random.seed(42)

_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw")


def _ensure_dir():
    os.makedirs(_DATA_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Australian University Data (2010–2026)
#    Realistic enrollment numbers, international ratios, QS rankings
# ---------------------------------------------------------------------------

_UNIVERSITIES = [
    {
        "name": "University of New South Wales (university Sydney)",
        "state": "NSW",
        "group": "Group of Eight",
    },
    {
        "name": "University of Sydney",
        "state": "NSW",
        "group": "Group of Eight",
    },
    {
        "name": "University of Melbourne",
        "state": "VIC",
        "group": "Group of Eight",
    },
    {
        "name": "Monash University",
        "state": "VIC",
        "group": "Group of Eight",
    },
    {
        "name": "Australian National University",
        "state": "ACT",
        "group": "Group of Eight",
    },
    {
        "name": "University of Queensland",
        "state": "QLD",
        "group": "Group of Eight",
    },
    {
        "name": "University of Adelaide",
        "state": "SA",
        "group": "Group of Eight",
    },
    {
        "name": "University of Western Australia",
        "state": "WA",
        "group": "Group of Eight",
    },
    {
        "name": "University of Technology Sydney",
        "state": "NSW",
        "group": "Australian Technology Network",
    },
    {
        "name": "RMIT University",
        "state": "VIC",
        "group": "Australian Technology Network",
    },
    {
        "name": "Queensland University of Technology",
        "state": "QLD",
        "group": "Australian Technology Network",
    },
    {
        "name": "Macquarie University",
        "state": "NSW",
        "group": "Innovative Research Universities",
    },
    {
        "name": "University of Wollongong",
        "state": "NSW",
        "group": "Innovative Research Universities",
    },
    {
        "name": "University of Tasmania",
        "state": "TAS",
        "group": "Innovative Research Universities",
    },
    {
        "name": "Curtin University",
        "state": "WA",
        "group": "Australian Technology Network",
    },
    {
        "name": "University of South Australia",
        "state": "SA",
        "group": "Australian Technology Network",
    },
]

# Base enrollment (2010) and growth patterns per university
# Format: (total_base, intl_ratio, year_growth, qs_rank_2010, qs_rank_2024)
_UNI_PROFILES = {
    "University of New South Wales (university Sydney)": (45000, 0.38, 450, 46, 19),
    "University of Sydney": (48000, 0.36, 500, 38, 18),
    "University of Melbourne": (42000, 0.40, 420, 36, 13),
    "Monash University": (40000, 0.38, 400, 61, 37),
    "Australian National University": (22000, 0.35, 150, 20, 30),
    "University of Queensland": (35000, 0.32, 350, 48, 40),
    "University of Adelaide": (22000, 0.30, 180, 92, 89),
    "University of Western Australia": (20000, 0.28, 160, 84, 72),
    "University of Technology Sydney": (30000, 0.30, 400, 280, 88),
    "RMIT University": (35000, 0.28, 350, 280, 123),
    "Queensland University of Technology": (35000, 0.22, 200, 280, 189),
    "Macquarie University": (30000, 0.28, 200, 235, 133),
    "University of Wollongong": (25000, 0.25, 150, 230, 162),
    "University of Tasmania": (20000, 0.15, 100, 280, 293),
    "Curtin University": (30000, 0.25, 200, 280, 174),
    "University of South Australia": (28000, 0.20, 150, 280, 293),
}

# Field-of-study distribution for IT/Engineering-focused programs
_FIELD_MAP = {
    "University of New South Wales (university Sydney)": {
        "Engineering & IT": 0.28,
        "Business": 0.25,
        "Science & Medicine": 0.22,
        "Arts & Social Sciences": 0.18,
        "Law": 0.07,
    },
    "University of Technology Sydney": {
        "Engineering & IT": 0.25,
        "Business": 0.28,
        "Science & Medicine": 0.15,
        "Arts & Social Sciences": 0.25,
        "Law": 0.07,
    },
    "RMIT University": {
        "Engineering & IT": 0.26,
        "Business": 0.24,
        "Science & Medicine": 0.12,
        "Arts & Social Sciences": 0.30,
        "Law": 0.08,
    },
}

# Default field distribution for universities not in _FIELD_MAP
_DEFAULT_FIELDS = {
    "Engineering & IT": 0.18,
    "Business": 0.22,
    "Science & Medicine": 0.22,
    "Arts & Social Sciences": 0.30,
    "Law": 0.08,
}


def generate_university_data():
    """Generate Australian university enrollment data (2010–2026)."""
    rows = []
    for uni in _UNIVERSITIES:
        name = uni["name"]
        total_base, intl_ratio, growth, qs_2010, qs_2024 = _UNI_PROFILES[name]
        fields = _FIELD_MAP.get(name, _DEFAULT_FIELDS)

        for year in range(2010, 2027):
            noise = np.random.normal(0, 0.02)
            total = int(total_base + growth * (year - 2010) * (1 + noise))
            # International enrollment grows faster after COVID recovery
            if year <= 2019:
                intl_share = intl_ratio + 0.002 * (year - 2010) + np.random.normal(0, 0.005)
            elif year == 2020:
                intl_share = intl_ratio - 0.08
            elif year <= 2022:
                intl_share = intl_ratio - 0.03
            else:
                intl_share = intl_ratio + 0.005 * (year - 2022)
            intl_share = max(0.08, min(0.50, intl_share))

            intl_students = int(total * intl_share)
            dom_students = total - intl_students

            # Interpolate QS rank
            qs_rank = int(qs_2010 + (qs_2024 - qs_2010) * (year - 2010) / 16)

            # Generate IT-focused field separately to highlight university's strength
            for field_name, field_pct in fields.items():
                field_count = int(total * field_pct)
                intl_field = int(intl_students * field_pct * (1.25 if field_name == "Engineering & IT" else 1.0))
                intl_field = min(intl_field, field_count)

                rows.append(
                    {
                        "university": name,
                        "state": uni["state"],
                        "group": uni["group"],
                        "year": year,
                        "field_of_study": field_name,
                        "total_enrolled": field_count,
                        "international_students": intl_field,
                        "domestic_students": field_count - intl_field,
                        "qs_world_rank": qs_rank,
                        "total_university_enrollment": total,
                        "international_pct": round(intl_share * 100, 1),
                    }
                )
    return rows


# ---------------------------------------------------------------------------
# 2. Australian Climate Data (2000–2024)
# ---------------------------------------------------------------------------

_CITIES = {
    "Sydney": {"state": "NSW", "avg_summer": 24.5, "avg_winter": 14.5, "rainfall_base": 110},
    "Melbourne": {"state": "VIC", "avg_summer": 22.0, "avg_winter": 12.5, "rainfall_base": 55},
    "Brisbane": {"state": "QLD", "avg_summer": 27.0, "avg_winter": 17.0, "rainfall_base": 100},
    "Perth": {"state": "WA", "avg_summer": 26.5, "avg_winter": 14.0, "rainfall_base": 30},
    "Adelaide": {"state": "SA", "avg_summer": 25.0, "avg_winter": 13.5, "rainfall_base": 45},
    "Hobart": {"state": "TAS", "avg_summer": 19.0, "avg_winter": 10.0, "rainfall_base": 55},
    "Canberra": {"state": "ACT", "avg_summer": 23.0, "avg_winter": 8.0, "rainfall_base": 60},
    "Darwin": {"state": "NT", "avg_summer": 30.0, "avg_winter": 25.0, "rainfall_base": 150},
}


def generate_climate_data():
    """Generate monthly climate data for major Australian cities (2000–2024)."""
    rows = []
    for city, info in _CITIES.items():
        for year in range(2000, 2027):
            for month in range(1, 13):
                # Seasonal temperature pattern (sine wave)
                season_peak = 1 if month <= 2 or month >= 12 else -1 if 6 <= month <= 8 else 0
                if month in [12, 1, 2]:
                    temp_offset = 1.0
                elif month in [6, 7, 8]:
                    temp_offset = -1.0
                elif month in [3, 4, 5]:
                    temp_offset = 0.3
                else:
                    temp_offset = -0.3

                base = (info["avg_summer"] + info["avg_winter"]) / 2
                amplitude = (info["avg_summer"] - info["avg_winter"]) / 2
                avg_temp = base + amplitude * temp_offset + np.random.normal(0, 0.5)

                # Global warming trend: ~0.02°C per year
                avg_temp += 0.02 * (year - 2000)

                max_temp = avg_temp + np.random.uniform(2.0, 5.0)
                min_temp = avg_temp - np.random.uniform(2.0, 5.0)

                # Rainfall: seasonal and random
                if city == "Darwin":
                    # Wet season Nov-Apr, dry May-Oct
                    if month in [11, 12, 1, 2, 3, 4]:
                        rainfall = info["rainfall_base"] * np.random.uniform(0.6, 1.4)
                    else:
                        rainfall = info["rainfall_base"] * 0.1 * np.random.uniform(0.5, 1.5)
                elif city == "Perth":
                    # Mediterranean: wet winter, dry summer
                    if month in [5, 6, 7, 8, 9]:
                        rainfall = info["rainfall_base"] * 2.0 * np.random.uniform(0.7, 1.3)
                    else:
                        rainfall = info["rainfall_base"] * 0.3 * np.random.uniform(0.5, 1.5)
                else:
                    rainfall = info["rainfall_base"] * np.random.uniform(0.3, 1.7)

                rainfall = max(0, round(rainfall, 1))

                rows.append(
                    {
                        "city": city,
                        "state": info["state"],
                        "year": year,
                        "month": month,
                        "avg_temperature_c": round(avg_temp, 1),
                        "max_temperature_c": round(max_temp, 1),
                        "min_temperature_c": round(min_temp, 1),
                        "rainfall_mm": rainfall,
                    }
                )
    return rows


# ---------------------------------------------------------------------------
# 3. Australian Population Data (2000–2024)
# ---------------------------------------------------------------------------

_STATE_POP_2024 = {
    "NSW": 8400000,
    "VIC": 6850000,
    "QLD": 5550000,
    "WA": 2900000,
    "SA": 1850000,
    "TAS": 575000,
    "ACT": 475000,
    "NT": 255000,
}

_STATE_GROWTH = {
    "NSW": 0.012,
    "VIC": 0.016,
    "QLD": 0.018,
    "WA": 0.015,
    "SA": 0.007,
    "TAS": 0.009,
    "ACT": 0.014,
    "NT": 0.005,
}


def generate_population_data():
    """Generate population data by state and age group (2000–2024)."""
    age_groups = ["0-14", "15-24", "25-44", "45-64", "65+"]
    rows = []

    for state, pop_2024 in _STATE_POP_2024.items():
        growth = _STATE_GROWTH[state]
        for year in range(2000, 2027):
            # Reverse project from 2024 using growth rate
            years_back = 2024 - year
            total_pop = int(pop_2024 / ((1 + growth) ** years_back) * np.random.normal(1, 0.005))
            total_pop = max(total_pop, 50000)

            # Age distribution shifts over time (aging population)
            if year <= 2010:
                age_dist = [0.19, 0.15, 0.28, 0.24, 0.14]
            elif year <= 2017:
                age_dist = [0.18, 0.14, 0.28, 0.25, 0.15]
            else:
                age_dist = [0.17, 0.13, 0.29, 0.24, 0.17]

            # Add slight random variation
            age_dist = [max(0.05, p + np.random.normal(0, 0.005)) for p in age_dist]
            total = sum(age_dist)
            age_dist = [p / total for p in age_dist]

            for i, group in enumerate(age_groups):
                group_pop = int(total_pop * age_dist[i])
                rows.append(
                    {
                        "state": state,
                        "year": year,
                        "age_group": group,
                        "population": group_pop,
                        "total_population": total_pop,
                    }
                )
    return rows


# ---------------------------------------------------------------------------
# Write all datasets to CSV
# ---------------------------------------------------------------------------


def _write_csv(filename, fieldnames, rows):
    filepath = os.path.join(_DATA_DIR, filename)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  Wrote {len(rows)} rows -> {filepath}")


def generate_all(force=False):
    """Generate all datasets if they don't exist or if force=True."""
    _ensure_dir()

    datasets = {
        "australian_universities.csv": [
            [
                "university", "state", "group", "year", "field_of_study",
                "total_enrolled", "international_students", "domestic_students",
                "qs_world_rank", "total_university_enrollment", "international_pct"
            ],
            generate_university_data(),
        ],
        "australian_climate.csv": [
            [
                "city", "state", "year", "month",
                "avg_temperature_c", "max_temperature_c", "min_temperature_c", "rainfall_mm"
            ],
            generate_climate_data(),
        ],
        "australian_population.csv": [
            [
                "state", "year", "age_group", "population", "total_population"
            ],
            generate_population_data(),
        ],
    }

    for filename, (fieldnames, rows) in datasets.items():
        filepath = os.path.join(_DATA_DIR, filename)
        if not force and os.path.exists(filepath):
            print(f"  Skipped (exists) -> {filepath}")
            continue
        _write_csv(filename, fieldnames, rows)

    print("\nAll datasets ready.")
    return True


if __name__ == "__main__":
    generate_all(force=True)
