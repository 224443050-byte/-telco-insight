
import json
import joblib
import pandas as pd

from pathlib import Path

from src.preprocessing import (
    FEATURES,
    TARGET,
    CATEGORICAL_FEATURES
)


ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = ROOT / "data/processed/telco_clean.csv"

MODEL_DIR = ROOT / "models"

MODEL_PATH = MODEL_DIR / "unsupervised_model.pkl"

OUTPUT_PATH = MODEL_DIR / "cluster_analysis.json"


def generate_cluster_analysis():

    df = pd.read_csv(DATA_PATH)

    model = joblib.load(MODEL_PATH)

    df["Cluster"] = model.predict(
        df[FEATURES]
    )

    overall_tenure = float(
        df["tenure"].mean()
    )

    overall_charges = float(
        df["MonthlyCharges"].mean()
    )

    overall_churn = float(
        df[TARGET].mean() * 100
    )

    analyses = []

    for cluster, group in df.groupby("Cluster"):

        customer_count = len(group)

        avg_tenure = float(
            group["tenure"].mean()
        )

        avg_charges = float(
            group["MonthlyCharges"].mean()
        )

        avg_total = float(
            group["TotalCharges"].mean()
        )

        churn_rate = float(
            group[TARGET].mean() * 100
        )

        tenure_category = (

            "di atas rata-rata"

            if avg_tenure >= overall_tenure

            else "di bawah rata-rata"

        )

        charges_category = (

            "di atas rata-rata"

            if avg_charges >= overall_charges

            else "di bawah rata-rata"

        )

        churn_difference = (
            churn_rate - overall_churn
        )

        if churn_difference > 0:

            churn_category = (
                "Di atas rata-rata"
            )

            recommendation = (
                "Prioritaskan evaluasi kepuasan pelanggan "
                "dan program retensi."
            )

        elif churn_difference < 0:

            churn_category = (
                "Di bawah rata-rata"
            )

            recommendation = (
                "Pertahankan kualitas layanan "
                "dan program loyalitas pelanggan."
            )

        else:

            churn_category = (
                "Setara dengan rata-rata"
            )

            recommendation = (
                "Pantau perkembangan perilaku pelanggan "
                "dan kualitas layanan."
            )

        dominant = {}

        for feature in CATEGORICAL_FEATURES:

            counts = (
                group[feature]
                .value_counts()
                .sort_index()
            )

            value = counts.idxmax()

            percentage = (
                counts.max() / customer_count * 100
            )

            dominant[feature] = {

                "value": str(value),

                "percentage": round(
                    float(percentage),
                    2
                )

            }

        description = (

            f"Cluster {cluster} memiliki rata-rata "
            f"lama berlangganan {avg_tenure:.2f} bulan, "
            f"yaitu {tenure_category} seluruh pelanggan. "

            f"Biaya bulanan rata-rata sebesar "
            f"${avg_charges:.2f}, "
            f"yaitu {charges_category}. "

            f"Jenis kontrak dominan adalah "
            f"{dominant['Contract']['value']}, "

            f"sedangkan layanan internet dominan adalah "
            f"{dominant['InternetService']['value']}. "

            f"Churn rate historis mencapai "
            f"{churn_rate:.2f}%."

        )

        analyses.append({

            "cluster": int(cluster),

            "name": f"Cluster {cluster}",

            "customer_count": int(
                customer_count
            ),

            "percentage": round(
                customer_count / len(df) * 100,
                2
            ),

            "average_tenure": round(
                avg_tenure, 2
            ),

            "average_monthly_charges": round(
                avg_charges, 2
            ),

            "average_total_charges": round(
                avg_total, 2
            ),

            "churn_rate": round(
                churn_rate, 2
            ),

            "churn_difference": round(
                churn_difference, 2
            ),

            "churn_category": churn_category,

            "dominant_characteristics": dominant,

            "description": description,

            "recommendation": recommendation

        })

    report = {

        "total_customers": int(len(df)),

        "overall_statistics": {

            "average_tenure": round(
                overall_tenure, 2
            ),

            "average_monthly_charges": round(
                overall_charges, 2
            ),

            "churn_rate": round(
                overall_churn, 2
            )

        },

        "clusters": analyses

    }

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    for item in analyses:

        print("\n" + "=" * 50)

        print(item["name"])

        print("=" * 50)

        print(
            "Jumlah pelanggan:",
            item["customer_count"]
        )

        print(
            "Churn rate:",
            item["churn_rate"],
            "%"
        )

        print("\n" + item["description"])

        print(
            "\nRekomendasi:",
            item["recommendation"]
        )

    print("\nAnalisis cluster berhasil disimpan.")

    print("Lokasi:", OUTPUT_PATH)


if __name__ == "__main__":

    generate_cluster_analysis()
