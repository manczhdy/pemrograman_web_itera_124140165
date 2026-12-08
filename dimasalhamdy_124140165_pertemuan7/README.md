# Pertemuan 7 — REST API Category & Product

## Identitas Diri

| Keterangan | Data |
| --- | --- |
| Nama | Dimas Alhamdy |
| NIM | 124140165 |
| Kelas | RB |
| Mata Kuliah | Praktikum Pengembangan Aplikasi Web |
| Pertemuan | 7 — Basis Data: SQLAlchemy, Alembic & Pyramid |

## Deskripsi Aplikasi

Aplikasi ini adalah backend REST API sederhana untuk mengelola **Category**
(kategori) dan **Product** (produk). Aplikasi dibangun dengan **Python
Pyramid**, **SQLAlchemy 2.x**, **Alembic**, **Marshmallow**, dan database
**PostgreSQL 19**. Seluruh operasi CRUD untuk kedua entitas tersedia melalui
endpoint `/api/v1/categories` dan `/api/v1/products`.

Arsitektur aplikasi dipisahkan menjadi beberapa lapisan agar tanggung jawab
setiap bagian jelas:

| Lapisan | Lokasi | Tanggung jawab |
| --- | --- | --- |
| Models | `category_product_api/models/` | Definisi tabel, kolom, foreign key, dan relationship SQLAlchemy. |
| Schemas | `category_product_api/schemas/` | Validasi masukan dan serialisasi keluaran dengan Marshmallow. |
| Services | `category_product_api/services/` | Logika bisnis: baca data aktif, cek duplikat, create, update, dan soft delete. |
| Views | `category_product_api/views/` | Menerima HTTP request, memanggil service + schema, dan mengembalikan response JSON. |
| Migration | `category_product_api/alembic/` | Perubahan skema database yang dikelola Alembic. |
| Tests | `tests/` | Pengujian model dan endpoint dengan pytest + WebTest (SQLite). |

## Alur Kerja

1. Request HTTP masuk ke route di `category_product_api/routes.py`.
2. View memvalidasi body JSON memakai schema Marshmallow.
3. View memanggil service layer; view tidak menulis query SQLAlchemy langsung.
4. Service menjalankan aturan bisnis (cek duplikat, validasi relasi, soft delete)
   dan melakukan `flush()` di dalam transaksi `pyramid_tm`.
5. Hasil dikembalikan sebagai JSON dengan status HTTP yang sesuai
   (`200`, `201`, `204`, `400`, `404`).

## Deskripsi Relasi 2 Model

Relasi utama aplikasi adalah **Category 1 — N Product** (satu kategori memiliki
banyak produk, satu produk hanya milik satu kategori).

- Tabel `categories` memiliki primary key `id`.
- Tabel `products` memiliki kolom `category_id` yang merupakan **foreign key**
  ke `categories.id` dan wajib diisi (`nullable=False`).
- Pada sisi ORM:
  - `Category.products` adalah `relationship('Product', back_populates='category')`
    (one-to-many).
  - `Product.category` adalah `relationship('Category', back_populates='products')`
    (many-to-one).
- Endpoint `POST /api/v1/products` menolak `category_id` yang tidak ada atau
  kategorinya sudah nonaktif dengan status `400`.
- Response produk menyertakan objek `category` (nested) sehingga relasi terlihat
  langsung pada output JSON.

### Perilaku Soft Delete dan Relasi

Kedua entitas memakai **soft delete** melalui kolom `is_active`; baris data
tidak dihapus permanen dari database.

- `DELETE /api/v1/categories/{id}` mengubah `category.is_active = False`
  **dan** seluruh produk milik kategori tersebut menjadi `is_active = False`.
  Dengan begitu produk tidak lagi muncul di endpoint daftar/detail, tetapi
  riwayatnya tetap tersimpan.
- `PUT /api/v1/categories/{id}` dengan `{"is_active": false}` juga menonaktifkan
  produk-produk di dalamnya (perilaku sama dengan DELETE).
- `DELETE /api/v1/products/{id}` hanya menonaktifkan produk tersebut; kategori
  tetap aktif.
