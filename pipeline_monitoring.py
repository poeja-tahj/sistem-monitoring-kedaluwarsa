
import argparse
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd


# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

FILE_INPUT = BASE_DIR / "Dataset_Demo_Monitoring_Kedaluwarsa_100K.xlsx"
SHEET_NAME = "Data_Demo_100K"

FOLDER_OUTPUT = BASE_DIR / "output"
FOLDER_OUTPUT.mkdir(parents=True, exist_ok=True)

FILE_BERSIH = FOLDER_OUTPUT / "data_bersih.csv"
FILE_BERMASALAH = FOLDER_OUTPUT / "data_bermasalah.csv"
FILE_NOTIFIKASI = FOLDER_OUTPUT / "notifikasi_kedaluwarsa.csv"
FILE_LOG = BASE_DIR / "pipeline.log"


# ==========================================
# 2. LOGGING
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(FILE_LOG, encoding="utf-8"),
        logging.StreamHandler()
    ],
    force=True
)


# ==========================================
# 3. TANGGAL ACUAN
# ==========================================

def tanggal_acuan():

    parser = argparse.ArgumentParser(
        description="Pipeline Monitoring Kedaluwarsa Produk"
    )

    parser.add_argument(
        "--tanggal",
        type=str,
        default="2026-10-27",
        help="Tanggal acuan format YYYY-MM-DD"
    )

    args = parser.parse_args()

    try:
        return pd.to_datetime(
            args.tanggal,
            format="%Y-%m-%d",
            errors="raise"
        ).normalize()

    except ValueError as exc:
        raise ValueError(
            "Format tanggal harus YYYY-MM-DD. "
            "Contoh: 2026-10-27"
        ) from exc


# ==========================================
# 4. INGESTION
# ==========================================

def ingestion():

    logging.info("Tahap ingestion dimulai")

    if not FILE_INPUT.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {FILE_INPUT}"
        )

    df = pd.read_excel(
        FILE_INPUT,
        sheet_name=SHEET_NAME
    )

    df.columns = df.columns.astype(str).str.strip()

    logging.info("Dataset berhasil dibaca")
    logging.info("Jumlah data sumber: %s", len(df))
    logging.info("Jumlah kolom: %s", len(df.columns))

    return df


# ==========================================
# 5. DATA QUALITY
# ==========================================

def data_quality(df):

    logging.info("Tahap pemeriksaan kualitas data dimulai")

    df = df.copy()

    kolom_wajib = [
        "Nama Barang",
        "Stock",
        "Satuan",
        "Last Receive",
        "Tanggal Kedaluwarsa"
    ]

    kolom_hilang = [
        kolom
        for kolom in kolom_wajib
        if kolom not in df.columns
    ]

    if kolom_hilang:
        raise ValueError(
            f"Kolom wajib tidak ditemukan: {kolom_hilang}"
        )

    # Membersihkan data teks
    for kolom in [
        "Nama Merchandise",
        "Nama Barang",
        "Satuan"
    ]:
        if kolom in df.columns:
            df[kolom] = (
                df[kolom]
                .astype("string")
                .str.strip()
            )

    # Konversi tipe data
    df["Stock"] = pd.to_numeric(
        df["Stock"],
        errors="coerce"
    )

    df["Last Receive"] = pd.to_datetime(
        df["Last Receive"],
        errors="coerce"
    )

    df["Tanggal Kedaluwarsa"] = pd.to_datetime(
        df["Tanggal Kedaluwarsa"],
        errors="coerce"
    )

    df["Masalah Kualitas"] = ""

    # --------------------------------------
    # PEMERIKSAAN TAMBAHAN:
    # Nama barang kosong
    # --------------------------------------

    df.loc[
        df["Nama Barang"].isna()
        | df["Nama Barang"].eq(""),
        "Masalah Kualitas"
    ] += "Nama barang kosong; "

    # --------------------------------------
    # PEMERIKSAAN TAMBAHAN:
    # Stock kosong atau bukan angka
    # --------------------------------------

    df.loc[
        df["Stock"].isna(),
        "Masalah Kualitas"
    ] += "Stock kosong atau bukan angka; "

    # --------------------------------------
    # ATURAN 1:
    # Stock negatif
    # --------------------------------------

    df.loc[
        df["Stock"] < 0,
        "Masalah Kualitas"
    ] += "Stock negatif; "

    # --------------------------------------
    # ATURAN 2:
    # Stock desimal pada satuan non-KG
    #
    # Stock desimal dengan satuan KG
    # diperbolehkan.
    # --------------------------------------

    satuan = df["Satuan"].fillna("").str.upper()

    df.loc[
        df["Stock"].notna()
        & (df["Stock"] % 1 != 0)
        & (satuan != "KG"),
        "Masalah Kualitas"
    ] += "Stock desimal pada satuan non-KG; "

    # --------------------------------------
    # ATURAN 3:
    # Last Receive kosong atau tidak valid
    # --------------------------------------

    df.loc[
        df["Last Receive"].isna(),
        "Masalah Kualitas"
    ] += "Tanggal penerimaan kosong/tidak valid; "

    # --------------------------------------
    # PEMERIKSAAN TAMBAHAN:
    # Tanggal kedaluwarsa kosong
    # atau tidak valid
    # --------------------------------------

    df.loc[
        df["Tanggal Kedaluwarsa"].isna(),
        "Masalah Kualitas"
    ] += "Tanggal kedaluwarsa kosong/tidak valid; "

    # --------------------------------------
    # ATURAN 4:
    # Last Receive lebih besar dari
    # Tanggal Kedaluwarsa
    # --------------------------------------

    df.loc[
        df["Last Receive"].notna()
        & df["Tanggal Kedaluwarsa"].notna()
        & (
            df["Last Receive"].dt.normalize()
            > df["Tanggal Kedaluwarsa"].dt.normalize()
        ),
        "Masalah Kualitas"
    ] += "Tanggal penerimaan setelah tanggal kedaluwarsa; "

    # --------------------------------------
    # PEMERIKSAAN TAMBAHAN:
    # Data duplikat
    # --------------------------------------

    kolom_duplikat = [
        kolom
        for kolom in [
            "Nama Merchandise",
            "Nama Barang",
            "Stock",
            "Satuan",
            "Last Receive",
            "Tanggal Kedaluwarsa"
        ]
        if kolom in df.columns
    ]

    duplikat = df.duplicated(
        subset=kolom_duplikat,
        keep=False
    )

    df.loc[
        duplikat,
        "Masalah Kualitas"
    ] += "Data duplikat perlu ditinjau; "

    # --------------------------------------
    # PEMISAHAN DATA
    # --------------------------------------

    kondisi_bermasalah = (
        df["Masalah Kualitas"] != ""
    )

    data_bersih = df.loc[
        ~kondisi_bermasalah
    ].copy()

    data_bermasalah = df.loc[
        kondisi_bermasalah
    ].copy()

    logging.info(
        "Data lolos pemeriksaan: %s",
        len(data_bersih)
    )

    logging.info(
        "Data bermasalah: %s",
        len(data_bermasalah)
    )

    return data_bersih, data_bermasalah


