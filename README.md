# 🎬 CineMatch — Sistem Rekomendasi Film

**CineMatch** adalah aplikasi web sistem rekomendasi film berbasis *Machine Learning* yang menggunakan pendekatan **Content-Based Filtering** untuk menyarankan film baru berdasarkan kemiripan atribut konten (genre, kata kunci, dan sinopsis).

## Metode & Algoritma
1. **Text Preprocessing:** Pembersihan metadata film (parsing JSON *genres* & *keywords*, penggabungan teks, *lowercasing*, dan penghapusan *English stopwords*).
2. **TF-IDF Vectorizer:** Mengubah deskripsi teks setiap film menjadi vektor numerik berbobot (maksimal 5.000 fitur kata).
3. **Cosine Similarity:** Menghitung tingkat kemiripan antarvektor film pada rentang nilai 0 hingga 1.

## Struktur Proyek
```text
cinematch-project/
├── data/
│   └── tmdb_5000_movies.csv      # Dataset sumber dari Kaggle
├── artifacts/
│   ├── movies_clean.pkl          # Dataset 2.000 film terpopuler yang telah dibersihkan
│   └── cosine_sim.pkl            # Matriks kemiripan antarfilm (float32)
├── build_model.py                # Skrip preprocessing & pembuatan model
├── app.py                        # Aplikasi antarmuka web Streamlit
├── requirements.txt              # Daftar dependensi Python
└── README.md                     # Dokumentasi proyek