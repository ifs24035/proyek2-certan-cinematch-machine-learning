import ast
import os
import pickle
import pandas as pd
import requests
from deep_translator import GoogleTranslator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class CineMatchAI:
    """
    Kelas AI untuk Sistem Rekomendasi Film berbasis Content-Based Filtering
    menggunakan algoritma TF-IDF Vectorizer dan Cosine Similarity.
    """

    def __init__(self, max_movies: int = 2000, max_features: int = 5000):
        self.max_movies = max_movies
        self.max_features = max_features
        self.movies = None
        self.vectorizer = None
        self.tfidf_matrix = None
        self.similarity = None
        self._cache_terjemahan = {}

    @staticmethod
    def ekstrak_nama_json(teks_json: str) -> list:
        """Mengekstrak nilai 'name' dari kolom berformat JSON pada dataset TMDB."""
        try:
            daftar = ast.literal_eval(teks_json)
            return [item["name"] for item in daftar]
        except (ValueError, SyntaxError):
            return []

    def preprocessing_dan_latih(self, csv_path: str) -> None:
        """
        Tahap 1: Membaca dataset mentah, membersihkan data, melakukan pembobotan
        TF-IDF, serta menghitung matriks kemiripan Cosine Similarity.
        """
        df = pd.read_csv(csv_path)

        kolom_dipakai = [
            "id",
            "title",
            "genres",
            "overview",
            "keywords",
            "release_date",
            "vote_average",
            "popularity",
        ]
        df = df[kolom_dipakai].copy()

        # Hapus baris kosong pada overview/genres dan judul duplikat
        df = df.dropna(subset=["overview", "genres"])
        df = df.drop_duplicates(subset=["title"])
        df["release_date"] = df["release_date"].fillna("Tidak diketahui")
        df["keywords"] = df["keywords"].fillna("[]")

        # Ambil N film terpopuler dan reset indeks agar sinkron dengan matriks
        df = df.sort_values(by="popularity", ascending=False).head(self.max_movies)
        df = df.reset_index(drop=True)

        # Ekstrak genre dan kata kunci
        genre_list = df["genres"].apply(self.ekstrak_nama_json)
        keyword_list = df["keywords"].apply(self.ekstrak_nama_json)

        df["genres_display"] = genre_list.apply(
            lambda x: ", ".join(x) if x else "Umum"
        )

        # Gabungkan fitur teks (Genre + Keywords + Sinopsis)
        tags = (
            genre_list.apply(lambda x: " ".join(x))
            + " "
            + keyword_list.apply(lambda x: " ".join(x))
            + " "
            + df["overview"]
        ).str.lower()

        # Vektorisasi TF-IDF & perhitungan Cosine Similarity
        self.vectorizer = TfidfVectorizer(
            max_features=self.max_features, stop_words="english"
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(tags)
        self.similarity = cosine_similarity(self.tfidf_matrix).astype("float32")

        self.movies = df[
            ["id", "title", "genres_display", "overview", "release_date", "vote_average"]
        ].copy()

    def simpan_artefak(self, folder_artefak: str = "artifacts") -> None:
        """Menyimpan model dan dataset bersih ke dalam file pickle (.pkl)."""
        os.makedirs(folder_artefak, exist_ok=True)
        with open(os.path.join(folder_artefak, "movies_clean.pkl"), "wb") as f:
            pickle.dump(self.movies, f)
        with open(os.path.join(folder_artefak, "cosine_sim.pkl"), "wb") as f:
            pickle.dump(self.similarity, f)
        with open(os.path.join(folder_artefak, "tfidf_vectorizer.pkl"), "wb") as f:
            pickle.dump(self.vectorizer, f)
        with open(os.path.join(folder_artefak, "tfidf_matrix.pkl"), "wb") as f:
            pickle.dump(self.tfidf_matrix, f)

    def muat_artefak(self, folder_artefak: str = "artifacts") -> None:
        """Memuat model tersimpan untuk proses inferensi cepat."""
        path_movies = os.path.join(folder_artefak, "movies_clean.pkl")
        path_sim = os.path.join(folder_artefak, "cosine_sim.pkl")
        path_vec = os.path.join(folder_artefak, "tfidf_vectorizer.pkl")
        path_mat = os.path.join(folder_artefak, "tfidf_matrix.pkl")

        if not os.path.exists(path_movies) or not os.path.exists(path_sim):
            raise FileNotFoundError(
                "Artefak model belum ditemukan. Jalankan 'python build_model.py' terlebih dahulu."
            )

        with open(path_movies, "rb") as f:
            self.movies = pickle.load(f)
        with open(path_sim, "rb") as f:
            self.similarity = pickle.load(f)

        # Jika vectorizer belum disimpan sebelumnya, bangun otomatis dari data bersih
        if os.path.exists(path_vec) and os.path.exists(path_mat):
            with open(path_vec, "rb") as f:
                self.vectorizer = pickle.load(f)
            with open(path_mat, "rb") as f:
                self.tfidf_matrix = pickle.load(f)
        else:
            korpus = (
                self.movies["genres_display"].str.replace(",", "")
                + " "
                + self.movies["overview"]
            ).str.lower()
            self.vectorizer = TfidfVectorizer(
                max_features=self.max_features, stop_words="english"
            )
            self.tfidf_matrix = self.vectorizer.fit_transform(korpus)

    def terjemahkan_teks(
        self, teks: str, source: str = "en", target: str = "id"
    ) -> str:
        """Menerjemahkan teks dengan cache internal dan fallback aman jika offline."""
        if not teks or not isinstance(teks, str):
            return teks

        kunci_cache = (source, target, teks)
        if kunci_cache in self._cache_terjemahan:
            return self._cache_terjemahan[kunci_cache]

        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": source,
                "tl": target,
                "dt": "t",
                "q": teks,
            }
            resp = requests.get(
                url, params=params, headers={"User-Agent": "Mozilla/5.0"}, timeout=6
            )
            resp.raise_for_status()
            data = resp.json()
            hasil = "".join([bagian[0] for bagian in data[0] if bagian[0]])
            if hasil.strip():
                self._cache_terjemahan[kunci_cache] = hasil
                return hasil
        except Exception:
            pass

        try:
            hasil_cadangan = GoogleTranslator(source=source, target=target).translate(
                teks
            )
            if hasil_cadangan and hasil_cadangan.strip():
                self._cache_terjemahan[kunci_cache] = hasil_cadangan
                return hasil_cadangan
        except Exception:
            pass

        return teks

    def _format_hasil(self, pasangan_skor: list, terjemahkan: bool) -> list:
        """Mengubah pasangan (indeks, skor) menjadi daftar kamus informasi film."""
        hasil = []
        for peringkat, (idx, skor) in enumerate(pasangan_skor, start=1):
            film = self.movies.iloc[idx]
            sinopsis = (
                self.terjemahkan_teks(film["overview"], source="en", target="id")
                if terjemahkan
                else film["overview"]
            )
            hasil.append(
                {
                    "peringkat": peringkat,
                    "title": str(film["title"]),
                    "tahun": str(film["release_date"])[:4],
                    "genres": str(film["genres_display"]),
                    "rating": float(film["vote_average"]),
                    "skor_persen": round(float(skor) * 100, 1),
                    "overview": str(sinopsis),
                }
            )
        return hasil

    def rekomendasi_dari_dataset(
        self, judul_film: str, top_n: int = 5, terjemahkan: bool = True
    ) -> dict:
        """Inferensi rekomendasi berdasarkan judul film yang dipilih dari dataset."""
        if judul_film not in self.movies["title"].values:
            raise ValueError(f"Judul film '{judul_film}' tidak ditemukan dalam dataset.")

        idx = self.movies[self.movies["title"] == judul_film].index[0]
        film_asal = self.movies.iloc[idx]

        sinopsis_asal = (
            self.terjemahkan_teks(film_asal["overview"], source="en", target="id")
            if terjemahkan
            else film_asal["overview"]
        )

        # Urutkan skor kemiripan tertinggi dan lewati indeks 0 (film itu sendiri)
        daftar_skor = list(enumerate(self.similarity[idx]))
        skor_terurut = sorted(daftar_skor, key=lambda x: x[1], reverse=True)[
            1 : top_n + 1
        ]

        return {
            "film_asal": {
                "title": str(film_asal["title"]),
                "tahun": str(film_asal["release_date"])[:4],
                "genres": str(film_asal["genres_display"]),
                "rating": float(film_asal["vote_average"]),
                "overview": str(sinopsis_asal),
            },
            "rekomendasi": self._format_hasil(skor_terurut, terjemahkan),
        }

    def rekomendasi_dari_teks(
        self, teks_bebas: str, top_n: int = 5, terjemahkan: bool = True
    ) -> dict:
        """Inferensi rekomendasi berdasarkan input teks bebas / kata kunci langsung."""
        if not teks_bebas or not teks_bebas.strip():
            raise ValueError("Silakan masukkan kata kunci atau deskripsi cerita terlebih dahulu.")

        # Terjemahkan input ke bahasa Inggris agar cocok dengan kosakata TF-IDF dataset
        teks_english = self.terjemahkan_teks(
            teks_bebas.strip(), source="auto", target="en"
        )
        vektor_input = self.vectorizer.transform([teks_english.lower()])
        skor_kemiripan = cosine_similarity(vektor_input, self.tfidf_matrix).flatten()

        daftar_skor = list(enumerate(skor_kemiripan))
        skor_terurut = sorted(daftar_skor, key=lambda x: x[1], reverse=True)[:top_n]
        skor_tertinggi = skor_terurut[0][1] if skor_terurut else 0.0

        return {
            "teks_diproses": teks_english,
            "skor_tertinggi": round(float(skor_tertinggi) * 100, 1),
            "rekomendasi": self._format_hasil(skor_terurut, terjemahkan),
        }