# ==========================================
# 6. TRANSFORMATION
# ==========================================

def transformation(df, hari_ini):

    logging.info("Tahap transformasi dimulai")

    logging.info(
        "Tanggal acuan: %s",
        hari_ini.strftime("%Y-%m-%d")
    )

    df = df.copy()

    # Menghitung sisa hari menuju kedaluwarsa
    df["Sisa Hari"] = (
        df["Tanggal Kedaluwarsa"].dt.normalize()
        - hari_ini
    ).dt.days

    # Status awal
    df["Status Kedaluwarsa"] = (
        "Masih aman (>30 hari)"
    )

    # Sudah melewati tanggal kedaluwarsa
    df.loc[
        df["Sisa Hari"] < 0,
        "Status Kedaluwarsa"
    ] = "Kedaluwarsa"

    # Kedaluwarsa dalam 0-7 hari
    df.loc[
        df["Sisa Hari"].between(0, 7),
        "Status Kedaluwarsa"
    ] = "Kedaluwarsa dalam 7 hari"

    # Kedaluwarsa dalam 8-30 hari
    df.loc[
        df["Sisa Hari"].between(8, 30),
        "Status Kedaluwarsa"
    ] = "Kedaluwarsa dalam 8-30 hari"

    logging.info("Transformasi status selesai")

    return df


# ==========================================
# 7. SERVING DAN NOTIFIKASI
# ==========================================

def serving(df):

    logging.info("Tahap serving dimulai")

    # Menyimpan seluruh data bersih
    df.to_csv(
        FILE_BERSIH,
        index=False,
        encoding="utf-8-sig"
    )

    # Notifikasi untuk produk yang sudah
    # atau akan kedaluwarsa dalam 7 hari
    notifikasi = df.loc[
        df["Sisa Hari"] <= 7
    ].copy()

    notifikasi.to_csv(
        FILE_NOTIFIKASI,
        index=False,
        encoding="utf-8-sig"
    )

    logging.info(
        "Jumlah notifikasi: %s",
        len(notifikasi)
    )

    logging.info(
        "Data bersih tersimpan: %s",
        FILE_BERSIH
    )

    logging.info(
        "Data notifikasi tersimpan: %s",
        FILE_NOTIFIKASI
    )

    return notifikasi


# ==========================================
# 8. MAIN PIPELINE
# ==========================================

def main():

    mulai = datetime.now()

    try:

        hari_ini = tanggal_acuan()

        # 1. INGESTION
        df = ingestion()

        # 2. DATA QUALITY
        data_bersih, data_bermasalah = data_quality(df)

        data_bermasalah.to_csv(
            FILE_BERMASALAH,
            index=False,
            encoding="utf-8-sig"
        )

        logging.info(
            "Data bermasalah tersimpan: %s",
            FILE_BERMASALAH
        )

        # 3. TRANSFORMATION
        data_transformasi = transformation(
            data_bersih,
            hari_ini
        )

        # 4. SERVING
        notifikasi = serving(data_transformasi)

        # ----------------------------------
        # RINGKASAN HASIL PIPELINE
        # ----------------------------------

        logging.info("========== RINGKASAN PIPELINE ==========")

        logging.info(
            "Data sumber: %s",
            len(df)
        )

        logging.info(
            "Data bersih: %s",
            len(data_transformasi)
        )

        logging.info(
            "Data bermasalah: %s",
            len(data_bermasalah)
        )

        logging.info(
            "Notifikasi: %s",
            len(notifikasi)
        )

        logging.info(
            "Rincian status:\n%s",
            data_transformasi[
                "Status Kedaluwarsa"
            ].value_counts().to_string()
        )

        logging.info(
            "Durasi proses: %.2f detik",
            (datetime.now() - mulai).total_seconds()
        )

        logging.info("Pipeline selesai")

    except Exception:

        logging.exception(
            "Pipeline gagal dijalankan"
        )

        raise


# ==========================================
# 9. PROGRAM UTAMA
# ==========================================

if __name__ == "__main__":
    main()
