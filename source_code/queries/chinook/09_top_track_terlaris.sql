-- Lagu (track) terlaris
SELECT
    t.Name                                     AS lagu,
    ar.Name                                    AS artis,
    COALESCE(g.Name, 'Tanpa Genre')            AS genre,
    SUM(il.Quantity)                           AS terjual,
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
GROUP BY t.TrackId, t.Name, ar.Name, g.Name
ORDER BY terjual DESC, pendapatan DESC, lagu;
