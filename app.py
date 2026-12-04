"""Aplikasi Utama Dashboard PantauBalita."""

from __future__ import annotations

import streamlit as st

from src.chatbot import CHATBOT_DISCLAIMER, render_sobat_pantau_launcher
from src.data_loader import filter_data, load_stunting_data
from src.ml_models import run_classification_models, run_kmeans_sweep
from src.pages import (
    page1_ringkasan,
    page2_tren,
    page3_wilayah,
    page4_hubungan,
    page5_pemodelan,
    page6_tentang,
)
from src.ui_theme import (
    SIDEBAR_BRAND_HTML,
    inject_global_styles,
    render_hero_banner,
    render_splash_onboarding,
)

st.set_page_config(
    page_title="PantauBalita — Dashboard Visualisasi Data Stunting",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_styles()

PAGES = [
    ("ringkasan", "🏠 Ringkasan"),
    ("tren", "📈 Tren Tahunan"),
    ("wilayah", "🗺️ Wilayah"),
    ("hubungan", "🔗 Korelasi"),
    ("pemodelan", "🤖 Model & Cluster"),
    ("tentang", "ℹ️ Tentang Data"),
]


def _warm_ml_models(df_all) -> None:
    run_kmeans_sweep(df_all)
    run_classification_models(df_all)


def main() -> None:
    # Layar loading onboarding pada kunjungan pertama (atau saat diputar ulang)
    if not st.session_state.get("intro_seen", False):
        render_splash_onboarding(load_stunting_data, _warm_ml_models)
        return

    df_all = load_stunting_data()
    all_years = sorted(df_all["tahun"].unique().tolist())
    all_provinces = sorted(df_all["provinsi"].unique().tolist())

    if "filter_years" not in st.session_state:
        st.session_state["filter_years"] = []
    if "filter_provinces" not in st.session_state:
        st.session_state["filter_provinces"] = []
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = PAGES[0][0]

    with st.sidebar:
        st.html(SIDEBAR_BRAND_HTML)

        st.html(
            "<div style='font-size:13.5px;font-weight:700;color:#7B2434;margin:4px 0 4px 0;'>"
            "Filter Global Data</div>"
        )

        # Tombol preset ringkas (2023-2025 disorot primary marun)
        c_p1, c_p2 = st.columns(2, gap="small")
        if c_p1.button("2023–2025", key="preset_recent", type="primary", width="stretch", help="Saring 3 tahun terakhir"):
            st.session_state["filter_years"] = [2023, 2024, 2025]
            st.rerun()
        if c_p2.button("Semua Data", key="preset_reset", type="secondary", width="stretch", help="Reset ke seluruh tahun & provinsi"):
            st.session_state["filter_years"] = []
            st.session_state["filter_provinces"] = []
            st.rerun()

        picked_years = st.multiselect(
            "Tahun (multi-pilih)",
            options=all_years,
            key="filter_years",
            placeholder="Semua Tahun (2013–2025)",
            help="Kosongkan untuk semua tahun (2013–2025), atau pilih tahun tertentu.",
        )

        picked_provinces = st.multiselect(
            "Provinsi (multi-pilih)",
            options=all_provinces,
            key="filter_provinces",
            placeholder="Semua Provinsi (32)",
            help="Kosongkan untuk semua 32 provinsi, atau pilih provinsi tertentu.",
        )

        selected_years = picked_years if picked_years else all_years
        selected_provinces = picked_provinces if picked_provinces else all_provinces

        df_filtered = filter_data(df_all, selected_years, selected_provinces)

        yr_summary = (
            f"{min(selected_years)}–{max(selected_years)}"
            if len(selected_years) > 1 and selected_years == list(range(min(selected_years), max(selected_years) + 1))
            else ", ".join(str(y) for y in sorted(selected_years))
        )
        st.html(
            f"""
            <div class="pb-filter-summary">
                <div style="width:22px;height:22px;border-radius:999px;background:#8E1B3A;color:#FFFFFF;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:2px;">i</div>
                <div>
                    <strong style="color:#7B1B36;">Cakupan Aktif</strong><br/>
                    Periode: <strong>{yr_summary}</strong> ({len(selected_years)} thn)<br/>
                    Wilayah: <strong>{len(selected_provinces)} provinsi</strong> · {len(df_filtered):,} baris
                </div>
            </div>
            """
        )

        st.divider()
        if st.button("Putar Ulang Intro", key="btn_replay_intro", width="stretch", help="Tampilkan kembali layar loading onboarding"):
            st.session_state["intro_seen"] = False
            st.rerun()
        st.caption(f"💬 Ikon **Sobat Pantau** tersedia di sudut kanan bawah.\n\n_{CHATBOT_DISCLAIMER}_")

    # Banner Hero + Bar Navigasi Tab Atas yang Seragam
    render_hero_banner(len(selected_years), len(selected_provinces), len(df_filtered))

    with st.container(key="top_nav"):
        nav_cols = st.columns(len(PAGES), gap="small")
        active_key = st.session_state["active_page"]
        for col_nav, (page_key, page_label) in zip(nav_cols, PAGES):
            is_active = page_key == active_key
            if col_nav.button(
                page_label,
                key=f"nav_btn_{page_key}",
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                st.session_state["active_page"] = page_key
                st.rerun()

    active_page = st.session_state["active_page"]
    if active_page == "ringkasan":
        page1_ringkasan.render(df_all, df_filtered, selected_years, selected_provinces)
    elif active_page == "tren":
        page2_tren.render(df_all, df_filtered, selected_years, selected_provinces)
    elif active_page == "wilayah":
        page3_wilayah.render(df_all, df_filtered, selected_years, selected_provinces)
    elif active_page == "hubungan":
        page4_hubungan.render(df_all, df_filtered, selected_years, selected_provinces)
    elif active_page == "pemodelan":
        page5_pemodelan.render(df_all, df_filtered, selected_years, selected_provinces)
    elif active_page == "tentang":
        page6_tentang.render(df_all, df_filtered, selected_years, selected_provinces)

    # Ikon melayang Sobat Pantau di sudut kanan bawah
    render_sobat_pantau_launcher(df_all, df_filtered)


if __name__ == "__main__":
    main()