- `GET /api/v1/categories` hanya mengembalikan kategori aktif.
- `GET /api/v1/products` hanya mengembalikan produk aktif yang kategorinya juga
  aktif (query melakukan `JOIN` ke tabel `categories`).
- Detail entitas yang sudah nonaktif mengembalikan `404 Not Found`.
- Nama kategori dan SKU produk tetap unik di level database, termasuk untuk
  data yang sudah soft-deleted, sehingga nama/SKU lama tidak dapat dipakai ulang.

### Aturan Validasi

| Entitas | Field | Aturan |
| --- | --- | --- |
| Category | `name` | Wajib, panjang 2–100, unik. |
| Category | `description` | Opsional, maksimal 500 karakter, boleh `null`. |
| Category | `is_active` | Boolean, default `true`. |
| Product | `name` | Wajib, panjang 2–100, terindeks. |
| Product | `description` | Opsional, maksimal 500 karakter, boleh `null`. |
| Product | `price` | Wajib, float minimal `0.01`. |
| Product | `sku` | Wajib, panjang 5–50, unik, **tidak dapat diubah lewat PUT**. |
| Product | `is_active` | Boolean, default `true`. |
| Product | `category_id` | Wajib, integer, harus merujuk kategori yang ada dan aktif. |

Field `id`, `created_at`, dan `updated_at` bersifat `dump_only` (hanya muncul di
response, tidak dapat dikirim client). Schema `PUT` bersifat parsial; karena
field `sku` tidak ada di `ProductUpdateSchema`, pengiriman `sku` pada PUT
ditolak dengan `400 {"errors": {"sku": ["Unknown field."]}}`.

## Struktur Folder

```text
dimasalhamdy_124140165_pertemuan7/
├── README.md
├── Screenshots/
│   └── 01_...png s/d 18_...png
├── .gitignore
└── category_product_api/
    ├── development.ini
    ├── production.ini
    ├── testing.ini          # SQLite khusus pytest
    ├── pytest.ini
    ├── setup.py
    ├── pyproject.toml
    ├── .env                 # TIDAK di-commit (git-ignored)
    ├── category_product_api/
    │   ├── __init__.py      # app factory, JSON renderer, CORS
    │   ├── routes.py
    │   ├── alembic/
    │   │   ├── env.py
    │   │   └── versions/
    │   │       └── f913e615f4bf_create_category_and_product_models.py
    │   ├── models/
    │   │   ├── __init__.py  # get_database_url, engine, session factory
    │   │   ├── meta.py      # naming convention Alembic
    │   │   ├── base.py      # BaseModel: id, created_at, updated_at
    │   │   ├── category.py
    │   │   └── product.py
    │   ├── schemas/
    │   │   ├── category.py
    │   │   └── product.py
    │   ├── services/
    │   │   ├── category.py
    │   │   └── product.py
    │   ├── scripts/
    │   │   └── initialize_db.py
    │   └── views/
    │       ├── category.py
    │       ├── product.py
    │       ├── cors.py
    │       ├── default.py
    │       └── notfound.py
    └── tests/
        ├── conftest.py
        ├── test_categories.py
        ├── test_products.py
        ├── test_functional.py
        └── test_views.py
```

## Kebutuhan Lingkungan

- Python 3.15.2 (lingkungan yang dipakai saat pengujian; modul menyarankan
  Python 3.10–3.13, aplikasi tetap berjalan di 3.15.2).
- PostgreSQL 19 di `localhost:5432`.
- Dependensi utama yang terpasang di virtual environment:
  - Pyramid 2.1
  - SQLAlchemy 2.1.10
  - Alembic 1.20.1
  - Marshmallow 3.26.2
  - psycopg2-binary 2.9.13
  - python-dotenv 1.2.4
  - pytest 9.2.0 + WebTest 3.0.7
  - Waitress 3.0.2

## Instalasi

Jalankan dari folder `dimasalhamdy_124140165_pertemuan7`:

```bat
python -m venv venv
venv\Scripts\activate
cd category_product_api
pip install -e ".[testing]"
```

