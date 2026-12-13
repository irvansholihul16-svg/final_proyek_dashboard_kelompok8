-- Pendapatan, transaksi, dan pelanggan per negara
SELECT
    i.BillingCountry                           AS negara,
    ROUND(SUM(il.UnitPrice * il.Quantity), 2)  AS pendapatan,
    COUNT(DISTINCT i.InvoiceId)                AS jumlah_transaksi,
    COUNT(DISTINCT i.CustomerId)               AS jumlah_pelanggan
FROM invoiceline il
JOIN invoice i      ON i.InvoiceId = il.InvoiceId
JOIN track t        ON t.TrackId   = il.TrackId
LEFT JOIN genre g   ON g.GenreId   = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre)
GROUP BY i.BillingCountry
ORDER BY pendapatan DESC;
