
import pandas as pd

FILE_INPUT = "Dataset_Demo_Monitoring_Kedaluwarsa_100K.xlsx"
FILE_OUTPUT = "Dataset_Hasil_Pembersihan.xlsx"

# 1. Membaca data
df = pd.read_excel(FILE_INPUT, sheet_name="Data_Demo_100K")
df.columns = df.columns.str.strip()

print("Jumlah data awal:", len(df))

# 2. Merapikan teks tanpa menghapus baris
for kolom in ["Nama Merchandise", "Nama Barang", "Satuan"]:
    df[kolom] = df[kolom].astype("string").str.strip()

# 3. Memastikan Stock berupa angka
df["Stock"] = pd.to_numeric(df["Stock"], errors="coerce")

# 4. Menandai masalah kualitas data
df["Masalah Kualitas"] = ""

df.loc[
    df["Last Receive"].isna(),
    "Masalah Kualitas"
] += "Tanggal penerimaan kosong; "

df.loc[
    df["Stock"].isna(),
    "Masalah Kualitas"
] += "Stock kosong atau bukan angka; "

df.loc[
    df["Stock"] < 0,
    "Masalah Kualitas"
] += "Stock negatif; "

df.loc[
    df["Stock"].notna() & (df["Stock"] % 1 != 0),
    "Masalah Kualitas"
] += "Stock desimal; "

# 5. Validasi tanggal
df["Last Receive"] = pd.to_datetime(
    df["Last Receive"], errors="coerce"
)

df["Tanggal Kedaluwarsa"] = pd.to_datetime(
    df["Tanggal Kedaluwarsa"], errors="coerce"
)

df.loc[
    df["Tanggal Kedaluwarsa"].isna(),
    "Masalah Kualitas"
] += "Tanggal kedaluwarsa kosong/tidak valid; "

# 6. Memisahkan data yang perlu diperiksa
mask_bermasalah = df["Masalah Kualitas"] != ""

data_bersih = df.loc[~mask_bermasalah].copy()
data_bermasalah = df.loc[mask_bermasalah].copy()

# 7. Menghitung status kedaluwarsa berdasarkan tanggal hari ini
hari_ini = pd.Timestamp.today().normalize()
sisa_hari = (
    data_bersih["Tanggal Kedaluwarsa"].dt.normalize() - hari_ini
).dt.days

data_bersih["Status Kedaluwarsa"] = "Masih aman (>30 hari)"
data_bersih.loc[sisa_hari < 0, "Status Kedaluwarsa"] = "Kedaluwarsa"
data_bersih.loc[
    sisa_hari.between(0, 7), "Status Kedaluwarsa"
] = "Kedaluwarsa dalam 7 hari"
data_bersih.loc[
    sisa_hari.between(8, 30), "Status Kedaluwarsa"
] = "Kedaluwarsa dalam 8–30 hari"

# 8. Membuat ringkasan
ringkasan = pd.DataFrame({
    "Keterangan": [
        "Jumlah data awal",
        "Data tanpa masalah terdeteksi",
        "Data yang perlu diperiksa",
        "Baris duplikat pada data awal"
    ],
    "Jumlah": [
        len(df),
        len(data_bersih),
        len(data_bermasalah),
        int(df.drop(columns=["Masalah Kualitas"]).duplicated().sum())
    ]
})

# 9. Menyimpan hasil
with pd.ExcelWriter(FILE_OUTPUT, engine="openpyxl") as writer:
    data_bersih.to_excel(
        writer, sheet_name="Data_Bersih", index=False
    )
    data_bermasalah.to_excel(
        writer, sheet_name="Data_Bermasalah", index=False
    )
    ringkasan.to_excel(
        writer, sheet_name="Ringkasan", index=False
    )

print("\n=== HASIL PEMBERSIHAN ===")
print(ringkasan.to_string(index=False))
print("\nFile hasil:", FILE_OUTPUT)
print("Proses selesai.")
