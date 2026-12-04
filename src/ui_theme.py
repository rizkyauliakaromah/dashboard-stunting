"""Tema visual marun-rose elegan, layar loading onboarding, kartu KPI, dan komponen antarmuka PantauBalita."""

from __future__ import annotations

import base64
import os
import time
from typing import Optional

import streamlit as st

HERO_IMAGE_PATH = os.path.join("assets", "anak_hero.png")
BANNER_IMAGE_PATH = os.path.join("assets", "anak_banner.png")

# Kartu merek sidebar bergaya modern dengan aksen marun-rose
SIDEBAR_BRAND_HTML = """
<div style="
    background: linear-gradient(155deg, #FFFFFF 65%, #FCECEF 100%);
    border: 1px solid #F0D6DC;
    border-radius: 16px;
    padding: 15px 15px 13px 15px;
    box-shadow: 0 4px 14px rgba(142, 27, 58, 0.07);
    margin-bottom: 14px;
">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:9px;">
    <div style="
        width:44px;height:44px;border-radius:12px;
        background:linear-gradient(135deg,#8E1B3A 0%,#C4496B 100%);
        display:flex;align-items:center;justify-content:center;flex-shrink:0;
        box-shadow:0 4px 10px rgba(142,27,58,0.28);
    ">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 19H20" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="5.5" y="12" width="3" height="5" rx="1" fill="#FDE68A"/>
        <rect x="10.5" y="9" width="3" height="8" rx="1" fill="#FECDD3"/>
        <rect x="15.5" y="5.5" width="3" height="11.5" rx="1" fill="#FFFFFF"/>
        <path d="M6 9.5L11.5 6L17 3.5" stroke="#FDE68A" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>
    <div>
      <div style="font-size:18px;font-weight:800;color:#7B1B36;line-height:1.15;">PantauBalita</div>
      <div style="font-size:11.5px;font-weight:600;color:#B83A5E;">Analisis Gizi &amp; Stunting</div>
    </div>
  </div>
  <div style="font-size:12px;color:#4B5563;line-height:1.45;">
    Visualisasi Data Prevalensi Status Gizi Balita Indonesia (2013–2025)
  </div>
</div>
"""

# Ilustrasi vektor transparan dua anak ceria di sisi kanan hero banner (menyatu mulus dengan gradien marun-rose)
HERO_EDITORIAL_SVG = """
<svg width="215" height="118" viewBox="0 0 215 118" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">
  <!-- Percikan ceria halus -->
  <path d="M18 34L22 30M15 44L20 43" stroke="#FDE68A" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M196 32L200 28M198 43L203 42" stroke="#FDE68A" stroke-width="2.2" stroke-linecap="round"/>
  <circle cx="108" cy="20" r="3" fill="#FDE68A" opacity="0.85"/>

  <!-- Anak laki-laki (kiri) -->
  <path d="M34 69 L24 51" stroke="#FDBA74" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M84 69 L94 51" stroke="#FDBA74" stroke-width="7.5" stroke-linecap="round"/>
  <circle cx="24" cy="50" r="4.2" fill="#FDBA74"/>
  <circle cx="94" cy="50" r="4.2" fill="#FDBA74"/>
  <path d="M39 71 C39 63 79 63 79 71 L82 118 L36 118 Z" fill="#9F1239"/>
  <rect x="44" y="96" width="30" height="22" rx="4" fill="#FFF1F2" opacity="0.25"/>
  <circle cx="59" cy="46" r="22" fill="#FDBA74"/>
  <path d="M37 42 C38 22 80 22 81 42 C74 32 44 32 37 42 Z" fill="#432825"/>
  <path d="M44 27 C49 21 67 21 73 27" stroke="#5A3834" stroke-width="3" stroke-linecap="round"/>
  <circle cx="51" cy="46" r="2.3" fill="#1F2937"/>
  <circle cx="67" cy="46" r="2.3" fill="#1F2937"/>
  <circle cx="46" cy="51" r="3" fill="#FB7185" opacity="0.45"/>
  <circle cx="72" cy="51" r="3" fill="#FB7185" opacity="0.45"/>
  <path d="M52 54 Q59 61 66 54" stroke="#7C2D12" stroke-width="2.2" stroke-linecap="round" fill="none"/>

  <!-- Anak perempuan (kanan) -->
  <path d="M126 73 L116 56" stroke="#FED7AA" stroke-width="7" stroke-linecap="round"/>
  <path d="M174 73 L184 56" stroke="#FED7AA" stroke-width="7" stroke-linecap="round"/>
  <circle cx="116" cy="55" r="4" fill="#FED7AA"/>
  <circle cx="184" cy="55" r="4" fill="#FED7AA"/>
  <path d="M131 74 C131 66 169 66 169 74 L173 118 L127 118 Z" fill="#FB7185"/>
  <circle cx="127" cy="40" r="8" fill="#432825"/>
  <circle cx="173" cy="40" r="8" fill="#432825"/>
  <circle cx="129" cy="43" r="2.5" fill="#F43F5E"/>
  <circle cx="171" cy="43" r="2.5" fill="#F43F5E"/>
  <circle cx="150" cy="49" r="20.5" fill="#FED7AA"/>
  <path d="M129.5 45 C131 27 169 27 170.5 45 C163 36 137 36 129.5 45 Z" fill="#432825"/>
  <circle cx="143" cy="49" r="2.2" fill="#1F2937"/>
  <circle cx="157" cy="49" r="2.2" fill="#1F2937"/>
  <circle cx="138" cy="54" r="2.8" fill="#FB7185" opacity="0.45"/>
  <circle cx="162" cy="54" r="2.8" fill="#FB7185" opacity="0.45"/>
  <path d="M144 56 Q150 62 156 56" stroke="#7C2D12" stroke-width="2.1" stroke-linecap="round" fill="none"/>
</svg>
"""

