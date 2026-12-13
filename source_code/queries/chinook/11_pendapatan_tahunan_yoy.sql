-- Pendapatan per tahun + pertumbuhan year-over-year 
WITH tahunan AS (
    SELECT
        YEAR(i.InvoiceDate)                        AS tahun,
        ROUND(SUM(il.UnitPrice * il.Quantity), 2)  AS pendapatan
    FROM invoiceline il
    JOIN invoice i      ON i.InvoiceId = il.InvoiceId
    JOIN track t        ON t.TrackId   = il.TrackId
    LEFT JOIN genre g   ON g.GenreId   = t.GenreId
    WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
      AND (:country = 'Semua' OR i.BillingCountry = :country)
      AND (:genre   = 'Semua' OR g.Name = :genre)
    GROUP BY YEAR(i.InvoiceDate)
)
SELECT
    tahun,
    pendapatan,
    ROUND(100 * (pendapatan - LAG(pendapatan) OVER (ORDER BY tahun))
              / LAG(pendapatan) OVER (ORDER BY tahun), 2) AS pertumbuhan_persen
FROM tahunan
ORDER BY tahun;
