-- Info database untuk halaman Overview: jumlah tabel dan jumlah record utama
SELECT
    (SELECT COUNT(*) FROM information_schema.tables
      WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE') AS jumlah_tabel,
    (SELECT COUNT(*) FROM invoice)     AS jumlah_transaksi,
    (SELECT COUNT(*) FROM customer)    AS jumlah_pelanggan,
    (SELECT COUNT(*) FROM track)       AS jumlah_lagu;
