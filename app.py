import html
import os
import pickle
import altair as alt
import requests
import streamlit as st
from deep_translator import GoogleTranslator

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="CineMatch — Sistem Rekomendasi Film",
    page_icon="🎬",
    layout="centered",
)

# ==========================================
# CUSTOM CSS (FONT, WARNA, & KARTU FILM)
# ==========================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #161F33 0%, #0F172A 60%, #1E1B18 100%);
        border: 1px solid rgba(245, 158, 11, 0.35);
        border-radius: 16px;
        padding: 26px 28px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(245, 158, 11, 0.15);
        color: #FBBF24;
        border: 1px solid rgba(245, 158, 11, 0.4);
        font-size: 0.75rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        letter-spacing: 0.5px;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        color: #F8FAFC;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }
    .hero-title span {
        color: #F59E0B;
    }
    .hero-subtitle {
        color: #94A3B8;
        font-size: 0.95rem;
        margin: 0;
    }

    /* Kartu Rekomendasi Film */
    .movie-card {
        background: #131A2A;
        border: 1px solid #232E47;
        border-left: 5px solid #F59E0B;
        border-radius: 14px;
        padding: 20px 22px;
        margin-bottom: 16px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .movie-card:hover {
        border-color: #F59E0B;
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
        margin-bottom: 10px;
    }
    .movie-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0;
    }
    .movie-year {
        color: #94A3B8;
        font-weight: 500;
        font-size: 1rem;
    }
    .match-badge {
        background: linear-gradient(135deg, #F59E0B, #D97706);
        color: #0B0F19;
        font-weight: 800;
        font-size: 0.85rem;
        padding: 6px 12px;
        border-radius: 10px;
        white-space: nowrap;
    }
    .meta-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
        margin-bottom: 12px;
    }
    .genre-pill {
        background: #1E293B;
        color: #CBD5E1;
        border: 1px solid #334155;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
    }
    .rating-pill {
        background: rgba(250, 204, 21, 0.12);
        color: #FDE047;
        border: 1px solid rgba(250, 204, 21, 0.3);
        font-size: 0.78rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
    }
    .movie-overview {
        color: #CBD5E1;
        font-size: 0.92rem;
        line-height: 1.65;
        margin: 0;
    }

    /* Kartu Statistik di Tab 2 */
    .stat-box {
        background: #131A2A;
        border: 1px solid #232E47;
        border-radius: 12px;
        padding: 16px 18px;
        text-align: center;
    }
    .stat-label {
        color: #94A3B8;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .stat-value {
        color: #F59E0B;
        font-size: 1.45rem;
        font-weight: 800;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# FUNGSI PEMUAT MODEL & PENERJEMAH
# ==========================================
@st.cache_resource
def muat_model():
    with open("artifacts/movies_clean.pkl", "rb") as f:
        movies = pickle.load(f)
    with open("artifacts/cosine_sim.pkl", "rb") as f:
        similarity = pickle.load(f)
    return movies, similarity


@st.cache_data(show_spinner=False)
def _request_terjemahan(teks: str) -> str:
    # Jalur 1: Endpoint publik ringan Google Translate (lebih cepat & stabil)
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": "en",
            "tl": "id",
            "dt": "t",
            "q": teks,
        }
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, params=params, headers=headers, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        hasil = "".join([bagian[0] for bagian in data[0] if bagian[0]])
        if hasil.strip():
            return hasil
    except Exception:
        pass

    # Jalur 2: Cadangan menggunakan deep-translator
    hasil_cadangan = GoogleTranslator(source="en", target="id").translate(teks)
    if not hasil_cadangan or not hasil_cadangan.strip():
        raise RuntimeError("Gagal menerjemahkan teks")
    return hasil_cadangan


def terjemahkan_sinopsis(teks: str) -> tuple[str, bool]:
    if not teks or not isinstance(teks, str):
        return teks, True
    try:
        # Jika gagal, exception dilempar agar @st.cache_data tidak menyimpan hasil gagal
        return _request_terjemahan(teks), True
    except Exception:
        return teks, False


# Cek ketersediaan file model
if not os.path.exists("artifacts/movies_clean.pkl") or not os.path.exists("artifacts/cosine_sim.pkl"):
    st.error("File model belum ditemukan. Jalankan 'python build_model.py' terlebih dahulu.")
    st.stop()

movies, similarity = muat_model()

# ==========================================
# HERO HEADER
# ==========================================
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-badge">CONTENT-BASED FILTERING • MACHINE LEARNING</div>
        <div class="hero-title">🎬 Cine<span>Match</span></div>
        <p class="hero-subtitle">
            Temukan rekomendasi film yang paling relevan berdasarkan kemiripan genre, kata kunci, dan alur cerita menggunakan algoritma TF-IDF & Cosine Similarity.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Membagi tampilan menjadi 2 Tab
tab_rekomendasi, tab_info = st.tabs(["🎬 Cari Rekomendasi", "📊 Info Dataset & Model"])

