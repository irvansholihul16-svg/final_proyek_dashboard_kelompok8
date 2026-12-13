-- KPI 1: Genre terlaris (berdasarkan jumlah lagu terjual, pendapatan sebagai pembanding)
SELECT
    COALESCE(g.Name, 'Tanpa Genre')            AS genre,
    SUM(il.Quantity)                           AS lagu_terjual,
    ROUND(SUM(il.UnitPrice * il.Quantity), 2)  AS pendapatan
FROM invoiceline il
JOIN invoice i      ON i.InvoiceId = il.InvoiceId
JOIN track t        ON t.TrackId   = il.TrackId
LEFT JOIN genre g   ON g.GenreId   = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre)
GROUP BY g.GenreId, g.Name
ORDER BY lagu_terjual DESC, pendapatan DESC;
