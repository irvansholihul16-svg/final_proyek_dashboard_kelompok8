"""Halaman Tentang: teknologi, versi database, definisi KPI, ERD."""
from pathlib import Path

import streamlit as st

DB_VERSION = [
    "Chinook (dump phpMyAdmin 5.2.1, MariaDB 10.4.32) - 11 tabel",
    "Classicmodels (dump phpMyAdmin 5.2.1, MariaDB 10.4.32) - 8 tabel",
]

st.title("ℹ️ Tentang Aplikasi")


st.subheader("Teknologi")
st.markdown("Python · Streamlit · pandas · SQLAlchemy + PyMySQL · Plotly · MySQL/MariaDB")

st.subheader("Versi Database")
for v in DB_VERSION:
    st.markdown(f"- {v}")

st.subheader("Definisi KPI")
st.markdown(
    """
| Database | KPI | Definisi |
|---|---|---|
| Chinook | Genre terlaris | Genre dengan jumlah lagu terjual terbanyak (`SUM(invoiceline.Quantity)`) |
| Chinook | Total pendapatan | `SUM(UnitPrice × Quantity)` seluruh `invoiceline` (hasilnya sama dengan `SUM(invoice.Total)`) |
| Chinook | Artis album terbanyak | `COUNT(DISTINCT album)` per artis, dihitung dari album yang lagunya terjual sesuai filter |
| Classicmodels | Produk terlaris | `SUM(quantityOrdered)` per produk |
| Classicmodels | Produk keuntungan tertinggi | `SUM((priceEach − buyPrice) × quantityOrdered)` per produk |
| Classicmodels | Karyawan penjualan terbanyak | `SUM(quantityOrdered × priceEach)` dari pelanggan yang ditangani tenaga penjualan (sales rep) |
"""
)
st.caption("Pada Classicmodels, pesanan berstatus *Cancelled* dikecualikan secara default (dapat dimatikan lewat filter).")
st.caption("Semua KPI dihitung ulang mengikuti filter tahun, negara, dan filter tambahan yang dipilih di masing-masing dashboard.")