# TelcoInsight

TelcoInsight merupakan aplikasi berbasis web untuk menganalisis
perilaku pelanggan perusahaan telekomunikasi menggunakan pendekatan
Supervised Learning dan Unsupervised Learning.

Proyek ini dikembangkan sebagai tugas besar Machine Learning
Politeknik Manufaktur Bandung.

## Fitur Aplikasi

### Dashboard

- Statistik dataset.
- Akurasi model klasifikasi.
- Jumlah customer segment.
- Distribusi pelanggan.
- Riwayat aktivitas analisis.

### Churn Prediction

- Prediksi pelanggan Churn dan No Churn.
- Input 12 parameter pelanggan.
- Estimasi probabilitas churn.
- Validasi input pelanggan.
- Penyimpanan hasil prediksi.

### Customer Segmentation

- Segmentasi pelanggan menggunakan K-Means.
- Prediksi cluster pelanggan baru.
- Informasi karakteristik cluster.
- Visualisasi PCA dan centroid.
- Visualisasi posisi pelanggan baru.

### Data Analytics

- Distribusi pelanggan setiap cluster.
- Historical churn rate.
- Average monthly charges.
- Average customer tenure.
- Interpretasi karakteristik cluster.
- Rekomendasi penanganan segmen pelanggan.

### Model Performance

- Perbandingan Decision Tree dan Random Forest.
- Accuracy, Precision, Recall, F1-Score, dan ROC-AUC.
- Confusion Matrix.
- ROC Curve.
- Feature Importance.
- Elbow Method.
- Silhouette Score.

### Prediction History

- Penyimpanan riwayat menggunakan SQLite.
- Riwayat supervised learning.
- Riwayat unsupervised learning.
- Detail parameter setiap analisis.

## Dataset

Dataset yang digunakan adalah Telco Customer Churn.

Sumber:
https://www.kaggle.com/datasets/blastchar/telco-customer-churn

Dataset awal memiliki 7.043 data pelanggan dan 21 kolom.

Sebanyak 12 fitur digunakan sebagai input sistem.

| No  | Feature          |
| --- | ---------------- |
| 1   | tenure           |
| 2   | MonthlyCharges   |
| 3   | TotalCharges     |
| 4   | PhoneService     |
| 5   | InternetService  |
| 6   | OnlineSecurity   |
| 7   | OnlineBackup     |
| 8   | DeviceProtection |
| 9   | TechSupport      |
| 10  | Contract         |
| 11  | PaymentMethod    |
| 12  | PaperlessBilling |

Target supervised learning:

- 0 = No Churn
- 1 = Churn

Target Churn tidak digunakan sebagai input K-Means.

## Metodologi

### Data Preprocessing

- Data cleaning.
- Missing value handling.
- Duplicate checking.
- Feature selection berdasarkan kebutuhan analisis.
- StandardScaler.
- OneHotEncoder.

### Supervised Learning

Algoritma yang dibandingkan:

- Decision Tree.
- Random Forest.

Pembagian dataset:

- Training: 60%.
- Validation: 20%.
- Testing: 20%.

Model terbaik dipilih berdasarkan F1-Score pada validation dataset.

Model terpilih dilatih kembali menggunakan training dan
validation dataset, kemudian dievaluasi menggunakan testing dataset.

### Unsupervised Learning

Algoritma:

- K-Means Clustering.

Evaluasi jumlah cluster:

- Elbow Method.
- Silhouette Score.

Principal Component Analysis digunakan untuk menampilkan
hasil clustering dalam visualisasi dua dimensi.

## Teknologi

| Teknologi        | Kegunaan                    |
| ---------------- | --------------------------- |
| Python           | Bahasa pemrograman backend  |
| Flask            | Web framework               |
| Pandas           | Pengolahan dataset          |
| NumPy            | Komputasi numerik           |
| Scikit-learn     | Machine Learning            |
| Matplotlib       | Visualisasi data            |
| Seaborn          | Visualisasi statistik       |
| Joblib           | Penyimpanan model           |
| SQLite           | Database lokal              |
| HTML             | Struktur website            |
| CSS              | Tampilan website            |
| JavaScript       | Interaktivitas website      |
| Chart.js         | Grafik interaktif           |
| Jupyter Notebook | Eksperimen Machine Learning |
| Git dan GitHub   | Version control             |