`pyproject.toml` dan `setup.py` sudah mencantumkan `psycopg2-binary`,
`python-dotenv`, dan `marshmallow`. Jika ingin memasangnya terpisah (seperti
pada modul), perintah berikut juga dapat dipakai:

```bat
pip install "sqlalchemy>=2.0.31" "psycopg2-binary>=2.9.10" python-dotenv "marshmallow>=3.19.0,<4.0.0"
```

Seluruh perintah `python`, `pip`, `alembic`, `pserve`, dan `pytest` pada
dokumentasi ini dijalankan memakai virtual environment tersebut.

## Konfigurasi `.env`

Buat file `.env` di folder `category_product_api/` (sejajar dengan
`development.ini`). File ini **tidak boleh di-commit** karena sudah tercantum
di `.gitignore`.

```ini
# Konfigurasi Database
DB_USER=pyramid_user
DB_PASSWORD=password_anda
DB_HOST=localhost
DB_PORT=5432
DB_NAME=category_product_db

# Konfigurasi Aplikasi
APP_SECRET=ganti-dengan-secret-acak-anda
DEBUG=true
```

`get_database_url()` di `models/__init__.py` membaca variabel tersebut dan
menyusun URL koneksi dengan `URL.create()`, sehingga password yang mengandung
karakter khusus seperti `@` atau `#` tetap aman.

### Penting: Driver `postgresql+psycopg2`

URL koneksi **wajib** memakai drivername `postgresql+psycopg2`:

```python
drivername='postgresql+psycopg2'
```

Alasannya, SQLAlchemy 2.1 memilih driver **psycopg v3** sebagai default untuk
URL `postgresql://`, sedangkan proyek ini hanya memasang **psycopg2-binary**.
Tanpa kualifikasi `+psycopg2`, koneksi akan gagal dengan error modul psycopg
tidak ditemukan. Gotcha ini sudah diterapkan di `models/__init__.py`.

## Membuat Database PostgreSQL

Masuk sebagai superuser PostgreSQL, lalu buat database baru (jangan memakai
database tugas lain seperti `pyramid_mahasiswa`):

```sql
CREATE ROLE pyramid_user WITH LOGIN PASSWORD 'password_anda';
CREATE DATABASE category_product_db OWNER pyramid_user;
```

Contoh dari terminal Windows:

```bat
psql -U postgres -h localhost -c "CREATE DATABASE category_product_db OWNER pyramid_user;"
```

Verifikasi koneksi:

```bat
psql -U pyramid_user -h localhost -d category_product_db -c "SELECT current_database(), current_user;"
```

## Migrasi Alembic

Jalankan dari folder `category_product_api/`:

```bat
alembic -c development.ini revision --autogenerate -m "Create category and product models"
alembic -c development.ini upgrade head
alembic -c development.ini current
```

File migrasi yang dihasilkan:
`category_product_api/alembic/versions/f913e615f4bf_create_category_and_product_models.py`.
Migrasi membuat tabel `categories` dan `products`, primary key, unique
constraint `categories.name`, unique constraint `products.sku`, foreign key
`products.category_id`, serta index `products.name` dan `products.category_id`.

`alembic/env.py` mendeteksi `testing.ini` dan memakai SQLite untuk pytest,
sedangkan `development.ini`/`production.ini` memakai PostgreSQL dari `.env`.
Dengan begitu menjalankan pytest tidak akan mengubah database PostgreSQL.

## Seeding Data Awal

```bat
python -m category_product_api.scripts.initialize_db
```

Script seeding bersifat **idempoten**: aman dijalankan berulang karena data
dicek berdasarkan nama kategori dan SKU produk. Data awal:

- Kategori: `Elektronik`, `Aksesoris`.
- Produk: `Laptop Premium` (LP1001), `Smartphone Pro` (SP2002),
  `Mouse Wireless` (MW3003).

## Menjalankan Server

```bat
pserve development.ini
```

Server Waitress berjalan di `http://localhost:6543`. Contoh pengecekan:

```bat
curl.exe -s -i http://localhost:6543/
curl.exe -s -i http://localhost:6543/api/v1/categories
```

## Menjalankan Pengujian

Dari folder `category_product_api/`:

