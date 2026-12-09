import ast
import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 1. Membaca dataset mentah
print("Membaca dataset...")
df = pd.read_csv("data/tmdb_5000_movies.csv")

# 2. Memilih kolom yang dibutuhkan saja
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
df = df[kolom_dipakai]

# 3. Menghapus data kosong dan judul duplikat
df = df.dropna(subset=["overview", "genres"])
df = df.drop_duplicates(subset=["title"])
df["release_date"] = df["release_date"].fillna("Tidak diketahui")
df["keywords"] = df["keywords"].fillna("[]")

# 4. Mempersempit cakupan: ambil 2.000 film terpopuler & reset indeks
df = df.sort_values(by="popularity", ascending=False).head(2000)
df = df.reset_index(drop=True)

# 5. Fungsi mengekstrak nama dari format JSON dataset TMDB
def ekstrak_nama(teks_json):
    try:
        daftar = ast.literal_eval(teks_json)
        return [item["name"] for item in daftar]
    except (ValueError, SyntaxError):
        return []

df["genre_list"] = df["genres"].apply(ekstrak_nama)
df["keyword_list"] = df["keywords"].apply(ekstrak_nama)

# Simpan format genre yang rapi untuk ditampilkan di web (contoh: "Action, Drama")
df["genres_display"] = df["genre_list"].apply(
    lambda x: ", ".join(x) if x else "Umum"
)

# 6. Menggabungkan fitur teks (Genre + Keywords + Sinopsis) menjadi kolom 'tags'
df["tags"] = (
    df["genre_list"].apply(lambda x: " ".join(x))
    + " "
    + df["keyword_list"].apply(lambda x: " ".join(x))
    + " "
    + df["overview"]
).str.lower()

# 7. Ekstraksi Fitur dengan TF-IDF
print("Menghitung matriks TF-IDF...")
tfidf = TfidfVectorizer(max_features=5000, stop_words="english")
tfidf_matrix = tfidf.fit_transform(df["tags"])

# 8. Menghitung Cosine Similarity (gunakan float32 agar ukuran file hemat)
print("Menghitung Cosine Similarity...")
similarity = cosine_similarity(tfidf_matrix).astype("float32")

# 9. Menyimpan hasil bersih ke folder artifacts/
os.makedirs("artifacts", exist_ok=True)
df_final = df[
    ["id", "title", "genres_display", "overview", "release_date", "vote_average"]
]

with open("artifacts/movies_clean.pkl", "wb") as f:
    pickle.dump(df_final, f)

with open("artifacts/cosine_sim.pkl", "wb") as f:
    pickle.dump(similarity, f)

print(f"Selesai! Total {len(df_final)} film berhasil diproses dan disimpan di folder artifacts/.")

# 10. Uji coba cepat di terminal
contoh_judul = "The Dark Knight"
if contoh_judul in df_final["title"].values:
    idx = df_final[df_final["title"] == contoh_judul].index[0]
    skor = sorted(
        list(enumerate(similarity[idx])), key=lambda x: x[1], reverse=True
    )[1:6]
    print(f"\nUji Rekomendasi untuk '{contoh_judul}':")
    for i, nilai in skor:
        print(f"- {df_final.iloc[i]['title']} (Kemiripan: {nilai * 100:.1f}%)")