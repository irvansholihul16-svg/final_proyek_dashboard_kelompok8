-- KPI 1: Produk terlaris (berdasarkan jumlah unit terjual)
SELECT
    p.productCode                                         AS kode,
    p.productName                                         AS produk,
    p.productLine                                         AS lini_produk,
    SUM(od.quantityOrdered)                               AS unit_terjual,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)      AS penjualan
FROM orderdetails od
JOIN orders o     ON o.orderNumber  = od.orderNumber
JOIN customers c  ON c.customerNumber = o.customerNumber
JOIN products p   ON p.productCode  = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY p.productCode, p.productName, p.productLine
ORDER BY unit_terjual DESC, penjualan DESC;
