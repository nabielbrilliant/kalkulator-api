# 1. Image dasar: Python versi ringan
FROM python:3.12-slim

# 2. Pengaturan Python di dalam container
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Folder kerja di dalam container
WORKDIR /app

# 4. Salin requirements dulu agar layer install dependency bisa di-cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Salin seluruh kode aplikasi
COPY . .

# 6. Jalankan sebagai user biasa (lebih aman daripada root)
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# 7. Port yang dipakai aplikasi
EXPOSE 5000

# 8. Cek kesehatan container
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/api/health')"

# 9. Perintah menjalankan server (1 worker agar riwayat di memori konsisten)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "app:app"]
