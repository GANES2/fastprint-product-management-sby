# Fastprint Product Management

Aplikasi web untuk manajemen data produk Fastprint Indonesia menggunakan Django dan MySQL.

## Fitur

- **Sync API** - Ambil data produk dari API Fastprint
- **CRUD Produk** - Tambah, edit, hapus produk
- **Filter Produk** - Tampilkan produk dengan status "bisa dijual"
- **Validasi Form** - Validasi input saat tambah/edit produk
- **Confirm Delete** - Konfirmasi sebelum menghapus produk

## Tech Stack

- Python 3.10+
- Django 4.2
- MySQL 8.0
- HTML/CSS (Custom)

## Instalasi

### 1. Clone Repository

```bash
git clone https://github.com/username/fastprint-product-app.git
cd fastprint-product-app
```

### 2. Setup Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Database MySQL

Buat database di MySQL:

```sql
CREATE DATABASE fastprint_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Konfigurasi Environment

Copy file `.env.example` ke `.env` dan sesuaikan:

```bash
copy .env.example .env
```

Edit `.env`:

```
DB_NAME=fastprint_db
DB_USER=root
DB_PASSWORD=password_anda
DB_HOST=127.0.0.1
DB_PORT=3306
API_USERNAME=username_dari_soal
```

### 6. Migrasi Database

```bash
python manage.py migrate
```

### 7. Sync Data dari API

```bash
python manage.py sync_fastprint
```

### 8. Jalankan Server

```bash
python manage.py runserver
```

Buka http://127.0.0.1:8000 di browser.

## Struktur Database

```
Kategori (id_kategori PK) 1 ──── * Produk (kategori_id FK)
Status   (id_status PK)   1 ──── * Produk (status_id FK)
```

### Tabel

| Tabel | Kolom |
|-------|-------|
| Kategori | id_kategori, nama_kategori |
| Status | id_status, nama_status |
| Produk | id_produk, nama_produk, harga, kategori_id, status_id |

## Screenshot

### Halaman Daftar Produk
![Daftar Produk](screenshot_list.png)

### Form Tambah/Edit
![Form Produk](screenshot_form.png)

### Konfirmasi Hapus
![Confirm Delete](screenshot_delete.png)

## API Endpoint

| Method | URL | Fungsi |
|--------|-----|--------|
| GET | `/` | Daftar semua produk |
| GET | `/bisa-dijual/` | Produk status "bisa dijual" |
| GET | `/tambah/` | Form tambah produk |
| POST | `/tambah/` | Simpan produk baru |
| GET | `/<id>/edit/` | Form edit produk |
| POST | `/<id>/edit/` | Update produk |
| GET | `/<id>/hapus/` | Konfirmasi hapus |
| POST | `/<id>/hapus/` | Hapus produk |
| POST | `/sync/` | Sync dari API |

## License

MIT License
