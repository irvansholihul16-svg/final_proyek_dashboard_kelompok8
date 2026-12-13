"""Dashboard Database 2 - Classicmodels (penjualan model kendaraan koleksi)."""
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
    "unit_terjual": "Unit Terjual",
    "total_penjualan": "Total Penjualan (USD)",
    "penjualan": "Penjualan (USD)",
    "pembayaran": "Pembayaran (USD)",
    "keuntungan": "Keuntungan (USD)",
    "margin_persen": "Margin (%)",
    "lini_produk": "Lini Produk",
    "jumlah_pesanan": "Jumlah Pesanan",
    "kode": "Kode Produk",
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


def top_n_lainnya(df: pd.DataFrame, label_col: str, value_col: str, n: int = 7) -> pd.DataFrame:
    """Ambil n teratas dan gabungkan sisanya menjadi 'Lainnya' (untuk donut chart)."""
    top = df[[label_col, value_col]].head(n)
    sisa = df[value_col].iloc[n:].sum()
    if sisa > 0:
        top = pd.concat([top, pd.DataFrame({label_col: ["Lainnya"], value_col: [sisa]})], ignore_index=True)
    return top


# HALAMAN DASHBOARD
DB = "classicmodels"
K = "cm_"  # prefix key session_state

st.markdown(
    '<div class="hero"><div><h1>🗄️ Dashboard Database Classicmodels</h1>'
    '<p>Ringkasan analisis dan visualisasi data penjualan model kendaraan koleksi.</p></div></div>',
    unsafe_allow_html=True,
)

ok, msg = check_connection(DB)
if not ok:
    st.error(f"Tidak dapat terhubung ke database **{DB}**. Periksa file `.env` dan pastikan MySQL berjalan.\n\n`{msg}`")
    st.stop()

# opsi filter
tahun_opts = run_query(DB, "00_opsi_tahun.sql")["tahun"].tolist()
negara_opts = ["Semua"] + run_query(DB, "00_opsi_negara.sql")["negara"].tolist()
line_opts = ["Semua"] + run_query(DB, "00_opsi_productline.sql")["lini_produk"].tolist()


def reset_filters():
    """Isi ulang nilai bawaan agar kotak pilihan ikut kembali ke tampilan awal."""
    st.session_state[K + "tahun"] = "Semua"
    st.session_state[K + "negara"] = "Semua"
    st.session_state[K + "line"] = "Semua"
    st.session_state[K + "cancel"] = True


with st.container(border=True, key="card_filter"):
    c1, c2, c3 = st.columns([1, 1, 0.5], vertical_alignment="bottom")
    f_tahun = c1.selectbox("Tahun pesanan", ["Semua"] + tahun_opts, key=K + "tahun")
    negara = c2.selectbox("Negara pelanggan", negara_opts, key=K + "negara")
    c3.button("↺ Reset Filter", on_click=reset_filters, width="stretch")
    with st.expander("Filter tambahan"):
        e1, e2 = st.columns(2)
        line = e1.selectbox("Lini produk", line_opts, key=K + "line")
        excl = e2.toggle("Tanpa pesanan Cancelled", value=True, key=K + "cancel",
                         help="Pesanan berstatus 'Cancelled' tidak dihitung sebagai penjualan.")

y1, y2 = (tahun_opts[0], tahun_opts[-1]) if f_tahun == "Semua" else (f_tahun, f_tahun)
P = params_tuple(dict(y1=y1, y2=y2, country=negara, line=line, excl_cancel=int(excl)))
q = lambda f: run_query(DB, f, P)  # noqa: E731

kpi = q("01_kpi_ringkasan.sql").fillna(0).iloc[0]
df_laris = q("02_produk_terlaris.sql")
df_profit = q("03_produk_keuntungan_tertinggi.sql")
df_emp = q("04_karyawan_penjualan_terbanyak.sql")
df_tren = q("05_tren_penjualan_bulanan.sql")
df_negara = q("06_penjualan_per_negara.sql")
df_line = q("07_penjualan_per_productline.sql")
df_cust = q("08_top_pelanggan.sql")
df_stok = q("09_stok_vs_terjual.sql")
df_kantor = q("10_penjualan_per_kantor.sql")
df_bayar = q("11_penjualan_vs_pembayaran_tahunan.sql")

