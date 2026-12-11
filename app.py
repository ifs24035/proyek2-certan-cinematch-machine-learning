import html
import os
import gradio as gr
from model_ai import CineMatchAI

# =========================================================
# INISIALISASI KELAS AI & PEMUATAN ARTEFAK MODEL
# =========================================================
ai_engine = CineMatchAI()
ai_engine.muat_artefak("artifacts")
daftar_judul_film = sorted(ai_engine.movies["title"].tolist())
judul_default = "Interstellar" if "Interstellar" in daftar_judul_film else daftar_judul_film[0]

MIN_REKOMENDASI = 3
MAX_REKOMENDASI = 10
DEFAULT_REKOMENDASI = 5


def _render_angka_stepper(nilai: int) -> str:
    """Merender kotak tampilan angka jumlah rekomendasi di antara tombol - dan +."""
    return f"""
    <div class="not-prose" style="background:#0F172A !important; border:1px solid #475569 !important;
         border-radius:10px !important; height:42px !important; display:flex !important;
         align-items:center !important; justify-content:center !important;
         color:#FBBF24 !important; font-size:17px !important; font-weight:800 !important;
         user-select:none !important;">
        {int(nilai)}
    </div>
    """


def kurangi_jumlah(nilai_sekarang: int):
    nilai_baru = max(MIN_REKOMENDASI, int(nilai_sekarang) - 1)
    return nilai_baru, _render_angka_stepper(nilai_baru)


def tambah_jumlah(nilai_sekarang: int):
    nilai_baru = min(MAX_REKOMENDASI, int(nilai_sekarang) + 1)
    return nilai_baru, _render_angka_stepper(nilai_baru)


def _buat_kartu_film_pilihan(judul_film: str, terjemahkan: bool) -> str:
    """Merender kartu detail & sinopsis film pilihan dengan kontras tinggi."""
    if not judul_film or judul_film not in ai_engine.movies["title"].values:
        return ""

    film = ai_engine.movies[ai_engine.movies["title"] == judul_film].iloc[0]
    judul = html.escape(str(film["title"]))
    tahun = html.escape(str(film["release_date"])[:4])
    rating = float(film["vote_average"])

    teks_overview = (
        ai_engine.terjemahkan_teks(str(film["overview"]), source="en", target="id")
        if terjemahkan
        else str(film["overview"])
    )
    sinopsis = html.escape(teks_overview)

    genre_tags = "".join(
        [
            f"<span style='background:#1E293B !important; color:#F8FAFC !important; border:1px solid #475569 !important; "
            f"font-size:12.5px !important; font-weight:600 !important; padding:4px 12px !important; border-radius:999px !important; "
            f"display:inline-block !important;'>{html.escape(g.strip())}</span>"
            for g in str(film["genres_display"]).split(",")
        ]
    )

    return f"""
    <div class="not-prose" style="background:#151E32 !important; border:1px solid #334155 !important;
         border-left:5px solid #F59E0B !important; border-radius:14px !important; padding:20px 22px !important; margin:8px 0 12px 0 !important;">
        <div style="color:#FBBF24 !important; font-size:12px !important; font-weight:800 !important; letter-spacing:0.6px !important; margin-bottom:8px !important;">
            🎬 DETAIL & SINOPSIS FILM YANG DIPILIH
        </div>
        <div style="display:flex !important; justify-content:space-between !important; align-items:center !important; flex-wrap:wrap !important; gap:10px !important; margin-bottom:10px !important;">
            <span style="color:#FFFFFF !important; font-size:20px !important; font-weight:800 !important;">
                {judul} <span style="color:#CBD5E1 !important; font-weight:500 !important; font-size:16px !important;">({tahun})</span>
            </span>
            <span style="background:rgba(250, 204, 21, 0.18) !important; color:#FEF08A !important; border:1px solid rgba(250, 204, 21, 0.45) !important;
                         font-size:13px !important; font-weight:700 !important; padding:4px 12px !important; border-radius:999px !important;">
                ⭐ {rating}/10
            </span>
        </div>
        <div style="display:flex !important; flex-wrap:wrap !important; gap:8px !important; margin-bottom:12px !important;">
            {genre_tags}
        </div>
        <p style="color:#F1F5F9 !important; font-size:15px !important; line-height:1.7 !important; margin:0 !important;">
            {sinopsis}
        </p>
    </div>
    """


