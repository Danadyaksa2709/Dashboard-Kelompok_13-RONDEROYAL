import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from difflib import get_close_matches
import difflib

# ======= KONFIGURASI DASAR =======
st.set_page_config(
    page_title="Analisis Sistem Masuk UPN dan Tempat Parkir",
    page_icon="📊",
    layout="wide"
)

# ======= HEADER DAN LOGO =======
col1, col2 = st.columns([1, 8])
with col1:
    st.image(r"Logo UPN.png", width=150)
with col2:
    st.markdown(
        """
        <h2 style='margin-bottom:0px; color:white;'>Analisis Sistem Masuk UPN & Tempat Parkir</h2>
        <h5 style='color:gray; margin-top:2px;'>Dashboard Interaktif</h5>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

# ======= MEMUAT DATA =======
df = pd.read_excel(r"Analisis Sistem Masuk UPN dan Tempat Parkir.xlsx")
df["Fakultas"] = df["Fakultas"].str.strip().str.title()
df["Program Studi"] = df["Program Studi"].str.strip().str.title()

# ======= SIDEBAR MENU =======
menu = st.sidebar.radio(
    "Pilih Menu",
    ["📋 Data Kuesioner", "📊 Kualitatif", "🏷️ Kuantitatif", "📈 Analisis"]
)

# =========================== MENU 1 ==================================

# ===================== TAMPILAN DATA =====================
if menu == "📋 Data Kuesioner":
    st.subheader("📋 Tampilan Data")
    st.dataframe(df, use_container_width=True)
    st.markdown("---")

    # ===================== DIAGRAM GARIS =====================
    st.subheader("📈 Tren Pengisian Kuesioner per Tanggal")

    if "Timestamp" in df.columns:
        df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
        df["Tanggal"] = df["Timestamp"].dt.date
        jumlah_per_tanggal = df.groupby("Tanggal").size().reset_index(name="Jumlah Responden")

        fig_tren = px.line(
            jumlah_per_tanggal,
            x="Tanggal",
            y="Jumlah Responden",
            title="Tren Pengisian Kuesioner per Tanggal",
            markers=True
        )
        st.plotly_chart(fig_tren, use_container_width=True)
    else:
        st.warning("Kolom Timestamp tidak ditemukan dalam dataset.")

    # ===================== PIE CHART =====================
    st.markdown("### 🍩 Distribusi Responden Berdasarkan Fakultas atau Program Studi")

    opsi_kategori = st.radio(
        "Pilih kategori analisis:",
        ["Fakultas", "Program Studi"],
        horizontal=True
    )

    if opsi_kategori not in df.columns:
        st.error(f"Kolom '{opsi_kategori}' tidak ditemukan di dataset.")
        st.stop()

    distribusi = df[opsi_kategori].value_counts().reset_index()
    distribusi.columns = [opsi_kategori, "Jumlah Responden"]

    distribusi["Persentase"] = (
        distribusi["Jumlah Responden"] / distribusi["Jumlah Responden"].sum() * 100
    )

    # Gabungkan kategori kecil jadi "Lainnya"
    distribusi["Kategori Gabungan"] = distribusi[opsi_kategori]
    distribusi.loc[distribusi["Persentase"] < 4, "Kategori Gabungan"] = "Lainnya"

    distribusi_final = (
        distribusi.groupby("Kategori Gabungan", as_index=False)
        .agg({"Jumlah Responden": "sum"})
    )

    distribusi_final["Persentase"] = (
        distribusi_final["Jumlah Responden"] / distribusi_final["Jumlah Responden"].sum() * 100
    )

    # PIE CHART dengan label di luar (tanpa slice keluar)
    fig_donut = px.pie(
        distribusi_final,
        names="Kategori Gabungan",
        values="Jumlah Responden",
        title=f"Distribusi Responden Berdasarkan {opsi_kategori}",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig_donut.update_traces(
        textposition="outside",
        textinfo="percent+label",
        showlegend=False  # legend disembunyikan karena label sudah di luar
    )

    fig_donut.update_layout(
        margin=dict(t=80, b=40, l=40, r=40),
        uniformtext_minsize=10,
        uniformtext_mode='hide'
    )

    st.plotly_chart(fig_donut, use_container_width=True)


# =========================== MENU 2 ==================================
elif menu == "📊 Kualitatif":
    st.subheader("📊 Analisis Data Kategorial")

    # ===================== DONUT CHART =====================
    st.markdown("### 🍩 Analisis Jawaban Responden per Pertanyaan")

    pertanyaan_opsi = [
        "Apakah Anda sering mengalami kemacetan di pintu masuk kampus?",
        "Apakah antrian pemeriksaan keamanan di pintu masuk mengganggu kelancaran masuk kampus?",
        "Apakah menurut Anda lahan parkir kampus saat ini sudah mencukupi kebutuhan?",
        "Apakah jumlah pintu masuk kampus perlu ditambah?",
        "Apakah Anda merasa perlu ada sistem parkir digital (misalnya e-ticket atau scan QR) di kampus?"
    ]

    pertanyaan_dipilih = st.selectbox("Pilih pertanyaan:", pertanyaan_opsi, key="kategorial_opsi")

    kolom_cocok = get_close_matches(pertanyaan_dipilih, df.columns, n=1)
    if not kolom_cocok:
        st.error("Kolom pertanyaan tidak ditemukan di dataset.")
        st.stop()
    kolom_digunakan = kolom_cocok[0]

    jawaban_counts = df[kolom_digunakan].value_counts().reset_index()
    jawaban_counts.columns = ["Jawaban", "Jumlah Responden"]

    fig_donut = px.pie(
        jawaban_counts,
        names="Jawaban",
        values="Jumlah Responden",
        title=f"Distribusi Jawaban: {pertanyaan_dipilih}",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig_donut.update_traces(textposition="inside", textinfo="percent+label")

    st.plotly_chart(fig_donut, use_container_width=True)

    st.markdown("---")

    st.subheader("📊 Distribusi Jawaban Ya/Tidak (Pertanyaan Kuantitatif)")

    pertanyaan_kuantitatif = [
    "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?",
    "Pada skala 1-5, seberapa lancar arus kendaraan di pintu masuk kampus?",
    "Berapa kali Anda menggunakan parkiran kampus dalam seminggu?",
    "Pada skala 1-10, bagaimana tingkat kenyamanan Anda terhadap ketersediaan lahan parkir?",
    "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?"
]

    pertanyaan_dipilih_kuant = st.selectbox(
    "Pilih pertanyaan kuantitatif:",
    pertanyaan_kuantitatif,
    key="kuantitatif"
)

    kolom_digunakan_kuant = get_close_matches(pertanyaan_dipilih_kuant, df.columns, n=1)[0]
    df[kolom_digunakan_kuant] = pd.to_numeric(df[kolom_digunakan_kuant], errors="coerce")
    rata2 = df[kolom_digunakan_kuant].mean()
    df["Kategori_Ya_Tidak"] = df[kolom_digunakan_kuant].apply(
    lambda x: "Ya" if x > rata2 else "Tidak"
)
    count_yn = df["Kategori_Ya_Tidak"].value_counts().reset_index()
    count_yn.columns = ["Jawaban", "Jumlah Responden"]

    # ===================== DIAGRAM BATANG =====================
    fig_bar_kuant = px.bar(
    count_yn,
    x="Jumlah Responden",
    y="Jawaban",
    orientation="h",  
    color="Jawaban",
    color_discrete_map={"Ya": "green", "Tidak": "red"},
    title=f"Distribusi Jawaban Ya/Tidak Berdasarkan Pertanyaan:\n'{pertanyaan_dipilih_kuant}'",
)
    fig_bar_kuant.update_traces(
    width=0.7  
)
    fig_bar_kuant.update_layout(
    bargap=0.15,  
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis_title=None,
    xaxis_title="Jumlah Responden",
    showlegend=False,
    height=400,  
    margin=dict(l=100, r=30, t=80, b=40)  
)

    st.plotly_chart(fig_bar_kuant, use_container_width=True)

    st.subheader("🏛️ Distribusi Jawaban Ya/Tidak per Fakultas (Pertanyaan Kuantitatif)")


    pertanyaan_kuantitatif = [
    "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?",
    "Pada skala 1-5, seberapa lancar arus kendaraan di pintu masuk kampus?",
    "Berapa kali Anda menggunakan parkiran kampus dalam seminggu?",
    "Pada skala 1-10, bagaimana tingkat kenyamanan Anda terhadap ketersediaan lahan parkir?",
    "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?"
]


    pertanyaan_dipilih_kuant = st.selectbox(
    "Pilih pertanyaan kuantitatif:",
    pertanyaan_kuantitatif,
    key="kuantitatif_stacked"
)

    kolom_digunakan_kuant = get_close_matches(pertanyaan_dipilih_kuant, df.columns, n=1)[0]
    df[kolom_digunakan_kuant] = pd.to_numeric(df[kolom_digunakan_kuant], errors="coerce")
    rata2 = df[kolom_digunakan_kuant].mean()
    df["Kategori_Ya_Tidak"] = df[kolom_digunakan_kuant].apply(
    lambda x: "Ya" if x > rata2 else "Tidak"
)
    data_stacked = (
    df.groupby(["Fakultas", "Kategori_Ya_Tidak"])
    .size()
    .reset_index(name="Jumlah Responden")
)
    total_per_fak = (
    data_stacked.groupby("Fakultas")["Jumlah Responden"]
    .sum()
    .sort_values(ascending=False)
    .index
    .tolist()
)

    # ===================== STACK BAR CHART =====================
    fig_stacked = px.bar(
    data_stacked,
    x="Jumlah Responden",
    y="Fakultas",
    color="Kategori_Ya_Tidak",
    orientation="h",
    barmode="stack",
    color_discrete_map={"Ya": "green", "Tidak": "red"},
    title=f"Distribusi Jawaban Ya/Tidak per Fakultas\n(Pertanyaan: '{pertanyaan_dipilih_kuant}')"
)
    fig_stacked.update_yaxes(
    categoryorder="array",
    categoryarray=total_per_fak 
)

    fig_stacked.update_layout(
    bargap=0.15,
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Jumlah Responden",
    yaxis_title=None,
    legend_title_text="Jawaban",
    height=450,
    margin=dict(l=120, r=30, t=80, b=40),
)


    st.plotly_chart(fig_stacked, use_container_width=True)

    st.subheader("🎓 Distribusi Jawaban Ya/Tidak per Program Studi (Pertanyaan Kuantitatif)")

    pertanyaan_kuantitatif_prodi = [
    "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?",
    "Pada skala 1-5, seberapa lancar arus kendaraan di pintu masuk kampus?",
    "Berapa kali Anda menggunakan parkiran kampus dalam seminggu?",
    "Pada skala 1-10, bagaimana tingkat kenyamanan Anda terhadap ketersediaan lahan parkir?",
    "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?"
]


    pertanyaan_dipilih_prodi = st.selectbox(
    "Pilih pertanyaan kuantitatif:",
    pertanyaan_kuantitatif_prodi,
    key="kuantitatif_stacked_prodi"
)
    kolom_digunakan_prodi = get_close_matches(pertanyaan_dipilih_prodi, df.columns, n=1)[0]
    df[kolom_digunakan_prodi] = pd.to_numeric(df[kolom_digunakan_prodi], errors="coerce")
    rata2_prodi = df[kolom_digunakan_prodi].mean()
    df["Kategori_Ya_Tidak_Prodi"] = df[kolom_digunakan_prodi].apply(
    lambda x: "Ya" if x > rata2_prodi else "Tidak"
)
    data_stacked_prodi = (
    df.groupby(["Program Studi", "Kategori_Ya_Tidak_Prodi"])
    .size()
    .reset_index(name="Jumlah Responden")
)
    total_per_prodi = (
    data_stacked_prodi.groupby("Program Studi")["Jumlah Responden"]
    .sum()
    .sort_values(ascending=False)
    .index
    .tolist()
)
    fig_stacked_prodi = px.bar(
    data_stacked_prodi,
    x="Jumlah Responden",
    y="Program Studi",
    color="Kategori_Ya_Tidak_Prodi",
    orientation="h",
    barmode="stack",
    color_discrete_map={"Ya": "green", "Tidak": "red"},
    title=f"Distribusi Jawaban Ya/Tidak per Program Studi\n(Pertanyaan: '{pertanyaan_dipilih_prodi}')"
)
    fig_stacked_prodi.update_yaxes(
    categoryorder="array",
    categoryarray=total_per_prodi
)
    fig_stacked_prodi.update_layout(
    bargap=0.15,
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Jumlah Responden",
    yaxis_title=None,
    legend_title_text="Jawaban",
    height=600,
    margin=dict(l=200, r=40, t=80, b=40),
)
    st.plotly_chart(fig_stacked_prodi, use_container_width=True)




# =========================== MENU 3 ==================================
elif menu == "🏷️ Kuantitatif":
    st.subheader("🏛️ Rata-Rata Jawaban per Fakultas")

    pertanyaan_fakultas = [
        "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?",
        "Pada skala 1–5, seberapa lancar arus kendaraan di pintu masuk kampus?",
        "Berapa kali Anda menggunakan parkiran kampus dalam seminggu?",
        "Pada skala 1–10, bagaimana tingkat kenyamanan Anda terhadap ketersediaan lahan parkir?",
        "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?"
    ]

    pertanyaan_dipilih_fak = st.selectbox("Pilih pertanyaan (Fakultas):", pertanyaan_fakultas, key="fakultas_select")
    kolom_digunakan_fak = get_close_matches(pertanyaan_dipilih_fak, df.columns, n=1)[0]

    df_fak = df.copy()
    df_fak[kolom_digunakan_fak] = pd.to_numeric(df_fak[kolom_digunakan_fak], errors="coerce")

    rata_fak = df_fak.groupby("Fakultas")[kolom_digunakan_fak].mean().reset_index()
    rata_fak_desc = rata_fak.sort_values(by=kolom_digunakan_fak, ascending=False)
    rata_fak_asc = rata_fak.sort_values(by=kolom_digunakan_fak, ascending=True)

    # ===================== DIAGRAM BATANG =====================
    fig_bar_fak = px.bar(
        rata_fak_desc,
        x=kolom_digunakan_fak,
        y="Fakultas",
        orientation="h",
        title=f"Rata-Rata: {pertanyaan_dipilih_fak} per Fakultas",
        color="Fakultas",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_bar_fak.update_yaxes(categoryorder="array", categoryarray=rata_fak_desc["Fakultas"].tolist()[::-1])
    fig_bar_fak.update_layout(showlegend=False)

    # ===================== DIAGRAM LOLLIPOP =====================
    fig_lollipop_fak = go.Figure()
    for _, row in rata_fak_asc.iterrows():
        fig_lollipop_fak.add_shape(
            type="line",
            x0=0, x1=row[kolom_digunakan_fak],
            y0=row["Fakultas"], y1=row["Fakultas"],
            line=dict(color="lightgray", width=3)
        )
    fig_lollipop_fak.add_trace(go.Scatter(
        x=rata_fak_asc[kolom_digunakan_fak],
        y=rata_fak_asc["Fakultas"],
        mode="markers+text",
        text=[f"{v:.2f}" for v in rata_fak_asc[kolom_digunakan_fak]],
        textposition="middle right",
        marker=dict(color="green", size=12)
    ))
    fig_lollipop_fak.update_layout(
        title="🍭 Diagram Lollipop per Fakultas",
        xaxis_title="Rata-Rata Jawaban",
        yaxis_title=None
    )

    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(fig_bar_fak, use_container_width=True)
    with col6:
        st.plotly_chart(fig_lollipop_fak, use_container_width=True)

    st.markdown("---")
    st.subheader("🎓 Rata-Rata Jawaban per Program Studi")

    pertanyaan_prodi = [
        "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?",
        "Pada skala 1–5, seberapa lancar arus kendaraan di pintu masuk kampus?",
        "Berapa kali Anda menggunakan parkiran kampus dalam seminggu?",
        "Pada skala 1–10, bagaimana tingkat kenyamanan Anda terhadap ketersediaan lahan parkir?",
        "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?"
    ]

    pertanyaan_dipilih_prodi = st.selectbox("Pilih pertanyaan (Program Studi):", pertanyaan_prodi, key="prodi_select")
    kolom_digunakan_prodi = get_close_matches(pertanyaan_dipilih_prodi, df.columns, n=1)[0]

    df_prodi = df.copy()
    df_prodi[kolom_digunakan_prodi] = pd.to_numeric(df_prodi[kolom_digunakan_prodi], errors="coerce")

    rata_prodi = df_prodi.groupby("Program Studi")[kolom_digunakan_prodi].mean().reset_index()
    rata_prodi_desc = rata_prodi.sort_values(by=kolom_digunakan_prodi, ascending=False)
    rata_prodi_asc = rata_prodi.sort_values(by=kolom_digunakan_prodi, ascending=True)

    # ===================== DIAGRAM BATANG=====================
    fig_bar_prodi = px.bar(
        rata_prodi_desc,
        x=kolom_digunakan_prodi,
        y="Program Studi",
        orientation="h",
        title=f"Rata-Rata: {pertanyaan_dipilih_prodi} per Program Studi",
        color="Program Studi",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_bar_prodi.update_yaxes(categoryorder="array", categoryarray=rata_prodi_desc["Program Studi"].tolist()[::-1])
    fig_bar_prodi.update_layout(showlegend=False)

    # ===================== DIAGRAM LOLLIPOP =====================
    fig_lollipop_prodi = go.Figure()
    for _, row in rata_prodi_asc.iterrows():
        fig_lollipop_prodi.add_shape(
            type="line",
            x0=0, x1=row[kolom_digunakan_prodi],
            y0=row["Program Studi"], y1=row["Program Studi"],
            line=dict(color="lightgray", width=3)
        )
    fig_lollipop_prodi.add_trace(go.Scatter(
        x=rata_prodi_asc[kolom_digunakan_prodi],
        y=rata_prodi_asc["Program Studi"],
        mode="markers+text",
        text=[f"{v:.2f}" for v in rata_prodi_asc[kolom_digunakan_prodi]],
        textposition="middle right",
        marker=dict(color="#1f77b4", size=12)
    ))
    fig_lollipop_prodi.update_layout(
        title="🍭 Diagram Lollipop per Program Studi",
        xaxis_title="Rata-Rata Jawaban",
        yaxis_title=None
    )

    col7, col8 = st.columns(2)
    with col7:
        st.plotly_chart(fig_bar_prodi, use_container_width=True)
    with col8:
        st.plotly_chart(fig_lollipop_prodi, use_container_width=True)


# =========================== MENU 4 ==================================
elif menu == "📈 Analisis":
    st.subheader("📈 Analisis Deskriptif Keseluruhan Pertanyaan Kualitatif")

    kolom_numerik_wanted = [
        "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?",
        "Pada skala 1–5, seberapa lancar arus kendaraan di pintu masuk kampus?",
        "Berapa kali Anda menggunakan parkiran kampus dalam seminggu?",
        "Pada skala 1–10, bagaimana tingkat kenyamanan Anda terhadap ketersediaan lahan parkir?",
        "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?"
    ]

    def _norm(s):
        if pd.isna(s):
            return ""
        return str(s).replace("\u2013", "-").replace("\u2014", "-").replace("–", "-").strip().lower()

    def match_column(target, columns, cutoff=0.6):
        m = difflib.get_close_matches(target, columns, n=1, cutoff=cutoff)
        if m:
            return m[0]
        norm_map = {_norm(c): c for c in columns}
        norm_target = _norm(target)
        if norm_target in norm_map:
            return norm_map[norm_target]
        m2 = difflib.get_close_matches(norm_target, list(norm_map.keys()), n=1, cutoff=cutoff)
        if m2:
            return norm_map[m2[0]]
        for k_norm, orig in norm_map.items():
            if norm_target in k_norm or k_norm in norm_target:
                return orig
        return None

    available_cols = list(df.columns)
    matched = {}
    for q in kolom_numerik_wanted:
        found = match_column(q, available_cols, cutoff=0.55)
        if found:
            matched[q] = found

    if not matched:
        st.error("Tidak ada kolom numerik yang cocok untuk analisis deskriptif.")
    else:
        for orig_col in matched.values():
            df[orig_col] = pd.to_numeric(df[orig_col], errors="coerce")

        # ======== STATISTIKA DESKRIPTIF ========
        deskriptif = pd.DataFrame({
            "Mean": [df[matched[q]].mean() for q in matched],
            "Median": [df[matched[q]].median() for q in matched],
            "Modus": [(df[matched[q]].mode().iloc[0] if not df[matched[q]].mode().empty else np.nan) for q in matched],
            "Standar Deviasi": [df[matched[q]].std() for q in matched],
            "Minimum": [df[matched[q]].min() for q in matched],
            "Maksimum": [df[matched[q]].max() for q in matched]
        }, index=list(matched.keys())).reset_index().rename(columns={"index": "Pertanyaan"})

        st.markdown("### 📋 Statistik Deskriptif")
        st.dataframe(deskriptif.style.format({
            "Mean": "{:.2f}",
            "Median": "{:.2f}",
            "Modus": "{:.2f}",
            "Standar Deviasi": "{:.2f}",
            "Minimum": "{:.2f}",
            "Maksimum": "{:.2f}"
        }), use_container_width=True)

        # ======== SCATTER PLOT ========
        st.markdown("### 🔵 Scatter Plot: Waktu Masuk vs Waktu Cari Parkir")

        label_pendek = {
            "Berapa menit yang anda butuhkan untuk masuk ke area kampus melalui pintu masuk utama?": "Waktu Masuk",
            "Berapa menit biasanya Anda habiskan untuk mencari tempat parkir yang kosong?": "Waktu Cari Parkir"
        }

        df_scatter = df[[matched[k] for k in label_pendek.keys() if k in matched]]
        df_scatter = df_scatter.rename(columns={matched[k]: v for k, v in label_pendek.items() if k in matched})
        fig_scatter = px.scatter(
            df_scatter,
            x="Waktu Masuk",
            y="Waktu Cari Parkir",
            trendline="ols",
            color_discrete_sequence=["blue"],
            title="Hubungan antara Waktu Masuk dan Waktu Cari Parkir"
        )
        fig_scatter.update_layout(height=500, width=1000)
        st.plotly_chart(fig_scatter, use_container_width=True)

        corr_value = df_scatter["Waktu Masuk"].corr(df_scatter["Waktu Cari Parkir"])
        st.info(f"Korelasi antara **Waktu Masuk** dan **Waktu Cari Parkir** = {corr_value:.2f}. "
                f"Nilai positif menunjukkan semakin lama waktu masuk, cenderung semakin lama juga waktu mencari parkir.")

        # ======== BOX PLOT INTERAKTIF ========
        st.markdown("### 📦 Boxplot Pertanyaan Kuantitatif")

        pilihan_box = st.selectbox(
            "Pilih pertanyaan untuk ditampilkan dalam boxplot:",
            options=list(matched.keys())
        )

        kolom_dipilih = matched[pilihan_box]

        fig_box = px.box(
            df,
            y=kolom_dipilih,
            color_discrete_sequence=["green"],
            title=f"Distribusi Jawaban untuk: {pilihan_box}"
        )
        fig_box.update_layout(
            yaxis_title="Nilai Jawaban",
            xaxis_title="",
            height=500,
            width=1000
        )
        st.plotly_chart(fig_box, use_container_width=True)





