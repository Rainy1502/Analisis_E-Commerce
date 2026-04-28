import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pathlib
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# KONFIGURASI HALAMAN
st.set_page_config(
    page_title="Dasbor RFM",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS KUSTOM
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@400;500&display=swap');

/* Variabel CSS — default mode terang */
:root {
    --title-color: #1a1a1a;
    --sub-color: #777;
    --sec-color: #888;
    --sec-border: rgba(0,0,0,0.1);
    --flag-color: #444;
    --flag-border: #aaa;
}
/* Override untuk mode gelap */
@media (prefers-color-scheme: dark) {
    :root {
        --title-color: #f0f0f0;
        --sub-color: #b0b0b0;
        --sec-color: #b0b0b0;
        --sec-border: rgba(255,255,255,0.12);
        --flag-color: #d0d0d0;
        --flag-border: #8899aa;
    }
}

/* Judul & subjudul dashboard */
.dash-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.4rem;
    color: var(--title-color);
    line-height: 1.15;
    margin: 0;
}
.dash-sub {
    font-size: 0.8rem;
    color: var(--sub-color);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-top: 4px;
}

/* Kartu KPI — selalu navy gelap (terlihat premium di kedua mode) */
.kpi-block {
    background: #1e2a38;
    border: 1px solid #2a3a4a;
    border-radius: 6px;
    padding: 16px 18px 12px;
}
.kpi-label {
    font-size: 10px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #8899aa;
    margin-bottom: 6px;
}
.kpi-value {
    font-family: 'DM Serif Display', serif;
    font-size: 1.7rem;
    color: #f0f0f0;
    line-height: 1;
}
.kpi-delta {
    font-size: 11px;
    color: #8899aa;
    margin-top: 4px;
}

/* Label seksi */
.sec-label {
    font-size: 10px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--sec-color);
    margin: 0 0 10px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid var(--sec-border);
}