# KPI
p_name, p_qty = top_names(df_laris, "produk", "unit_terjual")
f_name, f_val = top_names(df_profit, "produk", "keuntungan")
e_name, e_val = top_names(df_emp, "karyawan", "total_penjualan")

k1, k2, k3 = st.columns(3)
with k1:
    kpi_card("Produk terlaris", p_name, f"{num(p_qty)} unit terjual", "🏆", "KPI 1")
with k2:
    kpi_card("Produk dengan keuntungan tertinggi", f_name, f"Keuntungan {usd(f_val)}", "💎", "KPI 2")
with k3:
    kpi_card("Karyawan dengan penjualan terbanyak", e_name, f"Penjualan {usd(e_val)}", "🧑‍💼", "KPI 3")

st.caption((f"Total penjualan {usd(kpi['total_penjualan'])} · total keuntungan {usd(kpi['total_keuntungan'])} · "
            f"{num(kpi['jumlah_pesanan'])} pesanan · {num(kpi['jumlah_pelanggan'])} pelanggan").replace("$", r"\$"))

# grafik utama 
# KPI 1: produk terlaris 
if not empty_notice(df_laris):
    d = df_laris.head(10).sort_values("unit_terjual").copy()
    d["label"] = d["produk"].where(d["produk"].str.len() <= 30, d["produk"].str[:29] + "…")
    fig = px.bar(d, x="unit_terjual", y="label", orientation="h", text="unit_terjual",
                 title="KPI 1 · Top 10 Produk Terlaris (unit)", hover_data=["produk", "lini_produk"],
                 category_orders={"label": d["label"].tolist()[::-1]},
                 labels={"unit_terjual": "Unit terjual", "label": "", "produk": "Produk", "lini_produk": "Lini"})
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    st.plotly_chart(style_fig(fig, 360), width="stretch")

# KPI 2: produk keuntungan tertinggi 
if not empty_notice(df_profit):
    d = df_profit.head(10).copy()
    d["label"] = d["produk"].where(d["produk"].str.len() <= 22, d["produk"].str[:21] + "…")
    fig = px.bar(d, x="label", y="keuntungan", text="keuntungan", hover_data=["produk"],
                 title="KPI 2 · Top 10 Produk berdasarkan Keuntungan (USD)",
                 labels={"keuntungan": "Keuntungan (USD)", "label": "", "produk": "Produk"})
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False,
                      marker_color="#0F766E")
    fig.update_xaxes(tickangle=-30)
    st.plotly_chart(style_fig(fig, 360), width="stretch")

# KPI 3: karyawan penjualan terbanyak 
if not empty_notice(df_emp):
    top = top_n_lainnya(df_emp, "karyawan", "total_penjualan", 6)
    fig = px.pie(top, names="karyawan", values="total_penjualan", hole=0.5,
                 title="KPI 3 · Kontribusi Penjualan per Karyawan")
    fig.update_traces(textinfo="percent", sort=False)
    st.plotly_chart(style_fig(fig, 360, legend=True), width="stretch")

