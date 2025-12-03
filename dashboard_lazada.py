import streamlit as st
import pandas as pd
import plotly.express as px

# Set tema visual konsisten untuk semua grafik
px.defaults.template = "plotly_white"

# =========================
# LOAD DATA
# =========================
@st.cache_data
def load_data():
    # Pastikan nama file sama dengan yang kamu punya
    df = pd.read_excel("Hasil_Cleaning_Lazada_FINAL_NoKoma.xlsx")

    # Ubah kolom tanggal jadi datetime (format dd/mm/yyyy)
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        dayfirst=True,
        errors="coerce"  # jika ada format aneh → NaT tapi tidak error
    )

    return df

df = load_data()
df.index = range(1, len(df) + 1)

# =========================
# JUDUL DASHBOARD & KETERANGAN
# =========================
st.title("Dashboard Penjualan Produk (Lazada)")

st.write("**Dataset:** Hasil_Cleaning_Lazada_FINAL_NoKoma.xlsx")
st.write(
    """
    **Kolom utama:** `order_id`, `order_date`, `product_name`, `category`, 
    `unit_price`, `quantity`, `revenue`, `payment_method`, `rating`, `customer_city`
    """
)

st.markdown("Dashboard Interaktif")

# =========================
# FILTER DROPDOWN
# =========================
st.subheader("Filter Data")

col1, col2 = st.columns(2)

with col1:
    metode_options = ["Semua"] + sorted(df["payment_method"].unique())
    metode = st.selectbox("Pilih Metode Pembayaran:", metode_options)

with col2:
    kategori_options = ["Semua"] + sorted(df["category"].unique())
    kategori = st.selectbox("Pilih Kategori Produk:", kategori_options)

# Terapkan filter
filtered = df.copy()

if metode != "Semua":
    filtered = filtered[filtered["payment_method"] == metode]

if kategori != "Semua":
    filtered = filtered[filtered["category"] == kategori]

st.caption("Filter ini akan mempengaruhi semua visualisasi di bawah.")

# =========================
# TABEL DATA
# =========================
st.subheader("Tabel Data Transaksi (Setelah Filter)")
st.dataframe(
    filtered.style.format({
        "unit_price": "{:,.0f}",
        "quantity": "{:,.0f}",
        "revenue": "{:,.0f}",
        "rating": "{:.1f}"
    })
)

# =========================
# 1. BAR CHART – Total Revenue per Category
# =========================
st.subheader("1. Bar Chart - Total Revenue per Kategori")

bar_data = (
    filtered
    .groupby("category", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
)

if not bar_data.empty:
    fig_bar = px.bar(
        bar_data,
        x="category",
        y="revenue",
        text="revenue",
        title="Total Revenue per Kategori (sesuai filter)"
    )
    fig_bar.update_traces(textposition="outside")
    fig_bar.update_layout(xaxis_title="Kategori", yaxis_title="Revenue")
    st.plotly_chart(fig_bar, use_container_width=True)
else:
    st.info("Tidak ada data untuk ditampilkan pada bar chart.")

# =========================
# 2. LINE CHART – Tren Revenue per Tanggal Order
# =========================
st.subheader("2. Line Chart - Tren Revenue per Tanggal Order")

line_data = (
    filtered
    .groupby("order_date", as_index=False)["revenue"]
    .sum()
    .sort_values("order_date")
)

if not line_data.empty:
    fig_line = px.line(
        line_data,
        x="order_date",
        y="revenue",
        markers=True,
        title="Tren Revenue Harian (sesuai filter)"
    )
    fig_line.update_layout(xaxis_title="Tanggal Order", yaxis_title="Revenue")
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Tidak ada data untuk ditampilkan pada line chart.")

# =========================
# 3. PIE CHART – Proporsi Revenue per Metode Pembayaran
# =========================
st.subheader("3. Pie Chart - Proporsi Revenue per Metode Pembayaran")

pie_data = (
    filtered
    .groupby("payment_method", as_index=False)["revenue"]
    .sum()
)

if not pie_data.empty:
    fig_pie = px.pie(
        pie_data,
        names="payment_method",
        values="revenue",
        title="Proporsi Revenue per Metode Pembayaran (sesuai filter)"
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig_pie, use_container_width=True)
else:
    st.info("Tidak ada data untuk ditampilkan pada pie chart.")

# =========================
# 4. DIAGRAM HUBUNGAN – Scatter Plot (unit_price vs revenue)
# =========================
st.subheader("4. Diagram Hubungan - Scatter Plot Harga Satuan vs Revenue")

scatter_data = filtered.copy()

if not scatter_data.empty:
    fig_scatter = px.scatter(
        scatter_data,
        x="unit_price",
        y="revenue",
        color="category",
        size="quantity",
        hover_data=["product_name", "payment_method", "customer_city"],
        title="Hubungan Harga Satuan (unit_price) dan Revenue"
    )
    fig_scatter.update_layout(
        xaxis_title="Harga Satuan (unit_price)",
        yaxis_title="Revenue"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
else:
    st.info("Tidak ada data untuk ditampilkan pada scatter plot.")

# =========================
# 5. VISUALISASI LAINNYA – Heatmap Korelasi
# =========================
st.subheader("5. Visualisasi Lainnya - Heatmap Korelasi Variabel Numerik")

num_cols = ["unit_price", "quantity", "revenue", "rating"]
num_data = filtered[num_cols].dropna()

if not num_data.empty:
    corr = num_data.corr(numeric_only=True)

    fig_heat = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        title="Heatmap Korelasi: unit_price, quantity, revenue, rating"
    )
    st.plotly_chart(fig_heat, use_container_width=True)
else:
    st.info("Tidak ada data numerik yang cukup untuk membuat heatmap korelasi.")
