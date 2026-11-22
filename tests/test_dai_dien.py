"""Hành trình đại diện theo quy tắc hòa (mã tuyến nhỏ hơn theo thứ tự từ điển; giao_thuc_v2.json, mo_hinh.khi_bang_nhau).

1. Mạng nhỏ (hạt giống phép kiểm 16): liệt kê vét cạn mọi hành trình của mô hình (kể cả quy tắc quay đầu, không gộp trạng
   thái), với mỗi giá trị Pareto lấy dãy mã tuyến nhỏ nhất; dai_dien phải ra đúng dãy đó.
2. Truy vấn thật (S1, không dùng S2), đủ 5 lịch: hành trình đại diện đúng (T, K, W), đi được theo lịch, dãy mã tuyến không
   lớn hơn hành trình McRAPTOR.
"""
import numpy as np
import pytest

from src.danh_gia import e1_pareto as e1
from src.dinh_tuyen.can_duoi import can_duoi_toi_dich
from src.dinh_tuyen.dai_dien import dai_dien, khoa_tuyen
from src.dinh_tuyen.mang_nho import HAT_GIONG_PHEP_KIEM_16, sinh_mang
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo, giay_di_bo, kiem_hanh_trinh, tinh_tieu_chi
from src.dinh_tuyen.quay_dau import BO, CHI_XUONG_TAI_Q, xet_quay_dau
from src.du_lieu.lich_ngay import NAM_LOAI_NGAY


def _liet_ke(lich, a, b, g, ts, kc, toi_da=4):
    """Mọi hành trình của mô hình (≤ toi_da chuyến), không gộp trạng thái: [(T, số chuyến, W, khóa, các chặng)]."""
    ra = []

    def di(p, t, n, m, xe, d_ij, vua_bo, chang):
        if p == b and chang:
            ra.append((t - g, n, m, khoa_tuyen(lich, chang), chang))
            return
        if not vua_bo:
            for q, met in zip(lich.di_bo_tram[p].tolist(), lich.di_bo_met[p].tolist()):
                if met <= ts.ban_kinh_di_bo:
                    s = int(giay_di_bo(met, ts))
                    di(q, t + s, n, m + int(met), xe, float(met) if xe is not None else 0.0, True,
                       chang + [{"loai": "bo", "tu": p, "den": q, "gio_bat_dau": t, "gio_ket_thuc": t + s}])
        if n == toi_da:
            return
        for r, v in lich.tram_tuyen[p].tolist():
            ds = lich.tuyen_tram[r]
            if v == len(ds) - 1 or not lich.tuyen_len[r][v]:
                continue
            for c in range(lich.gio_di[r].shape[0]):
                if lich.gio_di[r][c, v] < t + ts.dem_len_xe:
                    continue
                kq = xet_quay_dau(lich, ts, kc, xe, d_ij, r, v, c)
                if kq == BO:
                    continue
                for w in range(v + 1, len(ds)):
                    if not lich.tuyen_xuong[r][w] or (kq == CHI_XUONG_TAI_Q and w != v + 1):
                        continue
                    ch = {"loai": "xe", "tuyen": r, "chuyen": c, "vi_tri_len": v, "vi_tri_xuong": w,
                          "gio_len": int(lich.gio_di[r][c, v]), "gio_xuong": int(lich.gio_den[r][c, w])}
                    di(int(ds[w]), ch["gio_xuong"], n + 1, m, (r, c, v, w), 0.0, False, chang + [ch])

    di(a, g, 0, 0, None, 0.0, False, [])
    return ra


@pytest.mark.cham
def test_dai_dien_mang_nho():
    rng = np.random.default_rng(HAT_GIONG_PHEP_KIEM_16)
    ts = ThamSo()
    so_gia_tri = so_hoa = 0
    for _ in range(200):
        lich, a, b, g = sinh_mang(rng)
        kc = BangKhoangCach(lich)
        tat_ca = _liet_ke(lich, a, b, g, ts, kc)
        cd = can_duoi_toi_dich(lich, b, ts)
        for t, sx, w, ma in mcraptor(lich, a, b, g, ts, so_vong_toi_da=4, kc=kc).pareto():
            cung = [x for x in tat_ca if (x[0], x[1], x[2]) == (int(t), int(sx), int(round(w)))]
            assert cung, "McRAPTOR trả giá trị không có trong liệt kê vét cạn"
            dd = dai_dien(lich, kc, a, b, g, int(t), int(sx), int(round(w)), ts, cd)
            assert dd is not None
            assert khoa_tuyen(lich, dd) == min(x[3] for x in cung)
            so_gia_tri += 1
            so_hoa += len({x[3] for x in cung}) > 1
    print("giá trị", so_gia_tri, "có hòa khác mã tuyến", so_hoa)
    assert so_gia_tri > 0


def test_dai_dien_vi_du_biet_truoc():
    """Ví dụ dựng tay (không đi bộ): 0 → 1 bằng tuyến "19" (tới 22200) hoặc "100" (tới 22500), rồi tuyến "5" 1 → 2 chạy
    23000. Cả hai cùng (T, K, W); McRAPTOR giữ "19" (tới trạm 1 sớm hơn). Quy tắc hòa so chuỗi: "100" < "19", nên chọn
    ("100", "5"). Tuyến "1" (nhỏ nhất) tới 1 lúc 22900, không kịp đệm 120 s, nên không được chọn."""
    from src.dinh_tuyen.mang_nho import tao_lich
    toa_do = np.array([[0, 0], [5000, 0], [10000, 0]], float)
    tuyen = [{"tram": [0, 1], "gio_di": [[21600, 22200]], "route_id": "19"},
             {"tram": [0, 1], "gio_di": [[21700, 22500]], "route_id": "100"},
             {"tram": [0, 1], "gio_di": [[21800, 22900]], "route_id": "1"},
             {"tram": [1, 2], "gio_di": [[23000, 23600]], "route_id": "5"}]
    lich = tao_lich(toa_do, tuyen)
    ts, kc = ThamSo(), BangKhoangCach(lich)
    kq = mcraptor(lich, 0, 2, 21000, ts, kc=kc)
    [(t, sx, w, ma)] = kq.pareto()
    assert (t, sx, w) == (2600, 2, 0) and khoa_tuyen(lich, kq.hanh_trinh(ma)) == ("19", "5")
    dd = dai_dien(lich, kc, 0, 2, 21000, 2600, 2, 0, ts, can_duoi_toi_dich(lich, 2, ts))
    assert khoa_tuyen(lich, dd) == ("100", "5")
    assert not kiem_hanh_trinh(lich, dd, 0, 21000, 2, 23600, ts)


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_dai_dien_truy_van_that(ngay):
    lich, kc = e1._lich(ngay)
    ts = ThamSo()
    for q in e1.doc_mau("S1").head(3).itertuples():
        a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
        kq = mcraptor(lich, a, b, g, ts, kc=kc)
        cd = can_duoi_toi_dich(lich, b, ts)
        for t, sx, w, ma in kq.pareto():
            dd = dai_dien(lich, kc, a, b, g, int(t), int(sx), int(round(w)), ts, cd)
            if dd is None:
                continue
            assert tinh_tieu_chi(lich, dd, g) == (int(t), int(sx), float(w))
            assert not kiem_hanh_trinh(lich, dd, a, g, b, g + int(t), ts)
            assert khoa_tuyen(lich, dd) <= khoa_tuyen(lich, kq.hanh_trinh(ma))
