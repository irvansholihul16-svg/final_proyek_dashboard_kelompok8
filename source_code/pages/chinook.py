"""Dashboard Database 1 - Chinook (toko musik digital)."""
import os
import re
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# KONEKSI DATABASE (kredensial dari .env, query dari folder queries/)
BASE_DIR = Path(__file__).resolve().parent.parent  # folder source_code
load_dotenv(BASE_DIR / ".env")                      # kredensial dibaca dari .env, tidak ditulis di kode
QUERY_DIR = BASE_DIR / "queries"


def _url(db_name: str) -> URL:
    return URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=db_name,
        query={"charset": "utf8mb4"},
    )


@st.cache_resource(show_spinner=False)
def get_engine(db_key: str):
    """db_key: 'chinook' atau 'classicmodels'."""
    db_name = os.getenv(f"DB_{db_key.upper()}", db_key)
    return create_engine(_url(db_name), pool_pre_ping=True, pool_recycle=1800)


def load_sql(db_key: str, filename: str) -> str:
    return (QUERY_DIR / db_key / filename).read_text(encoding="utf-8")


@st.cache_data(ttl=600, show_spinner=False)
def run_query(db_key: str, filename: str, params: tuple = ()) -> pd.DataFrame:
    """Jalankan file .sql dengan parameter bernama.

    params dikirim sebagai tuple of (key, value) agar bisa di-cache.
    """
    sql = load_sql(db_key, filename)
    with get_engine(db_key).connect() as conn:
        return pd.read_sql(text(sql), conn, params=dict(params))


def check_connection(db_key: str) -> tuple[bool, str]:
    try:
        with get_engine(db_key).connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Terhubung"
    except Exception as exc:  # noqa: BLE001
        return False, str(exc).split("\n")[0][:200]


# KOMPONEN TAMPILAN (kartu KPI, format angka, gaya grafik)
PALETTE = ["#2F6FED", "#14B8A6", "#F59E0B", "#EF4444", "#8B5CF6",
           "#EC4899", "#64748B", "#22C55E", "#0EA5E9", "#F97316"]
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = PALETTE

NAMA_KOLOM = {
    "jumlah_track": "Jumlah Track",
    "persen_katalog": "Persentase Katalog (%)",
    "lagu_terjual": "Lagu Terjual",
    "pendapatan": "Pendapatan (USD)",
    "jumlah_album": "Jumlah Album",
    "pertumbuhan_persen": "Pertumbuhan (%)",
}