def _buat_daftar_kartu_rekomendasi(daftar_rekomendasi: list) -> str:
    """Merender daftar film hasil rekomendasi dalam bentuk kartu modern berkontras tinggi."""
    if not daftar_rekomendasi:
        return "<p style='color:#E2E8F0 !important; text-align:center !important;'>Tidak ada hasil rekomendasi ditemukan.</p>"

    kartu_list = []
    for item in daftar_rekomendasi:
        judul = html.escape(item["title"])
        tahun = html.escape(item["tahun"])
        sinopsis = html.escape(item["overview"])
        skor = item["skor_persen"]
        rating = item["rating"]

        genre_tags = "".join(
            [
                f"<span style='background:#1E293B !important; color:#F8FAFC !important; border:1px solid #475569 !important; "
                f"font-size:12.5px !important; font-weight:600 !important; padding:4px 12px !important; border-radius:999px !important; "
                f"display:inline-block !important;'>{html.escape(g.strip())}</span>"
                for g in item["genres"].split(",")
            ]
        )

        kartu_list.append(
            f"""
            <div class="not-prose" style="background:#151E32 !important; border:1px solid #334155 !important; border-left:5px solid #F59E0B !important;
                        border-radius:14px !important; padding:20px 22px !important; margin-bottom:14px !important; box-shadow:0 4px 14px rgba(0,0,0,0.3) !important;">
                <div style="display:flex !important; justify-content:space-between !important; align-items:flex-start !important; gap:12px !important; margin-bottom:10px !important;">
                    <div style="font-size:19px !important; font-weight:800 !important; color:#FFFFFF !important; line-height:1.35 !important;">
                        <span style="color:#FBBF24 !important; margin-right:4px !important;">#{item['peringkat']}</span> {judul}
                        <span style="color:#CBD5E1 !important; font-weight:500 !important; font-size:15.5px !important;">({tahun})</span>
                    </div>
                    <div style="background:linear-gradient(135deg,#FBBF24,#D97706) !important; color:#0B0F19 !important;
                                font-weight:800 !important; font-size:14px !important; padding:6px 14px !important; border-radius:8px !important; white-space:nowrap !important;">
                        {skor:.1f}% Mirip
                    </div>
                </div>
                <div style="display:flex !important; flex-wrap:wrap !important; gap:8px !important; align-items:center !important; margin-bottom:12px !important;">
                    <span style="background:rgba(250,204,21,0.18) !important; color:#FEF08A !important; border:1px solid rgba(250,204,21,0.45) !important;
                                 font-size:13px !important; font-weight:700 !important; padding:4px 12px !important; border-radius:999px !important;">
                        ⭐ {rating}/10
                    </span>
                    {genre_tags}
                </div>
                <p style="color:#F1F5F9 !important; font-size:15px !important; line-height:1.7 !important; margin:0 !important;">{sinopsis}</p>
            </div>
            """
        )
    return "".join(kartu_list)


def _buat_grafik_genre_html() -> str:
    """Membuat grafik batang horizontal Top 10 Genre dalam dataset."""
    semua_genre = ai_engine.movies["genres_display"].str.split(", ").explode()
    top_10 = semua_genre[semua_genre != "Umum"].value_counts().head(10)
    nilai_maks = int(top_10.max()) if not top_10.empty else 1

    baris_html = []
    for genre, jumlah in top_10.items():
        lebar_persen = (jumlah / nilai_maks) * 100
        baris_html.append(
            f"""
            <div style="display:flex !important; align-items:center !important; gap:14px !important; margin-bottom:12px !important;">
                <div style="width:140px !important; color:#F8FAFC !important; font-size:14px !important; font-weight:600 !important; text-align:right !important;">
                    {html.escape(str(genre))}
                </div>
                <div style="flex:1 !important; background:#0B0F19 !important; border:1px solid #334155 !important; border-radius:8px !important; height:24px !important; overflow:hidden !important;">
                    <div style="width:{lebar_persen:.1f}% !important; background:linear-gradient(90deg,#D97706,#FBBF24) !important;
                                height:100% !important; border-radius:6px !important;"></div>
                </div>
                <div style="width:80px !important; color:#FBBF24 !important; font-size:14px !important; font-weight:700 !important;">
                    {jumlah} film
                </div>
            </div>
            """
        )

    return f"""
    <div class="not-prose" style="background:#151E32 !important; border:1px solid #334155 !important; border-radius:14px !important; padding:22px 24px !important; margin-bottom:16px !important;">
        <h4 style="color:#FFFFFF !important; margin:0 0 18px 0 !important; font-size:18px !important; font-weight:700 !important;">
            📊 Top 10 Genre Terbanyak dalam Dataset (2.000 Film)
        </h4>
        {''.join(baris_html)}
    </div>
    """


