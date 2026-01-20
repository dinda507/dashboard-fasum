import streamlit as st
import pandas as pd
import plotly.express as px

# =========================================================
# 1. LOAD DATA & CLEANING (DENGAN CACHING)
# =========================================================
@st.cache_data
def load_data():
    try:
        # Pastikan file CSV ada di folder yang sama
        path = "dataset_fasilitas_umum_indonesia.csv"
        df = pd.read_csv(path)
        
        # Pembersihan Data (Data Cleaning)
        df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce").fillna(0)
        df["Jumlah Review"] = pd.to_numeric(df["Jumlah Review"], errors="coerce").fillna(0)
        
        # Menghapus data tanpa koordinat agar peta tidak error
        df = df.dropna(subset=["Latitude", "Longitude"])
        return df
    except Exception as e:
        st.error(f"Gagal memuat data: {e}")
        return pd.DataFrame()

# Inisialisasi data menggunakan Session State agar data simulasi tidak hilang saat filter diubah
if 'df_utama' not in st.session_state:
    st.session_state.df_utama = load_data()

df_aktif = st.session_state.df_utama

if df_aktif.empty:
    st.warning("Data tidak ditemukan. Silakan periksa file CSV Anda.")
    st.stop()

# =========================================================
# 2. PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Dashboard Analisis & Simulasi Fasum",
    page_icon="🏙️",
    layout="wide"
)

st.title("📊 Dashboard Analisis & Simulasi Ranking Fasilitas Umum")
st.markdown("Integrasi Data Google Maps dengan Fitur **Real-time Benchmarking**")

# =========================================================
# 3. SIDEBAR: SIMULASI DATA & FILTER
# =========================================================
st.sidebar.header("➕ Daftarkan & Cek Ranking")
with st.sidebar.form("form_simulasi"):
    new_nama = st.text_input("Nama Fasilitas Baru (Misal: RS Kelompok 5)")
    kategori_list = sorted(df_aktif["Kategori"].unique())
    new_kat = st.selectbox("Pilih Kategori", kategori_list)
    new_rat = st.slider("Beri Rating", 0.0, 5.0, 4.5, 0.1)
    new_rev = st.number_input("Jumlah Ulasan", min_value=0, value=50)
    
    btn_simpan = st.form_submit_button("🚀 Simpan & Cek Ranking")

# Penampung info ranking untuk ditampilkan di dashboard utama
info_rank = None

if btn_simpan and new_nama:
    # Membuat baris data baru
    new_row = pd.DataFrame([{
        "Nama Fasilitas": new_nama,
        "Kategori": new_kat,
        "Rating": new_rat,
        "Jumlah Review": new_rev,
        "Latitude": df_aktif["Latitude"].mean(), 
        "Longitude": df_aktif["Longitude"].mean(),
        "Alamat": "Data Simulasi Baru"
    }])
    
    # Gabungkan ke dalam session state (memori aplikasi)
    st.session_state.df_utama = pd.concat([st.session_state.df_utama, new_row], ignore_index=True)
    df_aktif = st.session_state.df_utama
    
    # LOGIKA PERANKINGAN DINAMIS
    df_ranking = df_aktif[df_aktif["Kategori"] == new_kat].copy()
    df_ranking = df_ranking.sort_values(by=["Rating", "Jumlah Review"], ascending=False).reset_index(drop=True)
    
    posisi = df_ranking[df_ranking["Nama Fasilitas"] == new_nama].index[0] + 1
    total = len(df_ranking)
    
    info_rank = {"nama": new_nama, "posisi": posisi, "total": total, "kategori": new_kat}

# --- FILTER TAMPILAN ---
st.sidebar.divider()
st.sidebar.subheader("🔍 Filter Tampilan")
selected_kat = st.sidebar.multiselect("Filter Kategori", kategori_list, default=kategori_list)
min_rev = st.sidebar.number_input("Minimal Ulasan (Validitas)", value=5, min_value=0)

df_filtered = df_aktif[
    (df_aktif["Kategori"].isin(selected_kat)) & 
    (df_aktif["Jumlah Review"] >= min_rev)
]

