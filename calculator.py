"""
calculator.py
Logika bisnis kalkulator (Tahap 1: fundamental pemrograman + OOP).

Konsep yang dipakai di file ini:
- Variabel, tipe data, operator (aritmatika, logika, perbandingan)
- Percabangan (if), perulangan (for, while)
- Function / method terstruktur
- Struktur data: list (riwayat) dan dictionary (daftar operasi)
- OOP: Encapsulation, Inheritance, Polymorphism (+ Abstraction)
"""
import math
from abc import ABC, abstractmethod

BATAS_ANGKA = 1e15  # batas aman agar perhitungan tidak membebani server


# ---------------------------------------------------------------------------
# Exception khusus: tiap error membawa HTTP status code-nya sendiri
# ---------------------------------------------------------------------------
class KalkulatorError(Exception):
    """Error dasar untuk semua kesalahan kalkulator."""
    status_code = 400


class InputTidakValid(KalkulatorError):
    """Input salah / kosong / tipe data salah -> 400 Bad Request."""
    status_code = 400


class OperasiTidakDitemukan(KalkulatorError):
    """Nama operasi tidak terdaftar -> 404 Not Found."""
    status_code = 404


# ---------------------------------------------------------------------------
# Function bantu (validasi & format)
# ---------------------------------------------------------------------------
def pastikan_angka(nilai, nama_field):
    """Memastikan nilai adalah angka (int/float) yang valid dan tidak terlalu besar."""
    if nilai is None:
        raise InputTidakValid(f"Field '{nama_field}' wajib diisi.")
    # bool adalah turunan int di Python, jadi harus dicek lebih dulu
    if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
        cuplikan = str(nilai)[:30]
        raise InputTidakValid(
            f"Field '{nama_field}' harus berupa angka, bukan '{cuplikan}'."
        )
    if isinstance(nilai, float) and not math.isfinite(nilai):
        raise InputTidakValid(f"Field '{nama_field}' bukan angka yang valid.")
    if abs(nilai) > BATAS_ANGKA:
        raise InputTidakValid(
            f"Field '{nama_field}' terlalu besar (maksimal ±{int(BATAS_ANGKA)})."
        )
    return nilai


def pastikan_bulat(nilai, nama_field):
    """Memastikan angka adalah bilangan bulat (3 atau 3.0 boleh, 3.5 tidak)."""
    if nilai != int(nilai):
        raise InputTidakValid(f"Field '{nama_field}' harus bilangan bulat.")
    return int(nilai)


def rapikan(hasil):
    """Membulatkan galat floating point dan mengubah 8.0 menjadi 8."""
    if isinstance(hasil, float):
        hasil = round(hasil, 10)
        if hasil.is_integer() and abs(hasil) < BATAS_ANGKA:
            return int(hasil)
    return hasil


# ---------------------------------------------------------------------------
# OOP: kelas dasar abstrak (Abstraction + Encapsulation)
# ---------------------------------------------------------------------------
class Operasi(ABC):
    """Kelas induk semua operasi. Subclass wajib mengimplementasikan hitung()."""

    nama = ""
    simbol = ""
    deskripsi = ""
    jumlah_operand = 2

    def __init__(self):
        # atribut private (diawali underscore): hanya dibaca lewat property
        self._jumlah_dipakai = 0

    @property
    def jumlah_dipakai(self):
        return self._jumlah_dipakai

    def jalankan(self, a, b=None):
        """Validasi input -> hitung -> catat pemakaian."""
        a = pastikan_angka(a, "a")
        if self.jumlah_operand == 2:
            b = pastikan_angka(b, "b")
        else:
            b = None
        hasil = self.hitung(a, b)
        self._jumlah_dipakai += 1
        return hasil

    @abstractmethod
    def hitung(self, a, b=None):
        """Logika inti. Setiap subclass punya versinya sendiri (polymorphism)."""

    def info(self):
        return {
            "nama": self.nama,
            "simbol": self.simbol,
            "deskripsi": self.deskripsi,
            "jumlah_operand": self.jumlah_operand,
        }


# ---------------------------------------------------------------------------
# OOP: Inheritance + Polymorphism (method hitung() di-override)
# ---------------------------------------------------------------------------
class Penjumlahan(Operasi):
    nama, simbol, deskripsi = "tambah", "+", "Menjumlahkan a dan b"

    def hitung(self, a, b=None):
        return a + b