# =========================================================
# FUNGSI HANDLER GRADIO -> PEMROSESAN PYTHON -> INFERENSI AI
# =========================================================
def update_preview_film(judul_film: str, terjemahkan: bool):
    """Dipanggil otomatis saat halaman dibuka, dropdown diganti, atau checkbox diubah."""
    return _buat_kartu_film_pilihan(judul_film, terjemahkan)


def proses_rekomendasi_dataset(judul_film: str, jumlah_hasil: int, terjemahkan: bool):
    if not judul_film:
        return "<p style='color:#FCA5A5 !important; font-weight:600 !important;'>Silakan pilih judul film terlebih dahulu.</p>"

    hasil = ai_engine.rekomendasi_dari_dataset(
        judul_film=judul_film, top_n=int(jumlah_hasil), terjemahkan=terjemahkan
    )
    judul_aman = html.escape(judul_film)
    header_hasil = f"""
    <div class="not-prose" style="color:#FFFFFF !important; font-size:19px !important; font-weight:700 !important; margin:20px 0 14px 0 !important;">
        ✨ Top {int(jumlah_hasil)} Film Paling Mirip dengan <span style="color:#FBBF24 !important;">{judul_aman}</span>
    </div>
    """
    return header_hasil + _buat_daftar_kartu_rekomendasi(hasil["rekomendasi"])


def proses_rekomendasi_teks(teks_input: str, jumlah_hasil: int, terjemahkan: bool):
    if not teks_input or not teks_input.strip():
        return "<p style='color:#FCA5A5 !important; font-weight:600 !important;'>⚠️ Masukkan kata kunci tema atau deskripsi cerita terlebih dahulu.</p>"

    hasil = ai_engine.rekomendasi_dari_teks(
        teks_bebas=teks_input, top_n=int(jumlah_hasil), terjemahkan=terjemahkan
    )

    # Akuntabilitas: jangan tampilkan film yang skornya 0% (tidak ada kata yang cocok sama sekali),
    # agar sistem tidak memberi hasil acak yang tampak meyakinkan.
    hasil["rekomendasi"] = [
        item for item in hasil["rekomendasi"] if item["skor_persen"] > 0
    ]

    peringatan = ""
    if hasil["skor_tertinggi"] == 0:
        hasil["rekomendasi"] = []
        peringatan = (
            "<div style='color:#FDE047 !important; font-size:13.5px !important; margin-top:8px !important;'>"
            "⚠️ Kata kunci terlalu spesifik dan tidak ditemukan dalam kamus 5.000 kata. Coba gunakan kata tema cerita yang lebih umum."
            "</div>"
        )

    info_query = f"""
    <div class="not-prose" style="background:#151E32 !important; border:1px solid #334155 !important; border-left:5px solid #38BDF8 !important;
         border-radius:14px !important; padding:18px 20px !important; margin:12px 0 !important;">
        <div style="color:#38BDF8 !important; font-size:12px !important; font-weight:800 !important; letter-spacing:0.6px !important; margin-bottom:6px !important;">
            🧠 PEMROSESAN INPUT KE VEKTOR AI
        </div>
        <div style="color:#F1F5F9 !important; font-size:14.5px !important; line-height:1.65 !important;">
            <strong style="color:#FFFFFF !important;">Input Kamu:</strong> {html.escape(teks_input)}<br>
            <strong style="color:#FFFFFF !important;">Kata Kunci Pencocokan (Inggris):</strong> <em style="color:#CBD5E1 !important;">{html.escape(hasil['teks_diproses'])}</em>
        </div>
        {peringatan}
    </div>
    """

    # Judul hasil hanya ditampilkan bila ada film yang relevan
    if hasil["rekomendasi"]:
        info_query += f"""
    <div class="not-prose" style="color:#FFFFFF !important; font-size:19px !important; font-weight:700 !important; margin:18px 0 14px 0 !important;">
        ✨ Top {len(hasil["rekomendasi"])} Film yang Paling Sesuai dengan Ceritamu
    </div>
    """
    return info_query + _buat_daftar_kartu_rekomendasi(hasil["rekomendasi"])


