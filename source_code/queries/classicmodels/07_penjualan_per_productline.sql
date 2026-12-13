-- Penjualan, keuntungan, dan margin per lini produk
SELECT
    p.productLine                                                        AS lini_produk,
    SUM(od.quantityOrdered)                                              AS unit_terjual,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)                     AS penjualan,
    ROUND(SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)), 2)      AS keuntungan,
    ROUND(100 * SUM(od.quantityOrdered * (od.priceEach - p.buyPrice))
              / SUM(od.quantityOrdered * od.priceEach), 2)               AS margin_persen
FROM orderdetails od
JOIN orders o     ON o.orderNumber  = od.orderNumber
JOIN customers c  ON c.customerNumber = o.customerNumber
JOIN products p   ON p.productCode  = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY p.productLine
ORDER BY penjualan DESC;
