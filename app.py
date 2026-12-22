import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Dashboard Amazon Sales", page_icon="🛒", layout="wide")
st.title("🛒 Dashboard Analisis Penjualan Amazon E-Commerce")
st.caption("Proyek UAS Visualisasi Data | Lia Khamidatul Aufa | 231101001")
st.markdown("---")

# ===== LOAD DATA =====
@st.cache_data
def load_data():
    df = pd.read_csv('Amazon_Sales_Sample.csv')
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    # Bersihkan whitespace & NaN pada kolom kategorikal (PENTING untuk filter)
    for col in ['Category', 'Status', 'ship-state']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace('nan', None)
    return df

df = load_data()

# ===== SIDEBAR: FILTER =====
st.sidebar.header("⚙️ Filter Data")

# Ambil daftar unik yang bersih
cat_list = sorted(df['Category'].dropna().unique().tolist())
status_list = sorted(df['Status'].dropna().unique().tolist())
state_list = sorted(df['ship-state'].dropna().unique().tolist())

# Default: hanya "Set" terpilih → supaya perubahan LANGSUNG terlihat saat demo
default_cat = ['Set'] if 'Set' in cat_list else cat_list

selected_category = st.sidebar.multiselect("Kategori Produk:", cat_list, default=default_cat)
selected_status = st.sidebar.multiselect("Status Pesanan:", status_list, default=status_list)
selected_state = st.sidebar.multiselect("Wilayah (State):", state_list, default=state_list)

# ===== TERAPKAN FILTER =====
df_f = df[
    (df['Category'].isin(selected_category)) &
    (df['Status'].isin(selected_status)) &
    (df['ship-state'].isin(selected_state))
]

# ===== INDIKATOR HASIL FILTER (WAJIB untuk demo!) =====
st.info(f"🔎 **{len(df_f):,} baris** terpilih dari total **{len(df):,} baris** dataset. "
        f"(Kategori: {', '.join(selected_category) if selected_category else '—'})")

# ===== KPI =====
st.subheader("📌 Key Performance Indicators")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Transaksi", f"{len(df_f):,}")
c2.metric("Total Pendapatan", f"${df_f['Amount'].sum():,.0f}")
c3.metric("Rata-rata Order", f"${df_f['Amount'].mean():,.2f}")
c4.metric("Total Unit Terjual", f"{df_f['Qty'].sum():,.0f}")

st.markdown("---")

# ===== TAB =====
tab1, tab2, tab3 = st.tabs(["📈 Kategori", "🗓️ Tren Waktu", "🌏 Wilayah"])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Total Penjualan per Kategori")
        fig1 = px.bar(df_f.groupby('Category')['Amount'].sum().reset_index(),
                      x='Category', y='Amount', color='Category',
                      labels={'Amount': 'Total (USD)'})
        st.plotly_chart(fig1, use_container_width=True)
    with col_b:
        st.subheader("Proporsi Pendapatan per Kategori")
        fig2 = px.pie(df_f, names='Category', values='Amount', hole=0.4)
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Scatter: Qty vs Amount")
    fig3 = px.scatter(df_f.sample(min(3000, len(df_f)), random_state=42),
                      x='Qty', y='Amount', color='Category',
                      hover_data=['Order ID', 'ship-state'])
    st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader("Tren Pendapatan Bulanan")
    df_t = df_f.dropna(subset=['Date']).copy()
    df_t['Bulan'] = df_t['Date'].dt.to_period('M').astype(str)
    monthly = df_t.groupby('Bulan')['Amount'].sum().reset_index()
    fig4 = px.line(monthly, x='Bulan', y='Amount', markers=True)
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Distribusi Nilai Transaksi")
    fig5 = px.histogram(df_f, x='Amount', nbins=50, color='Category')
    st.plotly_chart(fig5, use_container_width=True)

with tab3:
    col_c, col_d = st.columns(2)
    with col_c:
        st.subheader("Top 10 Wilayah")
        top_state = df_f.groupby('ship-state')['Amount'].sum().nlargest(10).reset_index()
        fig6 = px.bar(top_state, x='Amount', y='ship-state', orientation='h')
        st.plotly_chart(fig6, use_container_width=True)
    with col_d:
        st.subheader("Komposisi Status Pesanan")
        fig7 = px.pie(df_f, names='Status', values='Amount', hole=0.5)
        st.plotly_chart(fig7, use_container_width=True)

# ===== INSIGHT =====
st.markdown("---")
st.subheader("💡 Insight & Rekomendasi")
st.markdown("""
- **Kategori "Set"** mendominasi penjualan (~39 Juta USD), diikuti **kurta** dan **Western Dress**.
- Pasar terkonsentrasi di **India Selatan**: Tamil Nadu (26,7%) dan Karnataka (23,8%).
- Rata-rata transaksi **$648,90** → pasar massal sensitif harga.
- **Korelasi Qty vs Amount = 0,99** → volume langsung menentukan nilai transaksi.
- **Rekomendasi:** Fokuskan stok & iklan pada kategori Set/kurta, ekspansi ke Maharashtra & Gujarat, buat strategi bundling.
""")
