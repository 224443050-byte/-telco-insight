
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from src.preprocessing import FEATURES


ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data/processed/telco_clean.csv"

MODEL_DIR = ROOT / "models"

MODEL_PATH = MODEL_DIR / "unsupervised_model.pkl"

OUTPUT_PATH = MODEL_DIR / "unsupervised_evaluation.json"


def generate_evaluation():

    df = pd.read_csv(DATA_PATH)

    X = df[FEATURES]

    model = joblib.load(MODEL_PATH)

    X_processed = model.named_steps[
        "preprocessing"
    ].transform(X)

    with open(
        MODEL_DIR / "unsupervised_metrics.json",
        encoding="utf-8"
    ) as file:

        metrics = json.load(file)

    results = []

    for k in range(1, 11):

        kmeans = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        labels = kmeans.fit_predict(
            X_processed
        )

        score = None

        if k >= 2:

            score = float(
                silhouette_score(
                    X_processed,
                    labels
                )
            )

        results.append({

            "k": k,

            "inertia": float(
                kmeans.inertia_
            ),

            "silhouette_score": score

        })

        print(
            f"K = {k} | "
            f"Inertia = {kmeans.inertia_:.4f} | "
            f"Silhouette = {score}"
        )

    candidates = [

        item for item in results

        if item["silhouette_score"] is not None

    ]

    best = max(
        candidates,
        key=lambda item: item["silhouette_score"]
    )

    selected_k = int(metrics["n_clusters"])

    saved_labels = model.predict(X)

    saved_score = silhouette_score(
        X_processed,
        saved_labels
    )

    if best["k"] != selected_k:

        raise ValueError(
            "Jumlah cluster terbaik berbeda "
            "dengan model sebelumnya."
        )

    if not np.isclose(
        saved_score,
        metrics["silhouette_score"],
        atol=0.000001
    ):

        raise ValueError(
            "Silhouette Score berbeda "
            "dengan hasil sebelumnya."
        )

    evaluation = {

        "model": "K-Means",

        "selection_metric": "Silhouette Score",

        "selected_k": selected_k,

        "best_silhouette_score": float(
            best["silhouette_score"]
        ),

        "evaluations": results

    }

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            evaluation,
            file,
            indent=4
        )

    print("\n" + "=" * 45)

    print("K-MEANS EVALUATION")

    print("=" * 45)

    print("Jumlah cluster terbaik:", selected_k)

    print(
        "Silhouette Score:",
        round(saved_score, 4)
    )

    print("\nEvaluasi berhasil disimpan.")

    print("Lokasi:", OUTPUT_PATH)


if __name__ == "__main__":

    generate_evaluation()
