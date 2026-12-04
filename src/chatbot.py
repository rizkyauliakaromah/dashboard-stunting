"""Modul Chatbot 'Sobat Pantau' berbasis template dan data aktual (modular untuk opsi API)."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

from src.data_loader import CATEGORY_ORDER, INDICATOR_SHORT, format_pct_val
from src.ml_models import build_cluster_profile, run_classification_models, run_kmeans_sweep

CHATBOT_TITLE = "Sobat Pantau - Asisten Penjelas Data"
CHATBOT_GREETING = (
    "Halo, saya Sobat Pantau. Tanyakan apa saja tentang data stunting balita di dashboard ini."
)
CHATBOT_DISCLAIMER = (
    "Sobat Pantau hanya menjelaskan data dan memberi edukasi umum, bukan diagnosis atau saran medis."
)

INDICATOR_DEFINITIONS: Dict[str, str] = {
    "stunting": (
        "**Stunting** adalah kondisi gagal tumbuh pada balita akibat kekurangan gizi kronis sehingga tinggi/panjang badan "
        "anak berada di bawah standar usianya (TB/U). Pada dataset ini, ambang WHO adalah <10% Rendah, 10–<20% Sedang, "
        "20–<30% Tinggi, dan >=30% Sangat Tinggi."
    ),
    "underweight": (
        "**Underweight** (berat badan kurang) menggambarkan berat badan anak yang terlalu rendah dibandingkan usianya (BB/U). "
        "Indikator ini dapat mencerminkan masalah gizi kronis maupun akut."
    ),
    "severe wasting": (
        "**Severe Wasting** (gizi buruk / sangat kurus) adalah bentuk kekurangan gizi akut tingkat berat di mana berat badan "
        "anak sangat rendah terhadap tinggi badannya (BB/TB)."
    ),
    "wasting": (
        "**Wasting** (gizi kurang / kurus) menunjukkan kekurangan gizi akut akibat asupan tidak mencukupi atau penyakit infeksi "
        "baru-baru ini, diukur dari berat badan yang rendah terhadap tinggi badan (BB/TB)."
    ),
    "overweight": (
        "**Overweight** (gizi lebih) adalah kondisi ketika berat badan anak melebihi standar terhadap tinggi badannya (BB/TB). "
        "Indikator ini membantu melihat beban ganda masalah gizi di suatu wilayah."
    ),
}


class BaseSobatPantau(ABC):
    """Antarmuka dasar asisten agar backend template mudah diganti ke model bahasa via API."""

    @abstractmethod
    def reply(self, user_query: str, df_all: pd.DataFrame, df_filtered: pd.DataFrame) -> str:
        """Menghasilkan jawaban berbasis data dashboard."""


class TemplateSobatPantau(BaseSobatPantau):
    """Implementasi asisten berbasis kata kunci dan template dari data aktual."""

    def _extract_year(self, text: str, available_years: List[int]) -> Optional[int]:
        matches = re.findall(r"\b(20\d{2})\b", text)
        for m in matches:
            yr = int(m)
            if yr in available_years:
                return yr
        return None

    def _extract_unknown_year(self, text: str, available_years: List[int]) -> Optional[int]:
        matches = re.findall(r"\b(19\d{2}|20\d{2})\b", text)
        for m in matches:
            yr = int(m)
            if yr not in available_years:
                return yr
        return None

    def _extract_province(self, text: str, provinces: List[str]) -> Optional[str]:
        low = text.lower()
        # Urutkan terpanjang lebih dahulu agar 'Sumatera Utara' cocok sebelum 'Sumatera'
        for prov in sorted(provinces, key=len, reverse=True):
            if prov.lower() in low:
                return prov
        # Alias umum
        aliases = {
            "jogja": "DI Yogyakarta",
            "yogyakarta": "DI Yogyakarta",
            "jakarta": "DKI Jakarta",
            "babel": "Kepulauan Bangka Belitung",
            "kepri": "Kepulauan Riau",
            "ntb": "Nusa Tenggara Barat",
            "sumut": "Sumatera Utara",
            "sumbar": "Sumatera Barat",
            "sumsel": "Sumatera Selatan",
            "jabar": "Jawa Barat",
            "jateng": "Jawa Tengah",
            "jatim": "Jawa Timur",
            "sulsel": "Sulawesi Selatan",
            "kaltim": "Kalimantan Timur",
            "kalsel": "Kalimantan Selatan",
            "kalteng": "Kalimantan Tengah",
            "kaltara": "Kalimantan Utara",
        }
        for alias, target in aliases.items():
            if re.search(rf"\b{alias}\b", low) and target in provinces:
                return target
        return None

    def _extract_kabupaten(self, text: str, kab_list: List[str]) -> Optional[str]:
        low = text.lower()
        for kab in sorted(kab_list, key=len, reverse=True):
            if len(kab) >= 4 and kab.lower() in low:
                return kab
        return None

    def reply(self, user_query: str, df_all: pd.DataFrame, df_filtered: pd.DataFrame) -> str:
        q = user_query.strip()
        if not q:
            return CHATBOT_GREETING

        low = q.lower()
        years_all = sorted(df_all["tahun"].unique().tolist())
        provs_all = sorted(df_all["provinsi"].unique().tolist())
        kabs_all = sorted(df_all["kabupaten_kota"].unique().tolist())

        # 0. Cek pertanyaan di luar cakupan data (NTT, Kalimantan Barat, tahun tidak ada)
        if any(term in low for term in ["ntt", "nusa tenggara timur", "kalimantan barat", "kalbar"]):
            return (
                "Data untuk **Nusa Tenggara Timur (NTT)** dan **Kalimantan Barat** tidak tersedia di dalam dataset "
                "`data_stunting_final.xlsx` (dataset hanya mencakup 32 provinsi). Sesuai aturan data, tidak ada angka "
                "yang ditambahkan atau dikarang."
            )

        unknown_yr = self._extract_unknown_year(low, years_all)
        if unknown_yr is not None:
            return (
                f"Data untuk tahun **{unknown_yr}** tidak tersedia. Dataset PantauBalita hanya mencakup rentang tahun "
                f"**{min(years_all)}–{max(years_all)}**."
            )

        # 1. Definisi indikator (stunting, underweight, wasting, severe wasting, overweight)
        if any(w in low for w in ["apa itu", "definisi", "arti dari", "pengertian", "maksud"]):
            if "severe wasting" in low or "severe_wasting" in low or "gizi buruk" in low:
                return INDICATOR_DEFINITIONS["severe wasting"]
            if "wasting" in low:
                return INDICATOR_DEFINITIONS["wasting"]
            if "underweight" in low:
                return INDICATOR_DEFINITIONS["underweight"]
            if "overweight" in low:
                return INDICATOR_DEFINITIONS["overweight"]
            if "stunting" in low:
                return INDICATOR_DEFINITIONS["stunting"]

        # Jika user mengetik nama indikator saja secara singkat
        for key_ind in ["severe wasting", "severe_wasting", "underweight", "wasting", "overweight"]:
            if low in {key_ind, f"definisi {key_ind}", f"arti {key_ind}"}:
                return INDICATOR_DEFINITIONS[key_ind.replace("_", " ")]

        # 2. Perbandingan akurasi / performa kedua model klasifikasi
        if any(
            w in low
            for w in ["akurasi", "model", "decision tree", "naive bayes", "klasifikasi", "f1", "macro", "perbandingan model"]
        ):
            clf_res = run_classification_models(df_all)
            dt_m = clf_res["dt_metrics"]
            nb_m = clf_res["nb_metrics"]
            return (
                "Perbandingan dua model klasifikasi pada data uji **2023–2025** (dilatih pada 2013–2022, tanpa kolom `stunting`):\n"
                f"- **Decision Tree (max_depth=5):** Akurasi **{format_pct_val(dt_m['accuracy'] * 100)}**, "
                f"Macro-F1 **{format_pct_val(dt_m['macro_f1'] * 100)}**, Macro-Presisi {format_pct_val(dt_m['macro_precision'] * 100)}, "
                f"Macro-Recall {format_pct_val(dt_m['macro_recall'] * 100)}.\n"
                f"- **Naive Bayes (GaussianNB):** Akurasi **{format_pct_val(nb_m['accuracy'] * 100)}**, "
                f"Macro-F1 **{format_pct_val(nb_m['macro_f1'] * 100)}**, Macro-Presisi {format_pct_val(nb_m['macro_precision'] * 100)}, "
                f"Macro-Recall {format_pct_val(nb_m['macro_recall'] * 100)}.\n"
                "Decision Tree lebih unggul di akurasi dan Macro-F1, yang penting karena proporsi kelas `Rendah` hanya sekitar 4%."
            )

        # 3. Indikator paling berpengaruh (feature importance)
        if any(w in low for w in ["berpengaruh", "penting", "dominan", "fitur", "feature importance", "faktor"]):
            clf_res = run_classification_models(df_all)
            fi = clf_res["feature_importance"]
            lines = [
                f"- **{row['Fitur']}**: {format_pct_val(float(row['Importance']) * 100)}"
                for _, row in fi.iterrows()
            ]
            corr_uw = float(df_all["stunting"].corr(df_all["underweight"]))
            return (
                "Berdasarkan *feature importance* model Decision Tree (dari 4 fitur input selain `stunting`), "
                "urutan pengaruhnya adalah:\n" + "\n".join(lines) + "\n"
                f"Secara korelasi linear pada seluruh data, `underweight` juga memiliki hubungan terkuat dengan `stunting` (r = {corr_uw:.2f})."
            )

        # 4. Arti tiap cluster (K-Means)
        if any(w in low for w in ["cluster", "klaster", "kelompok", "k-means", "kmeans", "elbow", "silhouette"]):
            km_res = run_kmeans_sweep(df_all)
            best_k = km_res["best_k"]
            k_match = re.search(r"\bk\s*=?\s*([2-6])\b", low)
            k_use = int(k_match.group(1)) if k_match else best_k
            sil_val = float(km_res["sweep_df"].loc[km_res["sweep_df"]["k"] == k_use, "silhouette"].iloc[0])
            profile, _ = build_cluster_profile(df_all, km_res["models"][k_use]["labels"])
            lines = []
            for _, row in profile.iterrows():
                lines.append(
                    f"- **{row['nama_cluster']}** ({int(row['jumlah_baris']):,} baris): rata-rata Underweight "
                    f"{format_pct_val(row['underweight_pct'])}, Wasting {format_pct_val(row['wasting_pct'])}, "
                    f"Severe Wasting {format_pct_val(row['severe_wasting_pct'])}, Overweight {format_pct_val(row['overweight_pct'])}. "
                    f"*(Interpretasi saja: rata-rata Stunting {format_pct_val(row['stunting_pct_interpretasi'])}, "
                    f"kategori dominan {row['kategori_dominan']})*."
                )
            return (
                f"Untuk **K-Means (k = {k_use})** (skor Silhouette = {sil_val:.3f}; pilihan optimal otomatis adalah k = {best_k}), "
                "berikut profil tiap cluster dari 4 fitur input:\n" + "\n".join(lines)
            )

        # 5. Jumlah wilayah per kategori kerawanan (pastikan bukan pertanyaan tertinggi/terendah)
        is_extremum_query = any(
            w in low for w in ["tertinggi", "terendah", "paling tinggi", "paling rendah", "terbesar", "terkecil", "peringkat"]
        )
        if not is_extremum_query and any(
            w in low for w in ["jumlah wilayah", "berapa wilayah", "kategori", "komposisi", "rendah", "sedang", "sangat tinggi"]
        ):
            yr = self._extract_year(low, years_all)
            if yr is not None:
                sub = df_all[df_all["tahun"] == yr]
                scope = f"pada tahun **{yr}**"
            else:
                latest_yr = int(df_filtered["tahun"].max())
                sub = df_filtered[df_filtered["tahun"] == latest_yr]
                scope = f"pada tahun **{latest_yr}** (cakupan filter aktif)"
            counts = sub["label_stunting"].value_counts().reindex(CATEGORY_ORDER, fill_value=0)
            total = int(counts.sum())
            parts = [
                f"- **{cat}**: {int(counts[cat])} wilayah ({format_pct_val(counts[cat] / total * 100 if total else 0)})"
                for cat in CATEGORY_ORDER
            ]
            return f"Jumlah kabupaten/kota per kategori kerawanan {scope} (total {total} wilayah):\n" + "\n".join(parts)

        # 6. Tren suatu provinsi (atau kabupaten/nasional)
        prov_match = self._extract_province(low, provs_all)
        if any(w in low for w in ["tren", "perkembangan", "perubahan", "dari tahun"]) or (
            prov_match is not None and not any(w in low for w in ["tertinggi", "terendah", "paling tinggi", "paling rendah"])
        ):
            if prov_match is not None:
                sub_p = df_all[df_all["provinsi"] == prov_match].groupby("tahun")["stunting_pct"].mean().sort_index()
                y0, v0 = int(sub_p.index[0]), float(sub_p.iloc[0])
                y1, v1 = int(sub_p.index[-1]), float(sub_p.iloc[-1])
                peak_y, peak_v = int(sub_p.idxmax()), float(sub_p.max())
                low_y, low_v = int(sub_p.idxmin()), float(sub_p.min())
                diff = v1 - v0
                arah = "turun" if diff < 0 else ("naik" if diff > 0 else "stabil")
                return (
                    f"Tren rata-rata stunting di **Provinsi {prov_match}** ({y0}–{y1}): {arah} sebesar "
                    f"{abs(diff):.1f} poin persentase (dari {format_pct_val(v0)} pada {y0} menjadi {format_pct_val(v1)} pada {y1}). "
                    f"Rata-rata tertinggi tercatat pada {peak_y} ({format_pct_val(peak_v)}) dan terendah pada {low_y} ({format_pct_val(low_v)}). "
                    "*(Catatan: sebagian wilayah memiliki nilai identik antar tahun sehingga tren perlu dibaca hati-hati).*"
                ).replace(".", ",", 1)
            else:
                sub_n = df_filtered.groupby("tahun")["stunting_pct"].mean().sort_index()
                y0, v0 = int(sub_n.index[0]), float(sub_n.iloc[0])
                y1, v1 = int(sub_n.index[-1]), float(sub_n.iloc[-1])
                diff = v1 - v0
                arah = "turun" if diff < 0 else ("naik" if diff > 0 else "stabil")
                return (
                    f"Tren rata-rata stunting pada cakupan filter aktif ({y0}–{y1}): {arah} sebesar {abs(diff):.1f} poin persentase, "
                    f"dari {format_pct_val(v0)} pada {y0} menjadi {format_pct_val(v1)} pada {y1}."
                ).replace(".", ",", 1)

        # 7. Provinsi atau kabupaten/kota tertinggi / terendah pada tahun tertentu
        if any(w in low for w in ["tertinggi", "terendah", "paling tinggi", "paling rendah", "terbesar", "terkecil", "peringkat"]):
            yr = self._extract_year(low, years_all)
            if yr is not None:
                sub_y = df_all[df_all["tahun"] == yr]
                yr_label = f"tahun **{yr}**"
            else:
                latest_yr = int(df_filtered["tahun"].max())
                sub_y = df_filtered[df_filtered["tahun"] == latest_yr]
                yr_label = f"tahun **{latest_yr}** (filter aktif)"

            if prov_match is not None:
                sub_y = sub_y[sub_y["provinsi"] == prov_match]
                yr_label += f" di Provinsi **{prov_match}**"

            want_kab = any(w in low for w in ["kabupaten", "kota", "kab", "wilayah", "daerah"]) and "provinsi" not in low
            if prov_match is not None:
                want_kab = True

            want_low = any(w in low for w in ["terendah", "paling rendah", "terkecil", "terbaik"])
            want_high = any(w in low for w in ["tertinggi", "paling tinggi", "terbesar", "terburuk"])
            if not want_low and not want_high:
                want_high = want_low = True

            if want_kab:
                s_kab = sub_y.sort_values("stunting_pct", ascending=False)
                hi = s_kab.iloc[0]
                lo = s_kab.iloc[-1]
                if want_high and not want_low:
                    return (
                        f"Pada {yr_label}, kabupaten/kota dengan stunting tertinggi adalah **{hi['kabupaten_kota']}** "
                        f"({hi['provinsi']}) sebesar **{format_pct_val(hi['stunting_pct'])}** (kategori {hi['label_stunting']})."
                    )
                if want_low and not want_high:
                    return (
                        f"Pada {yr_label}, kabupaten/kota dengan stunting terendah adalah **{lo['kabupaten_kota']}** "
                        f"({lo['provinsi']}) sebesar **{format_pct_val(lo['stunting_pct'])}** (kategori {lo['label_stunting']})."
                    )
                return (
                    f"Pada {yr_label}, kabupaten/kota tertinggi adalah **{hi['kabupaten_kota']}** ({hi['provinsi']}, "
                    f"**{format_pct_val(hi['stunting_pct'])}**), sedangkan terendah adalah **{lo['kabupaten_kota']}** "
                    f"({lo['provinsi']}, **{format_pct_val(lo['stunting_pct'])}**)."
                )
            else:
                s_prov = sub_y.groupby("provinsi")["stunting_pct"].mean().sort_values(ascending=False)
                hi_p, hi_v = s_prov.index[0], float(s_prov.iloc[0])
                lo_p, lo_v = s_prov.index[-1], float(s_prov.iloc[-1])
                if want_high and not want_low:
                    return f"Pada {yr_label}, provinsi dengan rata-rata stunting tertinggi adalah **{hi_p}** sebesar **{format_pct_val(hi_v)}**."
                if want_low and not want_high:
                    return f"Pada {yr_label}, provinsi dengan rata-rata stunting terendah adalah **{lo_p}** sebesar **{format_pct_val(lo_v)}**."
                return (
                    f"Pada {yr_label}, provinsi tertinggi adalah **{hi_p}** (**{format_pct_val(hi_v)}**), "
                    f"sedangkan terendah adalah **{lo_p}** (**{format_pct_val(lo_v)}**)."
                )

        # 8. Cek jika menyebut nama kabupaten/kota secara spesifik
        kab_match = self._extract_kabupaten(low, kabs_all)
        if kab_match is not None:
            yr = self._extract_year(low, years_all) or max(years_all)
            row = df_all[(df_all["kabupaten_kota"] == kab_match) & (df_all["tahun"] == yr)]
            if not row.empty:
                r = row.iloc[0]
                return (
                    f"Data **{r['kabupaten_kota']}** ({r['provinsi']}) tahun **{yr}**: "
                    f"Stunting **{format_pct_val(r['stunting_pct'])}** ({r['label_stunting']}), "
                    f"Underweight {format_pct_val(r['underweight_pct'])}, "
                    f"Wasting {format_pct_val(r['wasting_pct'])}, "
                    f"Severe Wasting {format_pct_val(r['severe_wasting_pct'])}, "
                    f"Overweight {format_pct_val(r['overweight_pct'])}."
                )

        # 9. Ringkasan cakupan / stunting definisi umum jika menyebut "stunting" saja
        if "stunting" in low and len(low.split()) <= 3:
            return INDICATOR_DEFINITIONS["stunting"]

        # 10. Di luar cakupan / tidak ditemukan kecocokan
        return (
            "Maaf, pertanyaan tersebut belum dapat dijawab dari data atau topik yang tersedia di dashboard ini. "
            "Saya dapat menjawab seputar: **provinsi/kabupaten tertinggi atau terendah pada tahun tertentu**, **tren provinsi**, "
            "**jumlah wilayah per kategori**, **arti tiap cluster K-Means**, **perbandingan akurasi Decision Tree vs Naive Bayes**, "
            "**indikator paling berpengaruh**, serta **definisi stunting, underweight, wasting, severe wasting, dan overweight**."
        )


def get_assistant() -> BaseSobatPantau:
    """Factory asisten; mudah ditukar ke implementasi API LLM di masa depan."""
    return TemplateSobatPantau()


def render_sobat_pantau_launcher(df_all: pd.DataFrame, df_filtered: pd.DataFrame) -> None:
    """Merender tombol ikon melayang Sobat Pantau di sudut kanan bawah yang membuka dialog obrolan."""
    if "sobat_history" not in st.session_state:
        st.session_state["sobat_history"] = [
            {"role": "assistant", "content": CHATBOT_GREETING}
        ]

    assistant = get_assistant()

    @st.dialog(f"💬 {CHATBOT_TITLE}", width="large")
    def _sobat_dialog() -> None:
        st.caption(f"ℹ️ {CHATBOT_DISCLAIMER}")

        @st.fragment
        def _chat_body() -> None:
            quick_cols = st.columns(4)
            sample_prompts = [
                "Provinsi tertinggi 2024?",
                "Tren Jawa Barat",
                "Perbandingan akurasi model",
                "Arti tiap cluster",
            ]
            for q_col, sp in zip(quick_cols, sample_prompts):
                if q_col.button(sp, key=f"quick_chat_{sp}", width="stretch"):
                    st.session_state["sobat_history"].append({"role": "user", "content": sp})
                    ans = assistant.reply(sp, df_all, df_filtered)
                    st.session_state["sobat_history"].append({"role": "assistant", "content": ans})
                    st.rerun(scope="fragment")

            chat_box = st.container(height=340, border=True)
            with chat_box:
                for msg in st.session_state["sobat_history"]:
                    with st.chat_message(msg["role"]):
                        st.markdown(msg["content"])

            user_msg = st.chat_input(
                "Tulis pertanyaan, misal: Kabupaten terendah tahun 2025?",
                key="sobat_dialog_input",
            )
            if user_msg and user_msg.strip():
                st.session_state["sobat_history"].append({"role": "user", "content": user_msg.strip()})
                reply_text = assistant.reply(user_msg.strip(), df_all, df_filtered)
                st.session_state["sobat_history"].append({"role": "assistant", "content": reply_text})
                st.rerun(scope="fragment")

        _chat_body()

    # Tombol pil melayang AI Sobat Pantau di sudut kanan bawah (distyling via .st-key-sobat_fab di ui_theme.py)
    with st.container(key="sobat_fab"):
        if st.button("🤖 AI Sobat Pantau", key="btn_open_sobat", help=f"{CHATBOT_TITLE} — Klik untuk membuka obrolan"):
            _sobat_dialog()

