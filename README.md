# Kalkulator API

Proyek tugas: Fundamental Pemrograman, Arsitektur API, dan Containerization (Docker).
Aplikasi berupa **RESTful API kalkulator** (Python + Flask) dengan client web sederhana, dibungkus Docker.

## Identitas Mahasiswa

| | |
|---|---|
| Nama | Muhammad Nabiel Putra Briliant |
| NIM | 2371020019 |
| Kelompok | 16 |

## Tautan

- Repositori GitHub:https://github.com/nabielbrilliant/kalkulator-api.git                              
- Video Tutorial (Google Drive, akses "Anyone with the link - Viewer"): https://drive.google.com/file/d/17lUaw_Wr_3EDWgO78JBIU3bVJy970Cne/view?usp=drive_link

## Fitur

- 9 operasi: `tambah`, `kurang`, `kali`, `bagi`, `pangkat`, `modulo`, `akar`, `faktorial`, `fpb`
- Pertukaran data JSON, riwayat perhitungan, client web di `/`
- Error handling menyeluruh (400, 404, 405, 500) dengan pesan JSON yang informatif
- OOP: Encapsulation, Inheritance, Polymorphism (+ Abstraction)

## Struktur Repositori

```
kalkulator-api/
├── app.py               # RESTful API (route + error handler)
├── calculator.py        # Logika bisnis + kelas OOP
├── static/index.html    # Client web
├── tests/test_api.py    # Pengujian skenario normal & gagal
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── docs/                # Panduan pemahaman, skrip video, langkah git
```

## Menjalankan Tanpa Docker

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python app.py                    # buka http://localhost:5000
python -m pytest -v              # jalankan tes
```

## Menjalankan Dengan Docker

```bash
docker build -t kalkulator-api .
docker run -d --name kalkulator-api -p 5000:5000 kalkulator-api
# atau: docker compose up --build
```

Buka http://localhost:5000 (client web) atau http://localhost:5000/api/health.

## Endpoint

| Method | Path | Fungsi |
|---|---|---|
| GET | `/api/health` | Cek kesehatan layanan |
| GET | `/api/operations` | Daftar operasi |
| POST | `/api/calculate` | Menghitung |
| GET | `/api/history` | Riwayat |
| DELETE | `/api/history` | Hapus riwayat |
| GET | `/api/demo-error` | Simulasi 500 (untuk demo) |

### Contoh

```bash
curl -X POST http://localhost:5000/api/calculate \
  -H "Content-Type: application/json" \
  -d '{"operasi":"tambah","a":10,"b":5}'
```
```json
{"status":"success","data":{"id":1,"operasi":"tambah","a":10,"b":5,"hasil":15,"hasil_teks":"15"}}
```

### Contoh Error

| Skenario | Request | Status |
|---|---|---|
| Bagi nol | `{"operasi":"bagi","a":10,"b":0}` | 400 |
| Input kosong | `{"operasi":"tambah","a":10}` | 400 |
| Tipe data salah | `{"operasi":"tambah","a":"sepuluh","b":5}` | 400 |
| Operasi tidak ada | `{"operasi":"logaritma","a":1,"b":2}` | 404 |
| Method salah | `GET /api/calculate` | 405 |
| Error server | `GET /api/demo-error` | 500 |

Format error selalu:
```json
{"status":"error","kode":400,"jenis":"InputTidakValid","pesan":"Pembagian dengan nol tidak diperbolehkan (b tidak boleh 0)."}
```
