-- KPI 3: Artis dengan jumlah album terbanyak
SELECT ar.ArtistId,
       ar.Name AS artis,
       COUNT(DISTINCT al.AlbumId) AS jumlah_album
FROM invoiceline il
JOIN invoice i  ON i.InvoiceId  = il.InvoiceId
JOIN track t    ON t.TrackId    = il.TrackId
JOIN album al   ON al.AlbumId   = t.AlbumId
JOIN artist ar  ON ar.ArtistId  = al.ArtistId
LEFT JOIN genre g ON g.GenreId  = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre)
GROUP BY ar.ArtistId, ar.Name
HAVING COUNT(DISTINCT al.AlbumId) >= :min_album
ORDER BY jumlah_album DESC, artis;
