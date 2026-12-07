
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return "TelcoInsight - Customer Churn Prediction and Segmentation"


@app.route("/api/health")
def health_check():
    return jsonify({
        "status": "success",
        "message": "TelcoInsight API is running"
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
