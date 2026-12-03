"""
app.py
RESTful API kalkulator (Tahap 2: arsitektur Client-Server, JSON, error handling).
"""
import os

from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from calculator import InputTidakValid, Kalkulator, KalkulatorError

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.json.ensure_ascii = False  # agar karakter seperti × ÷ √ tampil normal
kalkulator = Kalkulator()


def sukses(data, status=200, **tambahan):
    return jsonify({"status": "success", "data": data, **tambahan}), status


def respon_error(kode, pesan, jenis):
    return jsonify({"status": "error", "kode": kode, "jenis": jenis, "pesan": pesan}), kode


# ----------------------------- Endpoint -----------------------------------
@app.get("/")
def beranda():
    """Client (antarmuka web) dilayani dari server yang sama."""
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/health")
def health():
    return sukses({"layanan": "kalkulator-api", "kondisi": "sehat"})


@app.get("/api/operations")
def daftar_operasi():
    return sukses(kalkulator.daftar_operasi())


@app.post("/api/calculate")
def hitung():
    data = request.get_json(silent=True)  # silent=True: JSON rusak tidak membuat crash
    if not isinstance(data, dict):
        raise InputTidakValid(
            "Body request harus berupa JSON objek yang valid "
            "(set header Content-Type: application/json)."
        )
    if data.get("operasi") is None:
        raise InputTidakValid("Field 'operasi' wajib diisi.")
    hasil = kalkulator.hitung(data["operasi"], data.get("a"), data.get("b"))
    return sukses(hasil)


@app.get("/api/history")
def lihat_riwayat():
    riwayat = kalkulator.riwayat
    return sukses(riwayat, jumlah=len(riwayat))


@app.delete("/api/history")
def hapus_riwayat():
    kalkulator.hapus_riwayat()
    return sukses({"pesan": "Riwayat berhasil dihapus."})


@app.get("/api/demo-error")
def demo_error():
    """Endpoint khusus untuk mendemonstrasikan 500 Internal Server Error di video."""
    raise RuntimeError("Simulasi error tak terduga untuk keperluan demo")


# --------------------------- Error handling --------------------------------
@app.errorhandler(KalkulatorError)
def tangani_error_kalkulator(e):
    return respon_error(e.status_code, str(e), type(e).__name__)


@app.errorhandler(HTTPException)
def tangani_error_http(e):
    # 404 route tidak ada, 405 method salah, dll. -> tetap berformat JSON
    return respon_error(e.code, e.description, e.name)


@app.errorhandler(Exception)
def tangani_error_tak_terduga(e):
    app.logger.exception("Error tak terduga: %s", e)  # detail hanya di log server
    return respon_error(
        500, "Terjadi kesalahan pada server. Silakan coba lagi nanti.", "InternalServerError"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
