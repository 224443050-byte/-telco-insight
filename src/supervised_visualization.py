
import json
import joblib
import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_curve, roc_auc_score

from src.preprocessing import FEATURES, TARGET


ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data/processed/telco_clean.csv"

MODEL_DIR = ROOT / "models"

MODEL_PATH = MODEL_DIR / "supervised_model.pkl"

OUTPUT_PATH = MODEL_DIR / "supervised_visualization.json"


def generate_visualization():

    df = pd.read_csv(DATA_PATH)

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.4,
        random_state=42,
        stratify=y
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.5,
        random_state=42,
        stratify=y_temp
    )

    model = joblib.load(MODEL_PATH)

    with open(
        MODEL_DIR / "supervised_metrics.json",
        encoding="utf-8"
    ) as file:

        metrics = json.load(file)

    # ROC Curve

    probability = model.predict_proba(X_test)[:, 1]

    fpr, tpr, thresholds = roc_curve(
        y_test,
        probability
    )

    auc = roc_auc_score(
        y_test,
        probability
    )

    if abs(auc - metrics["roc_auc"]) > 0.000001:

        raise ValueError(
            "ROC-AUC berbeda dengan hasil evaluasi sebelumnya."
        )

    roc_data = [

        {
            "x": float(x),
            "y": float(y)
        }

        for x, y in zip(fpr, tpr)
    ]

    # Feature Importance

    preprocessor = model.named_steps[
        "preprocessing"
    ]

    classifier = model.named_steps[
        "classifier"
    ]

    feature_names = (
        preprocessor.get_feature_names_out()
    )

    importance = classifier.feature_importances_

    importance_df = pd.DataFrame({

        "feature": feature_names,

        "importance": importance

    })

    importance_df = importance_df.sort_values(
        "importance",
        ascending=False
    )

    feature_data = []

    for _, row in importance_df.iterrows():

        feature_name = str(row["feature"])

        feature_name = feature_name.replace(
            "numeric__", ""
        )

        feature_name = feature_name.replace(
            "categorical__", ""
        )

        feature_data.append({

            "feature": feature_name,

            "importance": float(row["importance"])

        })

    # Original Feature Importance

    aggregated = {
        feature: 0.0
        for feature in FEATURES
    }

    for item in feature_data:

        name = item["feature"]

        for feature in FEATURES:

            if name == feature or name.startswith(
                feature + "_"
            ):

                aggregated[feature] += item["importance"]

                break

    original_importance = [

        {
            "feature": feature,
            "importance": float(value)
        }

        for feature, value in sorted(
            aggregated.items(),
            key=lambda item: item[1],
            reverse=True
        )

    ]

    # Export JSON

    visualization = {

        "model": metrics["model"],

        "evaluation_dataset": "Testing",

        "testing_samples": int(len(X_test)),

        "roc_curve": {

            "auc": float(auc),

            "points": roc_data

        },

        "feature_importance": feature_data,

        "original_feature_importance": original_importance

    }

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            visualization,
            file,
            indent=4
        )

    print("=" * 50)
    print("SUPERVISED MODEL VISUALIZATION")
    print("=" * 50)

    print("Model:", metrics["model"])
    print("Testing samples:", len(X_test))
    print("ROC-AUC:", round(auc, 4))

    print("\nFeature Importance:\n")

    print(
        pd.DataFrame(original_importance)
        .round(4)
        .to_string(index=False)
    )

    print("\nVisualisasi berhasil disimpan.")

    print("Lokasi:", OUTPUT_PATH)


if __name__ == "__main__":

    generate_visualization()
