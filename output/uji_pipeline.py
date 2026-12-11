
import pandas as pd
from pathlib import Path

# Lokasi folder tempat file uji_pipeline.py berada
folder = Path(__file__).resolve().parent

# Membaca hasil pipeline
bersih = pd.read_csv(folder / "data_bersih.csv")
bermasalah = pd.read_csv(folder / "data_bermasalah.csv")
notifikasi = pd.read_csv(folder / "notifikasi_kedaluwarsa.csv")

print("=== PENGUJIAN PIPELINE ===")

# Tes 1: total data harus tetap 100.000
total = len(bersih) + len(bermasalah)
print(f"Tes 1 - Total data: {total}")
assert total == 100000, "Total data tidak sesuai!"
print("LULUS: seluruh data sudah diperhitungkan.")

# Tes 2: tidak ada data bermasalah di data bersih
print(f"\nTes 2 - Data bersih: {len(bersih)}")
assert bersih["Masalah Kualitas"].fillna("").eq("").all()
print("LULUS: data bersih tidak memiliki tanda masalah kualitas.")

# Tes 3: semua notifikasi memiliki sisa hari <= 7
print(f"\nTes 3 - Jumlah notifikasi: {len(notifikasi)}")
assert (notifikasi["Sisa Hari"] <= 7).all()
print("LULUS: semua produk memenuhi aturan notifikasi.")

# Tes 4: notifikasi harus sesuai dengan data bersih
jumlah_seharusnya = int((bersih["Sisa Hari"] <= 7).sum())
print(f"\nNotifikasi yang seharusnya: {jumlah_seharusnya}")
assert len(notifikasi) == jumlah_seharusnya
print("LULUS: jumlah notifikasi sesuai dengan aturan.")

print("\nSEMUA PENGUJIAN BERHASIL.")
