
import json
import pandas as pd

from pathlib import Path
from src.preprocessing import (
    FEATURES,
    TARGET,
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES
)


ROOT = Path(__file__).resolve().parent.parent

RAW_PATH = (
    ROOT / "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv"
)

CLEAN_PATH = (
    ROOT / "data/processed/telco_clean.csv"
)

REPORT_PATH = (
    ROOT / "docs/data_quality.json"
)


def generate_report():

    raw = pd.read_csv(RAW_PATH)
    clean = pd.read_csv(CLEAN_PATH)

    raw_check = raw.copy()

    raw_check["TotalCharges"] = pd.to_numeric(
        raw_check["TotalCharges"],
        errors="coerce"
    )

    target_counts = clean[TARGET].value_counts()

    numeric_summary = {}

    for feature in NUMERIC_FEATURES:

        numeric_summary[feature] = {
            "minimum": round(float(clean[feature].min()), 2),
            "maximum": round(float(clean[feature].max()), 2),
            "mean": round(float(clean[feature].mean()), 2),
            "median": round(float(clean[feature].median()), 2),
            "std": round(float(clean[feature].std()), 2)
        }

    categorical_summary = {}

    for feature in CATEGORICAL_FEATURES:

        counts = clean[feature].value_counts()

        categorical_summary[feature] = {
            str(key): int(value)
            for key, value in counts.items()
        }

    report = {

        "dataset": "Telco Customer Churn",

        "raw_data": {

            "rows": int(len(raw)),
            "columns": int(len(raw.columns)),

            "missing_values": int(
                raw_check.isna().sum().sum()
            ),

            "duplicate_rows": int(
                raw_check.duplicated().sum()
            )
        },

        "cleaned_data": {

            "rows": int(len(clean)),
            "columns": int(len(clean.columns)),

            "missing_values": int(
                clean.isna().sum().sum()
            ),

            "identical_feature_target_rows": int(
                clean.duplicated().sum()
            )
        },

        "cleaning_summary": {

            "removed_rows": int(len(raw) - len(clean)),

            "retained_percentage": round(
                len(clean) / len(raw) * 100,
                2
            )
        },

        "features": {

            "total": len(FEATURES),
            "numerical": NUMERIC_FEATURES,
            "categorical": CATEGORICAL_FEATURES,
            "target": TARGET
        },

        "target_distribution": {

            "no_churn": int(target_counts.get(0, 0)),

            "churn": int(target_counts.get(1, 0)),

            "churn_rate": round(
                float(clean[TARGET].mean() * 100),
                2
            )
        },

        "numerical_statistics": numeric_summary,

        "categorical_distribution": categorical_summary
    }

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(REPORT_PATH, "w", encoding="utf-8") as file:

        json.dump(report, file, indent=4)

    return report


if __name__ == "__main__":

    report = generate_report()

    print(json.dumps(report, indent=4))

    print("\nData quality report berhasil dibuat.")
    print("Lokasi:", REPORT_PATH)