/* Badge pill & flag */
.pill {
    display: inline-block;
    background: #3498db;
    color: #fff;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 12px;
    margin: 3px 4px 3px 0;
}
.flag {
    display: inline-block;
    border: 1px solid var(--flag-border);
    color: var(--flag-color);
    padding: 3px 10px;
    border-radius: 4px;
    font-size: 11px;
    margin: 3px 4px 3px 0;
}
</style>
""", unsafe_allow_html=True)

# KONSTANTA TEMA
FONT = "DM Sans, sans-serif"
BG   = "rgba(0,0,0,0)"
GRID = "rgba(255,255,255,0.12)"
TEXT = "#e8e8e8"
MUTE = "#b0b0b0"

# Peta warna per segmen
SEG_COLORS = {
    "Champions":       "#f1c40f",
    "Loyal Customers": "#3498db",
    "New Customers":   "#2ecc71",
    "At Risk":         "#e74c3c",
    "Hibernating":     "#95a5a6",
}

PRIMARY   = "#3498db"   # biru
SECONDARY = "#2ecc71"   # hijau
ACCENT    = "#e74c3c"   # merah
WARN      = "#f39c12"   # oranye

def theme(fig, height=320):
    """Terapkan tema gelap seragam ke semua grafik Plotly."""
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(family=FONT, color=TEXT, size=12),
        height=height,
        margin=dict(t=16, b=24, l=24, r=12),
        xaxis=dict(gridcolor=GRID, linecolor=GRID,
                   tickfont=dict(color=MUTE, size=11),
                   title_font=dict(color=MUTE, size=11)),
        yaxis=dict(gridcolor=GRID, linecolor=GRID,
                   tickfont=dict(color=MUTE, size=11),
                   title_font=dict(color=MUTE, size=11)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11, color=TEXT)),
        hoverlabel=dict(bgcolor="#2c2c2c", font_color="#f0f0f0",
                        font_size=12, bordercolor="#555"),
        colorway=["#3498db","#2ecc71","#e74c3c","#f1c40f","#9b59b6","#e67e22","#1abc9c"],
    )
    return fig

def sec(label):
    """Render label seksi bergaya."""
    st.markdown(f'<p class="sec-label">{label}</p>', unsafe_allow_html=True)

def kpi_html(col, label, value, delta=""):
    """Render kartu KPI ke dalam kolom Streamlit yang diberikan."""
    col.markdown(
        f'<div class="kpi-block">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-delta">{delta}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

# MUAT DATA
@st.cache_data
def load_data():
    # Ambil direktori tempat dashboard.py berada
    current_dir = pathlib.Path(__file__).parent
    csv_path = current_dir / "main_data.csv"   # asumsikan CSV satu folder dengan script
    return pd.read_csv(csv_path)

df    = load_data()
TOTAL = len(df)

# SIDEBAR — FILTER
with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**◈ RFM DASHBOARD**")
    st.markdown("---")

    # Ambil nilai unik dari data aktual, lalu urutkan
    def unique_sorted(series):
        return sorted(series.dropna().unique().tolist())

    all_segments = unique_sorted(df["segment"])
    all_beh      = unique_sorted(df["segment_behavioral"])
    all_reg      = unique_sorted(df["region"])

    # Nilai fallback jika list kosong (misal data belum siap)
    if not all_segments:
        all_segments = ["Champions", "Loyal Customers", "New Customers", "At Risk", "Hibernating"]
    if not all_beh:
        all_beh = ["High-Value Inactive", "Regular"]
    if not all_reg:
        all_reg = ["Center-West", "Northeast", "South", "Southeast"]

    # Default semua opsi terpilih agar multiselect tidak mulai kosong
    sel_seg = st.multiselect("Segmen",     options=all_segments, default=all_segments)
    sel_beh = st.multiselect("Perilaku",   options=all_beh,      default=all_beh)
    sel_reg = st.multiselect("Wilayah",    options=all_reg,      default=all_reg)

    st.markdown("---")
    churn_opt = st.radio("Risiko Churn", ["Semua", "Hanya Risiko Churn", "Bukan Risiko Churn"])
    hv_only   = st.checkbox("Hanya Pelanggan Bernilai Tinggi")

# TERAPKAN FILTER
fdf = df.copy()
if sel_seg:
    fdf = fdf[fdf["segment"].isin(sel_seg)]
if sel_beh:
    fdf = fdf[fdf["segment_behavioral"].isin(sel_beh)]
if sel_reg:
    fdf = fdf[fdf["region"].isin(sel_reg)]

if churn_opt == "Hanya Risiko Churn":
    fdf = fdf[fdf["churn_risk_flag"] == 1]
elif churn_opt == "Bukan Risiko Churn":
    fdf = fdf[fdf["churn_risk_flag"] == 0]
if hv_only and not fdf.empty:
    fdf = fdf[fdf["high_value_flag"] == 1]

N = max(len(fdf), 1)

# HEADER DASHBOARD
st.markdown(
    '<p class="dash-title">Analisis RFM Pelanggan</p>'
    '<p class="dash-sub">E-Commerce &nbsp;·&nbsp; Recency &nbsp;·&nbsp; Frequency &nbsp;·&nbsp; Monetary</p>',
    unsafe_allow_html=True,
)
st.markdown("<br>", unsafe_allow_html=True)

# BARIS KPI — tangani nilai NaN / Inf
def safe_val(x, default="–"):
    if pd.isna(x) or np.isinf(x):
        return default
    return x

k1, k2, k3, k4, k5 = st.columns(5)
active_n = int((fdf["is_inactive"] == 0).sum()) if not fdf.empty else 0
avg_freq  = safe_val(fdf["frequency"].mean() if not fdf.empty else np.nan, default=0)
avg_rec   = safe_val(fdf["recency_days"].mean() if not fdf.empty else np.nan, default=0)
total_rev = fdf["total_spent"].sum() if not fdf.empty else 0
avg_spent = fdf["total_spent"].mean() if not fdf.empty else 0

kpi_html(k1, "Pelanggan",     f"{len(fdf):,}",
         f"{len(fdf)/TOTAL*100:.1f}% dari total")
kpi_html(k2, "Total Pendapatan", f"R${total_rev:,.0f}",
         f"rata-rata R${avg_spent:,.0f}" if avg_spent != "–" else "–")
kpi_html(k3, "Rata-rata Frekuensi", f"{avg_freq:.1f}" if isinstance(avg_freq, (int, float)) else avg_freq,
         "transaksi / pelanggan")
kpi_html(k4, "Rata-rata Recency",   f"{avg_rec:.0f}" if isinstance(avg_rec, (int, float)) else avg_rec,
         "hari sejak terakhir beli")
kpi_html(k5, "Aktif",        f"{active_n:,}",
         f"{active_n/N*100:.1f}% dari terfilter")

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("---")

# TAB NAVIGASI
t1, t2, t3, t4, t5, t6 = st.tabs([
    "Ringkasan", "RFM", "Geografis", "Perilaku", "Risiko & Nilai", "Pelanggan"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — RINGKASAN
# ══════════════════════════════════════════════════════════════════════════════
with t1:
    if not fdf.empty:
        c1, c2 = st.columns(2, gap="large")

        with c1:
            sec("Distribusi Segmen")
            sd = fdf["segment"].value_counts().reset_index()
            sd.columns = ["Segment", "Count"]
            fig = px.pie(sd, values="Count", names="Segment",
                         color="Segment", color_discrete_map=SEG_COLORS, hole=0.55)
            fig.update_traces(textinfo="percent",
                              textfont=dict(color="#ffffff", size=13),
                              marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=1.5)))
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            sec("Pendapatan per Segmen")
            rd = (fdf.groupby("segment")["total_spent"].sum()
                     .reset_index()
                     .sort_values("total_spent", ascending=True)
                     .rename(columns={"segment": "Segment", "total_spent": "Revenue"}))
            fig = px.bar(rd, x="Revenue", y="Segment", orientation="h",
                         color="Segment", color_discrete_map=SEG_COLORS)
            fig.update_traces(marker_line_width=0, width=0.5)
            fig.update_layout(showlegend=False,
                              xaxis_title="Pendapatan (R$)", yaxis_title="")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        sec("Statistik per Segmen")
        seg_tbl = fdf.groupby("segment").agg(
            Pelanggan=("customer_id", "count"),
            Total_Pendapatan=("total_spent", "sum"),
            Rata_Pendapatan=("total_spent", "mean"),
            Rata_Frekuensi=("frequency", "mean"),
            Rata_Recency=("recency_days", "mean"),
            Rata_Rating=("avg_review_score", "mean"),
            Risiko_Churn=("churn_risk_flag", "sum"),
            Nilai_Tinggi=("high_value_flag", "sum"),
        ).round(1).reset_index()
        seg_tbl.columns = ["Segmen","Pelanggan","Total Pendapatan (R$)","Rata-rata Pendapatan (R$)",
                           "Rata-rata Frekuensi","Rata-rata Recency (hari)","Rata-rata Rating",
                           "Risiko Churn","Nilai Tinggi"]
        st.dataframe(seg_tbl, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data dengan filter saat ini.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — RFM
# ══════════════════════════════════════════════════════════════════════════════
with t2:
    if not fdf.empty:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            sec("Distribusi Skor R, F, M")
            fig = go.Figure()
            # Tambahkan histogram untuk setiap komponen RFM
            for col_name, label, color in [
                ("R_score", "Recency",   "#1a1a1a"),
                ("F_score", "Frequency", "#2980b9"),
                ("M_score", "Monetary",  "#c0392b"),
            ]:
                fig.add_trace(go.Histogram(
                    x=fdf[col_name], name=label,
                    marker_color=color, opacity=0.72,
                ))
            fig.update_layout(barmode="overlay",
                              xaxis_title="Skor (1–4)", yaxis_title="Pelanggan")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            sec("Rata-rata Skor RFM per Segmen")
            rs = (fdf.groupby("segment")["RFM_score"].mean()
                     .reset_index()
                     .sort_values("RFM_score", ascending=True)
                     .rename(columns={"segment": "Segment", "RFM_score": "Avg RFM"}))
            fig = px.bar(rs, x="Avg RFM", y="Segment", orientation="h",
                         color="Segment", color_discrete_map=SEG_COLORS)
            fig.update_traces(marker_line_width=0, width=0.5)
            fig.update_layout(showlegend=False,
                              xaxis_title="Rata-rata Skor RFM", yaxis_title="")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        sec("Sebaran: frekuensi vs moneter")
        fig = px.scatter(
            fdf, x="frequency", y="monetary",
            color="segment", color_discrete_map=SEG_COLORS,
            size="recency_days", size_max=18, opacity=0.65,
            hover_data={
                "customer_id":  True,
                "R_score":      ":.0f",
                "F_score":      ":.0f",
                "M_score":      ":.0f",
                "total_spent":  ":,.0f",
                "recency_days": ":.0f",
            },
            labels={"frequency": "Frekuensi", "monetary": "Moneter (R$)"},
        )
        fig.update_traces(marker=dict(line=dict(width=0)))
        theme(fig, height=380)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Ukuran bubble = recency (hari). Makin besar → makin lama tidak aktif.")
    else:
        st.info("Tidak ada data dengan filter saat ini.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — GEOGRAFIS
# ══════════════════════════════════════════════════════════════════════════════
with t3:
    if not fdf.empty:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            sec("Pelanggan per Wilayah")
            r1 = fdf["region"].value_counts().reset_index()
            r1.columns = ["Region", "Count"]
            fig = px.bar(r1, x="Region", y="Count",
                         color_discrete_sequence=[PRIMARY])
            fig.update_traces(marker_line_width=0, width=0.45)
            fig.update_layout(xaxis_title="Wilayah", yaxis_title="Pelanggan")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            sec("Pendapatan per Wilayah")
            r2 = (fdf.groupby("region")["total_spent"].sum()
                     .reset_index()
                     .sort_values("total_spent", ascending=False)
                     .rename(columns={"region": "Region", "total_spent": "Revenue"}))
            fig = px.bar(r2, x="Region", y="Revenue",
                         color_discrete_sequence=[SECONDARY])
            fig.update_traces(marker_line_width=0, width=0.45)
            fig.update_layout(xaxis_title="Wilayah", yaxis_title="Pendapatan (R$)")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        sec("Statistik Regional")
        reg_tbl = fdf.groupby("region").agg(
            Pelanggan=("customer_id", "count"),
            Total_Pendapatan=("total_spent", "sum"),
            Rata_Pendapatan=("total_spent", "mean"),
            Rata_Frekuensi=("frequency", "mean"),
            Rata_Rating=("avg_review_score", "mean"),
            Keterlambatan=("late_delivery_rate", "mean"),
        ).round(2).reset_index()
        reg_tbl.columns = ["Wilayah","Pelanggan","Total Pendapatan (R$)","Rata-rata Pendapatan (R$)",
                           "Rata-rata Frekuensi","Rata-rata Rating","Tingkat Keterlambatan"]
        st.dataframe(reg_tbl, use_container_width=True, hide_index=True)

        st.markdown("---")
        sec("10 Negara Bagian Teratas berdasarkan Pendapatan")
        top10 = (fdf.groupby("customer_state")
                   .agg(Pelanggan=("customer_id","count"), Pendapatan=("total_spent","sum"))
                   .sort_values("Pendapatan", ascending=False)
                   .head(10).reset_index()
                   .rename(columns={"customer_state": "Negara Bagian"}))
        fig = px.bar(top10, x="Negara Bagian", y="Pendapatan", hover_data=["Pelanggan"],
                     color_discrete_sequence=[PRIMARY])
        fig.update_traces(marker_line_width=0, width=0.55)
        fig.update_layout(xaxis_title="", yaxis_title="Pendapatan (R$)")
        theme(fig)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Tidak ada data dengan filter saat ini.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — PERILAKU
# ══════════════════════════════════════════════════════════════════════════════
with t4:
    if not fdf.empty:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            sec("Distribusi Segmen Perilaku")
            bd = fdf["segment_behavioral"].value_counts().reset_index()
            bd.columns = ["Behavioral", "Count"]
            fig = px.bar(bd, x="Count", y="Behavioral", orientation="h",
                         color_discrete_sequence=[WARN])
            fig.update_traces(marker_line_width=0, width=0.5)
            fig.update_layout(xaxis_title="Pelanggan", yaxis_title="")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            sec("Pendapatan per Segmen Perilaku")
            br = (fdf.groupby("segment_behavioral")["total_spent"].sum()
                     .reset_index()
                     .sort_values("total_spent", ascending=True)
                     .rename(columns={"segment_behavioral": "Behavioral",
                                      "total_spent": "Revenue"}))
            fig = px.bar(br, x="Revenue", y="Behavioral", orientation="h",
                         color_discrete_sequence=[PRIMARY])
            fig.update_traces(marker_line_width=0, width=0.5)
            fig.update_layout(xaxis_title="Pendapatan (R$)", yaxis_title="")
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        sec("Rincian Perilaku")
        beh_tbl = fdf.groupby("segment_behavioral").agg(
            Pelanggan=("customer_id", "count"),
            Rata_Recency=("recency_days", "mean"),
            Rata_Frekuensi=("frequency", "mean"),
            Total_Pendapatan=("total_spent", "sum"),
            Rata_Pendapatan=("total_spent", "mean"),
            Rata_Rating=("avg_review_score", "mean"),
        ).round(2).reset_index()
        beh_tbl.columns = ["Segmen Perilaku","Pelanggan","Rata-rata Recency (hari)",
                           "Rata-rata Frekuensi","Total Pendapatan (R$)","Rata-rata Pendapatan (R$)","Rata-rata Rating"]
        st.dataframe(beh_tbl, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data dengan filter saat ini.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — RISIKO & NILAI
# ══════════════════════════════════════════════════════════════════════════════
with t5:
    if not fdf.empty:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            sec("Risiko Churn")
            ch = pd.DataFrame({
                "Status": ["Risiko Churn", "Tidak Berisiko"],
                "Jumlah":  [int((fdf["churn_risk_flag"]==1).sum()),
                           int((fdf["churn_risk_flag"]==0).sum())],
            })
            fig = px.pie(ch, values="Jumlah", names="Status", hole=0.55,
                         color="Status",
                         color_discrete_map={"Risiko Churn": "#e74c3c", "Tidak Berisiko": "#2ecc71"})
            fig.update_traces(textinfo="percent+label",
                              textfont=dict(color="#ffffff", size=12),
                              marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=1.5)))
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            sec("Pelanggan Bernilai Tinggi")
            hv = pd.DataFrame({
                "Status": ["Nilai Tinggi", "Reguler"],
                "Jumlah":  [int((fdf["high_value_flag"]==1).sum()),
                           int((fdf["high_value_flag"]==0).sum())],
            })
            fig = px.pie(hv, values="Jumlah", names="Status", hole=0.55,
                         color="Status",
                         color_discrete_map={"Nilai Tinggi": "#f1c40f", "Reguler": "#95a5a6"})
            fig.update_traces(textinfo="percent+label",
                              textfont=dict(color="#ffffff", size=12),
                              marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=1.5)))
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        sec("Matriks Risiko")
        # Kelompokkan pelanggan berdasarkan kombinasi churn risk & high value
        risk_groups = [
            ("Risiko Rendah · Nilai Tinggi",  (fdf["churn_risk_flag"]==0) & (fdf["high_value_flag"]==1)),
            ("Risiko Rendah · Reguler",     (fdf["churn_risk_flag"]==0) & (fdf["high_value_flag"]==0)),
            ("Risiko Tinggi · Nilai Tinggi", (fdf["churn_risk_flag"]==1) & (fdf["high_value_flag"]==1)),
            ("Risiko Tinggi · Reguler",    (fdf["churn_risk_flag"]==1) & (fdf["high_value_flag"]==0)),
        ]
        risk_rows = []
        for label, mask in risk_groups:
            sub = fdf[mask]
            if len(sub):
                risk_rows.append({
                    "Grup": label,
                    "Pelanggan": len(sub),
                    "Rata-rata Pendapatan (R$)": round(sub["total_spent"].mean(), 0),
                })
        risk_df = pd.DataFrame(risk_rows)
        if not risk_df.empty:
            fig = px.bar(risk_df, x="Grup", y="Pelanggan",
                         color="Rata-rata Pendapatan (R$)",
                         color_continuous_scale=["#e0dbd2","#1a1a1a"],
                         text="Pelanggan")
            fig.update_traces(textposition="outside", marker_line_width=0)
            fig.update_layout(xaxis_title="", coloraxis_colorbar=dict(title="Rata-rata Pendapatan"))
            theme(fig)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(risk_df, use_container_width=True, hide_index=True)

    else:
        st.info("Tidak ada data dengan filter saat ini.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 — PELANGGAN
# ══════════════════════════════════════════════════════════════════════════════
with t6:
    mode = st.radio("Cari berdasarkan:", ["ID Pelanggan", "Filter Kriteria"],
                    horizontal=True)
    st.markdown("<br>", unsafe_allow_html=True)

    if mode == "ID Pelanggan":
        if not fdf.empty:
            cid = st.selectbox("ID Pelanggan",
                               options=sorted(fdf["customer_id"].unique()))
            row = fdf[fdf["customer_id"] == cid].iloc[0]

            sec("Profil Pelanggan")
            a, b, c, d = st.columns(4)
            kpi_html(a, "Negara Bagian · Wilayah",
                     str(row["customer_state"]),
                     str(row["region"]))
            kpi_html(b, "Segmen",
                     str(row["segment"]),
                     str(row["segment_behavioral"]))
            kpi_html(c, "Total Pengeluaran",
                     f"R${row['total_spent']:,.0f}",
                     f"{row['frequency']:.0f} pesanan")
            kpi_html(d, "Recency",
                     f"{row['recency_days']:.0f} hr",
                     f"Rating {row['avg_review_score']:.1f}/5")

            st.markdown("<br>", unsafe_allow_html=True)
            i1, i2, i3 = st.columns(3)

            with i1:
                sec("Skor RFM")
                st.markdown(
                    f"**R** {row['R_score']:.0f}/4 &nbsp;&nbsp;"
                    f"**F** {row['F_score']:.0f}/4 &nbsp;&nbsp;"
                    f"**M** {row['M_score']:.0f}/4"
                )
                st.metric("RFM Keseluruhan", f"{row['RFM_score']:.0f} / 12")

            with i2:
                sec("Metrik Pesanan")
                st.markdown(
                    f"**Total pesanan:** {row['total_orders']:.0f}  \n"
                    f"**Rata-rata nilai pesanan:** R${row['avg_order_value']:,.0f}  \n"
                    f"**Nilai pesanan maks:** R${row['max_order_value']:,.0f}  \n"
                    f"**Rata-rata waktu tunggu:** {row['avg_lead_time']:.0f} hari"
                )

            with i3:
                sec("Flag Status")
                # Kumpulkan semua flag yang aktif untuk customer ini
                flags = []
                if row.get("churn_risk_flag")      == 1: flags.append("Risiko Churn")
                if row.get("high_value_flag")       == 1: flags.append("Nilai Tinggi")
                if row.get("growth_potential_flag") == 1: flags.append("Potensi Pertumbuhan")
                if row.get("is_loyal")              == 1: flags.append("Loyal")
                if flags:
                    st.markdown(
                        " ".join(f'<span class="flag">{f}</span>' for f in flags),
                        unsafe_allow_html=True,
                    )
                else:
                    st.caption("Tidak ada flag khusus")

            top_cats = row.get("top_3_categories", None)
            if pd.notna(top_cats):
                st.markdown("<br>", unsafe_allow_html=True)
                sec("Kategori Favorit")
                cats = str(top_cats).split(", ")
                st.markdown(
                    " ".join(f'<span class="pill">{c}</span>' for c in cats),
                    unsafe_allow_html=True,
                )
        else:
            st.info("Tidak ada data dengan filter saat ini.")
    else:
        sec("Filter Kriteria")
        if fdf.empty:
            st.info("Tidak ada data dengan filter saat ini.")
        else:
            fc1, fc2 = st.columns(2)

            # Pastikan min < max agar slider tidak error (tambah +1 jika nilainya sama)
            spent_min = float(fdf["total_spent"].min())
            spent_max = float(fdf["total_spent"].max())
            if spent_min >= spent_max:
                spent_max = spent_min + 1.0

            freq_min = int(fdf["frequency"].min())
            freq_max = int(fdf["frequency"].max())
            if freq_min >= freq_max:
                freq_max = freq_min + 1

            rec_min = int(fdf["recency_days"].min())
            rec_max = int(fdf["recency_days"].max())
            if rec_min >= rec_max:
                rec_max = rec_min + 1

            with fc1:
                min_spent = st.slider(
                    "Min Total Pengeluaran (R$)",
                    spent_min, spent_max, spent_min,
                    format="R$%.0f",
                )
                min_freq = st.slider(
                    "Min Frekuensi",
                    freq_min, freq_max, freq_min,
                )
            with fc2:
                max_rec = st.slider(
                    "Maks Recency (hari)",
                    rec_min, rec_max, rec_max,
                )
                min_rate = st.slider("Min Rating", 0.0, 5.0, 0.0, step=0.5)

            # Filter data sesuai kriteria yang dipilih
            res = fdf[
                (fdf["total_spent"]     >= min_spent) &
                (fdf["frequency"]        >= min_freq)  &
                (fdf["recency_days"]     <= max_rec)   &
                (fdf["avg_review_score"] >= min_rate)
            ]
            st.markdown(f"<br>**{len(res):,}** pelanggan ditemukan",
                        unsafe_allow_html=True)
            # Kolom yang ditampilkan pada tabel hasil filter
            show_cols = [
                "customer_id", "segment", "segment_behavioral", "region",
                "total_spent", "frequency", "recency_days", "avg_review_score",
                "RFM_score", "churn_risk_flag", "high_value_flag",
            ]
            if len(res):
                st.dataframe(
                    res[show_cols].sort_values("total_spent", ascending=False),
                    use_container_width=True, hide_index=True,
                )
                st.download_button(
                    "Download CSV",
                    data=res[show_cols].to_csv(index=False).encode(),
                    file_name=f"rfm_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                )
            else:
                st.warning("Tidak ada pelanggan yang sesuai kriteria.")

# FOOTER
st.markdown("---")
st.markdown(
    '<p style="font-size:11px;color:#8899aa;text-align:center;letter-spacing:0.08em;">'
    "RFM DASHBOARD &nbsp;·&nbsp; 2026-04-28 &nbsp;·&nbsp; STREAMLIT + PLOTLY"
    "</p>",
    unsafe_allow_html=True,
)