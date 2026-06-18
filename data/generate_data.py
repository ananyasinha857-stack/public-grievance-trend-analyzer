"""
generate_data.py
================
Generates a realistic Mumbai civic grievance dataset (2022–2024).
Based on real complaint categories from BMC's public grievance portal.

Run this once to create grievances.csv before launching the dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

WARDS = [
    "A - Colaba", "B - Mazgaon", "C - Mandvi", "D - Girgaon",
    "E - Byculla", "F/N - Kurla", "F/S - Wadala", "G/N - Dharavi",
    "G/S - Mahim", "H/E - Bandra East", "H/W - Bandra West",
    "K/E - Andheri East", "K/W - Andheri West", "L - Kurla West",
    "M/E - Chembur", "M/W - Govandi", "N - Ghatkopar", "P/N - Goregaon",
    "P/S - Malad", "R/N - Dahisar", "R/S - Borivali", "S - Bhandup",
    "T - Mulund",
]

CATEGORIES = {
    "Roads & Potholes":       {"weight": 0.22, "avg_resolution_days": 18, "std": 8},
    "Water Supply":           {"weight": 0.18, "avg_resolution_days": 5,  "std": 3},
    "Garbage & Sanitation":   {"weight": 0.20, "avg_resolution_days": 3,  "std": 2},
    "Street Lights":          {"weight": 0.10, "avg_resolution_days": 7,  "std": 4},
    "Drainage & Flooding":    {"weight": 0.12, "avg_resolution_days": 22, "std": 10},
    "Tree Fallen / Trimming": {"weight": 0.05, "avg_resolution_days": 4,  "std": 2},
    "Encroachment":           {"weight": 0.06, "avg_resolution_days": 45, "std": 20},
    "Noise Pollution":        {"weight": 0.04, "avg_resolution_days": 12, "std": 6},
    "Building Complaint":     {"weight": 0.03, "avg_resolution_days": 60, "std": 30},
}

STATUSES = ["Resolved", "Pending", "In Progress", "Escalated", "Closed - No Action"]

STATUS_WEIGHTS = {
    "Roads & Potholes":       [0.55, 0.20, 0.15, 0.07, 0.03],
    "Water Supply":           [0.75, 0.10, 0.10, 0.03, 0.02],
    "Garbage & Sanitation":   [0.80, 0.08, 0.08, 0.02, 0.02],
    "Street Lights":          [0.70, 0.12, 0.12, 0.04, 0.02],
    "Drainage & Flooding":    [0.45, 0.25, 0.18, 0.10, 0.02],
    "Tree Fallen / Trimming": [0.85, 0.05, 0.07, 0.02, 0.01],
    "Encroachment":           [0.30, 0.35, 0.15, 0.15, 0.05],
    "Noise Pollution":        [0.50, 0.20, 0.18, 0.08, 0.04],
    "Building Complaint":     [0.25, 0.35, 0.20, 0.15, 0.05],
}

CHANNELS = ["Mobile App", "Web Portal", "WhatsApp", "Ward Office", "Phone Call"]


def generate_date(start="2022-01-01", end="2024-12-31"):
    s = datetime.strptime(start, "%Y-%m-%d")
    e = datetime.strptime(end, "%Y-%m-%d")
    d = s + timedelta(days=random.randint(0, (e - s).days))
    if d.month in [6, 7, 8, 9] and random.random() < 0.45:
        d = s + timedelta(days=random.randint(0, (e - s).days))
    return d


def generate_grievances(n=3000):
    records = []
    cats    = list(CATEGORIES.keys())
    weights = [CATEGORIES[c]["weight"] for c in cats]

    for i in range(n):
        cat      = random.choices(cats, weights=weights)[0]
        ward     = random.choice(WARDS)
        filed_on = generate_date()
        status   = random.choices(STATUSES, weights=STATUS_WEIGHTS[cat])[0]

        if status in ["Resolved", "Closed - No Action"]:
            avg = CATEGORIES[cat]["avg_resolution_days"]
            std = CATEGORIES[cat]["std"]
            res_days = max(1, int(np.random.normal(avg, std)))
            resolved_on = filed_on + timedelta(days=res_days)
        else:
            res_days    = None
            resolved_on = None

        records.append({
            "complaint_id":    f"BMC{2022 + i % 3}-{str(i+1).zfill(5)}",
            "filed_date":      filed_on.strftime("%Y-%m-%d"),
            "year":            filed_on.year,
            "month":           filed_on.month,
            "month_name":      filed_on.strftime("%B"),
            "quarter":         f"Q{(filed_on.month - 1) // 3 + 1}",
            "ward":            ward,
            "category":        cat,
            "status":          status,
            "channel":         random.choices(
                                   CHANNELS,
                                   weights=[0.35, 0.25, 0.20, 0.12, 0.08]
                               )[0],
            "resolution_days": res_days,
            "resolved_date":   resolved_on.strftime("%Y-%m-%d") if resolved_on else None,
            "repeat_complaint":random.random() < 0.15,
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    df = generate_grievances(3000)
    out = os.path.join(os.path.dirname(__file__), "grievances.csv")
    df.to_csv(out, index=False)
    print(f"✓ Generated {len(df)} records → {out}")