## Struktur Repository

    -telco-insight/
    |
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |
    |-- docs/
    |   |-- README_data.md
    |   |-- DATA_DOCUMENTATION.md
    |   |-- data_quality.json
    |
    |-- models/
    |   |-- supervised_model.pkl
    |   |-- supervised_metrics.json
    |   |-- supervised_comparison.json
    |   |-- supervised_visualization.json
    |   |-- unsupervised_model.pkl
    |   |-- unsupervised_metrics.json
    |   |-- unsupervised_evaluation.json
    |   |-- cluster_analysis.json
    |   |-- cluster_visualization.json
    |   |-- pca_model.pkl
    |
    |-- notebooks/
    |   |-- 01_eda.ipynb
    |   |-- 02_supervised.ipynb
    |   |-- 03_unsupervised.ipynb
    |
    |-- src/
    |   |-- preprocessing.py
    |   |-- clean_data.py
    |   |-- data_quality.py
    |   |-- supervised.py
    |   |-- supervised_comparison.py
    |   |-- supervised_visualization.py
    |   |-- unsupervised.py
    |   |-- unsupervised_evaluation.py
    |   |-- cluster_analysis.py
    |   |-- database.py
    |
    |-- static/
    |   |-- css/
    |   |   |-- style.css
    |   |-- js/
    |       |-- charts.js
    |       |-- unsupervised.js
    |
    |-- templates/
    |   |-- index.html
    |   |-- analytics.html
    |   |-- history.html
    |
    |-- tests/
    |   |-- test_app.py
    |   |-- test_data.py
    |
    |-- app.py
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

## Installation

Clone repository:

    git clone https://github.com/224443050-byte/-telco-insight.git

Masuk ke folder repository:

    cd -telco-insight

Buat virtual environment:

    python -m venv .venv

Aktifkan virtual environment pada Windows:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Gunakan versi Python dan Scikit-learn yang kompatibel
dengan model hasil training.

## Running Application

Jalankan aplikasi:

    python app.py

Buka browser:

    http://localhost:5000

Database SQLite akan dibuat secara otomatis.

Koneksi internet diperlukan untuk memuat Chart.js
melalui CDN.

## Dataset Preparation

Untuk menjalankan ulang proses pengolahan dataset,
unduh dataset Telco Customer Churn dari Kaggle.

Simpan dataset pada:

    data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv

Jalankan:

    python -m src.clean_data --write

Dataset hasil cleaning akan tersimpan pada:

    data/processed/telco_clean.csv

Untuk menghasilkan data quality report:

    python -m src.data_quality

## Model Training

Jalankan notebook secara berurutan:

1. notebooks/01_eda.ipynb
2. notebooks/02_supervised.ipynb
3. notebooks/03_unsupervised.ipynb

Untuk menghasilkan file evaluasi tambahan:

    python -m src.supervised_comparison

    python -m src.supervised_visualization

    python -m src.unsupervised_evaluation

    python -m src.cluster_analysis

## Testing

Pengujian aplikasi:

    python -m unittest discover -s tests -p "test_app.py" -v

Pengujian seluruh sistem:

    python -m unittest discover -s tests -v

Terdapat 22 pengujian otomatis yang mencakup
aplikasi, model, database, dan dataset.

Dataset mentah dan dataset hasil cleaning diperlukan
untuk menjalankan pengujian dataset.

## API Endpoints

| Method | Endpoint                      |
| ------ | ----------------------------- |
| GET    | /api/health                   |
| GET    | /api/cluster-visualization    |
| GET    | /api/supervised-comparison    |
| GET    | /api/supervised-visualization |
| GET    | /api/unsupervised-evaluation  |
| GET    | /api/cluster-analysis         |

## Development Team

| Nama              | Role                            |
| ----------------- | ------------------------------- |
| Bilal Rizky Akbar | Project Manager & Web Developer |
| Anggota 2         | Data Engineer                   |
| Anggota 3         | Supervised ML Engineer          |
| Anggota 4         | Unsupervised ML Engineer        |

## Git Workflow

Pengembangan dilakukan menggunakan feature branch.

- main: Versi final aplikasi.
- dev: Integrasi pengembangan.
- feature/web: Pengembangan website.
- feature/data: Pengolahan dataset.
- feature/supervised: Supervised Learning.
- feature/unsupervised: Unsupervised Learning.
- feature/integration: Integrasi Machine Learning.
- feature/data-finalization: Finalisasi dataset.
- feature/supervised-finalization: Finalisasi supervised.
- feature/unsupervised-finalization: Finalisasi unsupervised.
- feature/finalization: Finalisasi repository.

## Limitations

Hasil prediksi merupakan estimasi berdasarkan dataset
dan model Machine Learning yang digunakan.

Churn rate setiap cluster merupakan nilai historis,
bukan probabilitas churn individu.

Feature Importance tidak menunjukkan hubungan sebab-akibat.

Aplikasi dikembangkan untuk kebutuhan pembelajaran
dan demonstrasi secara lokal.

## Institution

Politeknik Manufaktur Bandung

Jurusan Automation Engineering

2026
