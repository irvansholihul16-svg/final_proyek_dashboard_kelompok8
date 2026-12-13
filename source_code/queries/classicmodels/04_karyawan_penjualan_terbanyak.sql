-- KPI 3: Karyawan (sales rep) dengan penjualan terbanyak
-- Rantai relasi: employees -> customers (salesRepEmployeeNumber) -> orders -> orderdetails -> products
SELECT
    e.employeeNumber                                       AS id_karyawan,
    CONCAT(e.firstName, ' ', e.lastName)                   AS karyawan,
    e.jobTitle                                             AS jabatan,
    ofc.city                                               AS kantor,
    COUNT(DISTINCT c.customerNumber)                       AS jumlah_pelanggan,
    COUNT(DISTINCT o.orderNumber)                          AS jumlah_pesanan,
    ROUND(SUM(od.quantityOrdered * od.priceEach), 2)       AS total_penjualan
FROM employees e
JOIN offices ofc  ON ofc.officeCode = e.officeCode
JOIN customers c  ON c.salesRepEmployeeNumber = e.employeeNumber
JOIN orders o     ON o.customerNumber = c.customerNumber
JOIN orderdetails od ON od.orderNumber = o.orderNumber
JOIN products p   ON p.productCode = od.productCode
WHERE YEAR(o.orderDate) BETWEEN :y1 AND :y2
  AND (:country = 'Semua' OR c.country = :country)
  AND (:line    = 'Semua' OR p.productLine = :line)
  AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
GROUP BY e.employeeNumber, e.firstName, e.lastName, e.jobTitle, ofc.city
ORDER BY total_penjualan DESC;
