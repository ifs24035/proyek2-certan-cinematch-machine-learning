# 🎬 CineMatch — Sistem Rekomendasi Film

## 👥 Identitas Kelompok

| NIM | Nama Anggota |
|---|---|
| 11S24035 | Immanuel Parasian Lumbantobing |
| 11S24013 | Rivaldi Adrian Siahaan |
| 11S24045 | Thimoty Geraldino Sianipar |

---

**CineMatch** adalah aplikasi web sistem rekomendasi film berbasis *Machine Learning* dengan pendekatan **Content-Based Filtering**. Proyek ini dikembangkan menggunakan bahasa pemrograman **Python** dengan arsitektur berorientasi objek (**Class `CineMatchAI`**) dan antarmuka interaktif **Gradio** untuk memenuhi tugas **Proyek II — 10S3001 Kecerdasan Buatan (S1 Informatika, Institut Teknologi Del)**.

---

## ✨ Fitur Utama

1. **Input dari Dataset (Pilih Film):**
   * Memilih atau mencari judul dari katalog **2.000 film terpopuler** (*TMDB 5000 Movie Dataset*).
   * **Pratinjau Sinopsis Otomatis:** Detail genre, rating TMDB, dan sinopsis film langsung tampil otomatis begitu judul dipilih sebelum tombol pencarian ditekan.
2. **Input Langsung (Kata Kunci / Cerita Bebas):**
   * Mendukung pencarian film berdasarkan kata kunci genre, tema, maupun deskripsi alur cerita dalam **Bahasa Indonesia maupun Bahasa Inggris**.
   * Input teks otomatis diproses dan diproyeksikan ke dalam ruang vektor **TF-IDF** untuk dicocokkan dengan seluruh katalog film.
3. **Kontrol Jumlah Hasil (`−` / `+`) & Terjemahan Otomatis:**
   * Pengaturan jumlah rekomendasi (3–10 film) menggunakan tombol *stepper* **`−`** dan **`+`**.
   * Fitur terjemahan sinopsis otomatis ke **Bahasa Indonesia** dengan mekanisme *caching* internal serta *fallback* aman apabila perangkat sedang *offline*.
4. **Transparansi Model & Statistik Dataset:**
   * Menampilkan persentase **Skor Kemiripan (*Cosine Similarity*)** secara terbuka pada setiap kartu rekomendasi.
   * Menyediakan tab **Arsitektur & Info Dataset** yang memuat parameter model, grafik batang **Top 10 Genre Terbanyak**, serta alur kerja sistem.

---

## ⚙️ Alur Integrasi Sistem

Aplikasi ini menerapkan alur integrasi lima tahap sesuai spesifikasi Proyek II:

1. **Pengguna Memasukkan Data:** Memilih judul film dari dataset atau mengetikkan deskripsi cerita secara langsung.
2. **Gradio Menerima Input:** Komponen antarmuka (`gr.Dropdown` / `gr.Textbox`) menangkap input pengguna dan mengirimkannya ke fungsi *handler* Python.
3. **Fungsi Python Memproses Input:** Modul `app.py` meneruskan input ke metode inferensi pada objek kelas `CineMatchAI` (`model_ai.py`).
4. **Model AI Melakukan Inferensi:** Kelas `CineMatchAI` mengonversi teks menjadi vektor berbobot **TF-IDF** (5.000 fitur kata) dan menghitung kemiripan sudut vektor menggunakan **Cosine Similarity**.
5. **Gradio Menampilkan Hasil:** Rekomendasi diurutkan dari skor kemiripan tertinggi dan ditampilkan dalam bentuk kartu informasi beserta persentase kemiripannya.

---

## 📁 Struktur Proyek

```text
proyek2-certan-cinematch-machine-learning/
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
└── README.md                     # Dokumentasi panduan proyek
```

---

## 🚀 Cara Menjalankan & Menguji di Perangkat Lokal

### Prasyarat
* Python **3.11 atau lebih baru** (cek dengan `python --version`)
* Koneksi internet saat `pip install` dan untuk fitur terjemahan

### 1. Kloning Repositori & Masuk ke Direktori Proyek

Buka terminal (Command Prompt / PowerShell / Terminal VS Code), lalu jalankan:

```bash
git clone https://github.com/ifs24035/proyek2-certan-cinematch-machine-learning.git
cd proyek2-certan-cinematch-machine-learning
```

*(Apabila mengunduh dalam format `.zip`, ekstrak arsip terlebih dahulu lalu buka folder hasil ekstrak di terminal).*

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

* **macOS / Linux:**

  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Instal Pustaka yang Dibutuhkan

```bash
pip install -r requirements.txt
```

### 4. *(Opsional)* Bangun Ulang Artefak Model

Seluruh file model (`.pkl`) sudah tersedia di dalam folder `artifacts/` sehingga aplikasi dapat langsung dijalankan. Jalankan perintah berikut hanya jika ingin melatih ulang model dari dataset mentah `data/tmdb_5000_movies.csv`:

```bash
python build_model.py
```

### 5. Jalankan Aplikasi Web Gradio

```bash
python app.py
```

Setelah terminal menampilkan **`Running on local URL: http://127.0.0.1:7860`**, buka alamat **`http://127.0.0.1:7860`** di browser.

---

## 🧪 Panduan Singkat Skenario Pengujian

1. **Uji Mode Input Dataset (Tab 1):** Pilih salah satu judul film (misalnya *Interstellar* atau *The Dark Knight*), amati pratinjau sinopsis yang muncul otomatis, atur jumlah hasil dengan tombol **`−` / `+`**, lalu klik **✨ Cari Rekomendasi Film**.
2. **Uji Mode Input Langsung (Tab 2):** Ketikkan deskripsi cerita bebas (contoh: *"petualangan astronaut menjelajahi luar angkasa dan lubang hitam"*), lalu klik **🔍 Proses Input & Cari Film Mirip**.
3. **Uji Transparansi & Statistik (Tab 3):** Buka tab **📊 Arsitektur & Info Dataset** untuk melihat ringkasan katalog 2.000 film, grafik distribusi Top 10 Genre, serta alur kerja model AI.

---

## 🛡️ Etika Penggunaan AI & Batasan Sistem

* **Privasi Data:** Sistem tidak mengumpulkan akun, data pribadi, maupun riwayat tontonan pengguna. Seluruh pemrosesan hanya menggunakan metadata publik film.
* **Transparansi (*Explainability*):** Persentase skor kemiripan (*Cosine Similarity*) ditampilkan secara terbuka pada setiap hasil rekomendasi agar pengguna memahami dasar pemeringkatan sistem.
* **Mitigasi Bias & Batasan Dataset:** Menggunakan subset 2.000 film terpopuler dari dataset publik non-komersial *TMDB 5000 Movie Dataset* (Kaggle) yang didominasi film berbahasa Inggris sebagai media pembelajaran akademik.
* **Rujukan Etika:** *UNESCO Recommendation on the Ethics of Artificial Intelligence* (2021) dan *Surat Edaran Menkominfo RI No. 9 Tahun 2023 tentang Etika Kecerdasan Artifisial*.