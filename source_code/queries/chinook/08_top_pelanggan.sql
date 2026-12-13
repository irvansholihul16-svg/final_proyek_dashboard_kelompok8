-- Pelanggan dengan total belanja tertinggi
SELECT
    CONCAT(c.FirstName, ' ', c.LastName)       AS pelanggan,
    c.Country                                  AS negara,
    COUNT(DISTINCT i.InvoiceId)                AS jumlah_transaksi,
    ROUND(SUM(il.UnitPrice * il.Quantity), 2)  AS total_belanja
FROM customer c
JOIN invoice i      ON i.CustomerId = c.CustomerId
JOIN invoiceline il ON il.InvoiceId = i.InvoiceId
JOIN track t        ON t.TrackId    = il.TrackId
LEFT JOIN genre g   ON g.GenreId    = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre)
GROUP BY c.CustomerId, c.FirstName, c.LastName, c.Country
HAVING SUM(il.UnitPrice * il.Quantity) > 0
ORDER BY total_belanja DESC;
