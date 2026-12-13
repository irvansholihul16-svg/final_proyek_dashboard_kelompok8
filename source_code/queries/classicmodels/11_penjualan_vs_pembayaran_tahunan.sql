-- Penjualan (nilai pesanan) vs pembayaran diterima per tahun (CTE + FULL gabung via UNION)
WITH jual AS (
    SELECT YEAR(o.orderDate) AS tahun,
           SUM(od.quantityOrdered * od.priceEach) AS penjualan
    FROM orders o
    JOIN orderdetails od ON od.orderNumber = o.orderNumber
    JOIN customers c     ON c.customerNumber = o.customerNumber
    WHERE (:country = 'Semua' OR c.country = :country)
      AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
    GROUP BY YEAR(o.orderDate)
), bayar AS (
    SELECT YEAR(pm.paymentDate) AS tahun,
           SUM(pm.amount) AS pembayaran
    FROM payments pm
    JOIN customers c ON c.customerNumber = pm.customerNumber
    WHERE (:country = 'Semua' OR c.country = :country)
    GROUP BY YEAR(pm.paymentDate)
), tahun_semua AS (
    SELECT tahun FROM jual UNION SELECT tahun FROM bayar
)
SELECT
    t.tahun,
    ROUND(COALESCE(j.penjualan, 0), 2)  AS penjualan,
    ROUND(COALESCE(b.pembayaran, 0), 2) AS pembayaran
FROM tahun_semua t
LEFT JOIN jual j  ON j.tahun = t.tahun
LEFT JOIN bayar b ON b.tahun = t.tahun
WHERE t.tahun BETWEEN :y1 AND :y2
ORDER BY t.tahun;