```bat
pytest -v
```

Hasil pengujian pada mesin ini: **24 passed** (0 failed). Pengujian memakai
`testing.ini` dengan database SQLite (`testing.sqlite`), bukan PostgreSQL.
`tests/conftest.py` menjalankan migrasi Alembic ke SQLite dan menyuntikkan
engine lewat `dbengine`; `models/__init__.py` memakai
`settings.get('dbengine') or get_engine(settings)` agar pytest tidak menyentuh
PostgreSQL.

Cakupan tes antara lain:

- Model: `id` otomatis, `created_at`, `updated_at`, dan `is_active` default.
- Category: create, validasi 400, duplikat nama 400, get all, get detail,
  detail 404, update, dan soft delete.
- Product: create dengan relasi, validasi 400, duplikat SKU 400, kategori tidak
  valid 400, get all, get detail, detail 404, update tanpa mengubah SKU,
  penolakan perubahan SKU, soft delete, dan cascade soft delete kategori.
- Fungsional: halaman home dan preflight CORS `OPTIONS`.

## Endpoint API

Base URL: `http://localhost:6543`

| No | Method | Endpoint | Fungsi | Status sukses |
| --- | --- | --- | --- | --- |
| 1 | GET | `/api/v1/categories` | Daftar kategori aktif | 200 OK |
| 2 | GET | `/api/v1/categories/{id}` | Detail kategori | 200 OK |
| 3 | POST | `/api/v1/categories` | Buat kategori | 201 Created |
| 4 | PUT | `/api/v1/categories/{id}` | Update kategori (parsial) | 200 OK |
| 5 | DELETE | `/api/v1/categories/{id}` | Soft delete kategori + produknya | 204 No Content |
| 6 | GET | `/api/v1/products` | Daftar produk aktif | 200 OK |
| 7 | GET | `/api/v1/products/{id}` | Detail produk + kategori | 200 OK |
| 8 | POST | `/api/v1/products` | Buat produk | 201 Created |
| 9 | PUT | `/api/v1/products/{id}` | Update produk (tanpa SKU) | 200 OK |
| 10 | DELETE | `/api/v1/products/{id}` | Soft delete produk | 204 No Content |
| — | OPTIONS | `/{path:.*}` | Preflight CORS | 200 OK |

Status error:

- `400 Bad Request` — body bukan JSON valid, validasi Marshmallow gagal,
  nama kategori/SKU duplikat, atau `category_id` tidak valid.
- `404 Not Found` — entitas tidak ditemukan atau sudah nonaktif.

Semua response memakai header CORS (`Access-Control-Allow-Origin: *`) dan
JSON renderer dengan indentasi 4 spasi.

### Contoh cURL (Windows CMD)

```bat
:: 1. GET semua kategori
curl.exe -s -i http://localhost:6543/api/v1/categories

:: 2. GET detail kategori
curl.exe -s -i http://localhost:6543/api/v1/categories/1

:: 3. POST kategori
curl.exe -s -i -X POST http://localhost:6543/api/v1/categories ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Mainan\",\"description\":\"Mainan edukasi anak\"}"

:: 4. PUT kategori (parsial)
curl.exe -s -i -X PUT http://localhost:6543/api/v1/categories/3 ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Mainan Edukasi\"}"

:: 5. DELETE kategori (soft delete)
curl.exe -s -i -X DELETE http://localhost:6543/api/v1/categories/3

:: 6. GET semua produk
curl.exe -s -i http://localhost:6543/api/v1/products

:: 7. GET detail produk
curl.exe -s -i http://localhost:6543/api/v1/products/1

:: 8. POST produk
curl.exe -s -i -X POST http://localhost:6543/api/v1/products ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Keyboard Mekanik\",\"price\":79.99,\"sku\":\"KB4004\",\"category_id\":2}"

:: 9. PUT produk (SKU tidak boleh dikirim)
curl.exe -s -i -X PUT http://localhost:6543/api/v1/products/4 ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Keyboard Mekanik Pro\",\"price\":89.99}"

:: 10. DELETE produk (soft delete)
curl.exe -s -i -X DELETE http://localhost:6543/api/v1/products/4
```

