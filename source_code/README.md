# Database Analytics Dashboard (Chinook + ClassicModels)

Aplikasi dashboard analitik interaktif berbasis **Python dan Streamlit** yang mengolah dua database relasional, yaitu **Chinook** (toko musik digital) dan **ClassicModels** (penjualan model kendaraan koleksi). Data diambil dan diolah menggunakan query **SQL** dengan operasi JOIN, fungsi agregasi, GROUP BY, ORDER BY, dan filtering. Hasil pengolahan kemudian disajikan dalam bentuk KPI, grafik interaktif, tabel, dan insight otomatis.

Dikembangkan di Universitas Negeri Yogyakarta. Identitas pengembang dapat dilihat pada halaman Overview.

## Fitur

- **Halaman Overview:** menampilkan identitas pengembang, ringkasan kedua database, tujuan proyek, status koneksi database, dan navigasi dashboard.
- **Dashboard Chinook dan ClassicModels**, masing-masing dilengkapi dengan:
  - 3 kartu KPI beserta grafik pendukungnya.
  - Filter interaktif berdasarkan tahun, negara, dan kategori tambahan sesuai database.
  - Tombol reset untuk mengembalikan pilihan filter ke pengaturan awal.
  - Tabel hasil analisis yang dapat dipilih dan diunduh dalam format CSV.
  - Insight utama yang dihitung berdasarkan hasil analisis dan menyesuaikan filter.
- **Halaman Tentang:** menampilkan teknologi yang digunakan, versi database, serta penjelasan definisi KPI.

## KPI

| Database | KPI |
|---|---|
| Chinook | Genre terlaris · Total pendapatan · Artis dengan album terbanyak |
| ClassicModels | Produk terlaris · Produk dengan keuntungan tertinggi · Karyawan dengan penjualan terbanyak |

Selain KPI utama, dashboard Chinook menyediakan analisis tambahan mengenai jumlah track berdasarkan genre untuk melihat komposisi genre dalam katalog musik.

## Prasyarat

Sebelum menjalankan aplikasi, pastikan perangkat telah memiliki:

- Python versi 3.10 atau lebih baru.
- MySQL 8 atau MariaDB 10.4 atau lebih baru.
- XAMPP atau server database lokal lainnya.
- Berkas database `chinook.sql` dan `classicmodels.sql`.

## Sumber Database

Database yang digunakan dalam proyek ini berasal dari sumber berikut:

- **Chinook (toko musik digital):** <https://github.com/lerocha/chinook-database>
- **ClassicModels (penjualan model kendaraan koleksi):** <https://www.mysqltutorial.org/getting-started-with-mysql/mysql-sample-database/>

## Instalasi dan Menjalankan Aplikasi

### 1. Impor Database

Buat dua database kosong melalui phpMyAdmin dengan nama:

- `chinook`
- `classicmodels`

Selanjutnya, impor masing-masing berkas SQL ke database yang sesuai:

- `chinook.sql` ke database `chinook`.
- `classicmodels.sql` ke database `classicmodels`.

Proses impor dapat dilakukan melalui tab **Import** pada phpMyAdmin atau menggunakan terminal. Panduan impor lebih lengkap tersedia pada berkas `../database/petunjuk_import_database.md`.

### 2. Pasang Dependensi

Buka terminal pada folder proyek, kemudian jalankan perintah berikut:

```bash
cd source_code

python -m venv .venv
```

Aktifkan lingkungan virtual sesuai sistem operasi:

**Windows:**

```bash
.venv\Scripts\activate
```

**Mac/Linux:**

```bash
source .venv/bin/activate
```

Pasang seluruh pustaka yang dibutuhkan melalui `requirements.txt`:

```bash
pip install -r requirements.txt
```

Pustaka yang digunakan meliputi Streamlit, pandas, Plotly, SQLAlchemy, PyMySQL, dan python-dotenv.

### 3. Atur Koneksi Database

