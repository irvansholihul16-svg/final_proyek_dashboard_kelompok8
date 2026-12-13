-- Artis dengan pendapatan penjualan tertinggi (JOIN 6 tabel)
SELECT
    ar.Name                                    AS artis,
    SUM(il.Quantity)                           AS lagu_terjual,
    ROUND(SUM(il.UnitPrice * il.Quantity), 2)  AS pendapatan
FROM invoiceline il
JOIN invoice i      ON i.InvoiceId = il.InvoiceId
JOIN track t        ON t.TrackId   = il.TrackId
JOIN album al       ON al.AlbumId  = t.AlbumId
JOIN artist ar      ON ar.ArtistId = al.ArtistId
LEFT JOIN genre g   ON g.GenreId   = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre)
GROUP BY ar.ArtistId, ar.Name
ORDER BY pendapatan DESC, lagu_terjual DESC;
