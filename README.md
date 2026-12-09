# 🎬 CineMatch — Sistem Rekomendasi Film

**CineMatch** adalah aplikasi web sistem rekomendasi film berbasis *Machine Learning* dengan pendekatan **Content-Based Filtering**. Proyek ini dibangun menggunakan bahasa pemrograman **Python** dengan arsitektur berorientasi objek (**Class `CineMatchAI`**) dan antarmuka interaktif **Gradio** untuk mata kuliah **10S3001 - Kecerdasan Buatan**.

---

## ✨ Fitur Utama

1. **Input dari Dataset (Pilih Film):**
   * Memilih atau mencari judul dari katalog **2.000 film terpopuler** (*TMDB 5000 Movie Dataset*).
   * **Pratinjau Sinopsis Otomatis:** Detail genre, rating TMDB, dan sinopsis film langsung muncul begitu judul dipilih sebelum pencarian dijalankan.
2. **Input Langsung (Kata Kunci / Cerita Bebas):**
   * Mendukung pencarian film berdasarkan kata kunci genre, tema, maupun deskripsi alur cerita dalam **Bahasa Indonesia maupun Bahasa Inggris**.
   * Input teks otomatis diterjemahkan dan diproyeksikan ke dalam ruang vektor **TF-IDF** untuk dicocokkan dengan seluruh katalog film.
3. **Kontrol Jumlah Hasil (`−` / `+`) & Terjemahan Otomatis:**
   * Pengaturan jumlah rekomendasi (3–10 film) menggunakan tombol *stepper* **`−`** dan **`+`**.
   * Fitur terjemahan sinopsis otomatis ke **Bahasa Indonesia** dengan mekanisme *caching* dan *fallback* aman apabila koneksi internet terputus.
4. **Transparansi Model & Statistik Dataset:**
   * Menampilkan persentase **Skor Kemiripan (*Cosine Similarity*)** pada setiap kartu rekomendasi.
   * Menyediakan tab **Arsitektur & Info Dataset** yang memuat ringkasan parameter model, grafik batang **Top 10 Genre Terbanyak**, serta alur kerja sistem.

---

## ⚙️ Alur Integrasi Sistem

Aplikasi ini menerapkan alur integrasi lima tahap sesuai spesifikasi proyek:

1. **Pengguna Memasukkan Data:** Memilih judul film dari dataset atau mengetikkan deskripsi cerita secara langsung.
2. **Gradio Menerima Input:** Komponen antarmuka (`gr.Dropdown` / `gr.Textbox`) menangkap input pengguna dan mengirimkannya ke fungsi *handler* Python.
3. **Fungsi Python Memproses Input:** Modul `app.py` meneruskan input ke metode inferensi pada objek kelas `CineMatchAI` (`model_ai.py`).
4. **Model AI Melakukan Inferensi:** Kelas `CineMatchAI` mengonversi teks menjadi vektor berbobot **TF-IDF** (5.000 fitur kata) dan menghitung kemiripan sudut vektor menggunakan **Cosine Similarity**.
5. **Gradio Menampilkan Hasil:** Rekomendasi diurutkan dari skor kemiripan tertinggi dan ditampilkan dalam bentuk kartu informasi beserta persentase kemiripannya.

---

## 📁 Struktur Proyek

```text
cinematch-project/
├── artifacts/
│   ├── cosine_sim.pkl            # Matriks kemiripan antarfilm (2.000 x 2.000, float32)
│   ├── movies_clean.pkl          # Dataset 2.000 film terpopuler yang telah dibersihkan
│   ├── tfidf_matrix.pkl          # Matriks vektor TF-IDF seluruh katalog film
│   └── tfidf_vectorizer.pkl      # Model TfidfVectorizer terlatih (5.000 fitur kata)
├── data/
│   └── tmdb_5000_movies.csv      # Dataset sumber dari Kaggle (TMDB 5000 Movie Dataset)
├── model_ai.py                   # Class OOP Python (CineMatchAI) untuk preprocessing & inferensi
├── build_model.py                # Skrip pelatihan model & pembuatan artefak (.pkl)
├── app.py                        # Aplikasi antarmuka web utama berbasis Gradio
├── requirements.txt              # Daftar pustaka Python yang dibutuhkan
├── .gitignore                    # Daftar file/folder yang diabaikan Git (venv/, __pycache__/)
└── README.md                     # Dokumentasi proyek
```

---

## 🚀 Cara Menjalankan di Lokal

### 1. Kloning atau Ekstrak Proyek
Buka folder proyek di terminal (Command Prompt / PowerShell / VS Code Terminal).

### 2. Buat & Aktifkan Virtual Environment
* **Windows Command Prompt (`cmd`):**
  ```cmd
  python -m venv venv
  venv\Scripts\activate.bat
  ```
* **Windows PowerShell:**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```

### 3. Instal Dependensi
```cmd
pip install -r requirements.txt
```

### 4. *(Opsional)* Bangun Ulang Artefak Model
Artefak model sudah tersedia di dalam folder `artifacts/`. Jalankan perintah berikut hanya jika ingin melatih ulang model dari dataset mentah:
```cmd
python build_model.py
```

### 5. Jalankan Aplikasi Web Gradio
```cmd
python app.py
```
Buka browser dan akses alamat lokal **`http://127.0.0.1:7860`**.

---

## 🛡️ Etika Penggunaan AI & Batasan Sistem

* **Privasi Data:** Sistem tidak mengumpulkan akun, data pribadi, maupun riwayat tontonan pengguna. Seluruh pemrosesan hanya menggunakan metadata publik film.
* **Transparansi (*Explainability*):** Persentase skor kemiripan (*Cosine Similarity*) ditampilkan secara terbuka pada setiap hasil rekomendasi agar pengguna memahami dasar pemeringkatan sistem.
* **Mitigasi Bias & Batasan Dataset:** Menggunakan subset 2.000 film terpopuler dari dataset publik non-komersial *TMDB 5000 Movie Dataset* (Kaggle) yang didominasi film berbahasa Inggris sebagai media pembelajaran akademik.
* **Rujukan Etika:** *UNESCO Recommendation on the Ethics of Artificial Intelligence* (2021) dan *Surat Edaran Menkominfo RI No. 9 Tahun 2023 tentang Etika Kecerdasan Artifisial*.