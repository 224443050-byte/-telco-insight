# Telco Customer Churn Dataset

## Sumber Dataset

Dataset yang digunakan adalah Telco Customer Churn
yang tersedia pada Kaggle.

https://www.kaggle.com/datasets/blastchar/telco-customer-churn

Dataset awal terdiri dari 7.043 data pelanggan
dengan 21 kolom.

## Tujuan Penggunaan

Dataset digunakan untuk dua pendekatan Machine Learning:

1. Supervised Learning untuk memprediksi customer churn.
2. Unsupervised Learning untuk segmentasi pelanggan.

## Fitur yang Digunakan

| No  | Fitur            | Tipe        |
| --- | ---------------- | ----------- |
| 1   | tenure           | Numerical   |
| 2   | MonthlyCharges   | Numerical   |
| 3   | TotalCharges     | Numerical   |
| 4   | PhoneService     | Categorical |
| 5   | InternetService  | Categorical |
| 6   | OnlineSecurity   | Categorical |
| 7   | OnlineBackup     | Categorical |
| 8   | DeviceProtection | Categorical |
| 9   | TechSupport      | Categorical |
| 10  | Contract         | Categorical |
| 11  | PaymentMethod    | Categorical |
| 12  | PaperlessBilling | Categorical |

Target supervised learning adalah Churn.

- 0 = No Churn
- 1 = Churn

Target Churn tidak digunakan sebagai input K-Means.

## Data Cleaning

Tahapan pengolahan dataset:

1. Membaca dataset menggunakan Pandas.
2. Mengubah TotalCharges menjadi numerik.
3. Menghapus data duplikat pada dataset awal.
4. Menghapus missing value pada TotalCharges.
5. Memilih 12 fitur input dan satu target.
6. Mengubah target Churn menjadi nilai numerik.
7. Menyimpan dataset hasil cleaning.

## Preprocessing

Fitur numerik:

- SimpleImputer dengan strategi median.
- StandardScaler.

Fitur kategorikal:

- SimpleImputer dengan strategi most frequent.
- OneHotEncoder.

Preprocessing disimpan bersama model melalui
Scikit-learn Pipeline.

## Pembagian Dataset Supervised

- Training: 60%.
- Validation: 20%.
- Testing: 20%.

Pembagian dilakukan menggunakan stratified split
dengan random state 42.

Model terbaik dipilih berdasarkan F1-Score validation.
Model akhir dievaluasi menggunakan testing dataset.

## Unsupervised Learning

K-Means menggunakan 12 fitur tanpa target Churn.

Jumlah cluster dievaluasi melalui Elbow Method
dan Silhouette Score.

PCA digunakan untuk visualisasi dua dimensi.

## Menyiapkan Dataset

Unduh dataset dari Kaggle dan simpan sebagai:

data/raw/WA*Fn-UseC*-Telco-Customer-Churn.csv

Jalankan perintah berikut dari root repository:

    python -m src.clean_data --write

Dataset hasil cleaning akan tersimpan pada:

    data/processed/telco_clean.csv

## Data Quality Report

Untuk menghasilkan laporan kualitas dataset:

    python -m src.data_quality

Hasil laporan tersimpan pada:

    docs/data_quality.json

## Dataset Testing

Jalankan pengujian menggunakan perintah:

    python -m unittest discover -s tests -p "test_data.py" -v

Pengujian mencakup:

- Ketersediaan data.
- Jumlah fitur.
- Struktur kolom.
- Missing values.
- Nilai target.
- Validitas fitur numerik.
- Validitas fitur kategorikal.
- Konsistensi layanan internet.
- Preprocessing.
- Reproduksibilitas data cleaning.

## Catatan

Dataset mentah dan dataset hasil cleaning disimpan
secara lokal dan tidak dimasukkan ke repository.

Jumlah data akhir dan distribusi target dapat dilihat
pada file data_quality.json.
