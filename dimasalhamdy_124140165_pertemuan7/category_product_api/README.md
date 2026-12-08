# CategoryProductAPI

Backend REST API **Category & Product** dengan Pyramid + SQLAlchemy + Alembic +
Marshmallow + PostgreSQL. Dokumentasi lengkap (identitas, deskripsi relasi,
konfigurasi `.env`, migrasi, endpoint, dan screenshot) ada di
[`../README.md`](../README.md).

## Menjalankan (Windows)

Dari folder ini (`category_product_api/`), dengan virtual environment di
`../venv`:

```bat
..\venv\Scripts\activate
pip install -e ".[testing]"

:: buat file .env di folder ini sesuai template pada ../README.md

..\venv\Scripts\alembic.exe -c development.ini upgrade head
..\venv\Scripts\python.exe -m category_product_api.scripts.initialize_db
..\venv\Scripts\pserve.exe development.ini
```

Server berjalan di `http://localhost:6543`.

## Pengujian

```bat
..\venv\Scripts\python.exe -m pytest -v
```

Pytest memakai `testing.ini` (SQLite) sehingga tidak menyentuh database
PostgreSQL development.

## Struktur Singkat

- `category_product_api/models/` — `Category`, `Product`, `BaseModel`.
- `category_product_api/schemas/` — validasi input & serialisasi output.
- `category_product_api/services/` — logika bisnis dan soft delete.
- `category_product_api/views/` — endpoint JSON + CORS.
- `category_product_api/alembic/` — migrasi database.
- `tests/` — unit test model dan endpoint.
