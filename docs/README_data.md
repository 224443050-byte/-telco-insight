# Telco Customer Churn Dataset

## Sumber Dataset

https://www.kaggle.com/datasets/blastchar/telco-customer-churn

## Informasi Dataset

- Jumlah data awal: 7043
- Jumlah kolom awal: 21
- Jumlah fitur terpilih: 12
- Target: Churn

## Data Cleaning

- Konversi TotalCharges menjadi numerik.
- Menghapus data duplikat.
- Menghapus data dengan TotalCharges kosong.
- Memilih 12 fitur input.
- Encoding target Churn menjadi 0 dan 1.

## Preprocessing

- StandardScaler untuk fitur numerik.
- OneHotEncoder untuk fitur kategorikal.
- SimpleImputer untuk penanganan missing value.

## Penggunaan Dataset

- Supervised Learning: Customer Churn Prediction.
- Unsupervised Learning: Customer Segmentation.

## Persiapan Dataset

Unduh dataset dari Kaggle dan simpan pada folder data/raw.
Jalankan notebook 01_eda.ipynb untuk menghasilkan
data/processed/telco_clean.csv.
