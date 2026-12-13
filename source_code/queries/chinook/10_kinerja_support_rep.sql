-- Pendapatan dari pelanggan yang ditangani tiap karyawan support (JOIN employee-customer-invoice)
SELECT
    CONCAT(e.FirstName, ' ', e.LastName)       AS karyawan,
    e.Title                                    AS jabatan,
    COUNT(DISTINCT c.CustomerId)               AS jumlah_pelanggan,
    ROUND(SUM(il.UnitPrice * il.Quantity), 2)  AS pendapatan
FROM employee e
JOIN customer c     ON c.SupportRepId = e.EmployeeId
JOIN invoice i      ON i.CustomerId   = c.CustomerId
JOIN invoiceline il ON il.InvoiceId   = i.InvoiceId
JOIN track t        ON t.TrackId      = il.TrackId
LEFT JOIN genre g   ON g.GenreId      = t.GenreId
WHERE YEAR(i.InvoiceDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR i.BillingCountry = :country)
  AND (:genre   = 'Semua' OR g.Name = :genre)
GROUP BY e.EmployeeId, e.FirstName, e.LastName, e.Title
ORDER BY pendapatan DESC;
