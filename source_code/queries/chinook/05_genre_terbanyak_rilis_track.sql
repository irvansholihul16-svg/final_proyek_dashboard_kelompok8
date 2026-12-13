--  dengan musik (track) paling banyak dirilis/dibuat di katalog
-- Catatan: tabel track tidak memiliki tanggal rilis, sehingga "paling sering rilis" = jumlah track terbanyak per genre
SELECT
    g.Name                                                  AS genre,
    COUNT(t.TrackId)                                        AS jumlah_track,
    ROUND(100 * COUNT(t.TrackId) / SUM(COUNT(t.TrackId)) OVER (), 2) AS persen_katalog
FROM genre g
JOIN track t ON t.GenreId = g.GenreId
GROUP BY g.GenreId, g.Name
ORDER BY jumlah_track DESC;
