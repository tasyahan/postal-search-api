# 📮 Postal Search API

REST API untuk pencarian data alamat pos Indonesia (kelurahan, kecamatan, kota, provinsi, kode pos) dengan autentikasi berbasis JWT dan rate limiting.

---

## 🚀 Tech Stack

| Layer         | Library                                                                                                  |
| ------------- | -------------------------------------------------------------------------------------------------------- |
| Framework     | [FastAPI](https://fastapi.tiangolo.com/)                                                                 |
| ORM           | [SQLAlchemy](https://www.sqlalchemy.org/)                                                                |
| Migrations    | [Alembic](https://alembic.sqlalchemy.org/)                                                               |
| Auth          | [python-jose](https://python-jose.readthedocs.io/) + [passlib / bcrypt](https://passlib.readthedocs.io/) |
| Rate Limiting | [SlowAPI](https://github.com/laurents/slowapi)                                                           |
| Database      | MySQL (via PyMySQL)                                                                                      |
| Server        | [Uvicorn](https://www.uvicorn.org/)                                                                      |

---

## 📂 Project Structure

```
api/
├── alembic/                  # Database migrations
│   └── versions/
├── src/
│   ├── main.py               # App entry point & middleware
│   ├── config.py             # Settings (env vars)
│   ├── auth/
│   │   ├── router.py         # Auth endpoints (register, login)
│   │   ├── schemas.py        # Pydantic request/response models
│   │   ├── service.py        # Business logic
│   │   ├── models.py         # SQLAlchemy User model
│   │   └── dependencies.py   # JWT token dependency
│   ├── areas/
│   │   ├── router.py         # Search endpoint
│   │   ├── service.py        # Areas search logic
│   │   ├── repository.py     # Database queries
│   │   ├── schemas.py        # Pydantic models
│   │   └── models.py         # SQLAlchemy models
│   ├── core/
│   │   ├── limiter.py        # SlowAPI limiter instance
│   │   └── exceptions/
│   │       └── handlers.py   # Global exception handlers
│   ├── database/
│   │   └── session.py        # DB session factory
│   └── data/                 # Seed / source data (CSV, etc.)
├── .env                      # Local environment variables (git-ignored)
├── .env.example              # Environment variable template
├── requirements.txt
├── alembic.ini
└── README.md
```

---

## ⚙️ Setup

### 1. Clone & masuk ke direktori

```bash
git clone <repo-url>
cd api
```

### 2. Buat virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Konfigurasi environment

```bash
cp .env.example .env
```

Edit file `.env` sesuai kebutuhan:

```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/postal_api
JWT_SECRET_KEY=ganti_dengan_secret_key_yang_kuat
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10
```

### 5. Jalankan migrasi database

```bash
alembic upgrade head
```

### 6. Import data

Masukkan data wilayah dan kode pos dari file CSV ke dalam database:

```bash
python -m src.scripts.import_data
```

### 7. Jalankan server

```bash
uvicorn src.main:app --reload
```

Server berjalan di **http://localhost:8000**

---

## 📡 API Endpoints

### Base URL: `http://localhost:8000`

---

### 🔐 Auth

#### `POST /auth/register`

Mendaftarkan user baru.

**Request Body:**

```json
{
  "username": "john_doe",
  "password": "secret123"
}
```

**Response:**

| Status                     | Keterangan                |
| -------------------------- | ------------------------- |
| `201 Created`              | User berhasil didaftarkan |
| `400 Bad Request`          | Username sudah digunakan  |
| `422 Unprocessable Entity` | Validasi request gagal    |

```json
// 201 Created
{
  "message": "User registered successfully",
  "data": {
    "id": 1,
    "username": "john_doe"
  }
}

// 400 Bad Request
{
  "message": "Username already exists"
}
```

---

#### `POST /auth/login`

Login dan mendapatkan Bearer token.

**Request Body:**

```json
{
  "username": "john_doe",
  "secret_key": "secret123"
}
```

**Response:**

| Status                     | Keterangan                         |
| -------------------------- | ---------------------------------- |
| `200 OK`                   | Login berhasil, token dikembalikan |
| `401 Unauthorized`         | Username atau password salah       |
| `422 Unprocessable Entity` | Validasi request gagal             |

```json
// 200 OK
{
  "message": "Login successful",
  "token_type": "bearer",
  "access_token": "<JWT_TOKEN>"
}

// 401 Unauthorized
{
  "message": "Invalid credentials"
}
```

---

### 🔍 Area Search

#### `GET /areas/search?q={query}&page={page}`

Mencari data area (provinsi, kabupaten/kota, kecamatan, kelurahan, dan kode pos) berdasarkan kata kunci.

**Headers:**

```
Authorization: Bearer <access_token>
```

**Query Parameters:**

| Parameter | Tipe    | Wajib | Default | Keterangan             |
| --------- | ------- | ----- | ------- | ---------------------- |
| `q`       | string  | ✅    | —       | Kata kunci pencarian   |
| `page`    | integer | ❌    | `1`     | Nomor halaman (min: 1) |

**Response:**

| Status                     | Keterangan                                |
| -------------------------- | ----------------------------------------- |
| `200 OK`                   | Data berhasil ditemukan                   |
| `401 Unauthorized`         | Token tidak valid atau tidak diberikan    |
| `422 Unprocessable Entity` | Query parameter tidak valid               |
| `429 Too Many Requests`    | Rate limit terlampaui (10 req / 10 detik) |

```json
// 200 OK
{
  "data": [...],
  "page": 1,
  "total": 42
}

// 401 Unauthorized
{
  "message": "Could not validate credentials"
}

// 429 Too Many Requests
{
  "message": "Rate limit exceeded. Too many requests."
}
```

---

### ⚠️ Global Error Responses

Semua endpoint mengembalikan response dalam format konsisten:

```json
{
  "message": "<deskripsi error>"
}
```

| Status Code | Keterangan                                             |
| ----------- | ------------------------------------------------------ |
| `400`       | Bad Request — data tidak valid secara logika           |
| `401`       | Unauthorized — autentikasi diperlukan atau gagal       |
| `403`       | Forbidden — tidak memiliki izin akses                  |
| `404`       | Not Found — resource tidak ditemukan                   |
| `422`       | Unprocessable Entity — validasi Pydantic gagal         |
| `429`       | Too Many Requests — rate limit terlampaui              |
| `500`       | Internal Server Error — kesalahan server tidak terduga |

---

## 🔒 Autentikasi

API menggunakan **Bearer JWT Token**. Sertakan token pada setiap request yang membutuhkan autentikasi:

```
Authorization: Bearer <access_token>
```

Token berlaku selama durasi yang dikonfigurasi di `JWT_EXPIRE_MINUTES`.

---

## 🛡️ Rate Limiting

Endpoint `/search` dibatasi **10 request per 10 detik** per IP. Jika limit terlampaui, API akan mengembalikan status `429 Too Many Requests`.

---

## 📖 Dokumentasi Interaktif

Setelah server berjalan, dokumentasi API tersedia di:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

> **Catatan:** Dokumentasi ini diproteksi. Username dan password untuk mengakses dapat dilihat di `docs.config.py`.

---

## 🛠️ Development

### Membuat migrasi baru

```bash
alembic revision --autogenerate -m "deskripsi_perubahan"
alembic upgrade head
```

### Rollback migrasi

```bash
alembic downgrade -1
```
