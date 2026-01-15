import streamlit as st
import pandas as pd
import plotly.express as px

# ===============================
# LOAD DATA
# ===============================

def load_data():
  df = pd.read_csv("dataset_fasilitas_umum_indonesia.csv")
  # pastikan tipe data numerik
  df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
  df["Jumlah Review"] = pd.to_numeric(df["Jumlah Review"], errors="coerce")
  return df

df = load_data()

# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="Dashboard Fasilitas Umum Indonesia",
    layout="wide"
)

st.title("📊 Dashboard Analisis Fasilitas Umum Indonesia")
st.markdown("**Sumber data:** Google Maps (SerpAPI)")

# ===============================
# SIDEBAR FILTER
# ===============================
st.sidebar.header("🔍 Filter Data")

kategori_opsi = sorted(df["Kategori"].dropna().unique())
selected_kategori = st.sidebar.multiselect(
    "Pilih Kategori Fasilitas",
    kategori_opsi,
    default=kategori_opsi
)

min_rating = st.sidebar.slider(
    "Rating Minimum",
    min_value=0.0,
    max_value=5.0,
    value=3.5,
    step=0.1
)

# filter data
df_filtered = df[
    (df["Kategori"].isin(selected_kategori)) &
    (df["Rating"] >= min_rating)
]

# ===============================
# KPI
# ===============================
st.subheader("📌 Ringkasan")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Jumlah Fasilitas", df_filtered.shape[0])
col2.metric("Jumlah Kategori", df_filtered["Kategori"].nunique())
col3.metric("Rata-rata Rating", round(df_filtered["Rating"].mean(), 2))
col4.metric("Rata-rata Review", int(df_filtered["Jumlah Review"].mean()))

# ===============================
# GRAFIK DISTRIBUSI
# ===============================
st.subheader("📈 Distribusi Rating")

fig_rating = px.histogram(
    df_filtered,
    x="Rating",
    nbins=10,
    color="Kategori",
    title="Distribusi Rating per Kategori"
)
st.plotly_chart(fig_rating, width="stretch")

# ===============================
# GRAFIK JUMLAH FASILITAS PER KATEGORI
# ===============================
st.subheader("🏷️ Jumlah Fasilitas per Kategori")

count_kategori = (
    df_filtered
    .groupby("Kategori", as_index=False)
    .agg(Jumlah=("Kategori", "count"))
)

fig_kategori = px.bar(
    count_kategori,
    x="Kategori",
    y="Jumlah",
    title="Jumlah Fasilitas per Kategori"
)

st.plotly_chart(fig_kategori, width="stretch")

# ===============================
# TOP 10 REVIEW TERBANYAK
# ===============================
st.subheader("⭐ Top 10 Fasilitas dengan Review Terbanyak")

top10 = df_filtered.sort_values(
    "Jumlah Review", ascending=False
).head(10)

fig_top = px.bar(
    top10,
    x="Jumlah Review",
    y="Nama Fasilitas",
    orientation="h",
    color="Kategori",
    title="Top 10 Fasilitas Paling Banyak Direview"
)
st.plotly_chart(fig_top, width="stretch")

# ===============================
# SCATTER RATING VS REVIEW
# ===============================
st.subheader("🔗 Hubungan Rating dan Jumlah Review")

fig_scatter = px.scatter(
    df_filtered,
    x="Jumlah Review",
    y="Rating",
    color="Kategori",
    hover_data=["Nama Fasilitas", "Alamat"],
    title="Rating vs Jumlah Review"
)
st.plotly_chart(fig_scatter, width="stretch")

# ===============================
# PETA INTERAKTIF
# ===============================
st.subheader("🗺️ Persebaran Fasilitas Umum")

map_data = df_filtered.dropna(subset=["Latitude", "Longitude"])

fig_map = px.scatter_mapbox(
    map_data,
    lat="Latitude",
    lon="Longitude",
    color="Kategori",
    hover_name="Nama Fasilitas",
    hover_data=["Alamat", "Rating", "Jumlah Review"],
    zoom=4,
    height=600
)

fig_map.update_layout(
    mapbox_style="open-street-map",
    margin={"r":0,"t":0,"l":0,"b":0}
)

st.plotly_chart(fig_map, width="stretch")

# ===============================
# TABEL DATA
# ===============================
st.subheader("📄 Data Fasilitas Umum")
st.dataframe(df_filtered)

# ===============================
# DOWNLOAD DATA
# ===============================
st.download_button(
    label="⬇️ Download Data (CSV)",
    data=df_filtered.to_csv(index=False),
    file_name="fasilitas_umum_filtered.csv",
    mime="text/csv"
)
