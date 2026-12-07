
import math
import json

from pathlib import Path
from flask import Flask, render_template, jsonify, request

from src.supervised import predict_churn
from src.unsupervised import predict_cluster

from src.database import (
    DB_PATH,
    init_db,
    save_prediction,
    get_history,
    get_history_summary
)


app = Flask(__name__)

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"

app.config["HISTORY_DB"] = DB_PATH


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
      "Bank transfer (automatic)",
      "Credit card (automatic)"]),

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

    with open(
        MODEL_DIR / filename,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def load_optional_json(filename):

    try:

        return load_json(filename)

    except (OSError, ValueError):

        app.logger.warning(
            "File unavailable: %s", filename
        )

        return None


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

            raise ValueError(
                f"{label} wajib diisi."
            )

        if field_type == "number":

            try:

                value = float(value)

            except ValueError:

                raise ValueError(
                    f"{label} harus berupa angka."
                )

            if not math.isfinite(value) or value < 0:

                raise ValueError(
                    f"{label} tidak valid."
                )

            if name == "tenure":

                if not value.is_integer():

                    raise ValueError(
                        "Lama berlangganan harus bilangan bulat."
                    )

                value = int(value)

        elif value not in options:

            raise ValueError(
                f"Pilihan {label} tidak valid."
            )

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

    supervised = load_optional_json(
        "supervised_metrics.json"
    )

    unsupervised = load_optional_json(
        "unsupervised_metrics.json"
    )

    history_summary = get_history_summary(
        db_path=app.config["HISTORY_DB"]
    )

    return render_template(
        "index.html",
        page="home",
        supervised=supervised,
        unsupervised=unsupervised,
        history_summary=history_summary
    )


@app.route("/prediction", methods=["GET", "POST"])
def prediction():

    result = None
    error = None
    saved = False

    if request.method == "POST":

        try:

            data = validate_input(request.form)

            result = predict_churn(data)

        except ValueError as e:

            error = str(e)

        except Exception:

            app.logger.exception(
                "Prediction failed"
            )

            error = "Model prediksi gagal dijalankan."

        if result is not None:

            try:

                save_prediction(
                    "supervised",
                    data,
                    result,
                    db_path=app.config["HISTORY_DB"]
                )

                saved = True

            except Exception:

                app.logger.exception(
                    "History save failed"
                )

    return render_template(
        "index.html",
        page="prediction",
        fields=FIELDS,
        values=request.form,
        result=result,
        error=error,
        saved=saved
    )


@app.route("/clustering", methods=["GET", "POST"])
def clustering():

    result = None
    error = None
    saved = False

    if request.method == "POST":

        try:

            data = validate_input(request.form)

            result = predict_cluster(data)

        except ValueError as e:

            error = str(e)

        except Exception:

            app.logger.exception(
                "Clustering failed"
            )

            error = "Model clustering gagal dijalankan."

        if result is not None:

            try:

                save_prediction(
                    "unsupervised",
                    data,
                    result,
                    db_path=app.config["HISTORY_DB"]
                )

                saved = True

            except Exception:

                app.logger.exception(
                    "History save failed"
                )

    return render_template(
        "index.html",
        page="clustering",
        fields=FIELDS,
        values=request.form,
        result=result,
        error=error,
        saved=saved
    )


@app.route("/analytics")
def analytics():

    metrics = load_optional_json(
        "unsupervised_metrics.json"
    )

    cluster_analysis = load_optional_json(
        "cluster_analysis.json"
    )

    error = None

    if metrics is None:

        error = "Data analytics belum tersedia."

    return render_template(
        "index.html",
        page="analytics",
        metrics=metrics,
        cluster_analysis=cluster_analysis,
        error=error
    )


@app.route("/performance")
def performance():

    supervised = load_optional_json(
        "supervised_metrics.json"
    )

    unsupervised = load_optional_json(
        "unsupervised_metrics.json"
    )

    comparison = load_optional_json(
        "supervised_comparison.json"
    )

    visualization = load_optional_json(
        "supervised_visualization.json"
    )

    unsupervised_evaluation = load_optional_json(
        "unsupervised_evaluation.json"
    )

    error = None

    if supervised is None or unsupervised is None:

        error = "Hasil evaluasi model belum tersedia."

    return render_template(
        "index.html",
        page="performance",
        supervised=supervised,
        unsupervised=unsupervised,
        comparison=comparison,
        visualization=visualization,
        unsupervised_evaluation=unsupervised_evaluation,
        error=error
    )


@app.route("/history")
def history():

    records = get_history(
        limit=50,
        db_path=app.config["HISTORY_DB"]
    )

    summary = get_history_summary(
        db_path=app.config["HISTORY_DB"]
    )

    return render_template(
        "index.html",
        page="history",
        records=records,
        summary=summary
    )


@app.route("/about")
def about():

    return render_template(
        "index.html",
        page="about"
    )


@app.route("/api/cluster-visualization")
def cluster_visualization():

    data = load_optional_json(
        "cluster_visualization.json"
    )

    if data is None:

        return jsonify({
            "error": "Data visualisasi belum tersedia."
        }), 404

    return jsonify(data)


@app.route("/api/supervised-comparison")
def supervised_comparison():

    data = load_optional_json(
        "supervised_comparison.json"
    )

    if data is None:

        return jsonify({
            "error": "Data perbandingan belum tersedia."
        }), 404

    return jsonify(data)


@app.route("/api/supervised-visualization")
def supervised_visualization():

    data = load_optional_json(
        "supervised_visualization.json"
    )

    if data is None:

        return jsonify({
            "error": "Data visualisasi belum tersedia."
        }), 404

    return jsonify(data)


@app.route("/api/unsupervised-evaluation")
def unsupervised_evaluation_api():

    data = load_optional_json(
        "unsupervised_evaluation.json"
    )

    if data is None:

        return jsonify({
            "error": "Data evaluasi K-Means belum tersedia."
        }), 404

    return jsonify(data)


@app.route("/api/cluster-analysis")
def cluster_analysis_api():

    data = load_optional_json(
        "cluster_analysis.json"
    )

    if data is None:

        return jsonify({
            "error": "Analisis cluster belum tersedia."
        }), 404

    return jsonify(data)


@app.route("/api/health")
def health_check():

    return jsonify({

        "status": "success",

        "message": "TelcoInsight API is running",

        "models_ready": models_ready(),

        "supervised_comparison_ready": (
            MODEL_DIR / "supervised_comparison.json"
        ).is_file(),

        "supervised_visualization_ready": (
            MODEL_DIR / "supervised_visualization.json"
        ).is_file(),

        "unsupervised_evaluation_ready": (
            MODEL_DIR / "unsupervised_evaluation.json"
        ).is_file(),

        "cluster_analysis_ready": (
            MODEL_DIR / "cluster_analysis.json"
        ).is_file()

    })


if __name__ == "__main__":

    init_db()

    app.run(debug=True, port=5000)
