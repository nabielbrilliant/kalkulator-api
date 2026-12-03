import pytest

from app import app, kalkulator
from calculator import (
    InputTidakValid, Kalkulator, OperasiTidakDitemukan, Operasi, Penjumlahan, Pembagian,
)


@pytest.fixture
def client():
    kalkulator.hapus_riwayat()
    return app.test_client()


def hitung(client, **body):
    return client.post("/api/calculate", json=body)


# ------------------------- Skenario normal (200) ---------------------------
def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["data"]["kondisi"] == "sehat"


@pytest.mark.parametrize("operasi,a,b,hasil", [
    ("tambah", 10, 5, 15),
    ("kurang", 10, 5, 5),
    ("kali", 3, 4, 12),
    ("bagi", 10, 4, 2.5),
    ("pangkat", 2, 10, 1024),
    ("modulo", 10, 3, 1),
    ("akar", 81, None, 9),
    ("faktorial", 5, None, 120),
    ("fpb", 48, 18, 6),
    ("tambah", 0.1, 0.2, 0.3),
])
def test_operasi_benar(client, operasi, a, b, hasil):
    res = hitung(client, operasi=operasi, a=a, b=b)
    assert res.status_code == 200
    assert res.get_json()["data"]["hasil"] == hasil


def test_riwayat_tersimpan_dan_bisa_dihapus(client):
    hitung(client, operasi="tambah", a=1, b=2)
    assert client.get("/api/history").get_json()["jumlah"] == 1
    assert client.delete("/api/history").status_code == 200
    assert client.get("/api/history").get_json()["jumlah"] == 0


# ------------------------- Skenario gagal (4xx / 5xx) ----------------------
def test_bagi_nol_400(client):
    res = hitung(client, operasi="bagi", a=10, b=0)
    assert res.status_code == 400
    assert "nol" in res.get_json()["pesan"]


def test_input_kosong_400(client):
    res = hitung(client, operasi="tambah", a=10)
    assert res.status_code == 400
    assert "'b' wajib diisi" in res.get_json()["pesan"]


def test_tipe_data_salah_400(client):
    res = hitung(client, operasi="tambah", a="sepuluh", b=5)
    assert res.status_code == 400
    assert "harus berupa angka" in res.get_json()["pesan"]


def test_operasi_tidak_ada_404(client):
    res = hitung(client, operasi="logaritma", a=1, b=2)
    assert res.status_code == 404


def test_body_bukan_json_400(client):
    res = client.post("/api/calculate", data="bukan json", content_type="text/plain")
    assert res.status_code == 400


def test_akar_negatif_400(client):
    assert hitung(client, operasi="akar", a=-4).status_code == 400


def test_faktorial_tidak_valid_400(client):
    assert hitung(client, operasi="faktorial", a=-1).status_code == 400
    assert hitung(client, operasi="faktorial", a=2.5).status_code == 400
    assert hitung(client, operasi="faktorial", a=21).status_code == 400


def test_pangkat_terlalu_besar_400(client):
    assert hitung(client, operasi="pangkat", a=1e15, b=1e15).status_code == 400


def test_route_tidak_ada_404_json(client):
    res = client.get("/api/tidak-ada")
    assert res.status_code == 404
    assert res.get_json()["status"] == "error"


def test_method_salah_405(client):
    assert client.get("/api/calculate").status_code == 405


def test_error_tak_terduga_500(client):
    res = client.get("/api/demo-error")
    assert res.status_code == 500
    assert "Simulasi" not in res.get_json()["pesan"]  # detail internal tidak bocor


# --------------------------- Unit test OOP ---------------------------------
def test_inheritance_dan_polymorphism():
    operasi = [Penjumlahan(), Pembagian()]
    assert all(isinstance(o, Operasi) for o in operasi)
    assert [o.hitung(8, 2) for o in operasi] == [10, 4]  # method sama, hasil berbeda


def test_encapsulation_riwayat_tidak_bisa_diubah_dari_luar():
    k = Kalkulator()
    k.hitung("tambah", 1, 2)
    k.riwayat.clear()            # hanya mengubah salinan
    assert len(k.riwayat) == 1


def test_kalkulator_lempar_exception_khusus():
    k = Kalkulator()
    with pytest.raises(OperasiTidakDitemukan):
        k.hitung("xyz", 1, 2)
    with pytest.raises(InputTidakValid):
        k.hitung("bagi", 1, 0)
