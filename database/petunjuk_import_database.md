# Petunjuk Impor Database Chinook dan ClassicModels

Dokumen ini menjelaskan cara menyiapkan database **Chinook** dan **ClassicModels** agar dapat digunakan oleh aplikasi Dashboard Analytics.

## 1. Persiapan Server Database

1. Jalankan XAMPP Control Panel atau server MariaDB/MySQL yang digunakan.
2. Aktifkan layanan MySQL/MariaDB.
3. Pastikan server database sudah berjalan sebelum melakukan impor.
4. Buka phpMyAdmin melalui tombol **Admin** pada baris MySQL di XAMPP Control Panel. Jika menggunakan alamat browser secara langsung, sesuaikan alamat dan port dengan konfigurasi Apache pada komputer.

## 2. Membuat Database

Buat dua database kosong melalui phpMyAdmin.

1. Pilih menu **New**.
2. Buat database bernama `chinook`.
3. Pilih collation `utf8mb4_general_ci` apabila tersedia.
4. Ulangi langkah yang sama untuk membuat database `classicmodels`.

Alternatifnya, jalankan perintah SQL berikut melalui tab SQL:

```sql
CREATE DATABASE chinook
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

CREATE DATABASE classicmodels
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;
```

Jika database dengan nama tersebut sudah ada dan berisi data, jangan membuat ulang atau menghapusnya sebelum memastikan data yang ada sudah dicadangkan. Proses impor sebaiknya dilakukan ke database kosong.

## 3. Mengimpor Berkas Chinook

1. Pilih database `chinook` pada panel sebelah kiri phpMyAdmin.
2. Buka tab **Import**.
3. Klik **Choose File**.
4. Pilih berkas `database/dumps/chinook.sql` dari folder proyek.
5. Pastikan format yang dipilih adalah SQL.
6. Klik **Import** atau **Go**.
7. Tunggu hingga phpMyAdmin menampilkan pemberitahuan bahwa proses impor selesai.

## 4. Mengimpor Berkas ClassicModels

1. Pilih database `classicmodels` pada panel sebelah kiri phpMyAdmin.
2. Buka tab **Import**.
3. Klik **Choose File**.
4. Pilih berkas `database/dumps/classicmodels.sql`.
5. Pastikan format yang dipilih adalah SQL.
6. Klik **Import** atau **Go**.
7. Tunggu hingga proses impor selesai.

**Penting:** pastikan `chinook.sql` diimpor ke database `chinook` dan `classicmodels.sql` diimpor ke database `classicmodels`, bukan tertukar.

## 5. Memeriksa Hasil Impor

Setelah impor selesai, periksa daftar tabel pada masing-masing database. Chinook seharusnya memiliki 11 tabel, sedangkan ClassicModels memiliki 8 tabel.

Jalankan perintah berikut melalui tab SQL phpMyAdmin untuk memeriksa tabel dan contoh data.

```sql
-- Memeriksa tabel pada database Chinook
USE chinook;
SHOW TABLES;
SELECT COUNT(*) AS jumlah_invoice FROM invoice;

-- Memeriksa tabel pada database ClassicModels
USE classicmodels;
SHOW TABLES;
SELECT COUNT(*) AS jumlah_orders FROM orders;
```

Pastikan query dapat dijalankan tanpa pesan kesalahan dan menghasilkan jumlah data. Pemeriksaan ini merupakan pemeriksaan awal bahwa tabel dan data telah berhasil diimpor.

## 6. Menghubungkan Database ke Aplikasi

Setelah kedua database berhasil diimpor, atur koneksi aplikasi melalui berkas `.env` di dalam folder `source_code`.

Contoh konfigurasi untuk XAMPP dengan akun root tanpa kata sandi:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_CHINOOK=chinook
DB_CLASSICMODELS=classicmodels
```

Sesuaikan host, port, nama pengguna, dan kata sandi dengan konfigurasi server lokal. Jangan membagikan berkas `.env` karena dapat berisi informasi akses database. Untuk pengumpulan source code, sertakan `.env.example`, bukan `.env`.

## 7. Informasi Berkas Dump

Berdasarkan header berkas dump yang disertakan, kedua database diekspor menggunakan phpMyAdmin 5.2.1 pada server MariaDB 10.4.32 dan PHP 8.2.12.

---

Jika proses impor mengalami kendala, pastikan layanan MySQL/MariaDB aktif, database tujuan sudah dipilih dengan benar, dan berkas SQL yang dipilih sesuai dengan nama databasenya.
