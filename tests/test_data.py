
import unittest
import pandas as pd

from pathlib import Path

from src.clean_data import clean_dataset

from src.preprocessing import (
    FEATURES,
    TARGET,
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
    create_preprocessor
)


ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    ROOT / "data/processed/telco_clean.csv"
)

RAW_PATH = (
    ROOT / "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv"
)


class TestDataset(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        if not DATA_PATH.exists():

            raise FileNotFoundError(
                "Dataset hasil cleaning belum tersedia."
            )

        cls.df = pd.read_csv(DATA_PATH)

    def test_dataset_not_empty(self):

        self.assertGreater(len(self.df), 0)

    def test_feature_count(self):

        self.assertEqual(len(FEATURES), 12)

        self.assertEqual(len(NUMERIC_FEATURES), 3)

        self.assertEqual(len(CATEGORICAL_FEATURES), 9)

    def test_required_columns(self):

        self.assertEqual(
            set(self.df.columns),
            set(FEATURES + [TARGET])
        )

    def test_missing_values(self):

        missing = self.df.isna().sum().sum()

        self.assertEqual(missing, 0)

    def test_target_values(self):

        values = set(self.df[TARGET].unique())

        self.assertEqual(values, {0, 1})

    def test_numeric_features(self):

        for feature in NUMERIC_FEATURES:

            with self.subTest(feature=feature):

                self.assertTrue(
                    pd.api.types.is_numeric_dtype(
                        self.df[feature]
                    )
                )

                self.assertTrue(
                    (self.df[feature] >= 0).all()
                )

    def test_categorical_features(self):

        for feature in CATEGORICAL_FEATURES:

            with self.subTest(feature=feature):

                self.assertGreater(
                    self.df[feature].nunique(),
                    0
                )

    def test_internet_consistency(self):

        features = [
            "OnlineSecurity",
            "OnlineBackup",
            "DeviceProtection",
            "TechSupport"
        ]

        without_internet = self.df[
            self.df["InternetService"] == "No"
        ]

        with_internet = self.df[
            self.df["InternetService"] != "No"
        ]

        for feature in features:

            self.assertTrue(
                (
                    without_internet[feature]
                    == "No internet service"
                ).all()
            )

            self.assertTrue(
                (
                    with_internet[feature]
                    != "No internet service"
                ).all()
            )

    def test_preprocessing(self):

        X = self.df[FEATURES]

        preprocessor = create_preprocessor()

        transformed = preprocessor.fit_transform(X)

        self.assertEqual(
            transformed.shape[0],
            len(X)
        )

        self.assertGreaterEqual(
            transformed.shape[1],
            len(FEATURES)
        )

    def test_cleaning_reproducibility(self):

        raw = pd.read_csv(RAW_PATH)

        cleaned = clean_dataset(raw)

        pd.testing.assert_frame_equal(
            self.df[FEATURES + [TARGET]],
            cleaned,
            check_dtype=False
        )


if __name__ == "__main__":

    unittest.main()