# =========================================================
# STYLING GLOBAL (DARK NEUTRAL SCALE & STEPPER CONTROLS)
# =========================================================
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root, .gradio-container, .dark {
    --body-background-fill: #0B0F19 !important;
    --body-text-color: #F8FAFC !important;
    --background-fill-primary: #0F172A !important;
    --background-fill-secondary: #151E32 !important;
    --block-background-fill: #151E32 !important;
    --block-border-color: #334155 !important;
    --block-label-background-fill: transparent !important;
    --block-label-border-color: transparent !important;
    --block-label-text-color: #F8FAFC !important;
    --block-title-background-fill: transparent !important;
    --block-title-text-color: #F8FAFC !important;
    --input-background-fill: #0F172A !important;
    --input-background-fill-focus: #0F172A !important;
    --input-background-fill-hover: #131C31 !important;
    --input-border-color: #475569 !important;
    --input-border-color-focus: #FBBF24 !important;
    --input-text-color: #FFFFFF !important;
    --input-placeholder-color: #94A3B8 !important;
    --button-secondary-background-fill: #1E293B !important;
    --button-secondary-background-fill-hover: #283548 !important;
    --button-secondary-text-color: #F8FAFC !important;
    --button-secondary-border-color: #475569 !important;
    --checkbox-background-color: #0F172A !important;
    --checkbox-background-color-hover: #1E293B !important;
    --checkbox-border-color: #64748B !important;
    --checkbox-label-background-fill: transparent !important;
    --checkbox-label-background-fill-hover: transparent !important;
    --checkbox-label-text-color: #F8FAFC !important;
    --color-accent-soft: rgba(251, 191, 36, 0.16) !important;
    --border-color-accent: #F59E0B !important;
    --border-color-primary: #334155 !important;

    --neutral-50: #0B0F19 !important;
    --neutral-100: #151E32 !important;
    --neutral-200: #1E293B !important;
    --neutral-300: #334155 !important;
    --neutral-400: #64748B !important;
    --neutral-500: #94A3B8 !important;
    --neutral-600: #CBD5E1 !important;
    --neutral-700: #E2E8F0 !important;
    --neutral-800: #F1F5F9 !important;
    --neutral-900: #FFFFFF !important;
    --neutral-950: #FFFFFF !important;

    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

body, .gradio-container {
    background-color: #0B0F19 !important;
    color: #F8FAFC !important;
}

.gradio-container {
    max-width: 940px !important;
    margin: 0 auto !important;
    padding: 20px 16px 40px 16px !important;
}

footer {
    display: none !important;
}

/* Container & Form Gradio */
.gradio-container .block,
.gradio-container .form,
.gradio-container .panel,
.gradio-container .block:hover,
.gradio-container .block:focus-within,
.gradio-container .form:focus-within {
    background-color: #151E32 !important;
    border-color: #334155 !important;
    border-radius: 12px !important;
}

/* Kotak Pembungkus Stepper Jumlah Rekomendasi */
.cm-stepper-box {
    background-color: #151E32 !important;
    border: 1px solid #334155 !important;
    border-radius: 12px !important;
    padding: 10px 14px 12px 14px !important;
}
.cm-stepper-row {
    display: flex !important;
    align-items: center !important;
    gap: 8px !important;
    margin-top: 6px !important;
}
.cm-stepper-row > .block,
.cm-stepper-row > div {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    box-shadow: none !important;
}

/* Tombol - dan + */
.gradio-container button.cm-step-btn {
    background-color: #1E293B !important;
    background: #1E293B !important;
    color: #FBBF24 !important;
    border: 1px solid #475569 !important;
    border-radius: 10px !important;
    height: 42px !important;
    min-height: 42px !important;
    font-size: 20px !important;
    font-weight: 800 !important;
    line-height: 1 !important;
    padding: 0 !important;
    cursor: pointer !important;
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease !important;
}
.gradio-container button.cm-step-btn:hover,
.gradio-container button.cm-step-btn:focus {
    background-color: #F59E0B !important;
    background: #F59E0B !important;
    color: #0B0F19 !important;
    border-color: #FBBF24 !important;
}

/* Semua Label Input & Judul Field */
.gradio-container label,
.gradio-container label:hover,
.gradio-container label:focus,
.gradio-container label:focus-within,
.gradio-container label span,
.gradio-container .label-wrap,
.gradio-container .label-wrap:hover,
.gradio-container .label-wrap span,
.gradio-container span[data-testid="block-info"],
.gradio-container .block:focus-within label,
.gradio-container .block:focus-within label span,
.gradio-container .block:focus-within span[data-testid="block-info"] {
    background-color: transparent !important;
    background: transparent !important;
    color: #F8FAFC !important;
    font-weight: 600 !important;
    font-size: 14.5px !important;
    box-shadow: none !important;
}

/* Input Text, Textarea, & Dropdown */
.gradio-container input,
.gradio-container input:hover,
.gradio-container input:focus,
.gradio-container textarea,
.gradio-container textarea:hover,
.gradio-container textarea:focus,
.gradio-container .wrap,
.gradio-container .wrap:hover,
.gradio-container .wrap:focus-within,
.gradio-container .wrap-inner,
.gradio-container .wrap-inner:hover,
.gradio-container .wrap-inner:focus-within,
.gradio-container .secondary-wrap,
.gradio-container .secondary-wrap:focus-within {
    background-color: #0F172A !important;
    color: #FFFFFF !important;
    border-color: #475569 !important;
    font-size: 15px !important;
}

.gradio-container .wrap:focus-within,
.gradio-container input:focus,
.gradio-container textarea:focus {
    border-color: #FBBF24 !important;
}

.gradio-container input::placeholder,
.gradio-container textarea::placeholder {
    color: #94A3B8 !important;
    opacity: 1 !important;
}

.gradio-container .icon-wrap,
.gradio-container svg {
    background-color: transparent !important;
    color: #F8FAFC !important;
}

/* Daftar pilihan Dropdown */
.gradio-container ul.options {
    background-color: #151E32 !important;
    border: 1px solid #475569 !important;
}
.gradio-container ul.options li {
    background-color: #151E32 !important;
    color: #F8FAFC !important;
    font-size: 14.5px !important;
}
.gradio-container ul.options li:hover,
.gradio-container ul.options li.selected,
.gradio-container ul.options li.active {
    background-color: #1E293B !important;
    color: #FBBF24 !important;
}

/* Tab Navigasi */
.gradio-container .tab-nav,
.gradio-container [role="tablist"] {
    border-bottom: 1px solid #334155 !important;
    margin-bottom: 18px !important;
    gap: 8px !important;
    background: transparent !important;
}
.gradio-container .tab-nav button,
.gradio-container button[role="tab"] {
    background-color: #151E32 !important;
    background: #151E32 !important;
    color: #E2E8F0 !important;
    border: 1px solid #334155 !important;
    border-bottom: 2px solid transparent !important;
    font-weight: 600 !important;
    font-size: 14.5px !important;
    padding: 10px 18px !important;
    border-radius: 10px 10px 0 0 !important;
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease !important;
}
.gradio-container .tab-nav button:hover,
.gradio-container button[role="tab"]:hover,
.gradio-container .tab-nav button:focus,
.gradio-container button[role="tab"]:focus {
    background-color: #1E293B !important;
    background: #1E293B !important;
    color: #FBBF24 !important;
    border-color: #F59E0B !important;
}
.gradio-container .tab-nav button.selected,
.gradio-container button[role="tab"][aria-selected="true"] {
    background-color: #1E293B !important;
    background: #1E293B !important;
    color: #FBBF24 !important;
    border-color: #F59E0B !important;
    border-bottom: 3px solid #F59E0B !important;
    font-weight: 700 !important;
}

/* Tombol Utama (Primary Button) */
.gradio-container button.primary {
    background: linear-gradient(135deg, #FBBF24 0%, #D97706 100%) !important;
    color: #0B0F19 !important;
    font-weight: 800 !important;
    font-size: 16px !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 13px 22px !important;
    box-shadow: 0 4px 16px rgba(245, 158, 11, 0.35) !important;
}
.gradio-container button.primary:hover {
    background: linear-gradient(135deg, #FCD34D 0%, #F59E0B 100%) !important;
    color: #0B0F19 !important;
}
</style>
"""


# =========================================================
# ANTARMUKA PENGGUNA GRADIO (BLOCKS)
# =========================================================
with gr.Blocks(title="CineMatch — Sistem Rekomendasi Film") as demo:
    gr.HTML(
        CUSTOM_CSS
        + """
        <div class="not-prose" style="background:linear-gradient(135deg, #17233B 0%, #0F172A 60%, #241D14 100%) !important;
             border:1px solid rgba(251, 191, 36, 0.5) !important; border-radius:16px !important; padding:26px 28px !important;
             margin-bottom:16px !important; box-shadow:0 10px 28px rgba(0, 0, 0, 0.45) !important;">
            <span style="display:inline-block !important; background:rgba(251, 191, 36, 0.2) !important; color:#FDE68A !important;
                         border:1px solid rgba(251, 191, 36, 0.55) !important; font-size:12px !important; font-weight:700 !important;
                         padding:4px 12px !important; border-radius:999px !important; letter-spacing:0.6px !important;">
                CONTENT-BASED FILTERING • MACHINE LEARNING • GRADIO
            </span>
            <h1 style="color:#FFFFFF !important; font-size:34px !important; font-weight:800 !important; margin:12px 0 8px 0 !important; line-height:1.2 !important;">
                🎬 <span style="color:#FFFFFF !important;">Cine</span><span style="color:#FBBF24 !important;">Match</span>
            </h1>
            <p style="color:#E2E8F0 !important; font-size:15px !important; margin:0 !important; line-height:1.65 !important;">
                Sistem Rekomendasi Film berbasis Kelas AI Python (<strong style="color:#FBBF24 !important;">TF-IDF Vectorizer</strong> & <strong style="color:#FBBF24 !important;">Cosine Similarity</strong>)
                yang mendukung pemilihan judul dari dataset maupun input deskripsi cerita secara langsung.
            </p>
        </div>
        """
    )

    with gr.Tabs():
        # =================================================
        # TAB 1: INPUT DARI DATASET (STEPPER - / +)
        # =================================================
        with gr.Tab("🎬 Input dari Dataset (Pilih Film)"):
            state_jumlah_ds = gr.State(DEFAULT_REKOMENDASI)

            with gr.Row():
                dropdown_film = gr.Dropdown(
                    choices=daftar_judul_film,
                    value=judul_default,
                    label="Pilih atau Ketik Judul Film Favoritmu (2.000 Film)",
                    scale=3,
                )
                with gr.Column(scale=1, min_width=220, elem_classes=["cm-stepper-box"]):
                    gr.HTML(
                        """
                        <div class="not-prose" style="color:#F8FAFC !important; font-size:14px !important; font-weight:600 !important;">
                            Jumlah Rekomendasi (3–10)
                        </div>
                        """
                    )
                    with gr.Row(elem_classes=["cm-stepper-row"]):
                        btn_minus_ds = gr.Button(
                            "−", elem_classes=["cm-step-btn"], scale=1, min_width=44
                        )
                        disp_jumlah_ds = gr.HTML(
                            value=_render_angka_stepper(DEFAULT_REKOMENDASI),
                            elem_classes=["cm-step-val"],
                        )
                        btn_plus_ds = gr.Button(
                            "+", elem_classes=["cm-step-btn"], scale=1, min_width=44
                        )

            cek_terjemah_ds = gr.Checkbox(
                value=True, label="Terjemahkan sinopsis ke Bahasa Indonesia"
            )

            out_preview_ds = gr.HTML(
                value=_buat_kartu_film_pilihan(judul_default, True)
            )

            btn_cari_ds = gr.Button("✨ Cari Rekomendasi Film", variant="primary")
            out_kartu_ds = gr.HTML()

            # Event tombol - dan + Tab 1
            btn_minus_ds.click(
                fn=kurangi_jumlah,
                inputs=state_jumlah_ds,
                outputs=[state_jumlah_ds, disp_jumlah_ds],
            )
            btn_plus_ds.click(
                fn=tambah_jumlah,
                inputs=state_jumlah_ds,
                outputs=[state_jumlah_ds, disp_jumlah_ds],
            )

            # Event preview sinopsis otomatis
            dropdown_film.change(
                fn=update_preview_film,
                inputs=[dropdown_film, cek_terjemah_ds],
                outputs=out_preview_ds,
            )
            cek_terjemah_ds.change(
                fn=update_preview_film,
                inputs=[dropdown_film, cek_terjemah_ds],
                outputs=out_preview_ds,
            )

            # Event pencarian rekomendasi
            btn_cari_ds.click(
                fn=proses_rekomendasi_dataset,
                inputs=[dropdown_film, state_jumlah_ds, cek_terjemah_ds],
                outputs=out_kartu_ds,
            )

        # =================================================
        # TAB 2: INPUT LANGSUNG (TANPA CONTOH + STEPPER - / +)
        # =================================================
        with gr.Tab("✍️ Input Langsung (Kata Kunci / Cerita)"):
            state_jumlah_teks = gr.State(DEFAULT_REKOMENDASI)

            textbox_query = gr.Textbox(
                lines=3,
                placeholder="Contoh: Petualangan astronaut menjelajahi luar angkasa dan lubang hitam...",
                label="Ketik Kata Kunci Genre, Tema, atau Alur Cerita Film yang Kamu Inginkan",
            )

            with gr.Row():
                with gr.Column(scale=1, min_width=230, elem_classes=["cm-stepper-box"]):
                    gr.HTML(
                        """
                        <div class="not-prose" style="color:#F8FAFC !important; font-size:14px !important; font-weight:600 !important;">
                            Jumlah Rekomendasi (3–10)
                        </div>
                        """
                    )
                    with gr.Row(elem_classes=["cm-stepper-row"]):
                        btn_minus_teks = gr.Button(
                            "−", elem_classes=["cm-step-btn"], scale=1, min_width=44
                        )
                        disp_jumlah_teks = gr.HTML(
                            value=_render_angka_stepper(DEFAULT_REKOMENDASI),
                            elem_classes=["cm-step-val"],
                        )
                        btn_plus_teks = gr.Button(
                            "+", elem_classes=["cm-step-btn"], scale=1, min_width=44
                        )

                with gr.Column(scale=2):
                    cek_terjemah_teks = gr.Checkbox(
                        value=True,
                        label="Terjemahkan sinopsis hasil ke Bahasa Indonesia",
                    )

            btn_cari_teks = gr.Button("🔍 Proses Input & Cari Film Mirip", variant="primary")
            out_kartu_teks = gr.HTML()

            # Event tombol - dan + Tab 2
            btn_minus_teks.click(
                fn=kurangi_jumlah,
                inputs=state_jumlah_teks,
                outputs=[state_jumlah_teks, disp_jumlah_teks],
            )
            btn_plus_teks.click(
                fn=tambah_jumlah,
                inputs=state_jumlah_teks,
                outputs=[state_jumlah_teks, disp_jumlah_teks],
            )

            # Event pencarian teks bebas
            btn_cari_teks.click(
                fn=proses_rekomendasi_teks,
                inputs=[textbox_query, state_jumlah_teks, cek_terjemah_teks],
                outputs=out_kartu_teks,
            )

        # =================================================
        # TAB 3: ARSITEKTUR INTEGRASI & INFO DATASET
        # =================================================
        with gr.Tab("📊 Arsitektur & Info Dataset"):
            gr.HTML(
                f"""
                <div class="not-prose" style="display:grid !important; grid-template-columns:repeat(3, 1fr) !important; gap:14px !important; margin-bottom:16px !important;">
                    <div style="background:#151E32 !important; border:1px solid #334155 !important; border-radius:14px !important; padding:18px !important; text-align:center !important;">
                        <div style="color:#CBD5E1 !important; font-size:13px !important; font-weight:600 !important;">Total Katalog Film</div>
                        <div style="color:#FBBF24 !important; font-size:26px !important; font-weight:800 !important; margin-top:6px !important;">{len(ai_engine.movies):,} Film</div>
                    </div>
                    <div style="background:#151E32 !important; border:1px solid #334155 !important; border-radius:14px !important; padding:18px !important; text-align:center !important;">
                        <div style="color:#CBD5E1 !important; font-size:13px !important; font-weight:600 !important;">Fitur Kata TF-IDF</div>
                        <div style="color:#FBBF24 !important; font-size:26px !important; font-weight:800 !important; margin-top:6px !important;">5.000 Kata</div>
                    </div>
                    <div style="background:#151E32 !important; border:1px solid #334155 !important; border-radius:14px !important; padding:18px !important; text-align:center !important;">
                        <div style="color:#CBD5E1 !important; font-size:13px !important; font-weight:600 !important;">Metrik Kemiripan</div>
                        <div style="color:#FBBF24 !important; font-size:26px !important; font-weight:800 !important; margin-top:6px !important;">Cosine Sim.</div>
                    </div>
                </div>
                """
            )

            gr.HTML(_buat_grafik_genre_html())

            gr.HTML(
                """
                <div class="not-prose" style="background:#151E32 !important; border:1px solid #334155 !important; border-radius:14px !important; padding:22px 24px !important;">
                    <h3 style="color:#FBBF24 !important; font-size:18px !important; font-weight:700 !important; margin:0 0 12px 0 !important;">
                        ⚙️ Alur Integrasi Sistem (Sesuai Panduan Proyek II)
                    </h3>
                    <ol style="padding-left:22px !important; margin:0 0 20px 0 !important; color:#F1F5F9 !important; font-size:14.5px !important; line-height:1.75 !important;">
                        <li style="margin-bottom:6px !important;"><strong style="color:#FFFFFF !important;">Pengguna Memasukkan Data:</strong> Memilih judul film dari katalog dataset atau mengetikkan deskripsi cerita secara langsung.</li>
                        <li style="margin-bottom:6px !important;"><strong style="color:#FFFFFF !important;">Gradio Menerima Input:</strong> Komponen <code style="background:#0F172A !important; color:#38BDF8 !important; padding:2px 6px !important; border-radius:4px !important;">gr.Dropdown</code> atau <code style="background:#0F172A !important; color:#38BDF8 !important; padding:2px 6px !important; border-radius:4px !important;">gr.Textbox</code> menangkap input dan mengirimkannya ke fungsi Python.</li>
                        <li style="margin-bottom:6px !important;"><strong style="color:#FFFFFF !important;">Fungsi Python Memproses Input:</strong> Modul <code style="background:#0F172A !important; color:#38BDF8 !important; padding:2px 6px !important; border-radius:4px !important;">app.py</code> meneruskan input ke kelas <code style="background:#0F172A !important; color:#38BDF8 !important; padding:2px 6px !important; border-radius:4px !important;">CineMatchAI</code> di dalam <code style="background:#0F172A !important; color:#38BDF8 !important; padding:2px 6px !important; border-radius:4px !important;">model_ai.py</code>.</li>
                        <li style="margin-bottom:6px !important;"><strong style="color:#FFFFFF !important;">Model AI Melakukan Inferensi:</strong> Kelas <code style="background:#0F172A !important; color:#38BDF8 !important; padding:2px 6px !important; border-radius:4px !important;">CineMatchAI</code> mengonversi teks menjadi vektor <strong style="color:#FBBF24 !important;">TF-IDF</strong> (5.000 kata) dan menghitung kemiripan sudut vektor menggunakan <strong style="color:#FBBF24 !important;">Cosine Similarity</strong>.</li>
                        <li><strong style="color:#FFFFFF !important;">Gradio Menampilkan Hasil:</strong> Hasil diurutkan dari skor tertinggi dan ditampilkan dalam bentuk kartu rekomendasi.</li>
                    </ol>

                    <h3 style="color:#FBBF24 !important; font-size:18px !important; font-weight:700 !important; margin:0 0 12px 0 !important;">
                        🛡️ Etika Penggunaan AI & Batasan Sistem
                    </h3>
                    <ul style="padding-left:22px !important; margin:0 !important; color:#F1F5F9 !important; font-size:14.5px !important; line-height:1.75 !important;">
                        <li style="margin-bottom:6px !important;"><strong style="color:#FFFFFF !important;">Privasi Data:</strong> Aplikasi tidak mengumpulkan akun, data pribadi, maupun riwayat tontonan pengguna.</li>
                        <li style="margin-bottom:6px !important;"><strong style="color:#FFFFFF !important;">Transparansi:</strong> Persentase skor kemiripan (<em>Cosine Similarity</em>) ditampilkan secara terbuka di setiap kartu hasil.</li>
                        <li><strong style="color:#FFFFFF !important;">Batasan Dataset:</strong> Menggunakan subset 2.000 film terpopuler dari <em>TMDB 5000 Movie Dataset</em> (didominasi film berbahasa Inggris) untuk tujuan pembelajaran.</li>
                    </ul>
                </div>
                """
            )


if __name__ == "__main__":
    demo.launch()