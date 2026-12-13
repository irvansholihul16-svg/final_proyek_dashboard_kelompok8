"""Halaman Utama (Overview)."""
import os
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


PROJECT_TITLE = "Database Analytics Dashboard"
PROJECT_SUBTITLE = "Analisis dan Visualisasi Data dari Dua Database Relasional"

INSTITUSI = "Universitas Negeri Yogyakarta"
PENGEMBANG = [
    # (nama lengkap, NIM)
    ("Aisyah Azzahra", "25031030078"),
    ("Miladi Husna Zumala", "25031030080"),
    ("Dea Reinata", "25031030081"),
    ("Irvan Sholihul ‘Ibad", "25031030106"),
]

# KONEKSI DATABASE
BASE_DIR = Path(__file__).resolve().parent.parent  # folder source_code
load_dotenv(BASE_DIR / ".env")                      # kredensial dibaca dari .env, tidak ditulis di kode
QUERY_DIR = BASE_DIR / "queries"

CSS_FILE = BASE_DIR / "assets" / "style.css"

with open(CSS_FILE, encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True,
    )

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

ICONS = {
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    "car": '<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
}

def _mask(path: str) -> str:
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' "
        "viewBox='0 0 24 24' fill='none' stroke='black' "
        f"stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>{path}</svg>"
    )
    return f'url("data:image/svg+xml,{quote(svg)}")'


ICON_CSS = "".join(
    f".i-{n}::before{{-webkit-mask-image:{_mask(p)};mask-image:{_mask(p)}}}" for n, p in ICONS.items()
)

st.html(f"<style>{ICON_CSS}</style>")


def head(name: str, title: str) -> str:
    return f'<div class="hd"><span class="ic i-{name}"></span><h3>{title}</h3></div>'


st.html(
    f'<div class="hero"><div><h1>{PROJECT_TITLE}</h1><p>{PROJECT_SUBTITLE}</p></div>'
    f'<span class="ic i-database"></span></div>'
)

# Identitas pengembang 
with st.container(border=True, key="box_tim"):
    st.html(head("users", "Identitas Pengembang"))
    st.caption(f"{PROJECT_TITLE} · {INSTITUSI}")
    for col, (nama, nim) in zip(st.columns(len(PENGEMBANG)), PENGEMBANG):
        col.markdown(f"**{nama}**  \nNIM {nim}")


# Dua kartu database
def db_card(col, ico, number, title, key, desc, goal, page, stat_file, stat_labels):
    with col, st.container(border=True, key=f"box_db_{key}"):
        st.html(head(ico, f"Database {title}"))
        st.markdown(f"**{title}**")
        ok, msg = check_connection(key)
        if ok:
            info = run_query(key, stat_file).iloc[0]
            stats = " · ".join(f"{int(info[c]):,} {label}" for c, label in stat_labels)
            st.caption(f"🟢 Terhubung · {stats}")
        else:
            st.caption(f"🔴 Belum terhubung: {msg}")
        st.write(desc)
        st.markdown(f"**Tujuan analisis:** {goal}")
        if st.button(f"Buka Dashboard {title} →", key=f"open_{key}", type="primary", width="stretch"):
            st.switch_page(page)


c1, c2 = st.columns(2)

db_card(c1, "music", 1, "Chinook", "chinook",
        "Database toko musik digital yang berisikan artis, album, lagu, genre, pelanggan, karyawan, "
        "dan transaksi pembelian lagu. Terdiri dari 11 tabel yang saling berelasi.",
        "Mengetahui genre musik yang paling banyak dibeli, total pendapatan penjualan, "
        "dan artis dengan jumlah album terbanyak.",
        "pages/chinook.py", "00_info_database.sql",
        [("jumlah_tabel", "tabel"), ("jumlah_transaksi", "invoice"), ("jumlah_lagu", "lagu")])

db_card(c2, "car", 2, "Classicmodels", "classicmodels",
        "Database perusahaan penjualan model kendaraan koleksi yang berisikan pelanggan, produk, pesanan, "
        "pembayaran, kantor, dan karyawan penjualan. Terdiri dari 8 tabel yang saling berelasi.",
        "Mengetahui produk terlaris, produk yang memberi keuntungan terbesar, "
        "dan karyawan dengan penjualan tertinggi.",
        "pages/classicmodels.py", "00_info_database.sql",
        [("jumlah_tabel", "tabel"), ("jumlah_pesanan", "pesanan"), ("jumlah_produk", "produk")])

# Tujuan proyek
with st.container(border=True, key="box_tujuan"):
    st.html(head("target", "Tujuan Proyek"))
    st.markdown(
        "1. Mengintegrasikan dua database relasional, yaitu Chinook dan Classicmodels, ke dalam satu dashboard interaktif berbasis web.\n"
        "2. Menerapkan query SQL (JOIN dan agregasi data) untuk mengekstrak informasi dari tabel-tabel yang saling berelasi.\n"
        "3. Mengidentifikasi indikator kinerja utama (KPI) pada Chinook, yaitu genre terlaris, total pendapatan seluruh transaksi, dan artis dengan album terbanyak.\n"
        "4. Mengidentifikasi indikator kinerja utama (KPI) pada Classicmodels, yaitu produk terlaris, produk dengan keuntungan tertinggi, dan karyawan dengan penjualan terbanyak.\n"
        "5. Memvisualisasikan data dalam bentuk grafik batang, grafik garis, grafik donat, dan tabel agar pola dan tren data mudah dipahami.\n"
        "6. Menyediakan fitur filter interaktif agar pengguna dapat menelusuri data sesuai kebutuhan analisis.\n"
        "7. Menyajikan insight utama dari data sebagai bahan pertimbangan dalam pengambilan keputusan bisnis."
    )