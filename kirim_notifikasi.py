# -*- coding: utf-8 -*-
"""
Kirim notifikasi kedaluwarsa lewat email (SMTP) dari notifikasi_kedaluwarsa.csv.

Pengaturan (environment variable, jangan tulis password di kode):
  EMAIL_PENGIRIM  alamat Gmail pengirim
  EMAIL_PASSWORD  App Password Gmail (16 karakter), bukan password login
  EMAIL_TUJUAN    alamat pengelola; beberapa alamat dipisah koma
Opsional:
  FILE_NOTIFIKASI path CSV (default: notifikasi_kedaluwarsa.csv di folder skrip)
"""
import os
import smtplib
import sys
from datetime import datetime
from email.message import EmailMessage
from html import escape

import pandas as pd

FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_CSV = os.environ.get("FILE_NOTIFIKASI", os.path.join(FOLDER, "output", "notifikasi_kedaluwarsa.csv"))
LOG = os.path.join(FOLDER, "log_notifikasi.txt")

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465  # SSL


def catat(pesan):
    baris = f"{datetime.now():%Y-%m-%d %H:%M:%S} | {pesan}"
    print(baris)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(baris + "\n")


def main():
    pengirim = os.environ.get("EMAIL_PENGIRIM")
    password = os.environ.get("EMAIL_PASSWORD")
    tujuan = os.environ.get("EMAIL_TUJUAN")
    if not (pengirim and password and tujuan):
        catat("GAGAL: EMAIL_PENGIRIM / EMAIL_PASSWORD / EMAIL_TUJUAN belum diatur.")
        sys.exit(1)

    if not os.path.exists(FILE_CSV):
        catat(f"GAGAL: berkas tidak ditemukan: {FILE_CSV}")
        sys.exit(1)

    df = pd.read_csv(FILE_CSV, encoding="utf-8-sig")
    if df.empty:
        catat("Tidak ada produk yang perlu dinotifikasi. Email tidak dikirim.")
        return

    jumlah = len(df)
    # Email berisi ringkasan + 30 produk paling mendesak; data lengkap ada di lampiran CSV
    if "Sisa Hari" in df.columns:
        df = df.sort_values("Sisa Hari", ascending=False)
    ringkasan = ""
    if "Status Kedaluwarsa" in df.columns:
        ringkasan = "".join(
            f"<li>{escape(str(k))}: <b>{v}</b></li>"
            for k, v in df["Status Kedaluwarsa"].value_counts().items()
        )
    kolom_email = [k for k in ["Nama Barang", "Stock", "Satuan", "Tanggal Kedaluwarsa",
                               "Sisa Hari", "Status Kedaluwarsa"] if k in df.columns]
    top = df[kolom_email].head(30)
    tabel_html = top.to_html(index=False, border=1, escape=True)
    tanggal = f"{datetime.now():%d-%m-%Y}"

    pesan = EmailMessage()
    pesan["Subject"] = f"[Monitoring Kedaluwarsa] {jumlah} produk perlu perhatian ({tanggal})"
    pesan["From"] = pengirim
    pesan["To"] = tujuan
    pesan.set_content(
        f"Terdapat {jumlah} produk yang mendekati atau telah melewati tanggal kedaluwarsa.\n\n"
        "30 produk paling mendesak:\n" + top.to_string(index=False)
        + "\n\nDaftar lengkap ada pada lampiran CSV."
    )
    pesan.add_alternative(
        f"<p>Terdapat <b>{jumlah}</b> produk yang mendekati atau telah melewati "
        f"tanggal kedaluwarsa (per {escape(tanggal)}).</p><ul>{ringkasan}</ul>"
        f"<p>30 produk paling mendesak (daftar lengkap pada lampiran CSV):</p>{tabel_html}",
        subtype="html",
    )
    # Lampirkan CSV supaya data lengkap tetap tersedia
    with open(FILE_CSV, "rb") as f:
        pesan.add_attachment(f.read(), maintype="text", subtype="csv",
                             filename=os.path.basename(FILE_CSV))

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=30) as server:
            server.login(pengirim, password)
            server.send_message(pesan)
        catat(f"BERHASIL: email terkirim ke {tujuan} ({jumlah} baris).")
    except Exception as e:  # noqa: BLE001
        catat(f"GAGAL kirim email: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
