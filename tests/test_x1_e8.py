"""Phép kiểm X1 (P*, m*, điểm có hỗ trợ) và E8 (chọn theo chi phí tổng quát) trên ví dụ biết trước."""
import numpy as np
import pytest

from src.danh_gia import x1_e8 as x


def test_diem_ho_tro_vi_du():
    """Sau chuẩn hóa (T, K): (0, 1), (1, 0), (0,6; 0,5), (0,4; 0,5); W không đổi.
    (0,6; 0,5) nằm trên đoạn nối hai đầu (tổng 1,1 > 1) nên không hỗ trợ; (0,4; 0,5) có hỗ trợ."""
    T = np.array([0, 100, 60, 40])
    K = np.array([2, 0, 1, 1])
    W = np.array([300, 300, 300, 300])
    assert x.co_ho_tro(T, K, W, 0) and x.co_ho_tro(T, K, W, 1)
    assert not x.co_ho_tro(T, K, W, 2)
    assert x.co_ho_tro(T, K, W, 3)


def test_hoa_von_cong_thuc():
    q = {"ma": "q", "tang": "<5km", "T": np.array([1000, 1120]), "K": np.array([0, 1]), "W": np.array([500, 100]),
         "A": 0, "B": 1, "F": 0}
    hv = x.hoa_von([q]).iloc[0]
    assert hv["P_sao_m2_phut"] == pytest.approx((400 / 1.33 - 120) / 60)
    assert hv["P_sao_m3_phut"] == pytest.approx((2 * 400 / 1.33 - 120) / 60)
    q2 = {**q, "K": np.array([1, 1])}
    assert x.hoa_von([q2]).iloc[0]["m_sao"] == pytest.approx(1 + 1.33 * 120 / 400)


def test_chon_chi_phi_bang_nhau_lay_lexmin():
    """Hai phần tử cùng C: lấy phần tử đứng trước trong thứ tự (T, K, W)."""
    q = {"T": np.array([600, 660]), "K": np.array([1, 0]), "W": np.array([0, 0])}
    j = x.chon_chi_phi(q, np.array([1.0]), np.array([1.0]), np.ones(2, bool))   # C = 600 + 60 = 660 và 660
    assert j.tolist() == [0]


def test_p_sao_dau_dung_nghia():
    """B rẻ hơn A khi và chỉ khi P < P*."""
    q = {"ma": "q", "tang": "<5km", "T": np.array([1000, 1120]), "K": np.array([0, 1]), "W": np.array([500, 100]),
         "A": 0, "B": 1, "F": 0}
    ps = x.hoa_von([q]).iloc[0]["P_sao_m2_phut"]
    for P in (ps - 0.5, ps + 0.5):
        j = x.chon_chi_phi(q, np.array([2.0]), np.array([P]), np.ones(2, bool))[0]
        assert (j == 1) == (P < ps)


def test_x3_theo_o_va_ngưỡng():
    """X3: ô < 10 truy vấn bị đánh dấu không đủ; trung vị W chỉ tính trên cặp A ≠ B."""
    import pandas as pd
    from src.danh_gia import x3_khong_gian as x3
    d = pd.DataFrame({"o_h3": ["a"] * 12 + ["b"] * 3, "a_trung_b": [True] * 4 + [False] * 8 + [False] * 3,
                      "chenh_W_A_B": [0] * 4 + list(range(100, 900, 100)) + [50, 60, 70]})
    o = x3.theo_o(d).set_index("o_h3")
    assert bool(o.at["a", "du_n"]) and not bool(o.at["b", "du_n"])
    assert o.at["a", "a_khac_b_pt"] == pytest.approx(100 * 8 / 12) and o.at["a", "trung_vi_W_A_tru_W_B"] == 450


def test_x4_bien_tram_mang_nho():
    """X4: số tuyến quanh trạm gồm chính trạm và trạm trong 500 m; giãn cách là trung vị khoảng giữa giờ đi liên tiếp."""
    from src.danh_gia import x4_hoi_quy as x4
    from src.dinh_tuyen.mang_nho import tao_lich
    toa_do = np.array([[0, 0], [300, 0], [2000, 0]], float)
    tuyen = [{"tram": [0, 2], "gio_di": [[25200, 25800], [25800, 26400], [27600, 28200]], "route_id": "1"},
             {"tram": [1, 2], "gio_di": [[25200, 25800]], "route_id": "2"}]
    lich = tao_lich(toa_do, tuyen)
    len_, xuong, gian = x4.bien_tram(lich)
    assert x4.so_tuyen_quanh(lich, 0, len_) == 2 and x4.so_tuyen_quanh(lich, 2, len_) == 2
    assert gian[0] == pytest.approx(np.median([600, 1800])) and 1 not in gian
