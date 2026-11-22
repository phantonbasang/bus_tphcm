"""F3 (Bảng 7.2): S1 (mẫu chỉnh, dùng chọn định nghĩa) và S2 (mẫu xác nhận) đặt cạnh nhau, lịch chính.

Cả hai mẫu tính bằng cùng một hàm (e3_fab.chon_fab, định nghĩa chốt) trên tập Pareto lịch chính (E1 cho S1, E3 cho S2).
Chỉ mô tả: ước lượng và KTC 95% hai phía (Clopper–Pearson; trung vị: thống kê thứ tự). Kiểm tra nhất quán: chỉ số S1
tính lại phải trùng chỉ số ghi trong dinh_nghia_chot.json.

Chạy: python -s -m src.danh_gia.f3_s1_s2
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, ten_tep as ten_tep_e1
from src.danh_gia.f1_kiem_dinh import can_duoi_trung_vi, cp_duoi, cp_tren
from src.du_lieu.lich_ngay import LICH_CHINH
from src.tien_ich import OUTPUTS, ghi_so_lieu


def fab_mau(ten_mau: str, dn) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(bảng F, A, B, bảng truy vấn) của một mẫu trên lịch chính."""
    if ten_mau == "S1":
        pa = pd.read_parquet(THU_MUC / ten_tep_e1("pareto", "S1", LICH_CHINH))
        tv = pd.read_parquet(THU_MUC / ten_tep_e1("truy_van", "S1", LICH_CHINH))
        fab, loi = e3_fab.chon_fab(pa, tv, dn)
        assert loi == 0
        return fab, tv
    return (pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, LICH_CHINH)),
            pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", ten_mau, LICH_CHINH)))


def chi_so(fab: pd.DataFrame, tv: pd.DataFrame) -> dict:
    n = len(fab)
    k1, k4, bc = int((~fab["a_trung_b"]).sum()), int(fab["co_k4"].sum()), int(fab["b_cham_gap_doi"].sum())
    chenh = fab.loc[~fab["a_trung_b"], "chenh_W_A_B"].to_numpy()
    ktc = lambda k: f"{100 * cp_duoi(k, n, 0.025):.1f}–{100 * cp_tren(k, n, 0.025):.1f}"
    return {
        "Số truy vấn": len(tv), "Có hành trình (mẫu số)": n,
        "Cỡ tập Pareto: trung vị": float(fab["so_pareto"].median()),
        "K1: A ≠ B (%)": round(100 * k1 / n, 1), "K1: KTC 95%": ktc(k1),
        "K2: trung vị W_A − W_B (m)": float(np.median(chenh)),
        "K2: KTC 95% (m)": f"{can_duoi_trung_vi(chenh, 0.025):.0f}–{-can_duoi_trung_vi(-chenh, 0.025):.0f}",
        "K4 (%)": round(100 * k4 / n, 1), "K4: KTC 95%": ktc(k4),
        "B chậm gấp đôi F (%)": round(100 * bc / n, 1)}


def chay() -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    dn, nd = e3_fab.doc_dinh_nghia()
    s1, s2 = chi_so(*fab_mau("S1", dn)), chi_so(*fab_mau("S2", dn))
    goc = nd["chi_so_tren_S1"]
    khop = (s1["Có hành trình (mẫu số)"] == goc["n"] and abs(s1["K1: A ≠ B (%)"] - round(100 * goc["k1_a_khac_b"], 1)) < 1e-9
            and abs(s1["K4 (%)"] - round(100 * goc["k4"], 1)) < 1e-9 and s1["K2: trung vị W_A − W_B (m)"] == goc["k2_trung_vi_m"])
    bang = pd.DataFrame({"chi_so": list(s1), "S1_chinh": [str(v) for v in s1.values()], "S2_xac_nhan": [str(v) for v in s2.values()]})
    tep = OUTPUTS / "bang" / "F3_S1_S2.csv"
    bang.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(bang, tep.with_suffix(".md"), "Bảng 7.2. S1 (chỉnh) và S2 (xác nhận) cạnh nhau",
            f"Lịch chính {LICH_CHINH}, định nghĩa chốt {nd['dinh_nghia']['ma']}, cùng một hàm chọn F, A, B. S1 chỉ dùng để chọn "
            "định nghĩa; kiểm định chỉ trên S2 (Bảng 7.3). KTC 95% hai phía, chỉ để mô tả.")
    ghi_so_lieu({"F3_S1_K1_pt": s1["K1: A ≠ B (%)"], "F3_S2_K1_pt": s2["K1: A ≠ B (%)"],
                 "F3_S1_K2_m": s1["K2: trung vị W_A − W_B (m)"], "F3_S2_K2_m": s2["K2: trung vị W_A − W_B (m)"],
                 "F3_S1_K4_pt": s1["K4 (%)"], "F3_S2_K4_pt": s2["K4 (%)"]})
    print(bang.to_string(index=False))
    print("S1 tính lại khớp dinh_nghia_chot.json:", khop)
    return khop


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
