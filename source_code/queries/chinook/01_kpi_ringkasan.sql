-- KPI 2: Total pendapatan seluruh transaksi (+ jumlah transaksi, pelanggan, lagu terjual)
-- Pendapatan dihitung dari invoiceline (UnitPrice x Quantity); hasilnya identik dengan SUM(invoice.Total)
SELECT
    ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS total_pendapatan,
    COUNT(DISTINCT i.InvoiceId)               AS jumlah_transaksi,
    COUNT(DISTINCT i.CustomerId)              AS jumlah_pelanggan,
    COALESCE(SUM(il.Quantity), 0)             AS lagu_terjual
FROM invoiceline il
JOIN invoice i      ON i.InvoiceId = il.InvoiceId
JOIN track t        ON t.TrackId   = il.TrackId
LEFT JOIN genre g   ON g.GenreId   = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre);
