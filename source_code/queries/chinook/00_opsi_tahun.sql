-- Opsi filter: daftar tahun transaksi yang tersedia
SELECT DISTINCT YEAR(InvoiceDate) AS tahun FROM invoice ORDER BY tahun;
