"""Phép kiểm X2 (mô phỏng trễ): lịch nhiễu, thực thi kế hoạch, mẫu."""
import numpy as np
import pytest

from src.danh_gia import x2_mo_phong as x2
from src.dinh_tuyen.mang_nho import tao_lich


def _lich():
    toa_do = np.array([[0, 0], [3000, 0], [6000, 0]], float)
    tuyen = [{"tram": [0, 1], "gio_di": [[21600, 22200], [22200, 22800]], "route_id": "1"},
             {"tram": [1, 2], "gio_di": [[22500, 23100], [23400, 24000]], "route_id": "2"}]
    return tao_lich(toa_do, tuyen)


CHANG = [{"loai": "xe", "tuyen": 0, "chuyen": 0, "vi_tri_len": 0, "vi_tri_xuong": 1, "gio_len": 21600, "gio_xuong": 22200},
         {"loai": "xe", "tuyen": 1, "chuyen": 0, "vi_tri_len": 0, "vi_tri_xuong": 1, "gio_len": 22500, "gio_xuong": 23100}]


def test_sigma_0_dung_ke_hoach():
    ln = x2.LichNhieu(_lich(), [0, 1], np.random.default_rng(1))
    assert x2.thuc_thi(ln, CHANG, 21400, 0.0) == (False, False, False, 23100.0)


class _Gia:
    """Lịch nhiễu giả: chuyến 0 của tuyến 2 chạy sớm hơn lúc hành khách tới."""
    def __init__(self, con_chuyen_sau=True):
        self.c = con_chuyen_sau

    def gio(self, r, s):
        if r == 0:
            return np.array([[21600., 22200.], [22200., 22800.]]), np.array([[21600., 22200.], [22200., 22800.]])
        di = np.array([[22100., 22700.], [23400., 24000.]]) if self.c else np.array([[22100., 22700.]])
        return di, di.copy()


def test_lo_noi_len_chuyen_sau():
    assert x2.thuc_thi(_Gia(), CHANG, 21400, 60.0) == (False, True, False, 24000.0)


def test_lo_noi_khong_toi():
    lo_dau, lo_noi, khong, t = x2.thuc_thi(_Gia(False), CHANG, 21400, 60.0)
    assert lo_noi and khong and np.isnan(t)


def test_lich_nhieu_khong_giam_va_cat_duoi():
    l = _lich()
    ln = x2.LichNhieu(l, [0, 1], np.random.default_rng(7))
    for r in (0, 1):
        di, den = ln.gio(r, 600.0)
        assert (np.diff(den, axis=1) >= 0).all() and (np.diff(di, axis=1) >= 0).all() and (di >= den).all()
        assert (di[:, 0] - l.gio_di[r][:, 0] >= -60 - 1e-9).all()      # trạm đầu: chỉ có D_r, cắt dưới −60 s
    # số ngẫu nhiên chung: ở trạm đầu độ lệch = max(σ·N, −60); cùng N cho mọi σ nên khi không bị cắt thì tỷ lệ đúng bằng tỷ lệ σ
    a = ln.gio(0, 60.0)[0][:, 0] - l.gio_di[0][:, 0]
    b = ln.gio(0, 180.0)[0][:, 0] - l.gio_di[0][:, 0]
    n = ln._goc[0][3]
    khong_cat = (60 * n > -60) & (180 * n > -60)
    assert np.allclose(b[khong_cat], 3 * a[khong_cat]) and np.allclose(a, np.maximum(60 * n, -60))


def test_mau_mo_phong():
    m = x2.mau_mo_phong()
    dem = m.groupby(["tang", "cua_so"]).size()
    assert len(m) == 285 and dem.max() == 20 and dem[(">15km", "21:00")] == 5 and m["ma_truy_van"].is_unique
