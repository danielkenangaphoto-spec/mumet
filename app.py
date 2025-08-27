import streamlit as st
import gspread
import pandas as pd
import datetime
import json
from streamlit_javascript import st_javascript

# === Google Sheets Setup ===
creds = json.loads(st.secrets["textkey"])
client = gspread.service_account_from_dict(creds)
sheet = client.open("Monitoring_Air").sheet1  

st.title("🌊 Monitoring Kualitas Air")

# === Ambil Lokasi Otomatis ===
location = st_javascript(
    """
    async () => {
        const loc = await new Promise((resolve, reject) => {
            navigator.geolocation.getCurrentPosition(
                (pos) => resolve({lat: pos.coords.latitude, lon: pos.coords.longitude}),
                (err) => resolve({lat: null, lon: null})
            );
        });
        return loc;
    }
    """
)

latitude = location.get("lat")
longitude = location.get("lon")

if latitude and longitude:
    st.success(f"📍 Lokasi terdeteksi: {latitude}, {longitude}")
else:
    st.warning("⚠️ GPS tidak aktif atau izin lokasi belum diberikan!")

# === Form Input Data ===
ph = st.number_input("pH", min_value=0.0, max_value=14.0, step=0.1)
suhu = st.number_input("Suhu Air (°C)", min_value=0.0, step=0.1)
tds = st.number_input("TDS (ppm)", min_value=0.0, step=1.0)
salinitas = st.number_input("Salinitas (ppt)", min_value=0.0, step=0.1)
turbiditas = st.number_input("Turbiditas (NTU)", min_value=0.0, step=0.1)

if st.button("💾 Simpan Data"):
    data = [
        str(datetime.datetime.now()), ph, suhu, tds, salinitas, turbiditas,
        latitude if latitude else "N/A", longitude if longitude else "N/A"
    ]
    sheet.append_row(data)
    st.success("✅ Data berhasil disimpan ke Google Sheets!")

# === Tampilkan data ===
st.subheader("📊 Data Tersimpan")
data_all = sheet.get_all_records()
df = pd.DataFrame(data_all)
st.dataframe(df)
