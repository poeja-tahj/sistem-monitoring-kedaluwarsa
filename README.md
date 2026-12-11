# Sistem Monitoring Tanggal Kedaluwarsa Produk Makanan

Sistem monitoring tanggal kedaluwarsa produk makanan menggunakan **Pipeline Extract, Transform, Load (ETL) berbasis Python** untuk membantu proses pemeriksaan kualitas data, pengelompokan status kedaluwarsa, dan pembuatan notifikasi produk yang mendekati atau telah melewati tanggal kedaluwarsa.

## Deskripsi Proyek

Pemeriksaan tanggal kedaluwarsa produk makanan secara manual berpotensi menyebabkan keterlambatan informasi, terutama ketika jumlah data produk cukup besar.

Proyek ini mengembangkan sistem monitoring yang mengolah data produk melalui tahapan ETL. Data diperiksa berdasarkan aturan kualitas tertentu, ditransformasikan berdasarkan tanggal kedaluwarsa, kemudian menghasilkan data bersih, data bermasalah, dan daftar notifikasi.

Sistem dilengkapi dengan antarmuka berbasis web serta program Python untuk mendukung proses pengolahan dan notifikasi melalui email.

## Fitur Utama

- **Data Ingestion:** Membaca dataset produk makanan dari file Excel.
- **Data Quality:** Memeriksa kelengkapan data, format tanggal, nilai stok, dan duplikasi.
- **Data Cleaning:** Memisahkan data yang lolos pemeriksaan dan data yang perlu ditinjau.
- **Data Transformation:** Menghitung sisa hari menuju tanggal kedaluwarsa.
- **Status Monitoring:** Mengelompokkan produk berdasarkan status kedaluwarsa.
- **Notification:** Menghasilkan daftar produk yang perlu mendapatkan perhatian.
- **Email Notification:** Mendukung pengiriman notifikasi melalui SMTP Gmail.
- **Web Interface:** Menyediakan antarmuka untuk mengunggah dataset, menjalankan pemrosesan, melihat ringkasan, dan mengunduh hasil.

## Teknologi yang Digunakan

| Teknologi             | Kegunaan                      |
| --------------------- | ----------------------------- |
| Python                | Bahasa pemrograman utama      |
| Pandas                | Pengolahan dan analisis data  |
| OpenPyXL              | Membaca file Excel            |
| HTML, CSS, JavaScript | Antarmuka sistem berbasis web |
| SMTP Gmail            | Pengiriman notifikasi email   |
| Git & GitHub          | Pengelolaan kode sumber       |

## Alur Pipeline ETL

1. **Extract (Ingestion)**  
   Membaca dataset produk makanan dari file Excel.

2. **Data Quality**  
   Memeriksa kualitas data, termasuk nama barang, stok, satuan, tanggal penerimaan, dan tanggal kedaluwarsa.

3. **Transform**  
   Menghitung sisa hari menuju tanggal kedaluwarsa dan menentukan status produk.

4. **Load (Serving)**  
   Menyimpan hasil pengolahan ke dalam file CSV.

5. **Notification**  
   Menghasilkan daftar produk yang sudah kedaluwarsa atau akan kedaluwarsa dalam waktu tujuh hari untuk mendukung proses pemberitahuan kepada pengelola.

## Kategori Status Kedaluwarsa

| Status                      | Keterangan                          |
| --------------------------- | ----------------------------------- |
| Kedaluwarsa                 | Tanggal kedaluwarsa telah terlewati |
| Kedaluwarsa dalam 7 hari    | Sisa waktu 0–7 hari                 |
| Kedaluwarsa dalam 8–30 hari | Sisa waktu 8–30 hari                |
| Masih aman (>30 hari)       | Sisa waktu lebih dari 30 hari       |

## Struktur Repository

```text
sistem-monitoring-kedaluwarsa/
│
├── .gitignore
├── bersihkan_data.py
├── cek_aturan_tabel.py
├── jalankan_harian.bat
├── kirim_notifikasi.py
├── pipeline_monitoring.py
│
├── output/
│   └── uji_pipeline.py
│
└── web/
    └── index.html
```

## Persyaratan Sistem

- Python 3.10 atau lebih baru.
- pip.
- Browser modern.
- Dataset Excel yang sesuai dengan struktur kolom sistem.

## Instalasi dan Penggunaan

### 1. Clone Repository

```bash
git clone https://github.com/poeja-tahj/sistem-monitoring-kedaluwarsa.git
```

### 2. Masuk ke Folder Proyek

```bash
cd sistem-monitoring-kedaluwarsa
```

### 3. Instalasi Library

```bash
pip install pandas openpyxl
```

### 4. Siapkan Dataset

Letakkan dataset Excel pada folder utama proyek dengan nama:

```text
Dataset_Demo_Monitoring_Kedaluwarsa_100K.xlsx
```

Dataset harus memiliki sheet bernama `Data_Demo_100K`.

Kolom yang digunakan meliputi:

- Nama Merchandise
- Nama Barang
- Stock
- Satuan
- Last Receive
- Tanggal Kedaluwarsa

Dataset tidak disertakan dalam repository GitHub.

### 5. Jalankan Pipeline

```bash
python pipeline_monitoring.py
```

Untuk menentukan tanggal acuan secara manual:

```bash
python pipeline_monitoring.py --tanggal 2026-10-27
```

### 6. Jalankan Pengujian Pipeline

Setelah pipeline selesai:

```bash
python output/uji_pipeline.py
```

### 7. Membuka Antarmuka Web

Buka file berikut menggunakan browser:

```text
web/index.html
```

Antarmuka web dapat digunakan untuk mengunggah dataset dan menjalankan proses monitoring melalui browser.

## Konfigurasi Notifikasi Email

Program `kirim_notifikasi.py` menggunakan SMTP Gmail.

Konfigurasi dilakukan melalui environment variable:

```text
EMAIL_PENGIRIM
EMAIL_PASSWORD
EMAIL_TUJUAN
```

Gunakan Gmail App Password, bukan password login akun Gmail.

Untuk menjalankan pipeline dan notifikasi secara berurutan melalui Windows:

```text
jalankan_harian.bat
```

Penjadwalan otomatis dapat dilakukan menggunakan Windows Task Scheduler.

## Keamanan dan Privasi Data

Dataset supermarket yang digunakan dalam penelitian tidak disertakan dalam repository publik ini.

File dataset, file CSV hasil pengolahan, dan file log dikecualikan dari Git melalui `.gitignore` untuk menjaga kerahasiaan data.

## Tujuan Proyek

Proyek ini dikembangkan sebagai bagian dari kegiatan akademik bidang Data Engineering dengan fokus pada penerapan pipeline ETL berbasis Python untuk monitoring tanggal kedaluwarsa produk makanan.

---

**Repository:** [sistem-monitoring-kedaluwarsa](https://github.com/poeja-tahj/sistem-monitoring-kedaluwarsa)

**Author:** Poeja Tahta Juwitama