class Pengurangan(Operasi):
    nama, simbol, deskripsi = "kurang", "-", "Mengurangi a dengan b"

    def hitung(self, a, b=None):
        return a - b


class Perkalian(Operasi):
    nama, simbol, deskripsi = "kali", "×", "Mengalikan a dan b"

    def hitung(self, a, b=None):
        return a * b


class Pembagian(Operasi):
    nama, simbol, deskripsi = "bagi", "÷", "Membagi a dengan b"

    def hitung(self, a, b=None):
        if b == 0:
            raise InputTidakValid("Pembagian dengan nol tidak diperbolehkan (b tidak boleh 0).")
        return a / b


class Pemangkatan(Operasi):
    nama, simbol, deskripsi = "pangkat", "^", "a dipangkatkan b"

    def hitung(self, a, b=None):
        try:
            return math.pow(a, b)
        except OverflowError:
            raise InputTidakValid("Hasil pemangkatan terlalu besar.") from None
        except ValueError:
            raise InputTidakValid(
                "Pemangkatan tidak valid (contoh: basis negatif dengan pangkat pecahan)."
            ) from None


class Modulo(Operasi):
    nama, simbol, deskripsi = "modulo", "%", "Sisa bagi a oleh b"

    def hitung(self, a, b=None):
        if b == 0:
            raise InputTidakValid("Modulo dengan nol tidak diperbolehkan (b tidak boleh 0).")
        return a % b


class AkarKuadrat(Operasi):
    nama, simbol, deskripsi = "akar", "√", "Akar kuadrat dari a"
    jumlah_operand = 1

    def hitung(self, a, b=None):
        if a < 0:
            raise InputTidakValid("Akar kuadrat dari bilangan negatif tidak didukung.")
        return math.sqrt(a)


class Faktorial(Operasi):
    nama, simbol, deskripsi = "faktorial", "!", "Faktorial dari a (bilangan bulat 0-20)"
    jumlah_operand = 1

    def hitung(self, a, b=None):
        n = pastikan_bulat(a, "a")
        if n < 0 or n > 20:
            raise InputTidakValid("Faktorial hanya untuk bilangan bulat 0 sampai 20.")
        hasil = 1
        for i in range(2, n + 1):  # perulangan for
            hasil *= i
        return hasil


class FPB(Operasi):
    nama, simbol, deskripsi = "fpb", "FPB", "Faktor Persekutuan Terbesar a dan b"

    def hitung(self, a, b=None):
        x = abs(pastikan_bulat(a, "a"))
        y = abs(pastikan_bulat(b, "b"))
        while y != 0:  # perulangan while (algoritma Euclid)
            x, y = y, x % y
        return x


# ---------------------------------------------------------------------------
# Kelas pengelola: dictionary (registry operasi) + list (riwayat)
# ---------------------------------------------------------------------------
class Kalkulator:
    BATAS_RIWAYAT = 50

    def __init__(self):
        daftar = [
            Penjumlahan(), Pengurangan(), Perkalian(), Pembagian(), Pemangkatan(),
            Modulo(), AkarKuadrat(), Faktorial(), FPB(),
        ]
        self._operasi = {op.nama: op for op in daftar}  # dictionary
        self._riwayat = []                               # list
        self._counter = 0

    def daftar_operasi(self):
        return [op.info() for op in self._operasi.values()]

    def hitung(self, nama_operasi, a, b=None):
        if not isinstance(nama_operasi, str):
            raise InputTidakValid("Field 'operasi' harus berupa teks.")
        if nama_operasi not in self._operasi:
            tersedia = ", ".join(self._operasi.keys())
            raise OperasiTidakDitemukan(
                f"Operasi '{nama_operasi[:30]}' tidak ditemukan. Pilihan: {tersedia}."
            )
        operasi = self._operasi[nama_operasi]       # polymorphism: tipe konkret dipilih saat runtime
        hasil = rapikan(operasi.jalankan(a, b))

        self._counter += 1
        catatan = {
            "id": self._counter,
            "operasi": nama_operasi,
            "a": a,
            "b": b if operasi.jumlah_operand == 2 else None,
            "hasil": hasil,
            "hasil_teks": str(hasil),
        }
        self._riwayat.append(catatan)
        while len(self._riwayat) > self.BATAS_RIWAYAT:
            self._riwayat.pop(0)
        return catatan

    @property
    def riwayat(self):
        return list(self._riwayat)  # salinan, agar data asli tidak bisa diubah dari luar

    def hapus_riwayat(self):
        self._riwayat.clear()
