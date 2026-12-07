
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

FIELDS = [
    ("tenure", "Lama Berlangganan (Bulan)", "number", []),
    ("MonthlyCharges", "Biaya Bulanan", "number", []),
    ("TotalCharges", "Total Biaya", "number", []),
    ("PhoneService", "Layanan Telepon", "select", ["Yes", "No"]),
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
    ("PaperlessBilling", "Tagihan Elektronik", "select", ["Yes", "No"])
]


@app.route("/")
def home():
    return render_template("index.html", page="home")


@app.route("/prediction", methods=["GET", "POST"])
def prediction():
    return render_template(
        "index.html",
        page="prediction",
        fields=FIELDS,
        submitted=request.method == "POST",
        values=request.form
    )


@app.route("/clustering", methods=["GET", "POST"])
def clustering():
    return render_template(
        "index.html",
        page="clustering",
        fields=FIELDS,
        submitted=request.method == "POST",
        values=request.form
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
