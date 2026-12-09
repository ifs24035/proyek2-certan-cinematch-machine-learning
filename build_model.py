from model_ai import CineMatchAI


def main():
    print("1. Inisialisasi kelas CineMatchAI...")
    ai_model = CineMatchAI(max_movies=2000, max_features=5000)

    print("2. Melakukan preprocessing dataset & training TF-IDF + Cosine Similarity...")
    ai_model.preprocessing_dan_latih("data/tmdb_5000_movies.csv")

    print("3. Menyimpan seluruh artefak model ke folder artifacts/...")
    ai_model.simpan_artefak("artifacts")
    print(f"Selesai! Total {len(ai_model.movies)} film berhasil diproses.\n")

    # Uji coba mode 1: Input dari Dataset
    hasil_ds = ai_model.rekomendasi_dari_dataset(
        "The Dark Knight", top_n=3, terjemahkan=False
    )
    print("Uji Mode 1 (Input Dataset - 'The Dark Knight'):")
    for item in hasil_ds["rekomendasi"]:
        print(f"- {item['title']} ({item['skor_persen']}% mirip)")

    # Uji coba mode 2: Input Teks Bebas
    hasil_teks = ai_model.rekomendasi_dari_teks(
        "space exploration wormhole astronaut", top_n=3, terjemahkan=False
    )
    print("\nUji Mode 2 (Input Teks Bebas - 'space exploration wormhole astronaut'):")
    for item in hasil_teks["rekomendasi"]:
        print(f"- {item['title']} ({item['skor_persen']}% mirip)")


if __name__ == "__main__":
    main()