# tabel + insight
tcol, icol = st.columns([1.6, 1])
with tcol:
    with st.container(border=True, key="card_tabel"):
        st.markdown('<div class="sec-title">📋 Tabel Hasil Analisis</div>', unsafe_allow_html=True)
        tabel = {
            "Produk terlaris (KPI 1)": df_laris,
            "Produk berdasarkan keuntungan (KPI 2)": df_profit,
            "Karyawan berdasarkan penjualan (KPI 3)": df_emp,
            "Penjualan per negara": df_negara,
            "Penjualan per lini produk": df_line,
            "Top pelanggan": df_cust,
            "Penjualan per kantor": df_kantor,
            "Penjualan vs pembayaran tahunan": df_bayar,
            "Stok vs unit terjual": df_stok,
        }
        pilih = st.selectbox("Pilih tabel", list(tabel), key=K + "tabel")
        dfx = rapikan_kolom(tabel[pilih])
        st.dataframe(dfx, width="stretch", hide_index=True, height=330,
                     column_config={
                         "Unit Terjual": st.column_config.NumberColumn(format="%d"),
                         "Penjualan (USD)": st.column_config.NumberColumn(format="$%.2f"),
                         "Total Penjualan (USD)": st.column_config.NumberColumn(format="$%.2f"),
                         "Keuntungan (USD)": st.column_config.NumberColumn(format="$%.2f"),
                         "Pembayaran (USD)": st.column_config.NumberColumn(format="$%.2f"),
                     })
        b1, b2 = st.columns([1, 2], vertical_alignment="center")
        b1.download_button("⬇ Unduh CSV", dfx.to_csv(index=False).encode("utf-8"),
                           file_name=f"classicmodels_{pilih[:20].replace(' ', '_').lower()}.csv", mime="text/csv")
        b2.caption(f"{len(dfx):,} baris · {len(dfx.columns)} kolom")

with icol:
    with st.container(border=True, key="card_insight"):
        st.markdown('<div class="sec-title">💡 Insight Utama</div>', unsafe_allow_html=True)
        insights = []
        if not df_laris.empty and not df_profit.empty:
            t, p = df_laris.iloc[0], df_profit.iloc[0]
            if t["kode"] == p["kode"]:
                insights.append(f"**{p['produk']}** adalah produk terlaris sekaligus paling menguntungkan: "
                                f"{num(t['unit_terjual'])} unit terjual, keuntungan {usd(p['keuntungan'])} "
                                f"(margin {pct(p['margin_persen'])}).")
            else:
                insights.append(f"**{t['produk']}** adalah produk terlaris dengan {num(t['unit_terjual'])} unit "
                                f"(lini {t['lini_produk']}).")
                insights.append(f"**{p['produk']}** memberi keuntungan tertinggi, {usd(p['keuntungan'])} "
                                f"dengan margin {pct(p['margin_persen'])}.")
                insights.append("Produk terlaris **bukan** produk paling menguntungkan: volume penjualan tinggi "
                                "tidak selalu sama dengan laba tertinggi.")
        if not df_emp.empty:
            r = df_emp.iloc[0]
            tot = df_emp["total_penjualan"].sum()
            insights.append(f"**{r['karyawan']}** ({r['kantor']}) mencatat penjualan terbesar: {usd(r['total_penjualan'])}, "
                            f"atau {pct(100 * r['total_penjualan'] / tot)} dari total penjualan seluruh tenaga penjualan.")
        if not df_line.empty:
            r = df_line.iloc[0]
            tot = df_line["penjualan"].sum()
            insights.append(f"Lini **{r['lini_produk']}** menyumbang {pct(100 * r['penjualan'] / tot)} penjualan.")
        if not df_negara.empty:
            r = df_negara.iloc[0]
            tot = df_negara["penjualan"].sum()
            insights.append(f"Negara **{r['negara']}** adalah pasar terbesar ({pct(100 * r['penjualan'] / tot)} dari penjualan).")
        if not df_tren.empty:
            r = df_tren.loc[df_tren["penjualan"].idxmax()]
            insights.append(f"Penjualan bulanan puncak terjadi pada **{r['periode']}** ({usd(r['penjualan'])}).")

        if insights:
            items = "".join(f'<div class="insight">{to_html(i)}</div>' for i in insights)
            st.markdown(f'<div class="insights">{items}</div>', unsafe_allow_html=True)
        else:
            st.write("Tidak ada insight untuk kombinasi filter ini.")
        st.caption("Dihitung otomatis dari hasil query dan mengikuti filter yang dipilih.")