def kpi_card(title: str, value: str, sub: str = "", icon: str = "", tag: str = "") -> None:
    tag_html = f'<span class="kpi-tag">{escape(tag)}</span>' if tag else ""
    st.markdown(
        f'<div class="kpi-card">{tag_html}<div class="kpi-title">{icon} {escape(title)}</div>'
        f'<div class="kpi-value">{escape(value)}</div><div class="kpi-sub">{escape(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def usd(x: float) -> str:
    return f"${x:,.2f}" if pd.notna(x) else "-"


def num(x: float) -> str:
    return f"{x:,.0f}" if pd.notna(x) else "-"


def pct(x: float) -> str:
    return f"{x:.1f}%"


def to_html(t: str) -> str:
    """**tebal** -> <b>, dan $ diamankan agar tidak dibaca sebagai rumus."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t).replace("$", "&#36;")


def rapikan_kolom(df: pd.DataFrame) -> pd.DataFrame:
    """Ubah nama kolom untuk tampilan: pakai kamus, sisanya otomatis tanpa underscore."""
    return df.rename(columns=lambda c: NAMA_KOLOM.get(c, str(c).replace("_", " ").title()))


def top_names(df: pd.DataFrame, name_col: str, value_col: str) -> tuple[str, float]:
    """Nama pemuncak (digabung jika seri/ties) dan nilainya."""
    if df.empty:
        return "-", 0.0
    best = df[value_col].max()
    names = df.loc[df[value_col] == best, name_col].tolist()
    label = names[0] if len(names) == 1 else f"{names[0]} (+{len(names) - 1} seri)"
    return label, float(best)


def empty_notice(df: pd.DataFrame, msg: str = "Tidak ada data untuk kombinasi filter ini.") -> bool:
    if df.empty:
        st.info(msg)
        return True
    return False


def style_fig(fig, height: int = 340, legend: bool = False):
    fig.update_yaxes(automargin=True)
    fig.update_layout(height=height, margin=dict(l=10, r=55, t=50, b=10),
                      title=dict(font=dict(size=15)), showlegend=legend,
                      legend=dict(orientation="h", y=-0.15))
    return fig


def params_tuple(d: dict) -> tuple:
    return tuple(sorted(d.items()))


# HALAMAN DASHBOARD
DB = "chinook"
K = "ch_"  # prefix key session_state

st.markdown(
    '<div class="hero"><div><h1>🗄️ Dashboard Database Chinook</h1>'
    '<p>Ringkasan analisis dan visualisasi data toko musik digital.</p></div></div>',
    unsafe_allow_html=True,
)

ok, msg = check_connection(DB)
if not ok:
    st.error(f"Tidak dapat terhubung ke database **{DB}**. Periksa file `.env` dan pastikan MySQL berjalan.\n\n`{msg}`")
    st.stop()

#  opsi filter
tahun_opts = run_query(DB, "00_opsi_tahun.sql")["tahun"].tolist()
negara_opts = ["Semua"] + run_query(DB, "00_opsi_negara.sql")["negara"].tolist()
genre_opts = ["Semua"] + run_query(DB, "00_opsi_genre.sql")["genre"].tolist()


def reset_filters():
    """Isi ulang nilai bawaan agar kotak pilihan ikut kembali ke tampilan awal."""
    st.session_state[K + "tahun"] = "Semua"
    st.session_state[K + "negara"] = "Semua"
    st.session_state[K + "genre"] = "Semua"
    st.session_state[K + "min_album"] = 1


with st.container(border=True, key="card_filter"):
    c1, c2, c3 = st.columns([1, 1, 0.5], vertical_alignment="bottom")
    f_tahun = c1.selectbox("Tahun", ["Semua"] + tahun_opts, key=K + "tahun")
    negara = c2.selectbox("Negara", negara_opts, key=K + "negara")
    c3.button("↺ Reset Filter", on_click=reset_filters, width="stretch")
    with st.expander("Filter tambahan"):
        e1, e2 = st.columns(2)
        genre = e1.selectbox("Genre", genre_opts, key=K + "genre")
        min_album = e2.number_input("Min. album per artis", min_value=1, max_value=25, value=1, key=K + "min_album",
                                    help="Hanya menampilkan artis dengan minimal sekian album yang terjual.")

y1, y2 = (tahun_opts[0], tahun_opts[-1]) if f_tahun == "Semua" else (f_tahun, f_tahun)
P = params_tuple(dict(y1=y1, y2=y2, country=negara, genre=genre, min_album=int(min_album)))
q = lambda f: run_query(DB, f, P)  # noqa: E731

kpi = q("01_kpi_ringkasan.sql").fillna(0).iloc[0]
df_genre = q("02_genre_terlaris.sql")
df_tren = q("03_tren_pendapatan_bulanan.sql")
df_artis = q("04_artis_album_terbanyak.sql")
df_gtrack = q("05_genre_terbanyak_rilis_track.sql")
df_negara = q("06_pendapatan_per_negara.sql")
df_top_artis = q("07_top_artis_pendapatan.sql")
df_pelanggan = q("08_top_pelanggan.sql")
df_track = q("09_top_track_terlaris.sql")
df_rep = q("10_kinerja_support_rep.sql")
df_yoy = q("11_pendapatan_tahunan_yoy.sql")

# KPI
g_name, g_qty = top_names(df_genre, "genre", "lagu_terjual")
a_name, a_cnt = top_names(df_artis, "artis", "jumlah_album")

k1, k2, k3 = st.columns(3)
with k1:
    kpi_card("Genre terlaris", g_name, f"{num(g_qty)} lagu terjual", "🏆", "KPI 1")
with k2:
    kpi_card("Total pendapatan", usd(kpi["total_pendapatan"]), "seluruh transaksi", "💰", "KPI 2")
with k3:
    kpi_card("Artis dengan album terbanyak", a_name, f"{num(a_cnt)} album terjual", "🎤", "KPI 3")
st.caption(f"{num(kpi['jumlah_transaksi'])} transaksi · {num(kpi['jumlah_pelanggan'])} pelanggan · "
           f"{num(kpi['lagu_terjual'])} lagu terjual")

# grafik utama 
# KPI 1: genre terlaris 
if not empty_notice(df_genre):
    d = df_genre.head(10)
    fig = px.bar(d, x="genre", y="lagu_terjual", text="lagu_terjual",
                 title="KPI 1 · Top 10 Genre Terlaris (lagu terjual)",
                 labels={"lagu_terjual": "Lagu terjual (unit)", "genre": ""})
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig.update_xaxes(tickangle=-30)
    st.plotly_chart(style_fig(fig, 360), width="stretch")

# KPI 2: total pendapatan 
if not empty_notice(df_tren):
    fig = px.line(df_tren, x="periode", y="pendapatan", markers=True,
                  title="KPI 2 · Tren Pendapatan Bulanan (USD)",
                  labels={"periode": "Bulan", "pendapatan": "Pendapatan (USD)"})
    fig.update_traces(line_color="#0F766E", marker_color="#0F766E")
    fig.update_xaxes(tickangle=-45, type="category")
    fig.add_annotation(
        xref="paper", yref="paper", x=0.01, y=0.99,
        xanchor="left", yanchor="top", showarrow=False, align="left",
        text=f"<b>Total pendapatan</b><br>{usd(kpi['total_pendapatan'])}",
        font=dict(size=13, color="#0F2A43"),
        bgcolor="rgba(255,255,255,.9)", bordercolor="#0F766E", borderwidth=1, borderpad=6,
    )
    st.plotly_chart(style_fig(fig, 360), width="stretch")

# KPI 3: artis dengan album terbanyak 
if not empty_notice(df_artis, "Tidak ada artis dengan jumlah album sebesar itu."):
    d = df_artis.head(10).sort_values("jumlah_album")
    fig = px.bar(d, x="jumlah_album", y="artis", orientation="h", text="jumlah_album",
                 title="KPI 3 · Top 10 Artis dengan Album Terbanyak",
                 labels={"jumlah_album": "Jumlah album", "artis": ""})
    fig.update_traces(textposition="outside", cliponaxis=False, marker_color="#B45309")
    st.plotly_chart(style_fig(fig, 360), width="stretch")

# tabel + insight
tcol, icol = st.columns([1.6, 1])
with tcol:
    with st.container(border=True, key="card_tabel"):
        st.markdown('<div class="sec-title">📋 Tabel Hasil Analisis</div>', unsafe_allow_html=True)

        df_ringkasan = pd.DataFrame({
            "indikator": ["Total pendapatan (USD)", "Jumlah transaksi", "Jumlah pelanggan", "Lagu terjual"],
            "nilai": [usd(kpi["total_pendapatan"]), num(kpi["jumlah_transaksi"]),
                      num(kpi["jumlah_pelanggan"]), num(kpi["lagu_terjual"])],
        })

        tabel = {
            "Genre terlaris (KPI 1)": df_genre,
            "Ringkasan pendapatan (KPI 2)": df_ringkasan,
            "Artis dengan album terbanyak (KPI 3)": df_artis,
            "Genre berdasarkan jumlah track": df_gtrack,
            "Pendapatan per negara": df_negara,
            "Top artis berdasarkan pendapatan": df_top_artis,
            "Top pelanggan": df_pelanggan,
            "Lagu terlaris": df_track,
            "Kinerja support rep": df_rep,
            "Pendapatan tahunan & pertumbuhan (YoY)": df_yoy,
        }
        pilih = st.selectbox("Pilih tabel", list(tabel), key=K + "tabel")
        dfx = rapikan_kolom(tabel[pilih].drop(columns=["ArtistId"], errors="ignore"))
        st.dataframe(dfx, width="stretch", hide_index=True, height=330)
        b1, b2 = st.columns([1, 2], vertical_alignment="center")
        b1.download_button("⬇ Unduh CSV", dfx.to_csv(index=False).encode("utf-8"),
                           file_name=f"chinook_{pilih[:20].replace(' ', '_').lower()}.csv", mime="text/csv")
        b2.caption(f"{len(dfx):,} baris · {len(dfx.columns)} kolom")

with icol:
    with st.container(border=True, key="card_insight"):
        st.markdown('<div class="sec-title">💡 Insight Utama</div>', unsafe_allow_html=True)
        insights = []
        if not df_genre.empty:
            tot = df_genre["lagu_terjual"].sum()
            s1 = df_genre.iloc[0]
            insights.append(f"**{s1['genre']}** adalah genre terlaris: {num(s1['lagu_terjual'])} lagu terjual "
                            f"({pct(100 * s1['lagu_terjual'] / tot)} dari total).")
        if not df_negara.empty:
            tot = df_negara["pendapatan"].sum()
            n1 = df_negara.iloc[0]
            insights.append(f"**{n1['negara']}** menyumbang pendapatan terbesar, {usd(n1['pendapatan'])} "
                            f"({pct(100 * n1['pendapatan'] / tot)} dari total {usd(tot)}).")
        if not df_tren.empty:
            r = df_tren.loc[df_tren["pendapatan"].idxmax()]
            insights.append(f"Pendapatan bulanan tertinggi terjadi pada **{r['periode']}** ({usd(r['pendapatan'])}).")
        if len(df_yoy) > 1 and df_yoy["pertumbuhan_persen"].notna().any():
            last = df_yoy.dropna(subset=["pertumbuhan_persen"]).iloc[-1]
            arah = "naik" if last["pertumbuhan_persen"] >= 0 else "turun"
            insights.append(f"Pendapatan tahun **{int(last['tahun'])}** {arah} {abs(last['pertumbuhan_persen']):.1f}% dibanding tahun sebelumnya.")
        if not df_artis.empty:
            a1 = df_artis.iloc[0]
            insights.append(f"Artis dengan album terjual terbanyak adalah **{a1['artis']}** dengan {int(a1['jumlah_album'])} album.")
        if not df_gtrack.empty:
            g = df_gtrack.iloc[0]
            insights.append(f"Katalog didominasi genre **{g['genre']}** ({pct(g['persen_katalog'])} dari seluruh track).")

        if insights:
            items = "".join(f'<div class="insight">{to_html(i)}</div>' for i in insights)
            st.markdown(f'<div class="insights">{items}</div>', unsafe_allow_html=True)
        else:
            st.write("Tidak ada insight untuk kombinasi filter ini.")
        st.caption("Dihitung otomatis dari hasil query dan mengikuti filter yang dipilih "
                   "(kecuali komposisi genre di katalog).")