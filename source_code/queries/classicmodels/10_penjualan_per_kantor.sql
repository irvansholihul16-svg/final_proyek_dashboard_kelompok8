-- Penjualan per kantor/wilayah melalui sales rep (JOIN offices-employees-customers-orders)
SELECT
    ofc.city                                               AS kantor,
    ofc.territory                                          AS wilayah,
    COUNT(DISTINCT e.employeeNumber)                       AS jumlah_sales_rep,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)       AS penjualan
FROM offices ofc
JOIN employees e  ON e.officeCode = ofc.officeCode
JOIN customers c  ON c.salesRepEmployeeNumber = e.employeeNumber
JOIN orders o     ON o.customerNumber = c.customerNumber
JOIN orderdetails od ON od.orderNumber = o.orderNumber
JOIN products p   ON p.productCode = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY ofc.officeCode, ofc.city, ofc.territory
ORDER BY penjualan DESC;
