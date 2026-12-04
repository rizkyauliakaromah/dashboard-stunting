"""Modul pemuatan data dan konstanta visualisasi untuk dashboard PantauBalita."""

from __future__ import annotations

import os
from typing import Dict, List, Tuple

import pandas as pd
import streamlit as st

DATA_FILE = "data_stunting_final.xlsx"
DATA_SHEET = "data"
GEOJSON_PATH = os.path.join("data", "provinsi.geojson")

CATEGORY_ORDER: List[str] = ["Rendah", "Sedang", "Tinggi", "Sangat Tinggi"]

# Palet warna bermakna dan konsisten sesuai tingkat kerawanan
CATEGORY_COLORS: Dict[str, str] = {
    "Rendah": "#16A34A",         # Hijau
    "Sedang": "#EAB308",         # Kuning
    "Tinggi": "#F97316",         # Oranye
    "Sangat Tinggi": "#DC2626",  # Merah
}

# Warna tema utama (marun muda elegan & slate netral, tidak bertabrakan dengan warna kategori WHO)
NEUTRAL_PRIMARY = "#882D3D"    # Marun elegan
NEUTRAL_SECONDARY = "#C06C7A"  # Marun muda / dusty rose
NEUTRAL_ACCENT = "#334155"     # Slate profesional
NEUTRAL_LIGHT = "#EAD1D6"

INDICATOR_COLS: List[str] = [
    "stunting",
    "underweight",
    "wasting",
    "severe_wasting",
    "overweight",
]

MODEL_FEATURES: List[str] = [
    "underweight",
    "wasting",
    "severe_wasting",
    "overweight",
]

INDICATOR_LABELS: Dict[str, str] = {
    "stunting": "Stunting (Pendek/Sangat Pendek)",
    "underweight": "Underweight (Berat Badan Kurang)",
    "wasting": "Wasting (Gizi Kurang/Kurus)",
    "severe_wasting": "Severe Wasting (Gizi Buruk)",
    "overweight": "Overweight (Gizi Lebih)",
}

INDICATOR_SHORT: Dict[str, str] = {
    "stunting": "Stunting",
    "underweight": "Underweight",
    "wasting": "Wasting",
    "severe_wasting": "Severe Wasting",
    "overweight": "Overweight",
}

WHO_THRESHOLDS: List[Tuple[str, str, str]] = [
    ("Rendah", "< 10%", "Prevalensi tergolong rendah menurut acuan WHO."),
    ("Sedang", "10% – < 20%", "Prevalensi kategori sedang, perlu pemantauan berkala."),
    ("Tinggi", "20% – < 30%", "Prevalensi tinggi, memerlukan intervensi prioritas."),
    ("Sangat Tinggi", ">= 30%", "Prevalensi sangat tinggi (kritis), butuh penanganan intensif."),
]


def format_pct(val: float, decimals: int = 1) -> str:
    """Format proporsi (0-1) menjadi string persentase berbahasa Indonesia."""
    if pd.isna(val):
        return "-"
    return f"{val * 100:.{decimals}f}%".replace(".", ",")


def format_pct_val(val_pct: float, decimals: int = 1) -> str:
    """Format nilai yang sudah berskala 0-100 menjadi string persentase."""
    if pd.isna(val_pct):
        return "-"
    return f"{val_pct:.{decimals}f}%".replace(".", ",")


@st.cache_data(show_spinner="Memuat data stunting balita...")
def load_stunting_data(filepath: str = DATA_FILE) -> pd.DataFrame:
    """Memuat sheet 'data' dari file Excel tanpa mengubah data asli."""
    df = pd.read_excel(filepath, sheet_name=DATA_SHEET)
    df["tahun"] = df["tahun"].astype(int)
    df["label_stunting"] = pd.Categorical(
        df["label_stunting"],
        categories=CATEGORY_ORDER,
        ordered=True,
    )
    # Kolom bantu skala persen (0-100) untuk keperluan tampilan grafik/tabel
    for col in INDICATOR_COLS:
        df[f"{col}_pct"] = df[col] * 100.0
    return df


@st.cache_data
def compute_data_audit(df: pd.DataFrame) -> Dict[str, object]:
    """Menghitung statistik audit & batasan langsung dari dataset."""
    df_sorted = df.sort_values(["id_wilayah", "tahun"])
    transitions = len(df_sorted) - df_sorted["id_wilayah"].nunique()

    same_all = int(
        (df_sorted.groupby("id_wilayah")[INDICATOR_COLS].diff().abs().sum(axis=1) == 0).sum()
    )
    same_stunting = int(
        (df_sorted.groupby("id_wilayah")["stunting"].diff() == 0).sum()
    )
    severe_gt_wasting = int((df["severe_wasting"] > df["wasting"]).sum())

    label_counts = df["label_stunting"].value_counts().reindex(CATEGORY_ORDER, fill_value=0)
    label_pcts = (label_counts / len(df) * 100.0).round(2)

    return {
        "n_rows": int(len(df)),
        "n_kabupaten": int(df["id_wilayah"].nunique()),
        "n_provinsi": int(df["provinsi"].nunique()),
        "tahun_min": int(df["tahun"].min()),
        "tahun_max": int(df["tahun"].max()),
        "n_tahun": int(df["tahun"].nunique()),
        "transitions": int(transitions),
        "same_all_count": same_all,
        "same_all_pct": round(same_all / transitions * 100.0, 1) if transitions else 0.0,
        "same_stunting_count": same_stunting,
        "same_stunting_pct": round(same_stunting / transitions * 100.0, 1) if transitions else 0.0,
        "severe_gt_wasting": severe_gt_wasting,
        "label_counts": label_counts.to_dict(),
        "label_pcts": label_pcts.to_dict(),
        "has_geojson": os.path.exists(GEOJSON_PATH),
    }


def filter_data(
    df: pd.DataFrame,
    selected_years: List[int],
    selected_provinces: List[str],
) -> pd.DataFrame:
    """Menyaring dataframe berdasarkan tahun dan provinsi terpilih di sidebar."""
    mask = df["tahun"].isin(selected_years) & df["provinsi"].isin(selected_provinces)
    return df.loc[mask].copy()


def classify_stunting_pct(pct_value: float) -> str:
    """Mengklasifikasikan nilai persentase stunting sesuai ambang WHO."""
    if pct_value < 10.0:
        return "Rendah"
    if pct_value < 20.0:
        return "Sedang"
    if pct_value < 30.0:
        return "Tinggi"
    return "Sangat Tinggi"

