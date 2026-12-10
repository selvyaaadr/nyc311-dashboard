
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================================================
# 1. KONFIGURASI
# =========================================================

st.set_page_config(
    page_title="NYC 311 Dashboard",
    page_icon="📊",
    layout="wide"
)

MART_PATH = Path(
    "nyc311_mart_csv"
)

TINGGI_CHART = 175

# =========================================================
# 2. CSS DASHBOARD
# =========================================================

st.markdown("""
<style>
    #MainMenu, footer, header {
        visibility: hidden;
    }

    .block-container {
        padding-top: 0.35rem !important;
        padding-bottom: 0.05rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
        max-width: 100% !important;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.25rem !important;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.65rem !important;
    }

    [data-testid="stMetric"] {
        background: #f5f7fa;
        border: 1px solid #e3e8ef;
        padding: 5px 9px !important;
        border-radius: 7px;
    }

    [data-testid="stMetricLabel"] {
        font-size: 10px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 20px !important;
    }

    [data-testid="stMetricDelta"] {
        font-size: 9px !important;
    }

    h1 {
        font-size: 23px !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        line-height: 1.2 !important;
    }

    .judul-dashboard {
        font-size: 22px;
        font-weight: 700;
        line-height: 1.2;
        margin-bottom: 2px;
        color: #245b91;
    }

    .subjudul-dashboard {
        font-size: 11px;
        color: #64748b;
        margin-top: 5px;
        margin-bottom: 12px;
        line-height: 1.5;
    }

    .judul-chart {
        font-size: 11px;
        font-weight: 650;
        line-height: 1.35;
        min-height: 35px;
        height: 35px;
        margin-top: 2px;
        margin-bottom: 5px;
        display: flex;
        align-items: center;
    }

    [data-testid="stPlotlyChart"] {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
    }

    [data-testid="stPlotlyChart"] iframe {
        margin: 0 !important;
    }

    [data-testid="stSelectbox"] {
        margin-bottom: 0 !important;
    }

    [data-testid="stSelectbox"] label {
        font-size: 10px !important;
        margin-bottom: 1px !important;
    }

    [data-testid="stSelectbox"] div[data-baseweb="select"] {
        min-height: 32px !important;
    }

    [data-testid="stCaptionContainer"] {
        font-size: 9px !important;
        line-height: 1.2 !important;
        margin-top: 1px !important;
    }

    [data-testid="stAlert"] {
        padding: 5px 8px !important;
        font-size: 10px !important;
    }

    @media screen and (max-height: 850px) {
        .judul-chart {
            min-height: 31px;
            height: 31px;
            font-size: 10px;
            margin-bottom: 3px;
        }

        .block-container {
            padding-top: 0.2rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. MEMBACA CSV
# =========================================================

@st.cache_data
def load_csv(nama_file):
    path = MART_PATH / nama_file

    if not path.exists():
        return pd.DataFrame()

    return pd.read_csv(path)


df_dashboard = load_csv("mart_dashboard.csv")
df_map = load_csv("mart_map.csv")
df_evaluation = load_csv("mart_model_evaluation.csv")
df_prediction = load_csv("mart_model_prediction.csv")

df_median_kpi = load_csv("mart_kpi.csv")
df_median_borough = load_csv("mart_borough.csv")


# =========================================================
# 4. PEMERIKSAAN DATA
# =========================================================

if df_dashboard.empty:
    st.error("mart_dashboard.csv tidak ditemukan atau kosong.")
    st.stop()

required_columns = [
    "created_month",
    "borough",
    "complaint_type",
    "total_reports",
    "completed_reports",
    "unresolved_reports"
]

missing_columns = [
    c for c in required_columns
    if c not in df_dashboard.columns
]

if missing_columns:
    st.error(f"Kolom tidak ditemukan: {missing_columns}")
    st.stop()


for col in [
    "total_reports",
    "completed_reports",
    "unresolved_reports"
]:
    df_dashboard[col] = pd.to_numeric(
        df_dashboard[col],
        errors="coerce"
    ).fillna(0)


if not df_prediction.empty:
    for col in [
        "total_reports",
        "median_actual_resolution_hours",
        "median_predicted_resolution_hours"
    ]:
        if col in df_prediction.columns:
            df_prediction[col] = pd.to_numeric(
                df_prediction[col],
                errors="coerce"
            )


# =========================================================
# 5. HEADER
# =========================================================

st.markdown(
    '<div class="judul-dashboard">'
    'NYC 311 SERVICE REQUEST DASHBOARD'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subjudul-dashboard">'
    'Analisis pengaduan masyarakat, persebaran wilayah, '
    'status penyelesaian, dan prediksi waktu penyelesaian'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 6. FILTER
# =========================================================

filter1, filter2, filter3 = st.columns(3)

with filter1:
    daftar_bulan = sorted(
        df_dashboard["created_month"]
        .dropna().astype(str).unique()
    )

    pilihan_bulan = st.selectbox(
        "Bulan",
        ["Semua Bulan"] + daftar_bulan
    )

with filter2:
    daftar_borough = sorted(
        df_dashboard["borough"]
        .dropna().astype(str).unique()
    )

    pilihan_borough = st.selectbox(
        "Wilayah",
        ["Semua Wilayah"] + daftar_borough
    )

with filter3:
    daftar_keluhan = sorted(
        df_dashboard["complaint_type"]
        .dropna().astype(str).unique()
    )

    pilihan_keluhan = st.selectbox(
        "Jenis Keluhan",
        ["Semua Keluhan"] + daftar_keluhan
    )


# =========================================================
# 7. FILTER DATA
# =========================================================

df = df_dashboard.copy()

if pilihan_bulan != "Semua Bulan":
    df = df[
        df["created_month"].astype(str) == pilihan_bulan
    ]

if pilihan_borough != "Semua Wilayah":
    df = df[
        df["borough"].astype(str) == pilihan_borough
    ]

if pilihan_keluhan != "Semua Keluhan":
    df = df[
        df["complaint_type"].astype(str) == pilihan_keluhan
    ]

if df.empty:
    st.warning("Tidak ada data untuk filter yang dipilih.")
    st.stop()


# =========================================================
# 8. KPI
# =========================================================

total_laporan = df["total_reports"].sum()
laporan_selesai = df["completed_reports"].sum()
laporan_belum_selesai = df["unresolved_reports"].sum()

if (
    not df_median_kpi.empty
    and "median_resolution_days" in df_median_kpi.columns
):
    median_penyelesaian = df_median_kpi[
        "median_resolution_days"
    ].iloc[0]
else:
    median_penyelesaian = None


kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric(
    "Total Pengaduan",
    f"{total_laporan:,.0f}"
)

kpi2.metric(
    "Pengaduan Selesai",
    f"{laporan_selesai:,.0f}"
)

kpi3.metric(
    "Pengaduan Belum Selesai",
    f"{laporan_belum_selesai:,.0f}"
)

kpi4.metric(
    "Median Waktu Penyelesaian",
    (
        f"{median_penyelesaian:.2f} hari"
        if pd.notna(median_penyelesaian)
        else "Belum tersedia"
    )
)


# =========================================================
# 9. FUNGSI PENGATURAN GRAFIK
# =========================================================

def atur_chart(fig, tinggi=TINGGI_CHART):

    fig.update_layout(
        height=tinggi,
        margin=dict(
            l=5,
            r=10,
            t=12,
            b=12
        ),
        font=dict(size=9),
        xaxis_title=None,
        yaxis_title=None,
        legend=dict(
            font=dict(size=8),
            title_font=dict(size=9)
        )
    )

    fig.update_xaxes(
        tickfont=dict(size=8),
        automargin=True
    )

    fig.update_yaxes(
        tickfont=dict(size=8),
        automargin=True
    )

    return fig


def tampilkan_chart(fig):

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True
        }
    )


def judul_chart(teks):

    st.markdown(
        f'<div class="judul-chart">{teks}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 10. BARIS PERTAMA - 3 GRAFIK
# =========================================================

col1, col2, col3 = st.columns(3)


# ---------------------------------------------------------
# A. TREN BULANAN
# ---------------------------------------------------------

with col1:

    judul_chart(
        "Perubahan Jumlah Pengaduan Menunjukkan Dinamika "
        "Permasalahan Warga Setiap Bulan"
    )

    data_bulan = (
        df.groupby("created_month", as_index=False)
        .agg(total_reports=("total_reports", "sum"))
        .sort_values("created_month")
    )

    fig_bulan = px.line(
        data_bulan,
        x="created_month",
        y="total_reports",
        markers=True
    )

    atur_chart(fig_bulan)
    tampilkan_chart(fig_bulan)


# ---------------------------------------------------------
# B. TOP 5 JENIS KELUHAN
# ---------------------------------------------------------

with col2:

    judul_chart(
        "Sebagian Jenis Keluhan Mendominasi Jumlah Pengaduan Warga"
    )

    data_keluhan = (
        df.groupby("complaint_type", as_index=False)
        ["total_reports"]
        .sum()
        .nlargest(5, "total_reports")
        .sort_values("total_reports")
    )

    fig_keluhan = px.bar(
        data_keluhan,
        x="total_reports",
        y="complaint_type",
        orientation="h",
        text_auto=True
    )

    fig_keluhan.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    atur_chart(fig_keluhan)
    tampilkan_chart(fig_keluhan)


# ---------------------------------------------------------
# C. MEDIAN WAKTU PENYELESAIAN ANTARWILAYAH
# ---------------------------------------------------------

with col3:

    judul_chart(
        "Perbandingan Median Waktu Penyelesaian "
        "Pengaduan Antarwilayah"
    )

    if (
        not df_median_borough.empty
        and all(
            c in df_median_borough.columns
            for c in ["borough", "median_resolution_days"]
        )
    ):

        data_wilayah = df_median_borough.copy()

        if pilihan_borough != "Semua Wilayah":
            data_wilayah = data_wilayah[
                data_wilayah["borough"].astype(str)
                == pilihan_borough
            ]

        if not data_wilayah.empty:

            fig_wilayah = px.bar(
                data_wilayah.sort_values(
                    "median_resolution_days"
                ),
                x="median_resolution_days",
                y="borough",
                orientation="h",
                text_auto=".2f",
                labels={
                    "median_resolution_days": "Median (hari)",
                    "borough": "Wilayah"
                }
            )

            fig_wilayah.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            atur_chart(fig_wilayah)
            tampilkan_chart(fig_wilayah)

        else:
            st.info("Data median wilayah tidak tersedia.")

    else:
        st.info("Data median antarwilayah belum tersedia.")


# =========================================================
# 11. BARIS KEDUA - 4 GRAFIK
# =========================================================

col4, col5, col6, col7 = st.columns(4)


# ---------------------------------------------------------
# D. PETA PERSEBARAN
# ---------------------------------------------------------

with col4:

    judul_chart(
        "Persebaran Pengaduan Berdasarkan Wilayah"
    )

    if not df_map.empty:

        map_data = df_map.copy()

        if (
            "latitude" not in map_data.columns
            and "sum_latitude" in map_data.columns
            and "coordinate_count" in map_data.columns
        ):
            map_data["latitude"] = (
                map_data["sum_latitude"]
                / map_data["coordinate_count"].replace(0, pd.NA)
            )

        if (
            "longitude" not in map_data.columns
            and "sum_longitude" in map_data.columns
            and "coordinate_count" in map_data.columns
        ):
            map_data["longitude"] = (
                map_data["sum_longitude"]
                / map_data["coordinate_count"].replace(0, pd.NA)
            )

        if pilihan_borough != "Semua Wilayah":
            if "borough" in map_data.columns:
                map_data = map_data[
                    map_data["borough"].astype(str)
                    == pilihan_borough
                ]

        kolom_peta = [
            "latitude",
            "longitude",
            "total_reports",
            "borough"
        ]

        if all(c in map_data.columns for c in kolom_peta):

            map_data = map_data.dropna(
                subset=kolom_peta
            )

            if not map_data.empty:

                fig_map = px.scatter_map(
                    map_data,
                    lat="latitude",
                    lon="longitude",
                    size="total_reports",
                    color="borough",
                    hover_name="borough",
                    hover_data={
                        "total_reports": True,
                        "latitude": False,
                        "longitude": False
                    },
                    zoom=8,
                    height=TINGGI_CHART,
                    color_discrete_sequence=[
                        "red",
                        "purple",
                        "blue",
                        "orange",
                        "green"
                    ]
                )

                fig_map.update_layout(
                    map_style="carto-positron",
                    margin=dict(
                        l=0,
                        r=0,
                        t=0,
                        b=0
                    ),
                    legend_title_text="Wilayah",
                    legend=dict(
                        font=dict(size=8)
                    )
                )

                tampilkan_chart(fig_map)

                st.caption(
                    "Warna menunjukkan borough; ukuran titik "
                    "menunjukkan jumlah pengaduan."
                )

            else:
                st.info("Koordinat peta tidak tersedia.")

        else:
            st.info("Kolom koordinat peta tidak lengkap.")

    else:
        st.info("Data peta tidak tersedia.")


# ---------------------------------------------------------
# E. AKTUAL VS PREDIKSI
# ---------------------------------------------------------

with col5:

    judul_chart(
        "Perbandingan Waktu Penyelesaian Aktual dan Prediksi"
    )

    kolom_prediksi = [
        "created_month",
        "median_actual_resolution_hours",
        "median_predicted_resolution_hours"
    ]

    if (
        not df_prediction.empty
        and all(c in df_prediction.columns for c in kolom_prediksi)
    ):

        prediction_data = (
            df_prediction.groupby(
                "created_month",
                as_index=False
            )
            .agg(
                median_actual_resolution_hours=(
                    "median_actual_resolution_hours",
                    "median"
                ),
                median_predicted_resolution_hours=(
                    "median_predicted_resolution_hours",
                    "median"
                )
            )
            .sort_values("created_month")
        )

        if pilihan_bulan != "Semua Bulan":
            prediction_data = prediction_data[
                prediction_data["created_month"].astype(str)
                == pilihan_bulan
            ]

        prediction_long = prediction_data.melt(
            id_vars="created_month",
            value_vars=[
                "median_actual_resolution_hours",
                "median_predicted_resolution_hours"
            ],
            var_name="Keterangan",
            value_name="Median Waktu (Jam)"
        )

        prediction_long["Keterangan"] = (
            prediction_long["Keterangan"].replace({
                "median_actual_resolution_hours": "Aktual",
                "median_predicted_resolution_hours": "Prediksi"
            })
        )

        fig_prediction = px.bar(
            prediction_long,
            x="created_month",
            y="Median Waktu (Jam)",
            color="Keterangan",
            barmode="group",
            text_auto=".2f",
            color_discrete_sequence=[
                "#245b91",
                "#f39c12"
            ],
            labels={
                "created_month": "",
                "Median Waktu (Jam)": "Waktu Penyelesaian (Jam)",
                "Keterangan": "Keterangan"
            },
            
        )
        # Menghilangkan label bulan pada sumbu X
        fig_prediction.update_xaxes(
            showticklabels=False,
            title_text=None
        )

        fig_prediction.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "%{fullData.name}<br>"
                "Median: %{y:.2f} jam"
                "<extra></extra>"
            )
        )

        fig_prediction.update_layout(
        showlegend=True,
        legend_title_text="Keterangan"
        )

        atur_chart(fig_prediction)
        tampilkan_chart(fig_prediction)

    else:
        st.info("Data aktual dan prediksi belum tersedia.")


# ---------------------------------------------------------
# F. EVALUASI MODEL
# ---------------------------------------------------------

with col6:

    judul_chart(
        "Perbedaan Tingkat Kesalahan Menunjukkan "
        "Performa Setiap Model Prediksi"
    )

    if (
        not df_evaluation.empty
        and all(
            c in df_evaluation.columns
            for c in ["model", "MAE_jam", "RMSE_jam"]
        )
    ):

        evaluation_long = df_evaluation.melt(
            id_vars="model",
            value_vars=["MAE_jam", "RMSE_jam"],
            var_name="Metrik",
            value_name="Kesalahan (Jam)"
        )

        evaluation_long["Metrik"] = (
            evaluation_long["Metrik"].replace({
                "MAE_jam": "MAE",
                "RMSE_jam": "RMSE"
            })
        )

        fig_evaluation = px.bar(
            evaluation_long,
            x="model",
            y="Kesalahan (Jam)",
            color="Metrik",
            barmode="group",
            text_auto=".2f"
        )

        fig_evaluation.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        atur_chart(fig_evaluation)
        tampilkan_chart(fig_evaluation)

    else:
        st.info("Data evaluasi model tidak tersedia.")


# ---------------------------------------------------------
# G. STATUS PENGADUAN
# ---------------------------------------------------------

with col7:

    judul_chart(
        "Pengaduan Terbagi Menjadi Laporan Selesai "
        "dan Belum Selesai"
    )

    status_data = pd.DataFrame({
        "Status": [
            "Selesai",
            "Belum Selesai"
        ],
        "Jumlah": [
            laporan_selesai,
            laporan_belum_selesai
        ]
    })

    status_data = status_data[
        status_data["Jumlah"] > 0
    ]

    if not status_data.empty:

        fig_status = px.pie(
            status_data,
            names="Status",
            values="Jumlah",
            hole=0.55
        )

        fig_status.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont_size=9
        )

        atur_chart(fig_status)
        tampilkan_chart(fig_status)

    else:
        st.info("Data status tidak tersedia.")


# =========================================================
# 12. CATATAN
# =========================================================

st.caption(
    "Median waktu penyelesaian dihitung menggunakan "
    "percentile ke-50 dari data detail pengaduan yang selesai."
)
