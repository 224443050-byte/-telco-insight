
import argparse

import pandas as pd

from pathlib import Path
from src.preprocessing import FEATURES, TARGET


ROOT = Path(__file__).resolve().parent.parent

RAW_PATH = (
    ROOT / "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv"
)

OUTPUT_PATH = (
    ROOT / "data/processed/telco_clean.csv"
)


def clean_dataset(df):

    df = df.copy()

    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"],
        errors="coerce"
    )

    df = df.drop_duplicates()

    df = df.dropna(subset=["TotalCharges"])

    df = df.reset_index(drop=True)

    df = df[FEATURES + [TARGET]].copy()

    df[TARGET] = df[TARGET].map({
        "No": 0,
        "Yes": 1
    })

    if df.isna().any().any():
        raise ValueError(
            "Dataset hasil cleaning masih memiliki missing value."
        )

    df[TARGET] = df[TARGET].astype(int)

    return df


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--write",
        action="store_true",
        help="Simpan dataset hasil cleaning."
    )

    args = parser.parse_args()

    if not RAW_PATH.exists():

        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {RAW_PATH}"
        )

    raw = pd.read_csv(RAW_PATH)

    cleaned = clean_dataset(raw)

    print("=" * 45)
    print("TELCO DATA CLEANING")
    print("=" * 45)

    print("Data awal       :", len(raw))
    print("Data bersih     :", len(cleaned))
    print("Data dihapus    :", len(raw) - len(cleaned))
    print("Jumlah fitur    :", len(FEATURES))
    print("Missing values  :", cleaned.isna().sum().sum())

    print("\nDistribusi target:")

    print(cleaned[TARGET].value_counts())

    if OUTPUT_PATH.exists():

        existing = pd.read_csv(OUTPUT_PATH)

        pd.testing.assert_frame_equal(
            existing[FEATURES + [TARGET]],
            cleaned,
            check_dtype=False
        )

        print("\nDataset sesuai dengan hasil cleaning sebelumnya.")

    if args.write:

        OUTPUT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        cleaned.to_csv(
            OUTPUT_PATH,
            index=False
        )

        print("Dataset tersimpan:", OUTPUT_PATH)

    else:

        print("Mode pemeriksaan: dataset tidak diubah.")


if __name__ == "__main__":
    main()
