-- Tren penjualan dan keuntungan per bulan
SELECT
    DATE_FORMAT(o.orderDate, '%Y-%m')                                      AS periode,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)                       AS penjualan,
    ROUND(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 2)        AS keuntungan,
    COUNT(DISTINCT o.orderNumber)                                          AS jumlah_pesanan
FROM orderdetails od
JOIN orders o     ON o.orderNumber  = od.orderNumber
JOIN customers c  ON c.customerNumber = o.customerNumber
JOIN products p   ON p.productCode  = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY periode
ORDER BY periode;
