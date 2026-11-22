"""Phép kiểm 1–16 và ba phép kiểm phụ (Brief thuật toán B.2, A1–A3). Phép kiểm 17 ở test_17_quay_dau.py.

Bản nhanh: vài truy vấn đầu của mẫu (M0, hoặc S1 khi đã có) trên đủ 5 lịch, 50 mạng nhỏ.
Bản chậm (@pytest.mark.cham): chạy đủ bộ của src.dinh_tuyen.kiem_thuat_toan.chay (5 lịch, ghi Bảng 7.1).
"""
import pytest

from src.dinh_tuyen import kiem_thuat_toan as k
from src.du_lieu.lich_ngay import NAM_LOAI_NGAY


@pytest.fixture(scope="module")
def mau():
    return k.doc_mau()[1]


def _khong_sai(kq: dict, cac_ma):
    for ma in cac_ma:
        n, sai, vd = kq.get(ma, [0, 0, []])
        assert n > 0, f"phép kiểm {ma} không có ca nào"
        assert sai == 0, f"phép kiểm {ma}: {sai}/{n} ca sai, ví dụ {vd}"


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_theo_truy_van_nhanh(mau, ngay):
    """Phép kiểm 1, 2, 3, 4, 5, 8, 9, 11, 13, P2, P3 trên 2 truy vấn."""
    kq = k.gop([k.kiem_truy_van((ngay, q.ma_truy_van, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat), True, True))
                for q in mau.head(2).itertuples()])
    _khong_sai(kq, ["01", "02", "03", "04", "05", "08", "09", "11", "13", "P2", "P3"])


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_15_nhanh(mau, ngay):
    kq = k.gop([k.kiem_15((ngay, q.ma_truy_van, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)))
                for q in mau.head(5).itertuples()])
    _khong_sai(kq, ["15"])


def test_06_di_bo():
    _khong_sai(k.kiem_06(), ["06"])


def test_12_diem_khong_ho_tro():
    _khong_sai(k.kiem_12(), ["12"])


def test_14_fifo():
    _khong_sai(k.kiem_14(), ["14"])


def test_16_nhanh():
    _khong_sai(k.kiem_16(50), ["16"])


def test_p1_mo_hinh_di_bo():
    _khong_sai(k.kiem_p1(), ["P1"])


@pytest.mark.cham
def test_07_toa_do(mau):
    _khong_sai(k.kiem_07(mau), ["07"])


@pytest.mark.cham
def test_10_tai_lap(mau):
    _khong_sai(k.kiem_10(mau), ["10"])


@pytest.mark.cham
def test_du_bo_bang_7_1():
    """Chạy đủ bộ, ghi outputs/bang/C_phep_kiem.{csv,md}; mọi phép kiểm phải đạt."""
    assert k.chay()
