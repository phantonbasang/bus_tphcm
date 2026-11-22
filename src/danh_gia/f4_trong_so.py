"""F4 (Bảng 7.10): K1, K2 (và K4) theo 3 cách trọng số mẫu (giao thức, mục trong_so). Phân tích khám phá: ước lượng, không
kiểm định lại.

- Không trọng số (chính): mỗi truy vấn như nhau.
- Hậu phân tầng: w_h = (N_h / N) / (n_h / n); N_h từ quần thể tham chiếu (data/processed/mau/quan_the_tham_chieu_tang.csv),
  n_h là số truy vấn có hành trình của tầng h trong mẫu số chung.
- Đại diện nhu cầu: w ∝ (số chuyến qua trạm đi) × (số chuyến qua trạm đến), lịch thứ Tư (giao thức); số chuyến qua trạm =
  số chuyến của chính ngày dừng tại trạm đó (đếm từ lịch chạy).
K1, K4: tỷ lệ có trọng số; K2: trung vị có trọng số của W_A − W_B trên cặp A ≠ B (điểm đầu tiên mà tổng trọng số tích lũy
≥ 1/2). Kèm cỡ mẫu hiệu dụng Kish n_eff = (Σw)² / Σw².
Chạy: python -s -m src.danh_gia.f4_trong_so S2
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.danh_gia.f1_kiem_dinh import doc_fab
from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, LichChay
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_so_lieu


def so_chuyen_qua_tram(lich) -> np.ndarray:
    dem = np.zeros(lich.so_tram, np.int64)
    for r in range(lich.so_tuyen):
        n = int((lich.lech_ngay[r] == 0).sum())
        np.add.at(dem, lich.tuyen_tram[r].astype(np.int64), n)
    return dem


def trung_vi_co_trong_so(x: np.ndarray, w: np.ndarray) -> float:
    t = np.argsort(x, kind="mergesort")
    c = np.cumsum(w[t]) / w.sum()
    return float(x[t][np.searchsorted(c, 0.5)])


def uoc(fab: pd.DataFrame, w: np.ndarray) -> dict:
    khac = ~fab["a_trung_b"].to_numpy()
    return {"k1_pt": 100 * float(np.average(khac, weights=w)),
            "k2_trung_vi_m": trung_vi_co_trong_so(fab["chenh_W_A_B"].to_numpy()[khac].astype(float), w[khac]),
            "k4_pt": 100 * float(np.average(fab["co_k4"].to_numpy(), weights=w)),
            "n": len(fab), "n_hieu_dung_kish": float(w.sum() ** 2 / (w ** 2).sum())}


def chay(ten_mau: str = "S2") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    fab = doc_fab(ten_mau, LICH_CHINH)   # giao thức: K1, K2, K4 trên lịch thứ Tư
    qt = pd.read_csv(THU_MUC_MAU / "quan_the_tham_chieu_tang.csv").set_index("tang")
    n_h = fab["tang"].value_counts()
    w_ps = fab["tang"].map(lambda h: (qt.at[h, "ty_le"]) / (n_h[h] / len(fab))).to_numpy(float)
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{LICH_CHINH}.npz")
    sc = so_chuyen_qua_tram(lich)
    mau = pd.read_csv(THU_MUC_MAU / f"truy_van_{ten_mau}.csv").set_index("ma_truy_van")
    a = mau.loc[fab["ma_truy_van"], "tram_di"].to_numpy(int)
    b = mau.loc[fab["ma_truy_van"], "tram_den"].to_numpy(int)
    w_nc = (sc[a] * sc[b]).astype(float)
    bang = pd.DataFrame([{"cach": "Không trọng số (chính)", **uoc(fab, np.ones(len(fab)))},
                         {"cach": "Hậu phân tầng", **uoc(fab, w_ps)},
                         {"cach": "Đại diện nhu cầu", **uoc(fab, w_nc)}])
    hien = bang.round({"k1_pt": 1, "k2_trung_vi_m": 0, "k4_pt": 1, "n_hieu_dung_kish": 0})
    tep = OUTPUTS / "bang" / "F4_trong_so.csv"
    hien.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(hien, tep.with_suffix(".md"), "Bảng 7.10. K1, K2, K4 theo 3 cách trọng số mẫu (phân tích khám phá)",
            f"{ten_mau}, lịch {LICH_CHINH}, n = {len(fab)} truy vấn có hành trình. Hậu phân tầng: tỷ lệ tầng của quần thể tham chiếu "
            f"(< 5 km {100 * qt.at['<5km', 'ty_le']:.1f}%, 5–15 km {100 * qt.at['5-15km', 'ty_le']:.1f}%, > 15 km "
            f"{100 * qt.at['>15km', 'ty_le']:.1f}%). Nhu cầu: tích số chuyến qua trạm đi và trạm đến. n_hieu_dung_kish: cỡ mẫu "
            "hiệu dụng Kish. Ước lượng, không kiểm định lại.")
    ghi_so_lieu({f"F4_{k}_{c}": round(float(getattr(r, c)), 3) for k, r in zip(["khong", "hau_phan_tang", "nhu_cau"],
                                                                                 bang.itertuples())
                 for c in ["k1_pt", "k2_trung_vi_m", "k4_pt", "n_hieu_dung_kish"]})
    print(hien.to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S2") else 1)
