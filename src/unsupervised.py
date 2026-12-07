
import joblib
import pandas as pd
import json

from pathlib import Path
from src.preprocessing import FEATURES, NUMERIC_FEATURES


ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "models" / "unsupervised_model.pkl"
PCA_PATH = ROOT / "models" / "pca_model.pkl"
METRICS_PATH = ROOT / "models" / "unsupervised_metrics.json"


def predict_cluster(data):

    model = joblib.load(MODEL_PATH)
    pca = joblib.load(PCA_PATH)

    df = pd.DataFrame([data])[FEATURES]

    for column in NUMERIC_FEATURES:
        df[column] = pd.to_numeric(df[column])

    cluster = int(model.predict(df)[0])

    transformed = model.named_steps[
        "preprocessing"
    ].transform(df)

    coordinates = pca.transform(transformed)[0]

    distances = model.named_steps[
        "clustering"
    ].transform(transformed)[0]

    with open(METRICS_PATH, "r") as file:
        metrics = json.load(file)

    profile = next(
        item for item in metrics["profiles"]
        if item["cluster"] == cluster
    )

    return {
        "cluster": cluster,
        "label": f"Cluster {cluster}",
        "distance": round(float(distances[cluster]), 4),
        "pc1": float(coordinates[0]),
        "pc2": float(coordinates[1]),
        "profile": profile
    }
