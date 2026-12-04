# PantauBalita — Dashboard Visualisasi Data Stunting Balita

Dashboard interaktif berbasis **Python**, **Streamlit**, **Plotly**, dan **scikit-learn** untuk mata kuliah **Visualisasi Data**. Seluruh antarmuka menggunakan Bahasa Indonesia dan membaca langsung dataset `data_stunting_final.xlsx` (sheet `data`) tanpa mengubah data sumber.

## Fitur Utama
1. **Ringkasan Nasional:** Kartu KPI (dengan selisih terhadap tahun sebelumnya), Pie/Donut Chart komposisi kategori kerawanan, dan Bar Chart kabupaten/kota tertinggi & terendah.
2. **Tren Antar Tahun:** Grafik garis indikator gizi 2013–2025 (gabungan maupun per provinsi) dan Heatmap Provinsi × Tahun.
3. **Perbandingan Wilayah:** Bar Chart peringkat provinsi, Box Plot sebaran antar kabupaten/kota per provinsi, Top 10 tertinggi & terendah, tabel interaktif yang dapat dicari dan diurutkan, serta peta choropleth opsional jika `data/provinsi.geojson` tersedia.
4. **Hubungan Antar Indikator:** Histogram dengan kurva density (KDE) sebaran stunting, Heatmap korelasi lima indikator, dan Scatter Plot interaktif dua indikator.
5. **Pengelompokan & Klasifikasi:**
   - **K-Means:** Kurva Elbow & Silhouette (`k = 2..6`), proyeksi PCA 2D, jumlah pengamatan per cluster, Radar Chart profil cluster, serta tabel anggota cluster.
   - **Klasifikasi:** Perbandingan Decision Tree (`max_depth=5`) dan Gaussian Naive Bayes (latih 2013–2022, uji 2023–2025) tanpa kolom `stunting` sebagai fitur untuk mencegah kebocoran label, lengkap dengan metrik per kelas, Macro-F1, Confusion Matrix, Feature Importance, dan diagram pohon keputusan.
6. **Tentang & Batasan Data:** Cakupan data, catatan nilai identik antar tahun, provinsi yang tidak tersedia (NTT & Kalimantan Barat), anomali `severe_wasting > wasting`, serta landasan pemilihan jenis grafik.
7. **Sobat Pantau:** Asisten penjelas data berbasis template dan kata kunci (tanpa API key) serta tombol **"Jelaskan grafik ini"** di setiap grafik utama.

## Cara Menjalankan
1. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan aplikasi:
   ```bash
   streamlit run app.py
   ```
   *(Jika perintah `streamlit` belum dikenali di PATH, gunakan: `python -m streamlit run app.py`)*

## Struktur Proyek
- `app.py` — Aplikasi utama dan filter sidebar global.
- `data_stunting_final.xlsx` — Sumber data (sheet `data`, tidak dimodifikasi).
- `src/data_loader.py` — Pemuatan data, palet warna WHO, dan audit kualitas data.
- `src/charts.py` — Utilitas tata letak grafik Plotly dan komponen cerita data.
- `src/ml_models.py` — Pipeline K-Means, PCA, Decision Tree, dan Naive Bayes.
- `src/chatbot.py` — Modul asisten penjelas data **Sobat Pantau**.
- `src/pages/` — Modul masing-masing halaman (Halaman 1–6).
