-- KPI ringkasan: total penjualan, total keuntungan, jumlah pesanan, pelanggan, unit terjual
-- Penjualan = quantityOrdered x priceEach ; Keuntungan = (priceEach - buyPrice) x quantityOrdered
SELECT
    ROUND(COALESCE(SUM(od.quantityOrdered * od.priceEach), 0), 2)                    AS total_penjualan,
    ROUND(COALESCE(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 0), 2)     AS total_keuntungan,
    COUNT(DISTINCT o.orderNumber)                                                    AS jumlah_pesanan,
    COUNT(DISTINCT o.customerNumber)                                                 AS jumlah_pelanggan,
    COALESCE(SUM(od.quantityOrdered), 0)                                             AS unit_terjual
FROM orderdetails od
JOIN orders o     ON o.orderNumber  = od.orderNumber
JOIN customers c  ON c.customerNumber = o.customerNumber
JOIN products p   ON p.productCode  = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled');
