"""Halaman 5: Pengelompokan (K-Means) dan Klasifikasi (Decision Tree & Naive Bayes)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots
from sklearn.tree import plot_tree

from src.charts import render_chart_with_story, render_insight_banner, style_plotly_figure
from src.data_loader import (
    CATEGORY_ORDER,
    INDICATOR_SHORT,
    MODEL_FEATURES,
    NEUTRAL_ACCENT,
    NEUTRAL_PRIMARY,
    NEUTRAL_SECONDARY,
    format_pct_val,
)
from src.ml_models import (
    build_cluster_profile,
    run_classification_models,
    run_kmeans_sweep,
)

# Palet elegan & matang untuk cluster (tidak memakai hijau-kuning-oranye-merah kategori WHO)
CLUSTER_PALETTE = ["#9F3A4B", "#334155", "#0F766E", "#B45309", "#6D28D9", "#0369A1"]


def render(df_all: pd.DataFrame, df_filtered: pd.DataFrame, selected_years: list[int], selected_provinces: list[str]) -> None:
    st.header("Pengelompokan Wilayah dan Klasifikasi Kerawanan Stunting")

    kmeans_res = run_kmeans_sweep(df_all)
    clf_res = run_classification_models(df_all)

    dt_m = clf_res["dt_metrics"]
    nb_m = clf_res["nb_metrics"]
    top_feat = clf_res["feature_importance"].iloc[0]
    best_k = kmeans_res["best_k"]
    best_sil = float(kmeans_res["sweep_df"].loc[kmeans_res["sweep_df"]["k"] == best_k, "silhouette"].iloc[0])

    # Insight utama otomatis dari hasil model
    insight = (
        f"Pada evaluasi uji 2023–2025, Decision Tree mencapai akurasi {format_pct_val(dt_m['accuracy'] * 100)} "
        f"(macro-F1 {format_pct_val(dt_m['macro_f1'] * 100)}) dibanding Naive Bayes {format_pct_val(nb_m['accuracy'] * 100)} "
        f"(macro-F1 {format_pct_val(nb_m['macro_f1'] * 100)}), dengan {top_feat['Fitur'].lower()} sebagai fitur paling berpengaruh "
        f"({format_pct_val(float(top_feat['Importance']) * 100)}), sementara K-Means memperoleh skor silhouette tertinggi pada k = {best_k} ({best_sil:.3f})."
    )
    render_insight_banner(insight)

    st.warning(
        "**Catatan Pencegahan Kebocoran Data:** Kolom `stunting` tidak dipakai sebagai fitur input karena menjadi dasar pembuatan "
        "label `label_stunting`, untuk mencegah kebocoran data (*data leakage*). Keempat fitur input yang digunakan adalah "
        "`underweight`, `wasting`, `severe_wasting`, dan `overweight`."
    )

    tab_km, tab_clf = st.tabs([
        "1. Pengelompokan Wilayah (K-Means)",
        "2. Klasifikasi Kategori (Decision Tree vs Naive Bayes)",
    ])

    # ==========================================================
    # TAB 1: K-MEANS CLUSTERING
    # ==========================================================
    with tab_km:
        sweep_df = kmeans_res["sweep_df"]

        col_k1, col_k2 = st.columns([1.6, 1])
        with col_k1:
            st.markdown(
                f"Evaluasi rentang `k = 2..6` menggunakan `StandardScaler` menghasilkan skor **Silhouette tertinggi pada `k = {best_k}`** "
                f"({best_sil:.3f}), sementara titik tekuk sekunder pada kurva Elbow terlihat di `k = 4`."
            )
        with col_k2:
            chosen_k = st.selectbox(
                "Pilih Jumlah Cluster (k) untuk Inspeksi",
                options=[2, 3, 4, 5, 6],
                index=[2, 3, 4, 5, 6].index(best_k),
                format_func=lambda k: f"k = {k} (Optimal Silhouette)" if k == best_k else f"k = {k}",
            )

        # 1. Grafik Kurva/Garis Elbow & Silhouette
        fig_sweep = make_subplots(
            rows=1,
            cols=2,
            subplot_titles=(
                "Grafik Garis (Kurva): Metode Elbow (Inertia)",
                "Grafik Garis (Kurva): Skor Silhouette",
            ),
        )
        fig_sweep.add_trace(
            go.Scatter(
                x=sweep_df["k"],
                y=sweep_df["inertia"],
                mode="lines+markers",
                name="Inertia (SSE)",
                line=dict(color=NEUTRAL_PRIMARY, width=3),
                marker=dict(size=9),
                hovertemplate="k = %{x}<br>Inertia: %{y:,.1f}<extra></extra>",
            ),
            row=1,
            col=1,
        )
        fig_sweep.add_trace(
            go.Scatter(
                x=sweep_df["k"],
                y=sweep_df["silhouette"],
                mode="lines+markers",
                name="Silhouette Score",
                line=dict(color=NEUTRAL_ACCENT, width=3),
                marker=dict(size=9),
                hovertemplate="k = %{x}<br>Silhouette: %{y:.4f}<extra></extra>",
            ),
            row=1,
            col=2,
        )
        fig_sweep.add_vline(x=chosen_k, line_dash="dash", line_color="#9F3A4B", row=1, col=1)
        fig_sweep.add_vline(x=chosen_k, line_dash="dash", line_color="#9F3A4B", row=1, col=2)
        fig_sweep.update_xaxes(title_text="Jumlah Cluster (k)", dtick=1, row=1, col=1)
        fig_sweep.update_xaxes(title_text="Jumlah Cluster (k)", dtick=1, row=1, col=2)
        fig_sweep.update_yaxes(title_text="Inertia", row=1, col=1)
        fig_sweep.update_yaxes(title_text="Skor Silhouette", row=1, col=2)
        style_plotly_figure(
            fig_sweep,
            title="Grafik Kurva/Garis: Penentuan Jumlah Cluster Optimal (k = 2–6)",
            height=390,
            show_legend=False,
        )

        render_chart_with_story(
            fig_sweep,
            why_text=(
                "Grafik kurva/garis dipilih untuk menunjukkan perubahan nilai inertia dan skor silhouette secara berurutan "
                "seiring bertambahnya jumlah cluster (k)."
            ),
            explain_fn=lambda: (
                f"Inertia menurun terus dari {sweep_df.iloc[0]['inertia']:,.0f} (k=2) hingga {sweep_df.iloc[-1]['inertia']:,.0f} (k=6). "
                f"Berdasarkan skor Silhouette tertinggi, pemisahan paling tegas dicapai pada k = {best_k} (silhouette {best_sil:.3f}), "
                f"sedangkan k = 4 menunjukkan tekuk sekunder dengan silhouette {float(sweep_df.loc[sweep_df['k']==4, 'silhouette'].iloc[0]):.3f}."
            ),
            button_key="p5_elbow_sil",
        )

        st.divider()

        # Hitung profil cluster untuk chosen_k
        raw_labels = kmeans_res["models"][chosen_k]["labels"]
        profile_all, ordered_labels = build_cluster_profile(df_all, raw_labels)

        df_clustered = df_all.copy()
        df_clustered["cluster_num"] = ordered_labels
        df_clustered["Cluster"] = df_clustered["cluster_num"].apply(lambda c: f"Cluster {c + 1}")
        df_clustered["PC1"] = kmeans_res["X_pca"][:, 0]
        df_clustered["PC2"] = kmeans_res["X_pca"][:, 1]

        # Terapkan filter sidebar global untuk tampilan anggota & grafik
        mask_f = (
            df_clustered["tahun"].isin(selected_years)
            & df_clustered["provinsi"].isin(selected_provinces)
        )
        df_cl_view = df_clustered.loc[mask_f].copy()

        cluster_names = [f"Cluster {i + 1}" for i in range(chosen_k)]
        cluster_color_map = {name: CLUSTER_PALETTE[i % len(CLUSTER_PALETTE)] for i, name in enumerate(cluster_names)}

        # 2. Scatter PCA 2D & Bar Jumlah Wilayah per Cluster
        col_pca, col_cnt = st.columns([1.35, 1])
        ev = kmeans_res["pca_explained_var"]

        with col_pca:
            fig_pca = px.scatter(
                df_cl_view,
                x="PC1",
                y="PC2",
                color="Cluster",
                color_discrete_map=cluster_color_map,
                category_orders={"Cluster": cluster_names},
                opacity=0.65,
                hover_data={
                    "kabupaten_kota": True,
                    "provinsi": True,
                    "tahun": True,
                    "underweight_pct": ":.1f",
                    "wasting_pct": ":.1f",
                    "stunting_pct": ":.1f",
                    "PC1": ":.2f",
                    "PC2": ":.2f",
                },
                labels={
                    "kabupaten_kota": "Kabupaten/Kota",
                    "provinsi": "Provinsi",
                    "tahun": "Tahun",
                    "underweight_pct": "Underweight (%)",
                    "wasting_pct": "Wasting (%)",
                    "stunting_pct": "Stunting (%)",
                },
            )
            style_plotly_figure(
                fig_pca,
                title=f"Scatter Plot Cluster (PCA 2 Dimensi, k = {chosen_k})",
                x_title=f"Komponen Utama 1 ({ev[0]:.1f}% varians)",
                y_title=f"Komponen Utama 2 ({ev[1]:.1f}% varians)",
                height=440,
                show_legend=True,
            )
            render_chart_with_story(
                fig_pca,
                why_text=(
                    "Scatter plot pada bidang PCA 2 dimensi memproyeksikan 4 fitur gizi agar batas dan pengelompokan cluster "
                    "dapat dilihat secara visual."
                ),
                explain_fn=lambda: (
                    f"Proyeksi PCA 2 dimensi merangkum {ev[0] + ev[1]:.1f}% variasi total dari empat fitur input. "
                    f"Pada cakupan filter aktif ({len(df_cl_view):,} pengamatan), tiap titik diwarnai berdasarkan {chosen_k} cluster "
                    "K-Means yang terbentuk tanpa melibatkan variabel stunting."
                ),
                button_key="p5_pca",
            )

        with col_cnt:
            cl_counts = (
                df_cl_view["Cluster"]
                .value_counts()
                .reindex(cluster_names, fill_value=0)
                .reset_index()
            )
            cl_counts.columns = ["Cluster", "Jumlah Pengamatan"]
            fig_cl_bar = px.bar(
                cl_counts,
                x="Cluster",
                y="Jumlah Pengamatan",
                color="Cluster",
                color_discrete_map=cluster_color_map,
                text="Jumlah Pengamatan",
            )
            fig_cl_bar.update_traces(
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Jumlah Pengamatan: %{y:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_cl_bar,
                title=f"Bar Chart: Jumlah Pengamatan per Cluster (k = {chosen_k})",
                x_title="Cluster",
                y_title="Jumlah Pengamatan (Kab/Kota × Tahun)",
                height=440,
                show_legend=False,
            )
            render_chart_with_story(
                fig_cl_bar,
                why_text="Bar chart membandingkan ukuran masing-masing cluster secara langsung melalui tinggi batang.",
                explain_fn=lambda: (
                    f"Dari {len(df_cl_view):,} pengamatan pada filter aktif, cluster terbesar adalah "
                    f"{cl_counts.sort_values('Jumlah Pengamatan', ascending=False).iloc[0]['Cluster']} "
                    f"({int(cl_counts['Jumlah Pengamatan'].max()):,} pengamatan), sedangkan terkecil "
                    f"{cl_counts.sort_values('Jumlah Pengamatan', ascending=True).iloc[0]['Cluster']} "
                    f"({int(cl_counts['Jumlah Pengamatan'].min()):,} pengamatan)."
                ),
                button_key="p5_cl_bar",
            )

        st.divider()

        # 3. Profil Tiap Cluster (Radar Chart + Tabel Profil)
        col_rad, col_prof = st.columns([1, 1.2])
        radar_cols = ["underweight_pct", "wasting_pct", "severe_wasting_pct", "overweight_pct"]
        radar_labels = ["Underweight", "Wasting", "Severe Wasting", "Overweight"]

        with col_rad:
            fig_radar = go.Figure()
            # Normalisasi min-max per fitur terhadap rata-rata global agar 4 skala (%) sebanding di radar
            means_global = df_all[[f"{c}_pct" for c in MODEL_FEATURES]].mean()
            stds_global = df_all[[f"{c}_pct" for c in MODEL_FEATURES]].std()

            for _, row in profile_all.iterrows():
                cname = row["nama_cluster"]
                raw_vals = [float(row[c]) for c in radar_cols]
                # Skala z-score tergeser (+2 agar positif pada radar) + tooltip nilai asli (%)
                z_vals = [((float(row[c]) - float(means_global[c])) / float(stds_global[c])) + 2.0 for c in radar_cols]
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=z_vals + [z_vals[0]],
                        theta=radar_labels + [radar_labels[0]],
                        fill="toself",
                        opacity=0.45,
                        name=cname,
                        line=dict(color=cluster_color_map[cname], width=2.5),
                        customdata=raw_vals + [raw_vals[0]],
                        hovertemplate="<b>%{fullData.name}</b><br>%{theta}: %{customdata:.2f}%<extra></extra>",
                    )
                )
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 4.2], tickvals=[1, 2, 3], ticktext=["-1 SD", "Rata2", "+1 SD"])
                )
            )
            style_plotly_figure(
                fig_radar,
                title=f"Radar Chart: Profil Relatif Tiap Cluster (k = {chosen_k})",
                height=430,
                show_legend=True,
            )
            render_chart_with_story(
                fig_radar,
                why_text=(
                    "Radar chart membandingkan karakteristik multi-indikator tiap cluster secara serempak pada sumbu radial "
                    "yang distandarkan."
                ),
                explain_fn=lambda: (
                    f"Cluster 1 memiliki rata-rata underweight terendah ({format_pct_val(profile_all.iloc[0]['underweight_pct'])}) "
                    f"dengan rata-rata stunting interpretasi {format_pct_val(profile_all.iloc[0]['stunting_pct_interpretasi'])}, "
                    f"sedangkan {profile_all.iloc[-1]['nama_cluster']} menunjukkan profil beban tertinggi atau karakteristik spesifik "
                    f"(rata-rata stunting interpretasi {format_pct_val(profile_all.iloc[-1]['stunting_pct_interpretasi'])})."
                ),
                button_key="p5_radar",
            )

        with col_prof:
            st.subheader(f"Ringkasan Profil Cluster (k = {chosen_k})")
            st.caption(
                "Empat kolom pertama adalah fitur pembentuk cluster. Kolom **Stunting (Interpretasi)** tidak dimasukkan ke K-Means."
            )
            prof_disp = profile_all[
                [
                    "nama_cluster",
                    "jumlah_baris",
                    "underweight_pct",
                    "wasting_pct",
                    "severe_wasting_pct",
                    "overweight_pct",
                    "stunting_pct_interpretasi",
                    "kategori_dominan",
                ]
            ].rename(
                columns={
                    "nama_cluster": "Cluster",
                    "jumlah_baris": "Jumlah Baris",
                    "underweight_pct": "Underweight (%)",
                    "wasting_pct": "Wasting (%)",
                    "severe_wasting_pct": "Severe Wasting (%)",
                    "overweight_pct": "Overweight (%)",
                    "stunting_pct_interpretasi": "Stunting (Interpretasi, %)",
                    "kategori_dominan": "Kategori Dominan",
                }
            )
            st.dataframe(
                prof_disp,
                width="stretch",
                hide_index=True,
                column_config={
                    "Underweight (%)": st.column_config.NumberColumn(format="%.2f%%"),
                    "Wasting (%)": st.column_config.NumberColumn(format="%.2f%%"),
                    "Severe Wasting (%)": st.column_config.NumberColumn(format="%.2f%%"),
                    "Overweight (%)": st.column_config.NumberColumn(format="%.2f%%"),
                    "Stunting (Interpretasi, %)": st.column_config.NumberColumn(format="%.2f%%"),
                },
            )

            # Daftar anggota cluster dengan filter
            st.subheader("Tabel Anggota Cluster (Filter Aktif)")
            sel_cl_filter = st.multiselect(
                "Saring Berdasarkan Cluster",
                options=cluster_names,
                default=cluster_names,
            )
            member_df = df_cl_view[df_cl_view["Cluster"].isin(sel_cl_filter)][
                [
                    "tahun",
                    "kabupaten_kota",
                    "provinsi",
                    "Cluster",
                    "underweight_pct",
                    "wasting_pct",
                    "overweight_pct",
                    "stunting_pct",
                    "label_stunting",
                ]
            ].rename(
                columns={
                    "tahun": "Tahun",
                    "kabupaten_kota": "Kabupaten/Kota",
                    "provinsi": "Provinsi",
                    "underweight_pct": "Underweight (%)",
                    "wasting_pct": "Wasting (%)",
                    "overweight_pct": "Overweight (%)",
                    "stunting_pct": "Stunting (%)",
                    "label_stunting": "Kategori Stunting",
                }
            )
            st.dataframe(
                member_df.sort_values(["Tahun", "Stunting (%)"], ascending=[False, False]),
                width="stretch",
                hide_index=True,
                height=260,
                column_config={
                    "Underweight (%)": st.column_config.NumberColumn(format="%.1f%%"),
                    "Wasting (%)": st.column_config.NumberColumn(format="%.1f%%"),
                    "Overweight (%)": st.column_config.NumberColumn(format="%.1f%%"),
                    "Stunting (%)": st.column_config.NumberColumn(format="%.1f%%"),
                },
            )

    # ==========================================================
    # TAB 2: KLASIFIKASI (DECISION TREE VS NAIVE BAYES)
    # ==========================================================
    with tab_clf:
        st.markdown(
            f"**Skema Pembagian Waktu:** Data latih menggunakan tahun **2013–2022** (`{clf_res['n_train']:,}` baris) dan "
            f"data uji menggunakan tahun **2023–2025** (`{clf_res['n_test']:,}` baris). Karena proporsi kelas tidak seimbang "
            "(kategori `Rendah` hanya sekitar 4%), evaluasi menyertakan **Presisi, Recall, F1 per kelas, dan Macro-F1**."
        )

        # 1. Perbandingan Metrik Global (Bar Chart + Tabel)
        comp_df = pd.DataFrame(
            {
                "Metrik": ["Akurasi", "Macro-Presisi", "Macro-Recall", "Macro-F1"],
                "Decision Tree (max_depth=5)": [
                    dt_m["accuracy"] * 100,
                    dt_m["macro_precision"] * 100,
                    dt_m["macro_recall"] * 100,
                    dt_m["macro_f1"] * 100,
                ],
                "Naive Bayes (GaussianNB)": [
                    nb_m["accuracy"] * 100,
                    nb_m["macro_precision"] * 100,
                    nb_m["macro_recall"] * 100,
                    nb_m["macro_f1"] * 100,
                ],
            }
        )

        col_m1, col_m2 = st.columns([1.25, 1])
        with col_m1:
            comp_melt = comp_df.melt(id_vars="Metrik", var_name="Model", value_name="Skor (%)")
            fig_comp = px.bar(
                comp_melt,
                x="Metrik",
                y="Skor (%)",
                color="Model",
                barmode="group",
                color_discrete_map={
                    "Decision Tree (max_depth=5)": "#9F3A4B",
                    "Naive Bayes (GaussianNB)": "#64748B",
                },
                text_auto=".1f",
            )
            fig_comp.update_yaxes(range=[0, 100])
            fig_comp.update_traces(
                hovertemplate="<b>%{fullData.name}</b><br>%{x}: %{y:.2f}%<extra></extra>"
            )
            style_plotly_figure(
                fig_comp,
                title="Bar Chart: Perbandingan Performa Decision Tree vs Naive Bayes (Data Uji 2023–2025)",
                x_title="Metrik Evaluasi",
                y_title="Skor (%)",
                height=410,
                show_legend=True,
            )
            render_chart_with_story(
                fig_comp,
                why_text=(
                    "Grouped bar chart mempermudah perbandingan langsung kinerja dua model klasifikasi di setiap metrik utama, "
                    "terutama Macro-F1 untuk data tidak seimbang."
                ),
                explain_fn=lambda: (
                    f"Decision Tree unggul di seluruh metrik dengan akurasi {format_pct_val(dt_m['accuracy']*100)} "
                    f"dan macro-F1 {format_pct_val(dt_m['macro_f1']*100)}, sedangkan Naive Bayes memperoleh akurasi "
                    f"{format_pct_val(nb_m['accuracy']*100)} dan macro-F1 {format_pct_val(nb_m['macro_f1']*100)}."
                ),
                button_key="p5_clf_comp",
            )

        with col_m2:
            st.subheader("Tabel Ringkasan Metrik Model")
            st.dataframe(
                comp_df,
                width="stretch",
                hide_index=True,
                column_config={
                    "Decision Tree (max_depth=5)": st.column_config.NumberColumn(format="%.2f%%"),
                    "Naive Bayes (GaussianNB)": st.column_config.NumberColumn(format="%.2f%%"),
                },
            )

            st.subheader("Metrik Per Kelas — Decision Tree")
            dt_pc = dt_m["per_class"].copy()
            for c in ["Presisi", "Recall", "F1-Score"]:
                dt_pc[c] = dt_pc[c] * 100
            st.dataframe(
                dt_pc,
                width="stretch",
                hide_index=True,
                column_config={
                    "Presisi": st.column_config.NumberColumn(format="%.1f%%"),
                    "Recall": st.column_config.NumberColumn(format="%.1f%%"),
                    "F1-Score": st.column_config.NumberColumn(format="%.1f%%"),
                },
            )

            st.subheader("Metrik Per Kelas — Naive Bayes")
            nb_pc = nb_m["per_class"].copy()
            for c in ["Presisi", "Recall", "F1-Score"]:
                nb_pc[c] = nb_pc[c] * 100
            st.dataframe(
                nb_pc,
                width="stretch",
                hide_index=True,
                column_config={
                    "Presisi": st.column_config.NumberColumn(format="%.1f%%"),
                    "Recall": st.column_config.NumberColumn(format="%.1f%%"),
                    "F1-Score": st.column_config.NumberColumn(format="%.1f%%"),
                },
            )

        st.divider()

        # 2. Confusion Matrix Keduanya
        col_cm1, col_cm2 = st.columns(2)
        for col_ui, title_m, m_dict, key_btn in [
            (col_cm1, "Decision Tree (max_depth=5)", dt_m, "p5_cm_dt"),
            (col_cm2, "Naive Bayes (GaussianNB)", nb_m, "p5_cm_nb"),
        ]:
            with col_ui:
                cm = m_dict["confusion_matrix"]
                row_sums = cm.sum(axis=1, keepdims=True)
                cm_pct = np.divide(cm, row_sums, out=np.zeros_like(cm, dtype=float), where=row_sums != 0) * 100
                annot = [[f"{cm[i, j]}\n({cm_pct[i, j]:.1f}%)" for j in range(len(CATEGORY_ORDER))] for i in range(len(CATEGORY_ORDER))]

                fig_cm = go.Figure(
                    data=go.Heatmap(
                        z=cm_pct,
                        x=CATEGORY_ORDER,
                        y=CATEGORY_ORDER,
                        colorscale="PuRd",
                        zmin=0,
                        zmax=100,
                        text=annot,
                        texttemplate="%{text}",
                        textfont=dict(size=12),
                        showscale=False,
                        hovertemplate="Aktual: <b>%{y}</b><br>Prediksi: <b>%{x}</b><br>Proporsi Baris: %{z:.1f}%<extra></extra>",
                    )
                )
                fig_cm.update_yaxes(autorange="reversed")
                style_plotly_figure(
                    fig_cm,
                    title=f"Heatmap Confusion Matrix: {title_m}",
                    x_title="Prediksi Model",
                    y_title="Kategori Aktual",
                    height=390,
                    show_legend=False,
                )
                render_chart_with_story(
                    fig_cm,
                    why_text="Heatmap confusion matrix menunjukkan ketepatan prediksi per kelas dan di mana kesalahan paling sering terjadi.",
                    explain_fn=lambda m=m_dict, t=title_m: (
                        f"Pada {t}, diagonal utama menunjukkan jumlah prediksi tepat dari {clf_res['n_test']:,} data uji. "
                        f"Kelas minoritas 'Rendah' (64 wilayah uji) terprediksi benar sebanyak {int(m['confusion_matrix'][0, 0])} wilayah, "
                        f"sedangkan kekeliruan terbesar umumnya terjadi antara kategori berdekatan seperti Sedang dan Tinggi."
                    ),
                    button_key=key_btn,
                )

        st.divider()

        # 3. Feature Importance & Visualisasi Pohon Keputusan
        col_fi, col_tree = st.columns([0.9, 1.35])

        with col_fi:
            fi_df = clf_res["feature_importance"].sort_values("Importance", ascending=True).copy()
            fi_df["Importance (%)"] = fi_df["Importance"] * 100.0
            fig_fi = px.bar(
                fi_df,
                x="Importance (%)",
                y="Fitur",
                orientation="h",
                color_discrete_sequence=[NEUTRAL_ACCENT],
                text_auto=".1f",
            )
            fig_fi.update_traces(hovertemplate="<b>%{y}</b><br>Kontribusi: %{x:.2f}%<extra></extra>")
            style_plotly_figure(
                fig_fi,
                title="Bar Chart: Feature Importance Decision Tree",
                x_title="Kontribusi Fitur (%)",
                y_title="Fitur Input",
                height=390,
                show_legend=False,
            )
            render_chart_with_story(
                fig_fi,
                why_text="Bar chart horizontal memeringkat bobot kontribusi masing-masing fitur dalam pemisahan cabang Decision Tree.",
                explain_fn=lambda: (
                    f"Fitur paling berpengaruh adalah {clf_res['feature_importance'].iloc[0]['Fitur']} dengan kontribusi "
                    f"{format_pct_val(float(clf_res['feature_importance'].iloc[0]['Importance']) * 100)}, diikuti oleh "
                    f"{clf_res['feature_importance'].iloc[1]['Fitur']} ({format_pct_val(float(clf_res['feature_importance'].iloc[1]['Importance']) * 100)}). "
                    "Hal ini sejalan dengan korelasi kuat antara underweight dan stunting."
                ),
                button_key="p5_fi",
            )

        with col_tree:
            st.subheader("Visualisasi Struktur Pohon Keputusan (Decision Tree)")
            vis_depth = st.slider(
                "Kedalaman Tampilan Pohon",
                min_value=2,
                max_value=5,
                value=3,
                help="Model tetap dilatih dengan max_depth=5; slider ini membatasi kedalaman tampilan agar label cabang mudah dibaca.",
            )
            fig_mpl, ax = plt.subplots(figsize=(13, 6.5), dpi=150)
            plot_tree(
                clf_res["dt_model"],
                max_depth=vis_depth,
                feature_names=[INDICATOR_SHORT[f] for f in MODEL_FEATURES],
                class_names=clf_res["dt_model"].classes_.tolist(),
                filled=True,
                rounded=True,
                fontsize=8,
                proportion=True,
                ax=ax,
            )
            ax.set_title(
                f"Struktur Decision Tree (Tampilan hingga Kedalaman {vis_depth} dari 5)",
                fontsize=11,
                pad=10,
            )
            plt.tight_layout()
            st.pyplot(fig_mpl, clear_figure=True)
            plt.close(fig_mpl)
            st.caption(
                "**Mengapa grafik ini?** Diagram pohon menampilkan aturan keputusan bertingkat (*if-then*) secara transparan "
                "sehingga alur prediksi mudah dijelaskan."
            )

