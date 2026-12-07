
import math
import json

from pathlib import Path
from flask import Flask, render_template, jsonify, request
from src.supervised import predict_churn
from src.unsupervised import predict_cluster

app = Flask(__name__)

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"

FIELDS = [
    ("tenure", "Lama Berlangganan (Bulan)", "number", []),
    ("MonthlyCharges", "Biaya Bulanan ($)", "number", []),
    ("TotalCharges", "Total Biaya ($)", "number", []),
    ("PhoneService", "Layanan Telepon", "select",
     ["Yes", "No"]),
    ("InternetService", "Layanan Internet", "select",
     ["DSL", "Fiber optic", "No"]),
    ("OnlineSecurity", "Keamanan Online", "select",
     ["Yes", "No", "No internet service"]),
    ("OnlineBackup", "Backup Online", "select",
     ["Yes", "No", "No internet service"]),
    ("DeviceProtection", "Perlindungan Perangkat", "select",
     ["Yes", "No", "No internet service"]),
    ("TechSupport", "Dukungan Teknis", "select",
     ["Yes", "No", "No internet service"]),
    ("Contract", "Jenis Kontrak", "select",
     ["Month-to-month", "One year", "Two year"]),
    ("PaymentMethod", "Metode Pembayaran", "select",
     ["Electronic check", "Mailed check",
      "Bank transfer (automatic)", "Credit card (automatic)"]),
    ("PaperlessBilling", "Tagihan Elektronik", "select",
     ["Yes", "No"])
]

MODEL_FILES = [
    "supervised_model.pkl",
    "supervised_metrics.json",
    "unsupervised_model.pkl",
    "unsupervised_metrics.json",
    "pca_model.pkl",
    "cluster_visualization.json"
]


def load_json(filename):

    with open(MODEL_DIR / filename, "r", encoding="utf-8") as file:
        return json.load(file)


def models_ready():

    return all(
        (MODEL_DIR / filename).is_file()
        for filename in MODEL_FILES
    )


def validate_input(form):

    data = {}

    for name, label, field_type, options in FIELDS:

        value = form.get(name, "").strip()

        if not value:
            raise ValueError(f"{label} wajib diisi.")

        if field_type == "number":

            try:
                value = float(value)
            except ValueError:
                raise ValueError(f"{label} harus berupa angka.")

            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{label} tidak valid.")

            if name == "tenure":

                if not value.is_integer():
                    raise ValueError(
                        "Lama berlangganan harus berupa bilangan bulat."
                    )

                value = int(value)

        elif value not in options:

            raise ValueError(f"Pilihan {label} tidak valid.")

        data[name] = value

    internet_features = [
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport"
    ]

    for feature in internet_features:

        if data["InternetService"] == "No":

            if data[feature] != "No internet service":

                raise ValueError(
                    "Pelanggan tanpa internet harus memilih "
                    "No internet service pada layanan terkait."
                )

        elif data[feature] == "No internet service":

            raise ValueError(
                "Pilihan layanan tambahan tidak sesuai "
                "dengan layanan internet."
            )

    return data


@app.context_processor
def inject_status():

    return {
        "models_ready": models_ready()
    }


@app.route("/")
def home():

    supervised = None
    unsupervised = None

    try:
        supervised = load_json("supervised_metrics.json")
        unsupervised = load_json("unsupervised_metrics.json")

    except (OSError, ValueError):
        app.logger.warning("Model metrics unavailable")

    return render_template(
        "index.html",
        page="home",
        supervised=supervised,
        unsupervised=unsupervised
    )


@app.route("/prediction", methods=["GET", "POST"])
def prediction():

    result = None
    error = None

    if request.method == "POST":

        try:

            data = validate_input(request.form)
            result = predict_churn(data)

        except ValueError as e:

            error = str(e)

        except Exception:

            app.logger.exception("Prediction failed")
            error = "Model prediksi gagal dijalankan."

    return render_template(
        "index.html",
        page="prediction",
        fields=FIELDS,
        values=request.form,
        result=result,
        error=error
    )


@app.route("/clustering", methods=["GET", "POST"])
def clustering():

    result = None
    error = None

    if request.method == "POST":

        try:

            data = validate_input(request.form)
            result = predict_cluster(data)

        except ValueError as e:

            error = str(e)

        except Exception:

            app.logger.exception("Clustering failed")
            error = "Model clustering gagal dijalankan."

    return render_template(
        "index.html",
        page="clustering",
        fields=FIELDS,
        values=request.form,
        result=result,
        error=error
    )


@app.route("/analytics")
def analytics():

    metrics = None
    error = None

    try:

        metrics = load_json("unsupervised_metrics.json")

    except (OSError, ValueError):

        error = "Data analytics belum tersedia."

    return render_template(
        "index.html",
        page="analytics",
        metrics=metrics,
        error=error
    )


@app.route("/performance")
def performance():

    supervised = None
    unsupervised = None
    error = None

    try:

        supervised = load_json("supervised_metrics.json")
        unsupervised = load_json("unsupervised_metrics.json")

    except (OSError, ValueError):

        error = "Hasil evaluasi model belum tersedia."

    return render_template(
        "index.html",
        page="performance",
        supervised=supervised,
        unsupervised=unsupervised,
        error=error
    )


@app.route("/about")
def about():

    return render_template(
        "index.html",
        page="about"
    )


@app.route("/api/cluster-visualization")
def cluster_visualization():

    try:

        return jsonify(
            load_json("cluster_visualization.json")
        )

    except (OSError, ValueError):

        return jsonify({
            "error": "Data visualisasi belum tersedia."
        }), 404


@app.route("/api/health")
def health_check():

    return jsonify({
        "status": "success",
        "message": "TelcoInsight API is running",
        "models_ready": models_ready()
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
