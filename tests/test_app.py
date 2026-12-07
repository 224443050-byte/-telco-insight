
import unittest
import tempfile

from pathlib import Path
from app import app
from src.database import get_history_summary
from src.supervised import predict_churn
from src.unsupervised import predict_cluster


SAMPLE = {
    "tenure": "12",
    "MonthlyCharges": "85.5",
    "TotalCharges": "1026",
    "PhoneService": "Yes",
    "InternetService": "Fiber optic",
    "OnlineSecurity": "No",
    "OnlineBackup": "No",
    "DeviceProtection": "Yes",
    "TechSupport": "No",
    "Contract": "Month-to-month",
    "PaymentMethod": "Electronic check",
    "PaperlessBilling": "Yes"
}


class TestTelcoInsight(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test_history.db"
        )

        self.previous_db = app.config["HISTORY_DB"]
        self.previous_testing = app.config["TESTING"]

        app.config["TESTING"] = True
        app.config["HISTORY_DB"] = self.db_path

        self.client = app.test_client()

    def tearDown(self):

        app.config["HISTORY_DB"] = self.previous_db
        app.config["TESTING"] = self.previous_testing

        self.temp_dir.cleanup()

    def test_home_page(self):

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    def test_all_pages(self):

        pages = [
            "/prediction",
            "/clustering",
            "/analytics",
            "/performance",
            "/history",
            "/about"
        ]

        for page in pages:

            with self.subTest(page=page):

                response = self.client.get(page)

                self.assertEqual(response.status_code, 200)

    def test_health_api(self):

        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertTrue(data["models_ready"])

    def test_supervised_model(self):

        result = predict_churn(SAMPLE)

        self.assertIn(result["prediction"], [0, 1])

        total = (
            result["probability_churn"] +
            result["probability_no_churn"]
        )

        self.assertAlmostEqual(total, 100, places=1)

    def test_unsupervised_model(self):

        result = predict_cluster(SAMPLE)

        self.assertGreaterEqual(result["cluster"], 0)

        self.assertGreaterEqual(result["distance"], 0)

        self.assertIn("profile", result)

    def test_prediction_form(self):

        response = self.client.post(
            "/prediction",
            data=SAMPLE
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"CUSTOMER CHURN PREDICTION",
            response.data
        )

        summary = get_history_summary(self.db_path)

        self.assertEqual(summary["supervised"], 1)

    def test_clustering_form(self):

        response = self.client.post(
            "/clustering",
            data=SAMPLE
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Dominant Characteristics",
            response.data
        )

        summary = get_history_summary(self.db_path)

        self.assertEqual(summary["unsupervised"], 1)

    def test_empty_input(self):

        response = self.client.post(
            "/prediction",
            data={}
        )

        self.assertIn(b"wajib diisi", response.data)

        summary = get_history_summary(self.db_path)

        self.assertEqual(summary["total"], 0)

    def test_negative_input(self):

        invalid_data = SAMPLE.copy()
        invalid_data["tenure"] = "-5"

        response = self.client.post(
            "/prediction",
            data=invalid_data
        )

        self.assertIn(b"tidak valid", response.data)

    def test_invalid_internet_service(self):

        invalid_data = SAMPLE.copy()
        invalid_data["InternetService"] = "No"

        response = self.client.post(
            "/clustering",
            data=invalid_data
        )

        self.assertIn(
            b"Pelanggan tanpa internet",
            response.data
        )

    def test_cluster_visualization(self):

        response = self.client.get(
            "/api/cluster-visualization"
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertIn("customers", data)
        self.assertIn("centroids", data)

        self.assertGreater(len(data["customers"]), 0)

    def test_prediction_history(self):

        self.client.post("/prediction", data=SAMPLE)
        self.client.post("/clustering", data=SAMPLE)

        summary = get_history_summary(self.db_path)

        self.assertEqual(summary["total"], 2)

        response = self.client.get("/history")

        self.assertEqual(response.status_code, 200)

        self.assertIn(b"Supervised", response.data)
        self.assertIn(b"Unsupervised", response.data)


if __name__ == "__main__":

    unittest.main()