# ==========================================
# TAB 1: SISTEM REKOMENDASI UTAMA
# ==========================================
with tab_rekomendasi:
    col1, col2 = st.columns([3, 1])
    with col1:
        film_pilihan = st.selectbox(
            "Pilih atau ketik judul film favoritmu:",
            options=movies["title"].values,
        )
    with col2:
        jumlah_rekomendasi = st.slider(
            "Jumlah hasil:", min_value=3, max_value=10, value=5
        )

    aktif_terjemahan = st.toggle(
        "Terjemahkan sinopsis ke Bahasa Indonesia", value=True
    )

    # Detail film yang dipilih pengguna sebagai pembanding
    data_film_asal = movies[movies["title"] == film_pilihan].iloc[0]
    tahun_asal = str(data_film_asal["release_date"])[:4]

    if aktif_terjemahan:
        sinopsis_asal, berhasil_asal = terjemahkan_sinopsis(data_film_asal["overview"])
    else:
        sinopsis_asal, berhasil_asal = data_film_asal["overview"], True

    with st.expander(f"Detail Film Pilihan: {film_pilihan} ({tahun_asal})", expanded=True):
        st.markdown(
            f"**Genre:** {data_film_asal['genres_display']}  |  **Rating TMDB:** ⭐ {data_film_asal['vote_average']}/10"
        )
        st.write(sinopsis_asal)
        if aktif_terjemahan and not berhasil_asal:
            st.caption("⚠️ Koneksi ke layanan terjemahan sedang terganggu (menampilkan sinopsis asli).")

    # Tombol eksekusi rekomendasi
    if st.button("✨ Cari Rekomendasi Film", type="primary", use_container_width=True):
        idx = movies[movies["title"] == film_pilihan].index[0]
        daftar_skor = list(enumerate(similarity[idx]))

        # Urutkan dari skor tertinggi, lewati indeks 0 (film itu sendiri)
        skor_terurut = sorted(daftar_skor, key=lambda x: x[1], reverse=True)[
            1 : jumlah_rekomendasi + 1
        ]

        st.markdown(
            f"#### Top {jumlah_rekomendasi} Film Paling Mirip dengan *{html.escape(film_pilihan)}*"
        )

        gagal_terjemah_list = False

        with st.spinner("Menyiapkan daftar rekomendasi film..."):
            for peringkat, (i, skor) in enumerate(skor_terurut, start=1):
                film = movies.iloc[i]
                tahun = html.escape(str(film["release_date"])[:4])
                judul = html.escape(str(film["title"]))
                persentase = skor * 100

                if aktif_terjemahan:
                    teks_sinopsis, status_ok = terjemahkan_sinopsis(film["overview"])
                    if not status_ok:
                        gagal_terjemah_list = True
                else:
                    teks_sinopsis = film["overview"]

                sinopsis_aman = html.escape(str(teks_sinopsis))

                daftar_genre = [g.strip() for g in str(film["genres_display"]).split(",")]
                genre_html = "".join(
                    [f'<span class="genre-pill">{html.escape(g)}</span>' for g in daftar_genre]
                )

                st.markdown(
                    f"""
                    <div class="movie-card">
                        <div class="card-header">
                            <div class="movie-title">#{peringkat} {judul} <span class="movie-year">({tahun})</span></div>
                            <div class="match-badge">{persentase:.1f}% Mirip</div>
                        </div>
                        <div class="meta-row">
                            <span class="rating-pill">⭐ {film['vote_average']}/10</span>
                            {genre_html}
                        </div>
                        <p class="movie-overview">{sinopsis_aman}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        if aktif_terjemahan and gagal_terjemah_list:
            st.warning(
                "Sebagian sinopsis gagal diterjemahkan karena koneksi internet/jaringan memblokir akses ke layanan terjemahan."
            )

# ==========================================
# TAB 2: STATISTIK DATASET & TRANSPARANSI AI
# ==========================================
with tab_info:
    st.subheader("Ringkasan Model & Dataset")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""
            <div class="stat-box">
                <div class="stat-label">Total Katalog Film</div>
                <div class="stat-value">{len(movies):,} Film</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="stat-box">
                <div class="stat-label">Fitur Kata TF-IDF</div>
                <div class="stat-value">5.000 Kata</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            """
            <div class="stat-box">
                <div class="stat-label">Algoritma Kemiripan</div>
                <div class="stat-value">Cosine Sim.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.subheader("Top 10 Genre Terbanyak dalam Dataset")

    semua_genre = movies["genres_display"].str.split(", ").explode()
    semua_genre = semua_genre[semua_genre != "Umum"]
    top_10_df = (
        semua_genre.value_counts()
        .head(10)
        .rename_axis("Genre")
        .reset_index(name="Jumlah Film")
    )

    chart = (
        alt.Chart(top_10_df)
        .mark_bar(cornerRadiusEnd=6, color="#F59E0B")
        .encode(
            x=alt.X("Jumlah Film:Q", title="Jumlah Film"),
            y=alt.Y("Genre:N", sort="-x", title=None),
            tooltip=["Genre", "Jumlah Film"],
        )
        .properties(height=360)
        .configure_axis(labelColor="#CBD5E1", titleColor="#94A3B8", gridColor="#1E293B")
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)

    st.divider()
    st.subheader("Arsitektur & Etika Penggunaan AI")
    st.markdown(
        """
        * **Alur Algoritma:** Penggabungan teks (`Genre + Keywords + Sinopsis`) $\\rightarrow$ *Lowercasing & English Stopwords Removal* $\\rightarrow$ Pembobotan **TF-IDF** $\\rightarrow$ Perhitungan sudut vektor dengan **Cosine Similarity**.
        * **Privasi Data:** Sistem tidak mengumpulkan riwayat tontonan maupun data pribadi pengguna.
        * **Transparansi:** Setiap hasil rekomendasi menampilkan persentase skor kemiripan konten secara terbuka.
        * **Batasan Dataset:** Menggunakan subset 2.000 film terpopuler dari *TMDB 5000 Movie Dataset* (didominasi film berbahasa Inggris).
        """
    )