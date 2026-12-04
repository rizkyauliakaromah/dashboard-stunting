"""Halaman 3: Perbandingan Wilayah."""

from __future__ import annotations

import json
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.charts import render_chart_with_story, render_insight_banner, style_plotly_figure
from src.data_loader import (
    CATEGORY_COLORS,
    CATEGORY_ORDER,
    GEOJSON_PATH,
    NEUTRAL_PRIMARY,
    classify_stunting_pct,
    format_pct_val,
)


def _render_optional_choropleth(prov_df: pd.DataFrame, scope_label: str) -> None:
    """Menampilkan peta choropleth hanya jika data/provinsi.geojson tersedia."""
    if not os.path.exists(GEOJSON_PATH):
        st.caption(
            "Catatan peta: File `data/provinsi.geojson` belum tersedia di folder proyek, "
            "sehingga peta choropleth dilewati tanpa membuat koordinat buatan."
        )
        return

    try:
        with open(GEOJSON_PATH, "r", encoding="utf-8") as f:
            geojson = json.load(f)
        features = geojson.get("features", [])
        if not features:
            return
        sample_props = features[0].get("properties", {})
        # Cari kunci nama provinsi yang cocok
        prov_set = set(prov_df["provinsi"].str.upper())
        feature_key = None
        for k in sample_props.keys():
            vals = {str(ft.get("properties", {}).get(k, "")).upper() for ft in features}
            if len(vals & prov_set) >= 5:
                feature_key = f"properties.{k}"
                break
        if feature_key is None:
            st.warning("Format atribut nama provinsi pada GeoJSON tidak cocok dengan dataset.")
            return

        fig_map = px.choropleth(
            prov_df,
            geojson=geojson,
            locations="provinsi",
            featureidkey=feature_key,
            color="stunting_pct",
            color_continuous_scale="YlOrRd",
            hover_name="provinsi",
            hover_data={"stunting_pct": ":.1f", "provinsi": False},
            labels={"stunting_pct": "Stunting (%)"},
        )
        fig_map.update_geos(fitbounds="locations", visible=False)
        style_plotly_figure(
            fig_map,
            title=f"Peta Choropleth: Rata-rata Stunting per Provinsi ({scope_label})",
            height=440,
            show_legend=False,
        )
        render_chart_with_story(
            fig_map,
            why_text="Peta choropleth memvisualisasikan ketimpangan geografis rata-rata stunting antarprovinsi.",
        )
    except Exception as exc:
        st.warning(f"Peta choropleth dilewati karena berkas GeoJSON tidak dapat dibaca ({exc}).")


