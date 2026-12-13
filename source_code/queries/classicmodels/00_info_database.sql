-- Info database untuk halaman Overview: jumlah tabel dan jumlah record utama
SELECT
    (SELECT COUNT(*) FROM information_schema.tables
      WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE') AS jumlah_tabel,
    (SELECT COUNT(*) FROM orders)      AS jumlah_pesanan,
    (SELECT COUNT(*) FROM customers)   AS jumlah_pelanggan,
    (SELECT COUNT(*) FROM products)    AS jumlah_produk;