# Ikon lingkaran pastel untuk 4 kartu KPI (sesuai gaya kartu modern)
KPI_ICONS = {
    "stunting": """
    <div style="width:52px;height:52px;border-radius:999px;background:#FCE7EC;border:1px solid #F5C2CF;display:flex;align-items:center;justify-content:center;">
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="14" cy="14" r="9" fill="#FDBA74"/>
        <path d="M5.5 13C6.5 6.5 21.5 6.5 22.5 13C19 9.5 9 9.5 5.5 13Z" fill="#4A2C2A"/>
        <circle cx="11" cy="14.5" r="1.2" fill="#1F2937"/>
        <circle cx="17" cy="14.5" r="1.2" fill="#1F2937"/>
        <path d="M11.5 18Q14 20 16.5 18" stroke="#9A3412" stroke-width="1.5" stroke-linecap="round" fill="none"/>
      </svg>
    </div>""",
    "underweight": """
    <div style="width:52px;height:52px;border-radius:999px;background:#E6FAF5;border:1px solid #A7F3D0;display:flex;align-items:center;justify-content:center;">
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="#0D9488"/>
        <path d="M7.5 12A4.5 4.5 0 0 1 16.5 12Z" fill="#FFFFFF"/>
        <path d="M12 12L14.5 9" stroke="#0D9488" stroke-width="1.8" stroke-linecap="round"/>
      </svg>
    </div>""",
    "wasting": """
    <div style="width:52px;height:52px;border-radius:999px;background:#FEF3C7;border:1px solid #FDE68A;display:flex;align-items:center;justify-content:center;">
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="11" cy="11" r="6" fill="#FBBF24" stroke="#D97706" stroke-width="1.5"/>
        <circle cx="11" cy="11" r="2.2" fill="#FFFBEB"/>
        <path d="M11 17H19.5" stroke="#D97706" stroke-width="2.5" stroke-linecap="round"/>
      </svg>
    </div>""",
    "overweight": """
    <div style="width:52px;height:52px;border-radius:999px;background:#EDE9FE;border:1px solid #DDD6FE;display:flex;align-items:center;justify-content:center;">
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="#8B5CF6"/>
        <path d="M7.5 12A4.5 4.5 0 0 1 16.5 12Z" fill="#FFFFFF"/>
        <path d="M12 12L15 9.5" stroke="#8B5CF6" stroke-width="1.8" stroke-linecap="round"/>
      </svg>
    </div>""",
}