def render(df_all: pd.DataFrame, df_filtered: pd.DataFrame, selected_years: list[int], selected_provinces: list[str]) -> None:
    st.header("Perbandingan Antar Provinsi dan Kabupaten/Kota")

    avail_years = sorted(df_filtered["tahun"].unique().tolist(), reverse=True)
    col_c1, col_c2 = st.columns([1.2, 1])
    with col_c1:
        agg_mode = st.radio(
            "Dasar Perhitungan Wilayah",
            options=["Tahun Tunggal", "Rata-rata Periode Terfilter"],
            horizontal=True,
        )
    with col_c2:
        if agg_mode == "Tahun Tunggal":
            focus_year = st.selectbox("Pilih Tahun Pembanding", options=avail_years, index=0)
            df_wil = df_filtered[df_filtered["tahun"] == focus_year].copy()
            scope_label = f"Tahun {focus_year}"
        else:
            df_wil = (
                df_filtered.groupby(["id_wilayah", "kabupaten_kota", "provinsi"], as_index=False)[
                    ["stunting_pct", "underweight_pct", "wasting_pct", "severe_wasting_pct", "overweight_pct"]
                ]
                .mean()
            )
            df_wil["label_stunting"] = pd.Categorical(
                df_wil["stunting_pct"].apply(classify_stunting_pct),
                categories=CATEGORY_ORDER,
                ordered=True,
            )
            scope_label = f"Rata-rata {min(avail_years)}–{max(avail_years)}"

    prov_rank = (
        df_wil.groupby("provinsi", as_index=False)
        .agg(
            stunting_pct=("stunting_pct", "mean"),
            underweight_pct=("underweight_pct", "mean"),
            wasting_pct=("wasting_pct", "mean"),
            jumlah_kab=("id_wilayah", "nunique"),
        )
        .sort_values("stunting_pct", ascending=False)
    )
    prov_rank["kategori"] = pd.Categorical(
        prov_rank["stunting_pct"].apply(classify_stunting_pct),
        categories=CATEGORY_ORDER,
        ordered=True,
    )

    # Insight utama otomatis
    hi_kab = df_wil.sort_values("stunting_pct", ascending=False).iloc[0]
    lo_kab = df_wil.sort_values("stunting_pct", ascending=True).iloc[0]
    if len(prov_rank) > 1:
        hi_prov = prov_rank.iloc[0]
        lo_prov = prov_rank.iloc[-1]
        insight = (
            f"Pada {scope_label}, rata-rata stunting antarprovinsi berkisar antara {format_pct_val(lo_prov['stunting_pct'])} "
            f"({lo_prov['provinsi']}) hingga {format_pct_val(hi_prov['stunting_pct'])} ({hi_prov['provinsi']}), "
            f"dengan wilayah tertinggi di {hi_kab['kabupaten_kota']} ({format_pct_val(hi_kab['stunting_pct'])})."
        )
    else:
        insight = (
            f"Pada {scope_label} di {prov_rank.iloc[0]['provinsi']}, rata-rata stunting sebesar "
            f"{format_pct_val(prov_rank.iloc[0]['stunting_pct'])} dengan rentang kabupaten/kota dari "
            f"{format_pct_val(lo_kab['stunting_pct'])} ({lo_kab['kabupaten_kota']}) hingga "
            f"{format_pct_val(hi_kab['stunting_pct'])} ({hi_kab['kabupaten_kota']})."
        )
    render_insight_banner(insight)

    # Peta choropleth opsional jika GeoJSON tersedia
    _render_optional_choropleth(prov_rank, scope_label)

    # 1. Bar Chart Peringkat Provinsi
    prov_plot = prov_rank.sort_values("stunting_pct", ascending=True)
    fig_prov = go.Figure()
    for cat in CATEGORY_ORDER:
        sub = prov_plot[prov_plot["kategori"] == cat]
        if sub.empty:
            continue
        fig_prov.add_trace(
            go.Bar(
                x=sub["stunting_pct"],
                y=sub["provinsi"],
                orientation="h",
                name=cat,
                marker_color=CATEGORY_COLORS[cat],
                customdata=sub[["jumlah_kab", "underweight_pct", "wasting_pct"]],
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Rata-rata Stunting: %{x:.1f}%<br>"
                    "Jumlah Kab/Kota: %{customdata[0]}<br>"
                    "Underweight: %{customdata[1]:.1f}% | Wasting: %{customdata[2]:.1f}%<extra></extra>"
                ),
            )
        )
    fig_prov.update_layout(
        yaxis=dict(categoryorder="array", categoryarray=prov_plot["provinsi"].tolist()),
    )
    fig_prov.add_vline(x=20, line_dash="dash", line_color="#64748B", annotation_text="Ambang Tinggi (20%)")
    fig_prov.add_vline(x=30, line_dash="dot", line_color="#DC2626", annotation_text="Sangat Tinggi (30%)")
    bar_height = max(430, min(860, 22 * len(prov_plot) + 120))
    style_plotly_figure(
        fig_prov,
        title=f"Bar Chart: Peringkat Rata-rata Stunting per Provinsi ({scope_label})",
        x_title="Rata-rata Stunting (%)",
        y_title="Provinsi",
        height=bar_height,
        show_legend=True,
    )

    def explain_prov_bar() -> str:
        n_high = int((prov_rank["stunting_pct"] >= 20.0).sum())
        top_p = prov_rank.iloc[0]
        bot_p = prov_rank.iloc[-1]
        return (
            f"Dari {len(prov_rank)} provinsi pada {scope_label}, sebanyak {n_high} provinsi memiliki rata-rata stunting >= 20% "
            f"(kategori Tinggi/Sangat Tinggi). Peringkat tertinggi ditempati {top_p['provinsi']} ({format_pct_val(top_p['stunting_pct'])}), "
            f"sedangkan terendah {bot_p['provinsi']} ({format_pct_val(bot_p['stunting_pct'])})."
        )

    render_chart_with_story(
        fig_prov,
        why_text=(
            "Bar chart horizontal dipilih untuk membandingkan peringkat antarprovinsi secara akurat menggunakan panjang batang "
            "dan garis ambang WHO."
        ),
        explain_fn=explain_prov_bar,
        button_key="p3_prov_bar",
    )

    st.divider()

    # 2. Box Plot Sebaran Kabupaten/Kota per Provinsi
    prov_median_order = (
        df_wil.groupby("provinsi")["stunting_pct"]
        .median()
        .sort_values(ascending=False)
        .index.tolist()
    )
    fig_box = px.box(
        df_wil,
        x="provinsi",
        y="stunting_pct",
        category_orders={"provinsi": prov_median_order},
        color_discrete_sequence=[NEUTRAL_PRIMARY],
        hover_data={"kabupaten_kota": True, "stunting_pct": ":.1f"},
        labels={"provinsi": "Provinsi", "stunting_pct": "Stunting (%)", "kabupaten_kota": "Kabupaten/Kota"},
    )
    fig_box.update_traces(
        marker=dict(opacity=0.65, size=5),
        hovertemplate="<b>%{x}</b><br>Stunting: %{y:.1f}%<extra></extra>",
    )
    fig_box.update_xaxes(tickangle=-40)
    style_plotly_figure(
        fig_box,
        title=f"Box Plot: Sebaran Stunting Antar Kabupaten/Kota per Provinsi ({scope_label})",
        x_title="Provinsi (diurutkan berdasarkan median menurun)",
        y_title="Prevalensi Stunting (%)",
        height=490,
        show_legend=False,
    )

    def explain_box() -> str:
        iqr_df = df_wil.groupby("provinsi")["stunting_pct"].agg(
            q75=lambda s: s.quantile(0.75),
            q25=lambda s: s.quantile(0.25),
            med="median",
        )
        iqr_df["iqr"] = iqr_df["q75"] - iqr_df["q25"]
        widest = iqr_df.sort_values("iqr", ascending=False).iloc[0]
        widest_name = widest.name
        top_med_name = prov_median_order[0]
        top_med_val = float(iqr_df.loc[top_med_name, "med"])
        return (
            f"Box plot menunjukkan ketimpangan internal kabupaten/kota di dalam tiap provinsi pada {scope_label}. "
            f"Median tertinggi ada di {top_med_name} ({format_pct_val(top_med_val)}), sedangkan variasi antar kabupaten/kota "
            f"(rentang antarkuartil/IQR) terlebar ditemukan di {widest_name} (IQR {format_pct_val(widest['iqr'])})."
        )

    render_chart_with_story(
        fig_box,
        why_text=(
            "Box plot merangkum nilai tengah (median), sebaran kuartil (IQR), dan pencilan (outlier) kabupaten/kota "
            "di dalam masing-masing provinsi sekaligus."
        ),
        explain_fn=explain_box,
        button_key="p3_box",
    )

    st.divider()

    # 3. Top 10 Tertinggi dan Top 10 Terendah (Bar Chart)
    col_t1, col_t2 = st.columns(2)
    top10 = df_wil.sort_values("stunting_pct", ascending=False).head(10).sort_values("stunting_pct", ascending=True)
    bot10 = df_wil.sort_values("stunting_pct", ascending=True).head(10).sort_values("stunting_pct", ascending=False)

    with col_t1:
        top10["nama"] = top10["kabupaten_kota"] + " (" + top10["provinsi"] + ")"
        fig_top10 = px.bar(
            top10,
            x="stunting_pct",
            y="nama",
            orientation="h",
            color="label_stunting",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"label_stunting": CATEGORY_ORDER},
            labels={"stunting_pct": "Stunting (%)", "nama": "Kabupaten/Kota", "label_stunting": "Kategori"},
        )
        fig_top10.update_layout(yaxis=dict(categoryorder="array", categoryarray=top10["nama"].tolist()))
        fig_top10.update_traces(hovertemplate="<b>%{y}</b><br>Stunting: %{x:.1f}%<extra></extra>")
        style_plotly_figure(
            fig_top10,
            title=f"Bar Chart: 10 Kabupaten/Kota Stunting Tertinggi ({scope_label})",
            x_title="Prevalensi Stunting (%)",
            y_title="",
            height=420,
            show_legend=True,
        )
        render_chart_with_story(
            fig_top10,
            why_text="Bar chart horizontal menyoroti 10 wilayah prioritas tertinggi secara langsung.",
            explain_fn=lambda: (
                f"Wilayah paling rawan adalah {top10.iloc[-1]['kabupaten_kota']} ({top10.iloc[-1]['provinsi']}) "
                f"sebesar {format_pct_val(top10.iloc[-1]['stunting_pct'])}. Kesepuluh wilayah teratas memiliki rentang "
                f"{format_pct_val(top10.iloc[0]['stunting_pct'])} hingga {format_pct_val(top10.iloc[-1]['stunting_pct'])}."
            ),
            button_key="p3_top10",
        )

    with col_t2:
        bot10["nama"] = bot10["kabupaten_kota"] + " (" + bot10["provinsi"] + ")"
        fig_bot10 = px.bar(
            bot10,
            x="stunting_pct",
            y="nama",
            orientation="h",
            color="label_stunting",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"label_stunting": CATEGORY_ORDER},
            labels={"stunting_pct": "Stunting (%)", "nama": "Kabupaten/Kota", "label_stunting": "Kategori"},
        )
        fig_bot10.update_layout(yaxis=dict(categoryorder="array", categoryarray=bot10["nama"].tolist()))
        fig_bot10.update_traces(hovertemplate="<b>%{y}</b><br>Stunting: %{x:.1f}%<extra></extra>")
        style_plotly_figure(
            fig_bot10,
            title=f"Bar Chart: 10 Kabupaten/Kota Stunting Terendah ({scope_label})",
            x_title="Prevalensi Stunting (%)",
            y_title="",
            height=420,
            show_legend=True,
        )
        render_chart_with_story(
            fig_bot10,
            why_text="Bar chart horizontal mempermudah identifikasi 10 wilayah dengan capaian terbaik.",
            explain_fn=lambda: (
                f"Wilayah terendah adalah {bot10.iloc[-1]['kabupaten_kota']} ({bot10.iloc[-1]['provinsi']}) "
                f"sebesar {format_pct_val(bot10.iloc[-1]['stunting_pct'])}. Kesepuluh wilayah terendah berada pada rentang "
                f"{format_pct_val(bot10.iloc[-1]['stunting_pct'])} hingga {format_pct_val(bot10.iloc[0]['stunting_pct'])}."
            ),
            button_key="p3_bot10",
        )

    st.divider()

    # 4. Tabel Wilayah yang Bisa Dicari dan Diurutkan
    st.subheader(f"Tabel Data Kabupaten/Kota ({scope_label})")
    search_q = st.text_input(
        "Cari Kabupaten/Kota atau Provinsi",
        placeholder="Ketik nama wilayah, misalnya: Aceh, Bandung, Surabaya...",
    ).strip().lower()

    table_df = df_wil[
        [
            "kabupaten_kota",
            "provinsi",
            "stunting_pct",
            "underweight_pct",
            "wasting_pct",
            "severe_wasting_pct",
            "overweight_pct",
            "label_stunting",
        ]
    ].copy()
    if search_q:
        mask_q = (
            table_df["kabupaten_kota"].str.lower().str.contains(search_q, na=False)
            | table_df["provinsi"].str.lower().str.contains(search_q, na=False)
        )
        table_df = table_df[mask_q]

    table_df = table_df.sort_values("stunting_pct", ascending=False).rename(
        columns={
            "kabupaten_kota": "Kabupaten/Kota",
            "provinsi": "Provinsi",
            "stunting_pct": "Stunting (%)",
            "underweight_pct": "Underweight (%)",
            "wasting_pct": "Wasting (%)",
            "severe_wasting_pct": "Severe Wasting (%)",
            "overweight_pct": "Overweight (%)",
            "label_stunting": "Kategori Kerawanan",
        }
    )

    st.dataframe(
        table_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Stunting (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Underweight (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Wasting (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Severe Wasting (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Overweight (%)": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    st.caption(f"Menampilkan {len(table_df)} kabupaten/kota. Klik judul kolom pada tabel untuk mengurutkan.")

