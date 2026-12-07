
import math

from flask import Flask, render_template, jsonify, request
from src.supervised import predict_churn
from src.unsupervised import predict_cluster

app = Flask(__name__)

FIELDS = [
    ("tenure", "Lama Berlangganan (Bulan)", "number", []),
    ("MonthlyCharges", "Biaya Bulanan", "number", []),
    ("TotalCharges", "Total Biaya", "number", []),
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


@app.route("/")
def home():
    return render_template("index.html", page="home")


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
        submitted=request.method == "POST",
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
        submitted=request.method == "POST",
        values=request.form,
        result=result,
        error=error
    )


@app.route("/about")
def about():
    return render_template("index.html", page="about")


@app.route("/api/health")
def health_check():

    return jsonify({
        "status": "success",
        "message": "TelcoInsight API is running"
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
