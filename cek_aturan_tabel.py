
import pandas as pd

# ==========================================
# 1. MEMBACA DATASET
# ==========================================

df = pd.read_excel(
    "Dataset_Demo_Monitoring_Kedaluwarsa_100K.xlsx",
    sheet_name="Data_Demo_100K"
)

# Menghapus spasi berlebih pada nama kolom
df.columns = df.columns.astype(str).str.strip()

# ==========================================
# 2. MENYIAPKAN DATA
# ==========================================

stock = pd.to_numeric(df["Stock"], errors="coerce")

last_receive = pd.to_datetime(
    df["Last Receive"], errors="coerce"
)

kedaluwarsa = pd.to_datetime(
    df["Tanggal Kedaluwarsa"], errors="coerce"
)

# ==========================================
# 3. PEMERIKSAAN KUALITAS DATA
# ==========================================

# Aturan 1: Last Receive kosong atau tidak valid
aturan1 = last_receive.isna()

# Aturan 2: Stock bernilai negatif
aturan2 = stock < 0

# Aturan 3: Stock desimal pada satuan selain KG
satuan = df["Satuan"].astype(str).str.strip().str.upper()

aturan3 = (
    stock.notna()
    & (stock % 1 != 0)
    & (satuan != "KG")
)

# Aturan 4: Last Receive lebih besar dari tanggal kedaluwarsa
aturan4 = (
    last_receive.notna()
    & kedaluwarsa.notna()
    & (
        last_receive.dt.normalize()
        > kedaluwarsa.dt.normalize()
    )
)

# ==========================================
# 4. MENGHITUNG TOTAL BARIS BERMASALAH
# ==========================================

total_unik = aturan1 | aturan2 | aturan3 | aturan4

# ==========================================
# 5. MENAMPILKAN HASIL
# ==========================================

print("\nHASIL PEMERIKSAAN KUALITAS DATA")
print("=" * 45)

print("Total data sumber:", len(df))
print("1. Last Receive kosong/tidak valid:", aturan1.sum())
print("2. Stock negatif:", aturan2.sum())
print("3. Stock desimal selain KG:", aturan3.sum())
print("4. Tanggal tidak wajar:", aturan4.sum())

print("-" * 45)
print("Total baris bermasalah unik:", total_unik.sum())
print("Total baris tidak bermasalah:", (~total_unik).sum())
print("=" * 45)
