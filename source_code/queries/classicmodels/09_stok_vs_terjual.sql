-- Perbandingan stok tersisa vs unit terjual per produk (scatter plot)
-- Nested join: orderdetails & orders digabung dulu, baru di-LEFT JOIN ke products,
-- sehingga filter tahun/status benar-benar membuang baris pesanan (bukan hanya mengosongkan kolom orders).
SELECT
    p.productCode                                         AS kode,
    p.productName                                         AS produk,
    p.productLine                                         AS lini_produk,
    p.quantityInStock                                     AS stok,
    COALESCE(SUM(od.quantityOrdered), 0)                  AS unit_terjual
FROM products p
LEFT JOIN (orderdetails od
           JOIN orders o     ON o.orderNumber = od.orderNumber
           JOIN customers c  ON c.customerNumber = o.customerNumber)
       ON od.productCode = p.productCode
      AND YEAR(o.orderDate) BETWEEN :y1 AND :y2
      AND (:country = 'Semua' OR c.country = :country)
      AND (:excl_cancel = 0 OR o.status <> 'Cancelled')
WHERE (:line = 'Semua' OR p.productLine = :line)
GROUP BY p.productCode, p.productName, p.productLine, p.quantityInStock
ORDER BY unit_terjual DESC;
