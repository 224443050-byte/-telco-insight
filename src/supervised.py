
import joblib
import pandas as pd

from pathlib import Path
from src.preprocessing import FEATURES


ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "supervised_model.pkl"


def predict_churn(data):

    model = joblib.load(MODEL_PATH)

    df = pd.DataFrame([data])[FEATURES]

    numeric_features = [
        "tenure",
        "MonthlyCharges",
        "TotalCharges"
    ]

    for column in numeric_features:
        df[column] = pd.to_numeric(df[column])

    prediction = int(model.predict(df)[0])
    probability = model.predict_proba(df)[0]

    return {
        "prediction": prediction,
        "label": "Churn" if prediction == 1 else "No Churn",
        "probability_churn": round(float(probability[1]) * 100, 2),
        "probability_no_churn": round(float(probability[0]) * 100, 2)
    }