KPI_CARD_THEMES = {
    "stunting": ("linear-gradient(180deg, #FFFFFF 45%, #FFF2F5 100%)", "#F3BAC7"),
    "underweight": ("linear-gradient(180deg, #FFFFFF 45%, #EEFCF8 100%)", "#9CE8D6"),
    "wasting": ("linear-gradient(180deg, #FFFFFF 45%, #FFF9EC 100%)", "#F9D68A"),
    "overweight": ("linear-gradient(180deg, #FFFFFF 45%, #F6F3FF 100%)", "#D1C1FA"),
}


def inject_global_styles() -> None:
    """Menyuntikkan CSS global bernuansa marun-rose lembut dengan latar gradien halus."""
    st.markdown(
        """
        <style>
            .stApp {
                background:
                    radial-gradient(circle at 85% 12%, rgba(222, 122, 146, 0.16) 0%, transparent 42%),
                    radial-gradient(circle at 18% 82%, rgba(184, 58, 94, 0.10) 0%, transparent 45%),
                    #FFF9FA;
            }
            .block-container {
                padding-top: 3.6rem !important;
                padding-bottom: 3rem !important;
            }
            header[data-testid="stHeader"] {
                background: rgba(255, 249, 250, 0.80) !important;
                backdrop-filter: blur(8px);
            }

            /* Sidebar marun-rose bersih */
            section[data-testid="stSidebar"] {
                background: linear-gradient(180deg, #FFF5F7 0%, #FFFFFF 100%);
                border-right: 1px solid #F0D6DC;
            }
            section[data-testid="stSidebar"] > div:first-child {
                padding-top: 1rem;
            }
            section[data-testid="stSidebar"] hr {
                margin: 0.7rem 0 !important;
                border-color: #F0D6DC !important;
            }

            /* Tombol preset sidebar bentuk kapsul */
            section[data-testid="stSidebar"] button {
                border-radius: 999px !important;
                padding: 6px 10px !important;
                min-height: 36px !important;
                font-size: 12.5px !important;
                font-weight: 600 !important;
            }
            section[data-testid="stSidebar"] button[kind="primary"] {
                background: linear-gradient(135deg, #8E1B3A 0%, #B83A5E 100%) !important;
                color: #FFFFFF !important;
                border: 1px solid #8E1B3A !important;
                box-shadow: 0 3px 10px rgba(142, 27, 58, 0.22) !important;
            }
            section[data-testid="stSidebar"] button[kind="secondary"] {
                background: #FFFFFF !important;
                color: #7B1B36 !important;
                border: 1px solid #E8C5CE !important;
            }
            section[data-testid="stSidebar"] button[kind="secondary"]:hover {
                background: #FCECEF !important;
                border-color: #B83A5E !important;
            }
            section[data-testid="stSidebar"] button p {
                font-size: 12.5px !important;
                font-weight: 600 !important;
                white-space: nowrap !important;
            }

            /* Dropdown Filter Sidebar */
            section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
                background-color: #FFFFFF;
                border-radius: 12px;
                border: 1.5px solid #E8C5CE;
                min-height: 40px;
                box-shadow: 0 1px 4px rgba(142, 27, 58, 0.05);
            }
            section[data-testid="stSidebar"] div[data-baseweb="select"] > div:focus-within {
                border-color: #9F3A4B;
                box-shadow: 0 0 0 2px rgba(159, 58, 75, 0.16);
            }
            section[data-testid="stSidebar"] span[data-baseweb="tag"] {
                background-color: #9F3A4B !important;
                color: #FFFFFF !important;
                border-radius: 999px !important;
                font-size: 12px !important;
                font-weight: 600 !important;
            }
            .pb-filter-summary {
                background: linear-gradient(155deg, #FFFFFF 55%, #FDF2F4 100%);
                border: 1px solid #F0D6DC;
                border-radius: 14px;
                padding: 11px 13px;
                font-size: 12.5px;
                color: #374151;
                margin-top: 8px;
                line-height: 1.5;
                display: flex;
                align-items: flex-start;
                gap: 10px;
                box-shadow: 0 2px 8px rgba(142, 27, 58, 0.05);
            }

            /* Navigasi Halaman Kapsul Mengambang di Atas */
            .st-key-top_nav {
                background: transparent;
                padding: 2px 0 6px 0;
                margin-bottom: 10px;
            }
            .st-key-top_nav button {
                border-radius: 999px !important;
                padding: 8px 12px !important;
                min-height: 42px !important;
                white-space: nowrap !important;
                transition: all 0.16s ease !important;
            }
            .st-key-top_nav button[kind="secondary"] {
                background: #FFFFFF !important;
                color: #374151 !important;
                border: 1px solid #EED6DC !important;
                box-shadow: 0 2px 8px rgba(142, 27, 58, 0.05) !important;
            }
            .st-key-top_nav button[kind="secondary"]:hover {
                background: #FCECEF !important;
                color: #8E1B3A !important;
                border-color: #D79CAB !important;
            }
            .st-key-top_nav button[kind="primary"] {
                background: linear-gradient(135deg, #8E1B3A 0%, #B83A5E 100%) !important;
                color: #FFFFFF !important;
                border: 1px solid #8E1B3A !important;
                box-shadow: 0 4px 12px rgba(142, 27, 58, 0.28) !important;
            }
            .st-key-top_nav button p {
                font-size: 13.5px !important;
                font-weight: 600 !important;
                margin: 0 !important;
            }

            /* Hero Banner Gradien Rose-Marun */
            .pb-hero {
                background: linear-gradient(110deg, #8E1B3A 0%, #B83A5E 52%, #DC748E 100%);
                border-radius: 18px;
                padding: 18px 24px;
                color: #FFFFFF;
                margin-top: 2px;
                margin-bottom: 14px;
                box-shadow: 0 8px 26px rgba(142, 27, 58, 0.22);
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 18px;
                overflow: hidden;
            }
            .pb-hero-title {
                font-size: 22px;
                font-weight: 800;
                margin: 0 0 3px 0;
                line-height: 1.2;
                letter-spacing: -0.2px;
            }
            .pb-hero-sub {
                font-size: 13.5px;
                margin: 0 0 12px 0;
                opacity: 0.94;
            }
            .pb-badge {
                display: inline-flex;
                align-items: center;
                gap: 5px;
                background: rgba(255, 255, 255, 0.18);
                border: 1px solid rgba(255, 255, 255, 0.34);
                color: #FFFFFF;
                padding: 4px 12px;
                border-radius: 999px;
                font-size: 12px;
                font-weight: 600;
            }

            /* Kartu KPI Kustom Halaman 1 */
            .pb-kpi-card {
                border-radius: 16px;
                padding: 15px 18px;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 10px;
                min-height: 122px;
            }
            .pb-kpi-label {
                font-size: 13.5px;
                font-weight: 600;
                color: #374151;
                margin-bottom: 4px;
            }
            .pb-kpi-val {
                font-size: 30px;
                font-weight: 800;
                color: #111827;
                line-height: 1.1;
                margin-bottom: 8px;
            }
            .pb-kpi-delta-bad {
                display: inline-block;
                background: #FCE7EC;
                color: #9F1239;
                font-size: 12px;
                font-weight: 600;
                padding: 3px 10px;
                border-radius: 999px;
            }
            .pb-kpi-delta-good {
                display: inline-block;
                background: #DCFCE7;
                color: #15803D;
                font-size: 12px;
                font-weight: 600;
                padding: 3px 10px;
                border-radius: 999px;
            }
            .pb-kpi-delta-neutral {
                display: inline-block;
                background: #F1F5F9;
                color: #475569;
                font-size: 12px;
                font-weight: 600;
                padding: 3px 10px;
                border-radius: 999px;
            }

            /* Kartu Grafik & Metrik bawaan */
            div[data-testid="stMetric"] {
                background: #FFFFFF;
                border: 1px solid #F0D6DC;
                border-top: 4px solid #9F3A4B;
                padding: 12px 16px;
                border-radius: 14px;
                box-shadow: 0 2px 10px rgba(142, 27, 58, 0.05);
            }
            div[data-testid="stPlotlyChart"] {
                background: #FFFFFF;
                border: 1px solid #F0D6DC;
                border-radius: 16px;
                padding: 10px 12px 4px 12px;
                box-shadow: 0 3px 12px rgba(142, 27, 58, 0.05);
            }

            /* Tabs */
            .stTabs [data-baseweb="tab-list"] {
                gap: 8px;
            }
            .stTabs [data-baseweb="tab"] {
                background-color: #FCECEF;
                border-radius: 10px 10px 0 0;
                padding: 8px 16px;
                font-weight: 600;
                color: #374151;
            }
            .stTabs [aria-selected="true"] {
                background-color: #9F3A4B !important;
                color: #FFFFFF !important;
            }

            /* Tombol pil melayang AI Sobat Pantau di sudut kanan bawah */
            .st-key-sobat_fab {
                position: fixed !important;
                bottom: 22px !important;
                right: 24px !important;
                z-index: 9999 !important;
                width: auto !important;
                background: transparent !important;
            }
            .st-key-sobat_fab button {
                width: auto !important;
                height: 48px !important;
                border-radius: 999px !important;
                background: linear-gradient(135deg, #6E1F2E 0%, #9F3A4B 100%) !important;
                color: #FFFFFF !important;
                border: 2.5px solid #FFFFFF !important;
                box-shadow: 0 8px 24px rgba(142, 27, 58, 0.36) !important;
                padding: 0 18px !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                transition: transform 0.18s ease, box-shadow 0.18s ease !important;
            }
            .st-key-sobat_fab button p {
                font-size: 13.5px !important;
                font-weight: 700 !important;
                white-space: nowrap !important;
                margin: 0 !important;
            }
            .st-key-sobat_fab button:hover {
                transform: translateY(-2px) scale(1.03) !important;
                box-shadow: 0 12px 28px rgba(142, 27, 58, 0.45) !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero_banner(n_years: int, n_provinces: int, n_rows: int) -> None:
    """Menampilkan header hero bernuansa marun-rose dengan ilustrasi anak transparan di kanan."""
    right_visual = HERO_EDITORIAL_SVG
    if os.path.exists(BANNER_IMAGE_PATH):
        with open(BANNER_IMAGE_PATH, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        right_visual = (
            f'<img src="data:image/png;base64,{b64}" '
            'style="max-height:112px;border-radius:14px;border:2px solid rgba(255,255,255,0.45);'
            'box-shadow:0 4px 14px rgba(110,31,46,0.22);flex-shrink:0;" alt="Ilustrasi PantauBalita" />'
        )

    st.html(
        f"""
        <div class="pb-hero">
            <div style="flex:1;">
                <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">
                    <div style="width:42px;height:42px;border-radius:11px;background:rgba(255,255,255,0.20);border:1px solid rgba(255,255,255,0.30);display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M4 18H20" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
                            <rect x="5" y="12" width="3" height="4" rx="1" fill="#FFFFFF"/>
                            <rect x="10.5" y="9" width="3" height="7" rx="1" fill="#FFFFFF"/>
                            <rect x="16" y="6" width="3" height="10" rx="1" fill="#FDE68A"/>
                            <path d="M5 10L11 6.5L17.5 3.5" stroke="#FDE68A" stroke-width="1.8" stroke-linecap="round"/>
                        </svg>
                    </div>
                    <div>
                        <div class="pb-hero-title">PantauBalita — Analisis Status Gizi Balita Indonesia</div>
                        <div style="font-size:13.5px;opacity:0.94;">
                            Dashboard Visualisasi Data Prevalensi Stunting &amp; Indikator Gizi (2013–2025)
                        </div>
                    </div>
                </div>
                <div style="display:flex;flex-wrap:wrap;gap:8px;">
                    <span class="pb-badge">👥 {n_rows:,} Pengamatan Aktif</span>
                    <span class="pb-badge">📍 {n_provinces} Provinsi</span>
                    <span class="pb-badge">📅 {n_years} Tahun</span>
                    <span class="pb-badge">🛡️ Standar Kategori WHO</span>
                </div>
            </div>
            {right_visual}
        </div>
        """
    )


def render_kpi_card(
    title: str,
    value_str: str,
    diff: Optional[float],
    prev_year: int,
    accent_color: str,
    icon_key: str,
) -> None:
    """Merender kartu KPI modern berwarna dengan gradien lembut dan border selaras."""
    if diff is None:
        delta_html = '<span class="pb-kpi-delta-neutral">Tidak ada tahun pembanding</span>'
    else:
        diff_fmt = f"{diff:+.2f} p.p. vs {prev_year}".replace(".", ",")
        if diff > 0:
            delta_html = f'<span class="pb-kpi-delta-bad">▲ {diff_fmt}</span>'
        elif diff < 0:
            delta_html = f'<span class="pb-kpi-delta-good">▼ {diff_fmt}</span>'
        else:
            delta_html = f'<span class="pb-kpi-delta-neutral">● {diff_fmt}</span>'

    icon_html = KPI_ICONS.get(icon_key, "")
    bg_grad, border_col = KPI_CARD_THEMES.get(icon_key, ("#FFFFFF", "#EAD1D6"))
    st.html(
        f"""
        <div class="pb-kpi-card" style="background:{bg_grad};border:1.5px solid {border_col};">
            <div>
                <div class="pb-kpi-label">{title}</div>
                <div class="pb-kpi-val">{value_str}</div>
                {delta_html}
            </div>
            <div style="flex-shrink:0;">{icon_html}</div>
        </div>
        """
    )


def render_splash_onboarding(load_data_fn, warm_ml_fn) -> None:
    """Menampilkan layar splash/loading onboarding dengan ilustrasi sebelum masuk ke dashboard."""
    st.markdown(
        """
        <style>
            section[data-testid="stSidebar"] { display: none !important; }
            .block-container { padding-top: 2.8rem !important; max-width: 760px !important; }
            @keyframes pbFadeUp {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }
            .pb-splash-card {
                background: linear-gradient(180deg, #FFFFFF 65%, #FFF2F5 100%);
                border: 1.5px solid #F0D6DC;
                border-top: 6px solid #9F3A4B;
                border-radius: 20px;
                padding: 28px 30px 24px 30px;
                box-shadow: 0 14px 36px rgba(142, 27, 58, 0.14);
                text-align: center;
                animation: pbFadeUp 0.45s ease-out;
                margin-bottom: 14px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    img_block = ""
    img_splash = BANNER_IMAGE_PATH if os.path.exists(BANNER_IMAGE_PATH) else HERO_IMAGE_PATH
    if os.path.exists(img_splash):
        with open(img_splash, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        img_block = (
            f'<img src="data:image/png;base64,{b64}" '
            'style="width:270px;max-width:100%;border-radius:16px;border:2px solid #F0D6DC;'
            'box-shadow:0 6px 18px rgba(15,23,42,0.08);margin:0 auto 16px auto;display:block;" '
            'alt="Ilustrasi Balita Sehat" />'
        )

    st.html(
        f"""
        <div class="pb-splash-card">
            {img_block}
            <div style="font-size:12px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#9F3A4B;margin-bottom:4px;">
                Dashboard Visualisasi Data
            </div>
            <div style="font-size:28px;font-weight:800;color:#7B1B36;margin-bottom:6px;">
                PantauBalita
            </div>
            <div style="font-size:14.5px;color:#4B5563;line-height:1.5;max-width:540px;margin:0 auto 10px auto;">
                Memantau Prevalensi Stunting &amp; Status Gizi Balita Indonesia (2013–2025)
                pada 478 Kabupaten/Kota di 32 Provinsi
            </div>
            <div style="display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin-top:8px;">
                <span style="background:#FCECEF;color:#7B1B36;border:1px solid #F0D6DC;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:600;">6 Halaman Interaktif</span>
                <span style="background:#FCECEF;color:#7B1B36;border:1px solid #F0D6DC;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:600;">K-Means &amp; Klasifikasi</span>
                <span style="background:#FCECEF;color:#7B1B36;border:1px solid #F0D6DC;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:600;">Asisten AI Sobat Pantau</span>
            </div>
        </div>
        """
    )

    progress_bar = st.progress(10, text="Menyiapkan antarmuka PantauBalita...")
    time.sleep(0.45)

    progress_bar.progress(40, text="Memuat 6.214 pengamatan data stunting & gizi balita...")
    df_all = load_data_fn()
    time.sleep(0.45)

    progress_bar.progress(75, text="Menyiapkan model K-Means, Decision Tree & Naive Bayes...")
    warm_ml_fn(df_all)
    time.sleep(0.45)

    progress_bar.progress(100, text="Dashboard siap! Membuka halaman utama...")
    time.sleep(0.35)

    st.session_state["intro_seen"] = True
    st.rerun()
