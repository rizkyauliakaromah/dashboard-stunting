"""Halaman 6: Tentang Dashboard dan Batasan Data."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.charts import render_chart_with_story, render_insight_banner, style_plotly_figure
from src.data_loader import (
    CATEGORY_COLORS,
    CATEGORY_ORDER,
    INDICATOR_LABELS,
    WHO_THRESHOLDS,
    compute_data_audit,
    format_pct_val,
)


def render(df_all: pd.DataFrame, df_filtered: pd.DataFrame, selected_years: list[int], selected_provinces: list[str]) -> None:
    st.header("Tentang Dashboard dan Batasan Data")

    audit = compute_data_audit(df_all)

    # Insight utama otomatis
    insight = (
        f"Dataset mencakup {audit['n_rows']:,} baris ({audit['n_kabupaten']} kabupaten/kota, {audit['n_provinsi']} provinsi, "
        f"{audit['tahun_min']}–{audit['tahun_max']}), dengan catatan {audit['same_stunting_pct']:.1f}% transisi tahunan stunting "
        f"bernilai identik serta {audit['severe_gt_wasting']} baris memiliki severe_wasting lebih besar dari wasting."
    ).replace(".", ",", 1)
    render_insight_banner(insight)

    # Ringkasan Cakupan
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Pengamatan", f"{audit['n_rows']:,}")
    c2.metric("Kabupaten / Kota", f"{audit['n_kabupaten']}")
    c3.metric("Provinsi Tercatat", f"{audit['n_provinsi']} (tanpa NTT & Kalbar)")
    c4.metric("Rentang Tahun", f"{audit['tahun_min']}–{audit['tahun_max']} ({audit['n_tahun']} thn)")

    st.divider()

    col_left, col_right = st.columns([1.15, 1])

    with col_left:
        st.subheader("Batasan dan Catatan Kualitas Data")
        st.markdown(
            f"""
            1. **Cakupan Provinsi Tidak Lengkap:** Data memuat **32 provinsi**. Provinsi **Nusa Tenggara Timur (NTT)** dan
               **Kalimantan Barat** tidak tersedia di dalam file sumber, sehingga seluruh agregasi nasional hanya mencerminkan
               32 provinsi yang ada.
            2. **Nilai Identik Antar Tahun:** Dari **{audit['transitions']:,}** transisi tahun ke tahun per kabupaten/kota,
               terdapat **{audit['same_stunting_count']:,} transisi ({format_pct_val(audit['same_stunting_pct'])})** dengan nilai
               `stunting` identik persis dengan tahun sebelumnya (dan **{audit['same_all_count']:,} transisi / {format_pct_val(audit['same_all_pct'])}**
               identik pada kelima indikator sekaligus). Karena itu, tren antar tahun harus dibaca dengan hati-hati.
            3. **Anomali `severe_wasting > wasting`:** Ditemukan **{audit['severe_gt_wasting']} baris** di mana nilai *severe wasting*
               tercatat lebih tinggi daripada total *wasting*. Sesuai prinsip integritas data, baris tersebut tidak diubah maupun dihapus.
            4. **Ketidakseimbangan Kelas Label:** Kategori **Rendah** hanya berjumlah **{audit['label_counts']['Rendah']} baris
               ({format_pct_val(audit['label_pcts']['Rendah'])})**, sehingga evaluasi model klasifikasi menggunakan metrik per kelas dan **Macro-F1**,
               bukan akurasi semata.
            5. **Integritas Data & Pencegahan Kebocoran Model:** Tidak ada penambahan, pengisian (*imputation*), atau pengubahan
               isi `data_stunting_final.xlsx`. Pada pemodelan ML, kolom `stunting` dikecualikan dari fitur karena merupakan dasar
               pembentukan label `label_stunting`.
            """
        )

        st.subheader("Ambang Kategori Kerawanan Stunting (Acuan WHO)")
        who_df = pd.DataFrame(WHO_THRESHOLDS, columns=["Kategori", "Ambang Prevalensi", "Interpretasi"])
        who_df["Jumlah Baris"] = [audit["label_counts"][k] for k in who_df["Kategori"]]
        who_df["Proporsi"] = [format_pct_val(audit["label_pcts"][k]) for k in who_df["Kategori"]]
        st.dataframe(who_df, width="stretch", hide_index=True)

    with col_right:
        dist_df = pd.DataFrame(
            {
                "Kategori": CATEGORY_ORDER,
                "Jumlah Baris": [audit["label_counts"][k] for k in CATEGORY_ORDER],
                "Persentase (%)": [audit["label_pcts"][k] for k in CATEGORY_ORDER],
            }
        )
        fig_dist = px.bar(
            dist_df,
            x="Kategori",
            y="Jumlah Baris",
            color="Kategori",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"Kategori": CATEGORY_ORDER},
            text="Persentase (%)",
        )
        fig_dist.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Jumlah: %{y:,} baris<br>Proporsi: %{text:.2f}%<extra></extra>",
        )
        style_plotly_figure(
            fig_dist,
            title="Bar Chart: Distribusi Keseluruhan Kategori Kerawanan (2013–2025)",
            x_title="Kategori Kerawanan (WHO)",
            y_title="Jumlah Baris Data",
            height=410,
            show_legend=False,
        )
        render_chart_with_story(
            fig_dist,
            why_text=(
                "Bar chart memperlihatkan ketimpangan frekuensi antar 4 kategori label secara langsung melalui tinggi batang."
            ),
            explain_fn=lambda: (
                f"Kategori Tinggi mendominasi dataset sebanyak {audit['label_counts']['Tinggi']:,} baris "
                f"({format_pct_val(audit['label_pcts']['Tinggi'])}), diikuti Sedang ({format_pct_val(audit['label_pcts']['Sedang'])}). "
                f"Sebaliknya, kategori Rendah hanya {audit['label_counts']['Rendah']} baris ({format_pct_val(audit['label_pcts']['Rendah'])})."
            ),
            button_key="p6_dist",
        )

        st.subheader("Definisi Lima Indikator Gizi")
        ind_df = pd.DataFrame(
            [
                {"Kolom": k, "Keterangan": v}
                for k, v in INDICATOR_LABELS.items()
            ]
        )
        st.dataframe(ind_df, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Pemilihan Jenis Grafik (Landasan Visualisasi Data)")
    chart_guide = pd.DataFrame(
        [
            ("Bar Chart", "Halaman 1, 3, 5, 6", "Membandingkan besaran atau peringkat antar kategori/wilayah menggunakan panjang batang yang presisi."),
            ("Pie / Donut Chart", "Halaman 1", "Menampilkan proporsi bagian-terhadap-keseluruhan dari 4 kategori kerawanan pada satu waktu."),
            ("Grafik Garis (Kurva)", "Halaman 2, 5", "Menunjukkan perubahan berurutan menurut waktu (tren tahunan) atau iterasi k (Elbow & Silhouette)."),
            ("Box Plot", "Halaman 3", "Merangkum sebaran (median, kuartil/IQR, dan outlier) antar kabupaten/kota di tiap provinsi."),
            ("Histogram + Kurva Density (KDE)", "Halaman 4", "Menggambarkan bentuk distribusi dan kepadatan probabilitas data numerik kontinu."),
            ("Heatmap", "Halaman 2, 4, 5", "Memadatkan matriks dua dimensi (Provinsi×Tahun, Korelasi, Confusion Matrix) melalui intensitas warna."),
            ("Scatter Plot & Radar Chart", "Halaman 4, 5", "Memperlihatkan hubungan dua variabel/proyeksi PCA serta profil multi-indikator tiap cluster."),
        ],
        columns=["Jenis Grafik", "Lokasi", "Alasan Visualisasi"],
    )
    st.dataframe(chart_guide, width="stretch", hide_index=True)
