-- Penjualan per negara pelanggan
SELECT
    c.country                                              AS negara,
    COUNT(DISTINCT c.customerNumber)                       AS jumlah_pelanggan,
    COUNT(DISTINCT o.orderNumber)                          AS jumlah_pesanan,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)       AS penjualan
FROM orderdetails od
JOIN orders o     ON o.orderNumber  = od.orderNumber
JOIN customers c  ON c.customerNumber = o.customerNumber
JOIN products p   ON p.productCode  = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY c.country
ORDER BY penjualan DESC;
