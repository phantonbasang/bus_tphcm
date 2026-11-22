"""Phép kiểm các hàm thống kê của F1 (đối chiếu statsmodels, định nghĩa) và dữ liệu đầu vào."""
import numpy as np
import pandas as pd
import pytest
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

from src.danh_gia import f1_kiem_dinh as f1

A = 0.05 / 3


@pytest.mark.parametrize("k,n", [(0, 50), (7, 50), (25, 50), (50, 50), (743, 1041), (56, 1041)])
def test_clopper_pearson_khop_statsmodels(k, n):
    lo, hi = proportion_confint(k, n, alpha=2 * A, method="beta")
    assert f1.cp_duoi(k, n, A) == pytest.approx(lo, abs=1e-12)
    assert f1.cp_tren(k, n, A) == pytest.approx(hi, abs=1e-12)


@pytest.mark.parametrize("k,n", [(7, 50), (743, 1041), (56, 1041)])
def test_wilson_khop_statsmodels(k, n):
    lo, hi = proportion_confint(k, n, alpha=2 * A, method="wilson")
    assert f1.wilson_mot_phia(k, n, A) == pytest.approx((lo, hi), abs=1e-12)


@pytest.mark.parametrize("m", [5, 10, 37, 743])
def test_can_duoi_trung_vi_dung_dinh_nghia(m):
    """x_(r): P(Bin(m, ½) ≥ r) ≥ 1 − α và r lớn nhất như vậy."""
    x = np.arange(1, m + 1, dtype=float)
    L = f1.can_duoi_trung_vi(x[::-1], A)
    if L == float("-inf"):
        assert stats.binom.sf(0, m, 0.5) < 1 - A or m < 7
        return
    r = int(L)
    assert stats.binom.sf(r - 1, m, 0.5) >= 1 - A
    assert stats.binom.sf(r, m, 0.5) < 1 - A


def test_holm_khop_statsmodels():
    p = [0.01, 0.04, 0.03]
    assert f1.holm(p) == pytest.approx(list(multipletests(p, method="holm")[1]))


def _fab(rows):
    return pd.DataFrame(rows, columns=["a_trung_b", "chenh_W_A_B", "co_k4", "T_sao", "b_cham_gap_doi"])


def test_uoc_luong_va_p3():
    fab = _fab([(False, 300, False, 600, False), (False, 100, True, 600, True), (True, 0, False, 1200, False),
                (False, 250, False, 2000, False)])
    u = f1.uoc_luong(fab, 200)
    assert u["n"] == 4 and u["so_a_khac_b"] == 3 and u["k2_trung_vi_m"] == 250 and u["so_k4"] == 1
    p = f1.p3(fab)
    assert p["n"].tolist() == [2, 2] and p["so_b_cham_gap_doi"].tolist() == [1, 0]


def test_kiem_dinh_bo_cap_d_bang_0():
    """Cặp có W_A − W_B = δ bị bỏ khỏi kiểm định dấu và được đếm."""
    fab = _fab([(False, 200, False, 600, False)] * 3 + [(False, 500, False, 600, False)] * 10)
    k = f1.kiem_dinh(fab, 200.0).set_index("gia_thuyet")
    assert "bỏ 3 cặp d = 0" in k.at["K2", "ghi_chu"] and "10/10" in k.at["K2", "ghi_chu"]


def test_doc_fab_mau_so_chung():
    """Mẫu số chung = truy vấn có hành trình; có trạm đi cho bootstrap theo cụm."""
    from src.du_lieu.lich_ngay import LICH_CHINH
    fab = f1.doc_fab("S2", LICH_CHINH)
    ms = f1.mau_so("S2")
    assert len(fab) == int(ms.iloc[-1]["co_hanh_trinh"]) and fab["tram_di"].notna().all()


def test_al4_vi_pham_va_bac():
    """AL4: cờ K4, chênh bậc ⌊W/h⌋, hai chặng liền nhau cùng mã tuyến."""
    import json
    from src.danh_gia import al4_ca_dien_hinh as al4
    xe = lambda r: {"loai": "xe", "route_id": r}
    fab = pd.DataFrame([
        {"ma_truy_van": "q1", "tang": "<5km", "cua_so": "06:30", "co_k4": True, "K_A": 1, "K_B": 2, "W_A": 301, "W_B": 299,
         "T_A": 1000, "T_B": 1500, "cac_chang_A": json.dumps([xe("405")]), "cac_chang_B": json.dumps([xe("405"), xe("405")])},
        {"ma_truy_van": "q2", "tang": "<5km", "cua_so": "06:30", "co_k4": False, "K_A": 0, "K_B": 0, "W_A": 100, "W_B": 100,
         "T_A": 900, "T_B": 900, "cac_chang_A": json.dumps([xe("1")]), "cac_chang_B": json.dumps([xe("1")])}])
    v = al4.vi_pham(fab, 50.0)
    assert len(v) == 1 and v.iloc[0]["chenh_bac"] == 1 and v.iloc[0]["W_A_tru_W_B"] == 2
    assert bool(v.iloc[0]["B_hai_chang_cung_tuyen"]) and v.iloc[0]["tuyen_B"] == "405 → 405"
