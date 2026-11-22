"""X1 (trọng số hòa vốn P*, m*; điểm có hỗ trợ) và E8 (đối chứng chi phí tổng quát) trên tập Pareto của E3, E4.

Giao thức (thuc_nghiem.X1, thuc_nghiem.E8; Brief giao thức mục 7.3, 7.4). Lịch chính T4; bốn lịch còn lại là khám phá.
v = 1,33 m/s; K = số lần chuyển; T, W như E3.
- P* (cặp K_B > K_A, W_B < W_A) = [(m − 1)(W_A − W_B)/v − (T_B − T_A)] / (K_B − K_A), phút; m = 2 (chính), 1,5; 3.
- m* (cặp K_B = K_A, W_B < W_A) = 1 + v(T_B − T_A)/(W_A − W_B).
- Điểm có hỗ trợ: chuẩn hóa T, K, W về [0, 1] theo min–max trong P (tiêu chí không đổi trong P thì bằng 0); |P| = 1 bỏ
  qua. x ∈ {A, B} có hỗ trợ nếu có w ≥ 10⁻⁶, Σw = 1, w·(f_j − f_x) ≥ 0 với mọi j ∈ P (linprog, highs).
- E8: C(j) = T + (m − 1)·W/v + 60·P·K (giây; P tính bằng phút mỗi lần chuyển). Chọn argmin C, bằng nhau thì
  lexmin(T, K, W). Biến thể không chặn (trên P) và có chặn (trên Ω). Mỗi bộ (m, P): % cặp đạt bậc đi bộ của B
  (⌊W/h⌋ ≤ ⌊W_B/h⌋, h của định nghĩa chốt), % cặp vượt Ω (không chặn), % trùng A, % trùng B, % trùng F.
  Lưới 108 bộ; lưới mịn 50 × 50 (m ∈ [1, 5], P ∈ [0, 90]) cho bản đồ.
Chạy: python -s -m src.danh_gia.x1_e8 S2
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC
from src.danh_gia.f1_kiem_dinh import cp_duoi, cp_tren
from src.dinh_tuyen.chon import omega
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_bang_bam, ghi_so_lieu

V = 1.33
M_LUOI = [1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0]
P_LUOI = [0, 1, 2, 5, 8, 10, 15, 20, 30, 45, 60, 90]
DANH_DAU = {(2.0, 10): "OTP mặc định", (2.0, 15): "Madrid"}
M_MIN = np.linspace(1, 5, 50)
P_MIN = np.linspace(0, 90, 50)


def doc(ten_mau: str, ngay: str) -> list[dict]:
    """Mỗi truy vấn có hành trình: tập Pareto (xếp theo T, K, W) và chỉ số của F, A, B trong đó."""
    pa = pd.read_parquet(THU_MUC / e3_fab.ten_tep("pareto", ten_mau, ngay))
    fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay)).set_index("ma_truy_van")
    ra = []
    for ma, g in pa.groupby("ma_truy_van", sort=True):
        g = g.sort_values(["T", "K", "W"], kind="mergesort")
        T, K, W = g["T"].to_numpy(np.int64), g["K"].to_numpy(np.int64), g["W"].to_numpy(np.int64)
        r = fab.loc[ma]
        vi_tri = {x: int(np.nonzero((T == r[f"T_{x}"]) & (K == r[f"K_{x}"]) & (W == r[f"W_{x}"]))[0][0]) for x in "FAB"}
        ra.append({"ma": ma, "tang": r["tang"], "T": T, "K": K, "W": W, **vi_tri})
    return ra


# ---------- X1 ----------

def hoa_von(cac: list[dict]) -> pd.DataFrame:
    """P* (m = 1,5; 2; 3) và m* cho từng cặp đủ điều kiện."""
    ra = []
    for q in cac:
        a, b = q["A"], q["B"]
        dT, dK, dW = q["T"][b] - q["T"][a], q["K"][b] - q["K"][a], q["W"][a] - q["W"][b]
        d = {"ma_truy_van": q["ma"], "tang": q["tang"]}
        if dK > 0 and dW > 0:
            for m in (1.5, 2.0, 3.0):
                d[f"P_sao_m{m:g}_phut"] = ((m - 1) * dW / V - dT) / dK / 60
        if dK == 0 and dW > 0:
            d["m_sao"] = 1 + V * dT / dW
        if len(d) > 2:
            ra.append(d)
    return pd.DataFrame(ra)


def co_ho_tro(T, K, W, x: int) -> bool:
    """Điểm x có hỗ trợ: tồn tại w ≥ 1e-6, Σw = 1, w·(f_j − f_x) ≥ 0 với mọi j (sau chuẩn hóa min–max)."""
    f = np.column_stack([T, K, W]).astype(float)
    rong = f.max(axis=0) - f.min(axis=0)
    f = np.where(rong > 0, (f - f.min(axis=0)) / np.where(rong > 0, rong, 1), 0.0)
    kq = linprog(np.zeros(3), A_ub=-(f - f[x]), b_ub=np.zeros(len(f)), A_eq=np.ones((1, 3)), b_eq=[1.0],
                 bounds=[(1e-6, None)] * 3, method="highs")
    return kq.status == 0


def ho_tro(cac: list[dict]) -> pd.DataFrame:
    ra = []
    for q in cac:
        if len(q["T"]) == 1:
            ra.append({"ma_truy_van": q["ma"], "tang": q["tang"], "bo_qua": True, "A_ho_tro": np.nan, "B_ho_tro": np.nan})
            continue
        ra.append({"ma_truy_van": q["ma"], "tang": q["tang"], "bo_qua": False,
                   "A_ho_tro": co_ho_tro(q["T"], q["K"], q["W"], q["A"]), "B_ho_tro": co_ho_tro(q["T"], q["K"], q["W"], q["B"])})
    return pd.DataFrame(ra)


# ---------- E8 ----------

def chon_chi_phi(q: dict, m: np.ndarray, P: np.ndarray, mat_na: np.ndarray) -> np.ndarray:
    """Chỉ số argmin C cho từng (m, P) (mảng cùng độ dài), trong các phần tử mat_na; bằng nhau lấy vị trí nhỏ hơn
    (tập đã xếp theo T, K, W nên đó là lexmin(T, K, W))."""
    C = q["T"][None, :] + (m[:, None] - 1) * q["W"][None, :] / V + 60 * P[:, None] * q["K"][None, :]
    C = np.round(C, 6)
    C[:, ~mat_na] = np.inf
    return C.argmin(axis=1)


def luoi_chi_phi(cac: list[dict], dn, m: np.ndarray, P: np.ndarray) -> pd.DataFrame:
    """Chỉ số của bảng 108 bộ hoặc lưới mịn: mỗi (m, P, biến thể) một dòng."""
    h = 1.0 if dn.h is None else float(dn.h)
    n = len(cac)
    dem = {bt: {k: np.zeros(len(m)) for k in ["bac_B", "vuot", "A", "B", "F"]} for bt in ["không chặn", "có chặn"]}
    for q in cac:
        om = omega(q["T"], dn)
        bac = np.floor(q["W"] / h)
        for bt, mn in [("không chặn", np.ones(len(q["T"]), bool)), ("có chặn", om)]:
            j = chon_chi_phi(q, m, P, mn)
            d = dem[bt]
            d["bac_B"] += bac[j] <= bac[q["B"]]
            d["vuot"] += ~om[j]
            for x in "ABF":
                d[x] += j == q[x]
    ra = []
    for bt, d in dem.items():
        for i in range(len(m)):
            ra.append({"bien_the": bt, "m": float(m[i]), "P_phut": float(P[i]),
                       "dat_bac_di_bo_B_pt": 100 * d["bac_B"][i] / n,
                       "vuot_omega_pt": 100 * d["vuot"][i] / n if bt == "không chặn" else np.nan,
                       "trung_A_pt": 100 * d["A"][i] / n, "trung_B_pt": 100 * d["B"][i] / n, "trung_F_pt": 100 * d["F"][i] / n})
    return pd.DataFrame(ra)


def chay(ten_mau: str = "S2") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    dn, nd = e3_fab.doc_dinh_nghia()
    b, thu_muc_hinh = OUTPUTS / "bang", OUTPUTS / "hinh"
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)
    m108 = np.repeat(M_LUOI, len(P_LUOI)).astype(float)
    p108 = np.tile(P_LUOI, len(M_LUOI)).astype(float)
    mm, pp = np.meshgrid(M_MIN, P_MIN, indexing="ij")
    theo_ngay, so_lieu = [], {}
    for ngay in NAM_LOAI_NGAY:
        cac = doc(ten_mau, ngay)
        n = len(cac)
        hv, ht = hoa_von(cac), ho_tro(cac)
        l108 = luoi_chi_phi(cac, dn, m108, p108)
        l108["danh_dau"] = [DANH_DAU.get((r.m, int(r.P_phut)), "") for r in l108.itertuples()]
        ps = hv["P_sao_m2_phut"].dropna()
        ms = hv["m_sao"].dropna() if "m_sao" in hv else pd.Series(dtype=float)
        hop = ht[~ht["bo_qua"]]
        otp = l108[(l108["danh_dau"] == "OTP mặc định") & (l108["bien_the"] == "không chặn")].iloc[0]
        theo_ngay.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá", "n": n,
                          "so_cap_P_sao": len(ps), "P_sao_trung_vi_phut": round(float(ps.median()), 1),
                          "P_sao_tren_10_pt": round(100 * float((ps > 10).mean()), 1),
                          "P_sao_tren_15_pt": round(100 * float((ps > 15).mean()), 1),
                          "so_cap_m_sao": len(ms), "m_sao_trung_vi": round(float(ms.median()), 2) if len(ms) else np.nan,
                          "A_khong_ho_tro_pt": round(100 * float((~hop["A_ho_tro"].astype(bool)).mean()), 1),
                          "B_khong_ho_tro_pt": round(100 * float((~hop["B_ho_tro"].astype(bool)).mean()), 1),
                          "OTP_dat_bac_B_pt": round(float(otp.dat_bac_di_bo_B_pt), 1),
                          "OTP_trung_B_pt": round(float(otp.trung_B_pt), 1)})
        if ngay != LICH_CHINH:
            continue
        # ----- lịch chính: bảng và dữ liệu hình -----
        hv.to_csv(thu_muc_hinh / "H7_9.csv", index=False, encoding="utf-8")
        tom_hv = []
        for m in (1.5, 2.0, 3.0):
            s = hv[f"P_sao_m{m:g}_phut"].dropna()
            tom_hv.append({"khoa": f"P_sao_m{m:g}", "chi_so": f"P* (m = {m:g})", "so_cap": len(s), "trung_vi": round(float(s.median()), 1),
                           "p25": round(float(s.quantile(0.25)), 1), "p75": round(float(s.quantile(0.75)), 1),
                           "tren_10_phut_pt": round(100 * float((s > 10).mean()), 1),
                           "tren_15_phut_pt": round(100 * float((s > 15).mean()), 1), "am_pt": round(100 * float((s < 0).mean()), 1)})
        tom_hv.append({"khoa": "m_sao", "chi_so": "m*", "so_cap": len(ms), "trung_vi": round(float(ms.median()), 2) if len(ms) else np.nan,
                       "p25": round(float(ms.quantile(0.25)), 2) if len(ms) else np.nan,
                       "p75": round(float(ms.quantile(0.75)), 2) if len(ms) else np.nan,
                       "tren_10_phut_pt": np.nan, "tren_15_phut_pt": np.nan, "am_pt": np.nan})
        tom_hv = pd.DataFrame(tom_hv)
        tom_hv.to_csv(b / "X1_hoa_von.csv", index=False, encoding="utf-8")
        _ghi_md(tom_hv, b / "X1_hoa_von.md", "X1. Trọng số hòa vốn P* (phút mỗi lần chuyển) và m*",
                f"{ten_mau}, lịch {LICH_CHINH}, n = {n} truy vấn có hành trình. P*: cặp K_B > K_A và W_B < W_A; người có mức ngại "
                "chuyển tuyến dưới P* (với hệ số đi bộ m) thì B có chi phí tổng quát thấp hơn A. m*: cặp K_B = K_A và W_B < W_A. "
                "am_pt: % cặp có P* < 0: với hệ số m đó, B không có chi phí tổng quát thấp hơn A ở bất kỳ P ≥ 0 nào (thời gian tăng "
                "thêm lớn hơn phần đi bộ bớt được đã quy đổi). Chi phí: C_B − C_A = ΔT − (m − 1)ΔW/v + 60·P·ΔK, B rẻ hơn khi P < P*.")
        # Bảng 7.7: không hỗ trợ theo tầng
        dong = []
        for tang, g in [*hop.groupby("tang", sort=False), ("Tổng", hop)]:
            n_g = len(g)
            for x in "AB":
                k = int((~g[f"{x}_ho_tro"].astype(bool)).sum())
                dong.append({"tang": tang, "phuong_an": x, "n": n_g, "khong_ho_tro": k,
                             "khong_ho_tro_pt": round(100 * k / n_g, 1),
                             "ktc95": f"{100 * cp_duoi(k, n_g, 0.025):.1f}–{100 * cp_tren(k, n_g, 0.025):.1f}"})
        thu_tu = {"<5km": 0, "5-15km": 1, ">15km": 2, "Tổng": 3}
        b77 = pd.DataFrame(dong).sort_values(["tang", "phuong_an"], key=lambda c: c.map(thu_tu) if c.name == "tang" else c,
                                             kind="mergesort")
        b77.to_csv(b / "X1_diem_ho_tro.csv", index=False, encoding="utf-8")
        b77.to_csv(thu_muc_hinh / "H7_10.csv", index=False, encoding="utf-8")
        _ghi_md(b77, b / "X1_diem_ho_tro.md", "Bảng 7.7. A, B là điểm Pareto không hỗ trợ (U1), theo tầng",
                f"{ten_mau}, lịch {LICH_CHINH}. Bỏ {int(ht['bo_qua'].sum())} truy vấn có |P| = 1. Không hỗ trợ: không bộ trọng số "
                "dương nào (trên T, K, W đã chuẩn hóa min–max trong P) chọn ra phương án đó. Mô tả, không đặt ngưỡng; KTC 95% "
                "Clopper–Pearson.")
        hien = l108.copy()
        for c in ["dat_bac_di_bo_B_pt", "vuot_omega_pt", "trung_A_pt", "trung_B_pt", "trung_F_pt"]:
            hien[c] = hien[c].round(1)
        hien.to_csv(b / "E8_luoi_108.csv", index=False, encoding="utf-8")
        _ghi_md(hien, b / "E8_luoi_108.md", "Bảng 7.6. Đối chứng chi phí tổng quát: 108 bộ trọng số × 2 biến thể",
                f"{ten_mau}, lịch {LICH_CHINH}, n = {n}. C = T + (m − 1)·W/v + P·K (P phút mỗi lần chuyển, hệ số chờ 1). Đạt bậc "
                f"đi bộ của B: ⌊W/h⌋ ≤ ⌊W_B/h⌋, h = {dn.h:g} m. Có chặn: chỉ chọn trong Ω.")
        min_ = luoi_chi_phi(cac, dn, mm.ravel(), pp.ravel())
        min_.to_parquet(OUTPUTS / "thuc_nghiem" / f"E8_luoi_min_{ten_mau}.parquet", index=False)
        min_[["bien_the", "m", "P_phut", "dat_bac_di_bo_B_pt"]].to_csv(thu_muc_hinh / "H7_11.csv", index=False, encoding="utf-8")
        ghi_bang_bam([b / "E8_luoi_108.csv", b / "X1_diem_ho_tro.csv", b / "X1_hoa_von.csv"], ghi_chu=f"X1, E8 {ten_mau}")
        so_lieu.update({f"X1_{ten_mau}_{r.khoa}_{c}": getattr(r, c)
                        for r in tom_hv.itertuples() for c in ["so_cap", "trung_vi", "tren_10_phut_pt", "tren_15_phut_pt"]})
        so_lieu.update({f"X1_{ten_mau}_{r.phuong_an}_khong_ho_tro_{r.tang}_pt": r.khong_ho_tro_pt for r in b77.itertuples()})
        so_lieu.update({f"E8_{ten_mau}_{r.danh_dau.split()[0]}_{'khong_chan' if r.bien_the == 'không chặn' else 'co_chan'}_{c}":
                        round(float(getattr(r, c)), 1) for r in l108[l108["danh_dau"] != ""].itertuples()
                        for c in ["dat_bac_di_bo_B_pt", "trung_B_pt", "trung_A_pt"]})
    tn = pd.DataFrame(theo_ngay)
    tn.to_csv(b / "X1_E8_theo_ngay.csv", index=False, encoding="utf-8")
    _ghi_md(tn, b / "X1_E8_theo_ngay.md", "X1, E8 theo ngày (phân tích khám phá)",
            f"{ten_mau}, đủ 5 lịch; lịch chính {LICH_CHINH}. P* với m = 2. OTP: m = 2, P = 10 phút, biến thể không chặn.")
    so_lieu.update({f"X1E8_kham_pha_{r.loai_ngay}_{c}": getattr(r, c) for r in tn.itertuples()
                    for c in ["P_sao_trung_vi_phut", "A_khong_ho_tro_pt", "B_khong_ho_tro_pt", "OTP_dat_bac_B_pt"]})
    ghi_so_lieu({k: (float(v) if isinstance(v, (np.floating, float)) else int(v) if isinstance(v, (np.integer,)) else v)
                 for k, v in so_lieu.items()})
    with pd.option_context("display.width", 250):
        print(tom_hv.to_string(index=False)); print(b77.to_string(index=False))
        print(hien[hien["danh_dau"] != ""].to_string(index=False)); print(tn.to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S2") else 1)