# =========================================================
# 4. OUTPUT HASIL RANKING (DASHBOARD UTAMA)
# =========================================================
if info_rank:
    st.balloons()
    st.success(f"### 🏆 Hasil Simulasi Ranking")
    st.markdown(f"""
    Fasilitas **{info_rank['nama']}** berhasil dianalisis.
    Berdasarkan perbandingan dengan fasilitas sejenis, posisinya adalah:
    # **Peringkat #{info_rank['posisi']}** dari **{info_rank['total']}**
    total fasilitas dalam kategori **{info_rank['kategori']}**.
    """)
    st.divider()

# =========================================================
# 5. KPI METRICS
# =========================================================
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Fasilitas", len(df_filtered))
c2.metric("Rata-rata Rating", f"{round(df_filtered['Rating'].mean(), 2)} ⭐")
c3.metric("Total Ulasan", f"{int(df_filtered['Jumlah Review'].sum()):,}")
c4.metric("Kategori Aktif", len(selected_kat))

st.divider()

# =========================================================
# 6. LEADERBOARD (TERBAIK VS PERLU PERBAIKAN)
# =========================================================
st.subheader("🎯 Analisis Performa Fasilitas (Leaderboard)")
col_best, col_worst = st.columns(2)

with col_best:
    st.success("✨ **5 Fasilitas Rating Tertinggi (Top Performers)**")
    top_5_best = df_filtered.sort_values(by=["Rating", "Jumlah Review"], ascending=False).head(5)
    for i, (idx, row) in enumerate(top_5_best.iterrows()):
        st.markdown(f"**#{i+1} {row['Nama Fasilitas']}**")
        st.caption(f"⭐ {row['Rating']} | 💬 {int(row['Jumlah Review'])} ulasan | 📍 {row['Kategori']}")

with col_worst:
    st.error("⚠️ **5 Fasilitas Rating Terendah (Bahan Evaluasi)**")
    # Mengambil data dengan rating > 0 agar data kosong tidak merusak analisis
    top_5_worst = df_filtered[df_filtered["Rating"] > 0].sort_values(by=["Rating", "Jumlah Review"], ascending=[True, False]).head(5)
    for i, (idx, row) in enumerate(top_5_worst.iterrows()):
        st.markdown(f"**{row['Nama Fasilitas']}**")
        st.caption(f"⭐ {row['Rating']} | 💬 {int(row['Jumlah Review'])} ulasan | 📍 {row['Kategori']}")

st.divider()

# =========================================================
# 7. VISUALISASI TABS
# =========================================================
tab1, tab2, tab3 = st.tabs(["📍 Peta Lokasi", "📈 Statistik Kategori", "📄 Dataset Lengkap"])

with tab1:
    st.subheader("Persebaran Geografis")
    fig_map = px.scatter_mapbox(
        df_filtered, lat="Latitude", lon="Longitude", color="Kategori",
        hover_name="Nama Fasilitas", size="Jumlah Review", zoom=4, height=600,
        hover_data=["Rating", "Alamat"]
    )
    fig_map.update_layout(mapbox_style="open-street-map", margin={"r":0,"t":0,"l":0,"b":0})
    st.plotly_chart(fig_map, use_container_width=True)

with tab2:
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        avg_rating = df_filtered.groupby("Kategori")["Rating"].mean().reset_index()
        fig_bar = px.bar(avg_rating, x="Kategori", y="Rating", color="Kategori", title="Rata-rata Rating")
        st.plotly_chart(fig_bar, use_container_width=True)
    with col_chart2:
        fig_pie = px.pie(df_filtered, names="Kategori", title="Distribusi Jumlah Fasilitas per Kategori")
        st.plotly_chart(fig_pie, use_container_width=True)

with tab3:
    st.subheader("Eksplorasi Data Mentah")
    st.dataframe(df_filtered, use_container_width=True)
    st.download_button("⬇️ Unduh CSV", df_filtered.to_csv(index=False), "data_analisis_fasum.csv", "text/csv")
