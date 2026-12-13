-- Opsi filter: daftar tahun pesanan
SELECT DISTINCT YEAR(orderDate) AS tahun FROM orders ORDER BY tahun;