Di shell bash/macOS/Linux, gunakan kutip tunggal untuk body JSON:

```bash
curl -s -i -X POST http://localhost:6543/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Keyboard Mekanik","price":79.99,"sku":"KB4004","category_id":2}'
```

## Hasil Pengujian Live (Ringkasan)

Seluruh endpoint diuji dengan `curl` terhadap server Waitress di port 6543.
Hasil aktual yang terlihat pada screenshot:

| Operasi | Status aktual |
| --- | --- |
| GET all categories | 200 OK |
| GET detail category | 200 OK |
| POST category | 201 Created |
| POST category duplikat | 400 Bad Request |
| POST category tidak valid | 400 Bad Request |
| PUT category | 200 OK |
| DELETE category | 204 No Content |
| GET category setelah delete | 404 Not Found |
| GET all products | 200 OK |
| GET detail product | 200 OK |
| POST product | 201 Created |
| POST product kategori tidak ada | 400 Bad Request |
| POST product SKU duplikat | 400 Bad Request |
| PUT product | 200 OK |
| PUT product dengan SKU | 400 Bad Request |
| DELETE product | 204 No Content |
| GET product setelah delete | 404 Not Found |
| OPTIONS preflight CORS | 200 OK |
| pytest | 24 passed |

`alembic current` pada database akhir: `f913e615f4bf (head)`.

## Screenshots

Screenshot di bawah diambil langsung dari jendela terminal Windows asli
(conhost) yang menjalankan perintah dan menampilkan output sungguhan.

### 1. Environment Python & PostgreSQL

![Versi Python, paket terpasang, dan psql](Screenshots/01_environment_python_postgresql.png)

### 2. Migrasi Alembic

![alembic current, history, dan upgrade head](Screenshots/02_alembic_migrasi.png)

### 3. Seeding Idempoten

![Seeding dijalankan dua kali tanpa duplikasi](Screenshots/03_seeding_idempoten.png)

### 4. Verifikasi Tabel & Data di PostgreSQL

![\dt dan SELECT data seed](Screenshots/04_verifikasi_postgresql.png)

### 5. Server Berjalan di Port 6543

![pserve development.ini](Screenshots/05_server_pserve_6543.png)

### 6. Categories — GET All

![GET /api/v1/categories](Screenshots/06_categories_get_all.png)

### 7. Categories — GET Detail

![GET /api/v1/categories/1](Screenshots/07_categories_get_detail.png)

### 8. Categories — POST Create

![POST /api/v1/categories](Screenshots/08_categories_create.png)

### 9. Categories — Error 400

![Duplikat nama dan validasi nama](Screenshots/09_categories_error_400.png)

### 10. Categories — PUT Update

![PUT /api/v1/categories/3](Screenshots/10_categories_update.png)

### 11. Categories — DELETE & 404

![DELETE 204 lalu GET 404](Screenshots/11_categories_delete_204_404.png)

### 12. Products — GET All

![GET /api/v1/products](Screenshots/12_products_get_all.png)

### 13. Products — GET Detail

![GET /api/v1/products/1](Screenshots/13_products_get_detail.png)

### 14. Products — POST Create

![POST /api/v1/products](Screenshots/14_products_create.png)

### 15. Products — Error 400

![Kategori tidak ditemukan dan SKU duplikat](Screenshots/15_products_error_400.png)

### 16. Products — PUT Update & SKU Tidak Berubah

![PUT produk dan penolakan perubahan SKU](Screenshots/16_products_update.png)

### 17. Products — DELETE & 404

![DELETE 204 lalu GET 404](Screenshots/17_products_delete_204_404.png)

### 18. Pytest

![pytest -v: 24 passed](Screenshots/18_pytest_passed.png)

## Catatan

- File `.env`, folder `venv/`, `__pycache__/`, dan `*.sqlite` sudah masuk
  `.gitignore` sehingga tidak ikut dikumpulkan.
- Database yang dipakai: `category_product_db` (bukan `pyramid_mahasiswa`).
- Bonus frontend React tidak dikerjakan karena bersifat opsional.
