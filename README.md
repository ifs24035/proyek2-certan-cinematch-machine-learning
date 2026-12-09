---
title: CineMatch Movie Recommender
emoji: 🎬
colorFrom: yellow
colorTo: gray
sdk: gradio
app_file: app.py
pinned: false
---

# 🎬 CineMatch — Sistem Rekomendasi Film (Gradio)

**CineMatch** adalah aplikasi web sistem rekomendasi film berbasis *Machine Learning* dengan pendekatan **Content-Based Filtering** yang dibangun menggunakan arsitektur berorientasi objek (**Class Python `CineMatchAI`**) dan antarmuka **Gradio**.

## Fitur Utama & Alur Integrasi
1. **Input dari Dataset:** Memilih judul film dari katalog 2.000 film terpopuler *TMDB 5000 Movie Dataset*.
2. **Input Langsung (Teks Bebas):** Mengetikkan kata kunci genre, tema, atau sinopsis cerita (mendukung Bahasa Indonesia maupun Inggris).
3. **Inferensi AI (`model_ai.py`):** Pembobotan teks menggunakan **TF-IDF Vectorizer** (5.000 fitur kata) dan perhitungan kemiripan menggunakan **Cosine Similarity**.
4. **Transparansi & Terjemahan:** Menampilkan persentase skor kemiripan secara terbuka serta terjemahan sinopsis otomatis ke Bahasa Indonesia.

## Cara Menjalankan di Lokal (Windows CMD)
1. Aktifkan *virtual environment*:
   ```cmd
   venv\Scripts\activate.bat