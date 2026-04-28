# Analisis E-Commerce Public Dataset

- **Nama:** Fattan Naufan Islami
- **Email:** fattan124@gmail.com
- **ID Dicoding:** CDCC282D6Y0755

Repositori ini memuat hasil analisis data penjualan e-commerce Olist dalam bentuk dashboard interaktif berbasis Streamlit. Proyek difokuskan pada segmentasi pelanggan, evaluasi nilai pelanggan, pemetaan risiko churn, dan analisis performa berdasarkan wilayah serta perilaku transaksi.

## Deskripsi Proyek

Tujuan proyek ini adalah menyajikan insight bisnis yang dapat digunakan untuk pengambilan keputusan operasional dan pemasaran. Proses analisis dilakukan melalui pembersihan data, penggabungan beberapa tabel transaksi, feature engineering pada level pelanggan, serta penyusunan dataset akhir yang siap divisualisasikan.

## Lingkup Analisis

Dashboard ini dirancang untuk menjawab kebutuhan berikut:

- segmentasi pelanggan berdasarkan metrik RFM,
- identifikasi pelanggan dengan risiko churn,
- identifikasi pelanggan bernilai tinggi,
- analisis kontribusi pendapatan berdasarkan wilayah,
- peninjauan profil pelanggan secara individual.

## Struktur Proyek

- [Dashboard/dashboard.py](Dashboard/dashboard.py): aplikasi Streamlit utama.
- [Dashboard/main_data.csv](Dashboard/main_data.csv): dataset final hasil preprocessing untuk dashboard.
- [Data/](Data): kumpulan dataset mentah E-Commerce Public Dataset.
- [Notebook.ipynb](Notebook.ipynb): notebook analisis dan eksplorasi data.
- [requirements.txt](requirements.txt): daftar dependensi Python.

## Sumber Data

Dataset mentah dalam folder [Data](Data) terdiri atas tabel berikut:

- `orders_dataset.csv`
- `order_items_dataset.csv`
- `order_payments_dataset.csv`
- `order_reviews_dataset.csv`
- `products_dataset.csv`
- `product_category_name_translation.csv`
- `customers_dataset.csv`
- `sellers_dataset.csv`
- `geolocation_dataset.csv`

Dataset yang digunakan oleh dashboard adalah [Dashboard/main_data.csv](Dashboard/main_data.csv), yaitu hasil olahan pada level pelanggan yang telah melalui proses cleaning dan penggabungan data. Dataset tersebut memuat informasi utama seperti identitas pelanggan, wilayah, segmentasi RFM, skor RFM, nilai transaksi, kualitas layanan, perilaku pembayaran, serta penanda risiko churn dan nilai tinggi.

## Fitur Dashboard

- Filter interaktif berdasarkan segmen, perilaku, wilayah, risiko churn, dan status pelanggan bernilai tinggi.
- Ringkasan KPI untuk jumlah pelanggan, total pendapatan, frekuensi transaksi, recency, dan pelanggan aktif.
- Visualisasi distribusi segmen serta kontribusi pendapatan per segmen.
- Analisis RFM melalui histogram, scatter plot, dan rata-rata skor per segmen.
- Analisis geografis berdasarkan wilayah dan negara bagian.
- Analisis perilaku pelanggan, risiko, dan nilai pelanggan.
- Pencarian pelanggan berdasarkan ID atau kriteria tertentu, disertai opsi unduh CSV.

## Instalasi

Pastikan Python telah tersedia, kemudian instal dependensi berikut:

```bash
pip install -r requirements.txt
```

## Menjalankan Dashboard

Jalankan perintah berikut dari root proyek:

```bash
streamlit run Dashboard/dashboard.py
```

Menjalankan perintah dari root proyek memastikan file [Dashboard/main_data.csv](Dashboard/main_data.csv) terbaca dengan benar oleh aplikasi.

## Dependensi Utama

- `streamlit`
- `pandas`
- `numpy`
- `plotly`

## Catatan Penggunaan

- Dataset mentah pada folder [Data](Data) tidak perlu diubah untuk menjalankan dashboard.
- File [Dashboard/main_data.csv](Dashboard/main_data.csv) merupakan output siap pakai untuk visualisasi.
- Repositori ini disusun untuk kebutuhan submission Dicoding dan eksplorasi analisis data e-commerce.
