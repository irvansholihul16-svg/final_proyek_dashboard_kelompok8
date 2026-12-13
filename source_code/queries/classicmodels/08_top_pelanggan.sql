-- Pelanggan dengan nilai pembelian tertinggi
SELECT
    c.customerName                                         AS pelanggan,
    c.country                                              AS negara,
    COUNT(DISTINCT o.orderNumber)                          AS jumlah_pesanan,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)       AS total_pembelian
FROM customers c
JOIN orders o     ON o.customerNumber = c.customerNumber
JOIN orderdetails od ON od.orderNumber = o.orderNumber
JOIN products p   ON p.productCode = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY c.customerNumber, c.customerName, c.country
HAVING SUM(od.quantityOrdered * od.priceEach) > 0
ORDER BY total_pembelian DESC;
