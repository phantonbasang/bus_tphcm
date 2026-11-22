"""Phép kiểm số 17 (đặc tả mục 12.4, quyết định 20/11/2026): bật và tắt quy tắc quay đầu (bản chốt, sáu điều kiện)
cho cùng tập giá trị Pareto (T, K, W).

Mẫu: S1 nếu đã có (data/processed/mau/truy_van_S1.csv, sau khi chốt giao thức), nếu chưa thì M0 (đặc tả mục 3.6).
Bản nhanh: 10 truy vấn đầu trên mỗi lịch trong 5 lịch. Bản đủ (@pytest.mark.cham): mọi truy vấn của mẫu, đủ 5 lịch.
"""
import pandas as pd
import pytest

from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo
from src.du_lieu.lich_ngay import DATA_PROCESSED, NAM_LOAI_NGAY, LichChay  # noqa: F401
from src.mau.sinh_mau import THU_MUC_MAU


def _mau() -> pd.DataFrame:
    tep = THU_MUC_MAU / "truy_van_S1.csv"
    return pd.read_csv(tep if tep.exists() else THU_MUC_MAU / "truy_van_M0.csv")


def _truy_van_khac(ngay: str, mau: pd.DataFrame) -> list[str]:
    """Các truy vấn mà tập giá trị Pareto khi bật quy tắc khác khi tắt."""
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
    kc = BangKhoangCach(lich)
    khac = []
    for q in mau.itertuples():
        a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
        if mcraptor(lich, a, b, g, ThamSo(quay_dau="tat"), kc=kc).gia_tri() != \
                mcraptor(lich, a, b, g, ThamSo(), kc=kc).gia_tri():
            khac.append(q.ma_truy_van)
    return khac


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_17_nhanh(ngay):
    assert _truy_van_khac(ngay, _mau().head(10)) == []


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_17_ca_lam_tron_w(ngay):
    """Ca tái hiện (S1_0275, lệch trên cả 5 lịch): khi W là số thực và bị làm tròn trong phép so trội, bật và tắt quy tắc
    quay đầu giữ hai đại diện khác bậc mét (47,51 m và 47,216 m). W tính bằng mét nguyên thì hai tập phải bằng nhau."""
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
    kc = BangKhoangCach(lich)
    a, b, g = 1005, 1608, 24230
    assert str(lich.ma_tram[a]) == "1970" and str(lich.ma_tram[b]) == "2580"
    tat = mcraptor(lich, a, b, g, ThamSo(quay_dau="tat"), kc=kc)
    bat = mcraptor(lich, a, b, g, ThamSo(), kc=kc)
    assert sorted(tat.gia_tri()) == sorted(bat.gia_tri())
    assert all(float(w).is_integer() for _, _, w, _ in bat.pareto())


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_quang_di_bo_la_met_nguyen(ngay):
    """Mọi quãng đi bộ giữa hai trạm của lịch là số mét nguyên (Định nghĩa 4: W so ở độ phân giải 1 m).
    Lịch lưu tới 800 m để dùng cho cấu hình độ nhạy r = 800 m; mô hình gốc lọc ≤ 500 m khi tìm đường."""
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
    import numpy as np
    met = np.concatenate(lich.di_bo_met).astype(np.float64)
    assert (met == np.rint(met)).all() and met.max() <= 800


@pytest.mark.cham
def test_17_du():
    """Đủ mẫu trên 5 lịch, mỗi lịch một tiến trình."""
    from multiprocessing import Pool

    from src.dinh_tuyen.kiem_quay_dau import truy_van_khac_tren_lich
    with Pool(len(NAM_LOAI_NGAY)) as pool:
        kq = dict(zip(NAM_LOAI_NGAY, pool.map(truy_van_khac_tren_lich, NAM_LOAI_NGAY)))
    assert all(v == [] for v in kq.values()), kq
