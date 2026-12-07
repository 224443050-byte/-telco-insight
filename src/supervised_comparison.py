
import json
import pandas as pd

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

from src.preprocessing import (
    FEATURES,
    TARGET,
    create_preprocessor
)


ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data/processed/telco_clean.csv"
MODEL_DIR = ROOT / "models"


def generate_comparison():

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

    classifiers = {
        "Decision Tree": DecisionTreeClassifier(
            max_depth=5,
            class_weight="balanced",
            random_state=42
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        )
    }

    results = []

    for name, classifier in classifiers.items():

        model = Pipeline([
            ("preprocessing", create_preprocessor()),
            ("classifier", classifier)
        ])

        model.fit(X_train, y_train)

        prediction = model.predict(X_val)

        probability = model.predict_proba(X_val)[:, 1]

        results.append({
            "model": name,

            "accuracy": float(
                accuracy_score(y_val, prediction)
            ),

            "precision": float(
                precision_score(
                    y_val, prediction, zero_division=0
                )
            ),

            "recall": float(
                recall_score(
                    y_val, prediction, zero_division=0
                )
            ),

            "f1_score": float(
                f1_score(
                    y_val, prediction, zero_division=0
                )
            ),

            "roc_auc": float(
                roc_auc_score(y_val, probability)
            )
        })

    best_model = max(
        results,
        key=lambda item: (
            item["f1_score"],
            item["model"] == "Random Forest"
        )
    )

    with open(
        MODEL_DIR / "supervised_metrics.json",
        encoding="utf-8"
    ) as file:

        saved_metrics = json.load(file)

    if best_model["model"] != saved_metrics["model"]:

        raise ValueError(
            "Model terpilih berbeda dengan model sebelumnya. "
            "Periksa dataset dan konfigurasi training."
        )

    comparison = {
        "evaluation_dataset": "Validation",
        "selection_metric": "F1-Score",
        "best_model": best_model["model"],

        "data_split": {
            "training": int(len(X_train)),
            "validation": int(len(X_val)),
            "testing": int(len(X_test))
        },

        "models": results
    }

    with open(
        MODEL_DIR / "supervised_comparison.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(comparison, file, indent=4)

    print("\nMODEL COMPARISON\n")

    print(
        pd.DataFrame(results)
        .round(4)
        .to_string(index=False)
    )

    print("\nModel terbaik:", best_model["model"])

    print(
        "F1-Score:",
        round(best_model["f1_score"], 4)
    )

    print("\nHasil perbandingan berhasil disimpan.")


if __name__ == "__main__":
    generate_comparison()