Buat berkas `.env` berdasarkan `.env.example` yang tersedia.

**Windows:**

```cmd
copy .env.example .env
```

**Mac/Linux:**

```bash
cp .env.example .env
```

Buka berkas `.env`, kemudian sesuaikan informasi koneksi dengan konfigurasi MySQL/MariaDB pada komputer yang digunakan.

Contoh konfigurasi:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_CHINOOK=chinook
DB_CLASSICMODELS=classicmodels
```

Keterangan:

- `DB_HOST`: alamat server database.
- `DB_PORT`: port yang digunakan server database.
- `DB_USER`: nama pengguna database.
- `DB_PASSWORD`: kata sandi pengguna database.
- `DB_CHINOOK`: nama database Chinook.
- `DB_CLASSICMODELS`: nama database ClassicModels.

Pada konfigurasi standar XAMPP, nama pengguna biasanya `root` dengan kata sandi kosong. Sesuaikan pengaturan tersebut apabila konfigurasi database berbeda.

### 4. Jalankan Aplikasi

Pastikan server MySQL/MariaDB sudah aktif dan kedua database berhasil diimpor.

Jalankan aplikasi melalui terminal pada folder `source_code` menggunakan perintah:

```bash
streamlit run app.py
```

Setelah aplikasi berjalan, buka browser dan akses alamat:

<http://localhost:8501>

Halaman Overview akan menampilkan status koneksi masing-masing database. Apabila kedua database berhasil diakses, status akan menunjukkan **Terhubung**.

## Menyesuaikan Identitas Pengembang

Identitas pengembang dapat disesuaikan melalui file `pages/overview.py`.

Cari daftar `PENGEMBANG`, kemudian ubah nama dan NIM sesuai identitas anggota kelompok.

Pastikan seluruh nilai sementara seperti `ISI_NIM` sudah diganti sebelum aplikasi dikumpulkan.

## Struktur Folder

```text
source_code/
├── app.py
├── assets/
│   └── style.css
├── pages/
│   ├── overview.py
│   ├── chinook.py
│   ├── classicmodels.py
│   └── tentang.py
├── queries/
│   ├── chinook/
│   │   ├── 00_info_database.sql
│   │   ├── 00_opsi_genre.sql
│   │   ├── 00_opsi_negara.sql
│   │   ├── 00_opsi_tahun.sql
│   │   └── ... query analisis lainnya
│   └── classicmodels/
│       ├── 00_info_database.sql
│       ├── 00_opsi_negara.sql
│       └── ... query analisis lainnya
├── requirements.txt
├── .env.example
└── README.md
```

Keterangan:

- `app.py`: mengatur navigasi dan sidebar aplikasi.
- `assets/`: menyimpan file pendukung tampilan, termasuk CSS.
- `pages/`: menyimpan halaman Overview, dashboard Chinook, dashboard ClassicModels, dan halaman Tentang.
- `queries/chinook/`: menyimpan query SQL untuk analisis database Chinook serta query pembantu untuk menyediakan pilihan filter.
- `queries/classicmodels/`: menyimpan query SQL untuk analisis database ClassicModels serta query pembantu untuk menyediakan pilihan filter.
- `requirements.txt`: berisi daftar pustaka Python yang dibutuhkan.
- `.env.example`: menyediakan contoh konfigurasi koneksi database.
- `README.md`: berisi dokumentasi dan panduan penggunaan aplikasi.

Setiap halaman dashboard memiliki fungsi koneksi database, pembacaan query SQL, serta komponen tampilan yang diperlukan. Informasi koneksi dibaca dari `.env`, sedangkan query SQL disimpan terpisah dalam folder `queries/` agar lebih mudah dikelola.

## Definisi KPI

### Chinook

- **Genre terlaris:** genre dengan jumlah lagu terjual tertinggi berdasarkan `SUM(invoiceline.Quantity)`.
- **Total pendapatan:** jumlah pendapatan transaksi berdasarkan `SUM(invoice.Total)` sesuai cakupan data yang dianalisis.
- **Artis dengan album terbanyak:** artis dengan jumlah album berbeda terbanyak berdasarkan `COUNT(DISTINCT album.AlbumId)`, dengan memperhitungkan album yang memiliki lagu terjual sesuai filter yang dipilih.
- **Analisis tambahan:** jumlah track berdasarkan genre digunakan untuk melihat komposisi genre dalam katalog. Analisis ini tidak mengikuti filter tahun dan negara karena menggunakan data katalog track, bukan data transaksi.

### ClassicModels

- **Produk terlaris:** produk dengan total unit terjual tertinggi berdasarkan `SUM(orderdetails.quantityOrdered)`.
- **Produk dengan keuntungan tertinggi:** produk dengan total keuntungan terbesar berdasarkan `SUM((orderdetails.priceEach - products.buyPrice) × orderdetails.quantityOrdered)`.
- **Karyawan dengan penjualan terbanyak:** sales representative dengan total nilai penjualan tertinggi berdasarkan `SUM(orderdetails.quantityOrdered × orderdetails.priceEach)` melalui relasi pelanggan yang ditangani.
- **Status pesanan:** pesanan berstatus `Cancelled` dikecualikan secara bawaan dan dapat disertakan kembali melalui pilihan filter status.

Seluruh nilai uang pada dashboard menggunakan mata uang **Dolar Amerika Serikat (USD)**.

## Catatan

- Hasil query disimpan sementara menggunakan fitur *cache* Streamlit selama 10 menit. Apabila data pada database diubah, hasil dashboard dapat tetap menampilkan data sebelumnya sampai masa cache berakhir. Untuk memperbarui hasil, pengguna dapat membersihkan cache melalui menu aplikasi atau menjalankan ulang aplikasi.
- Komposisi genre pada katalog Chinook tidak mengikuti filter tahun dan negara karena perhitungannya menggunakan tabel `track`, yang tidak memiliki informasi tanggal transaksi.
- KPI artis dengan album terbanyak menggunakan data album yang memiliki lagu terjual sesuai cakupan filter. Oleh karena itu, hasilnya dapat berbeda dari perhitungan seluruh album dalam katalog.
- Perhitungan keuntungan pada ClassicModels merupakan keuntungan berdasarkan selisih harga jual dan harga beli produk. Perhitungan belum memperhitungkan biaya operasional, pajak, maupun biaya pengiriman sehingga tidak dapat diartikan sebagai laba bersih.
- Penjualan karyawan dihitung berdasarkan transaksi pelanggan yang terhubung dengan sales representative pada database.

## Pemecahan Masalah

- **Tidak dapat terhubung ke database:** pastikan layanan MySQL/MariaDB sedang berjalan, konfigurasi `.env` sudah benar, dan kedua database telah diimpor.
- **Nama database berbeda:** sesuaikan nilai `DB_CHINOOK` atau `DB_CLASSICMODELS` pada berkas `.env`.
- **Port database berbeda:** ubah nilai `DB_PORT` sesuai port MySQL/MariaDB yang digunakan.
- **Error `width="stretch"`:** perbarui Streamlit ke versi 1.50 atau lebih baru menggunakan perintah:

```bash
pip install -U "streamlit>=1.50"
```

- **Perubahan tampilan atau ikon belum muncul:** lakukan refresh browser menggunakan `Ctrl + Shift + R`.
- **Data belum berubah setelah database diperbarui:** bersihkan cache Streamlit atau jalankan ulang aplikasi.

## Keamanan Konfigurasi

Informasi koneksi database disimpan secara terpisah dalam berkas `.env` dan tidak dituliskan secara langsung dalam source code.

Berkas `.env` berisi informasi koneksi pribadi sehingga **tidak boleh disertakan dalam pengumpulan source code atau diunggah ke repository publik**.

Gunakan `.env.example` sebagai contoh konfigurasi yang dapat disesuaikan oleh pengguna lain.
