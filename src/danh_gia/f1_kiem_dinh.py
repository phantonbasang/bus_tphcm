"""F1: kiểm định tầng 1 (K1, K2, K4) trên S2, lịch chính; F2: tính chất P3 (giao thức, mục gia_thuyet).

Mẫu số chung: các truy vấn S2 (thứ Tư) có F, A, B (E3_FAB_S2.parquet). Định nghĩa F, A, B và δ lấy từ
giao_thuc/dinh_nghia_chot.json (kiểm mã băm có trong nhật ký chốt trước khi chạy).
- K1: p₁ = P[A ≠ B] > 0,5. Nhị thức chính xác một phía (H₀: p₁ ≤ 0,5); cận dưới Clopper–Pearson một phía 98,33%.
- K2: trên cặp A ≠ B, trung vị(W_A − W_B) > δ. Kiểm định dấu trên d = W_A − W_B − δ (bỏ d = 0, báo số lượng);
  cận dưới một phía 98,33% của trung vị theo thống kê thứ tự nhị thức (chính xác).
- K4: p₄ = P[K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m] ≤ 5%. Nhị thức một phía (H₀: p₄ ≥ 0,05); cận trên
  Clopper–Pearson một phía 98,33%.
- Kết luận theo khoảng tin cậy đồng thời 98,33% (= 1 − 0,05/3); p sau Holm báo kèm; khác nhau thì báo cả hai.
- Phụ lục: khoảng Wilson; bootstrap phân vị 2.000 lần; bootstrap theo cụm trạm đi 2.000 lần (độ bền); tính lại p và
  khoảng bằng statsmodels (kiểm chéo phần mềm). Hạt giống 20261209: một bộ sinh số, dùng lần lượt cho bootstrap phân
  vị rồi bootstrap cụm.
- F2 (P3): tỷ lệ B chậm gấp đôi F trong nhóm T* ≤ 900 s và T* > 900 s; nhóm sau phải bằng 0 (khác 0 là lỗi code, dừng).
- Khám phá theo ngày (tầng 3): ước lượng K1, K2, K4 và KTC 95% trên đủ 5 lịch; không kết luận.

Chạy: python -s -m src.danh_gia.f1_kiem_dinh S2
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, doc_mau
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_so_lieu

ALPHA = 0.05
ALPHA_MOT = ALPHA / 3                    # mức cho khoảng tin cậy đồng thời 98,33%, một phía
NGUONG_K4_M = 50
P0_K1, P0_K4 = 0.5, 0.05
SO_BOOTSTRAP = 2000
HAT_GIONG_BOOTSTRAP = 20261209
TOC_DO_DI_BO = 1.33


# ---------- các phép tính thống kê (hàm thuần, có phép kiểm riêng) ----------

def cp_duoi(k: int, n: int, alpha: float) -> float:
    """Cận dưới Clopper–Pearson một phía mức 1 − alpha."""
    return 0.0 if k == 0 else float(stats.beta.ppf(alpha, k, n - k + 1))


def cp_tren(k: int, n: int, alpha: float) -> float:
    """Cận trên Clopper–Pearson một phía mức 1 − alpha."""
    return 1.0 if k == n else float(stats.beta.ppf(1 - alpha, k + 1, n - k))


def wilson_mot_phia(k: int, n: int, alpha: float) -> tuple[float, float]:
    """(cận dưới, cận trên) Wilson, mỗi cận là cận một phía mức 1 − alpha."""
    z = stats.norm.ppf(1 - alpha)
    p = k / n
    tam = (p + z * z / (2 * n)) / (1 + z * z / n)
    nua = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return float(tam - nua), float(tam + nua)


def can_duoi_trung_vi(x: np.ndarray, alpha: float) -> float:
    """Cận dưới một phía mức 1 − alpha của trung vị theo thống kê thứ tự (chính xác, không giả định phân phối).

    L = x_(r) với r lớn nhất sao cho P(Bin(m, 1/2) ≥ r) ≥ 1 − alpha, tức P(Bin ≤ r − 1) ≤ alpha.
    """
    x = np.sort(np.asarray(x))
    m = len(x)
    cdf = stats.binom.cdf(np.arange(m + 1), m, 0.5)
    r = int(np.nonzero(cdf <= alpha)[0].max()) + 1 if (cdf <= alpha).any() else 0
    return float("-inf") if r == 0 else float(x[r - 1])


def holm(p: list[float]) -> list[float]:
    """p sau hiệu chỉnh Holm (giữ thứ tự đầu vào)."""
    thu_tu = np.argsort(p)
    m = len(p)
    ra, cao = [0.0] * m, 0.0
    for i, j in enumerate(thu_tu):
        cao = max(cao, min(1.0, (m - i) * p[j]))
        ra[j] = cao
    return ra


# ---------- dữ liệu ----------

def doc_fab(ten_mau: str, ngay: str) -> pd.DataFrame:
    """Bảng F, A, B của một lịch, kèm trạm đi (cho bootstrap theo cụm)."""
    fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay))
    tram = doc_mau(ten_mau).set_index("ma_truy_van")["tram_di"]
    return fab.assign(tram_di=fab["ma_truy_van"].map(tram).astype(int))


def uoc_luong(fab: pd.DataFrame, delta: float) -> dict:
    """K1, K2, K4 điểm (dùng chung cho bản chính, bootstrap, theo ngày)."""
    khac = ~fab["a_trung_b"].to_numpy()
    chenh = fab["chenh_W_A_B"].to_numpy()[khac]
    return {"n": len(fab), "k1": float(khac.mean()), "so_a_khac_b": int(khac.sum()),
            "k2_trung_vi_m": float(np.median(chenh)) if len(chenh) else float("nan"),
            "k4": float(fab["co_k4"].mean()), "so_k4": int(fab["co_k4"].sum())}


def kiem_dinh(fab: pd.DataFrame, delta: float) -> pd.DataFrame:
    """Bảng 7.3: ba giả thuyết tầng 1."""
    u = uoc_luong(fab, delta)
    n = u["n"]
    k1, k4 = u["so_a_khac_b"], u["so_k4"]
    p1 = stats.binomtest(k1, n, P0_K1, alternative="greater").pvalue
    l1 = cp_duoi(k1, n, ALPHA_MOT)
    chenh = fab.loc[~fab["a_trung_b"], "chenh_W_A_B"].to_numpy()
    d = chenh - delta
    so_bang_0 = int((d == 0).sum())
    duong, khac0 = int((d > 0).sum()), int((d != 0).sum())
    p2 = stats.binomtest(duong, khac0, 0.5, alternative="greater").pvalue
    l2 = can_duoi_trung_vi(chenh, ALPHA_MOT)
    p4 = stats.binomtest(k4, n, P0_K4, alternative="less").pvalue
    u4 = cp_tren(k4, n, ALPHA_MOT)
    ph = holm([p1, p2, p4])
    dong = [
        {"gia_thuyet": "K1", "phat_bieu": "P[A ≠ B] > 50%", "n": n, "so_dem": k1, "uoc_luong": 100 * u["k1"],
         "can_9833": 100 * l1, "loai_can": "dưới", "nguong": 50.0, "don_vi": "%", "p_goc": p1, "p_holm": ph[0],
         "dat_theo_ktc": l1 > P0_K1, "dat_theo_holm": ph[0] < ALPHA, "ghi_chu": ""},
        {"gia_thuyet": "K2", "phat_bieu": f"trung vị(W_A − W_B) > δ = {delta:.0f} m (cặp A ≠ B)", "n": len(chenh),
         "so_dem": duong, "uoc_luong": float(np.median(chenh)), "can_9833": l2, "loai_can": "dưới", "nguong": delta,
         "don_vi": "m", "p_goc": p2, "p_holm": ph[1], "dat_theo_ktc": l2 > delta, "dat_theo_holm": ph[1] < ALPHA,
         "ghi_chu": f"kiểm định dấu: {duong}/{khac0} cặp d > 0; bỏ {so_bang_0} cặp d = 0"},
        {"gia_thuyet": "K4", "phat_bieu": "P[K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m] < 5%", "n": n, "so_dem": k4,
         "uoc_luong": 100 * u["k4"], "can_9833": 100 * u4, "loai_can": "trên", "nguong": 5.0, "don_vi": "%",
         "p_goc": p4, "p_holm": ph[2], "dat_theo_ktc": u4 < P0_K4, "dat_theo_holm": ph[2] < ALPHA, "ghi_chu": ""},
    ]
    b = pd.DataFrame(dong)
    b["ket_luan"] = np.where(b["dat_theo_ktc"], "Đạt", "Không đạt")
    b["hai_cach_khac_nhau"] = b["dat_theo_ktc"] != b["dat_theo_holm"]
    return b


def phu_luc(fab: pd.DataFrame, delta: float) -> pd.DataFrame:
    """Wilson, bootstrap phân vị, bootstrap theo cụm trạm đi, kiểm chéo statsmodels."""
    from statsmodels.stats.proportion import binom_test as sm_binom_test, proportion_confint
    u = uoc_luong(fab, delta)
    n, k1, k4 = u["n"], u["so_a_khac_b"], u["so_k4"]
    rng = np.random.default_rng(HAT_GIONG_BOOTSTRAP)
    # bootstrap phân vị: lấy lại truy vấn
    bs = [uoc_luong(fab.iloc[rng.integers(0, n, n)], delta) for _ in range(SO_BOOTSTRAP)]
    # bootstrap theo cụm trạm đi
    nhom = {t: g.index.to_numpy() for t, g in fab.reset_index(drop=True).groupby("tram_di", sort=True)}
    cac_tram = np.array(sorted(nhom))
    fab0 = fab.reset_index(drop=True)
    bc = []
    for _ in range(SO_BOOTSTRAP):
        chon = cac_tram[rng.integers(0, len(cac_tram), len(cac_tram))]
        bc.append(uoc_luong(fab0.iloc[np.concatenate([nhom[t] for t in chon])], delta))
    w1, w4 = wilson_mot_phia(k1, n, ALPHA_MOT)[0], wilson_mot_phia(k4, n, ALPHA_MOT)[1]
    chenh = fab.loc[~fab["a_trung_b"], "chenh_W_A_B"].to_numpy()
    d = chenh - delta
    sm1 = sm_binom_test(k1, n, P0_K1, alternative="larger")
    sm2 = sm_binom_test(int((d > 0).sum()), int((d != 0).sum()), 0.5, alternative="larger")
    sm4 = sm_binom_test(k4, n, P0_K4, alternative="smaller")
    smc1 = proportion_confint(k1, n, alpha=2 * ALPHA_MOT, method="beta")[0]
    smc4 = proportion_confint(k4, n, alpha=2 * ALPHA_MOT, method="beta")[1]
    q = lambda xs, key, a: float(np.quantile([x[key] for x in xs], a))
    return pd.DataFrame([
        {"gia_thuyet": "K1", "wilson_9833": 100 * w1, "bootstrap_9833": 100 * q(bs, "k1", ALPHA_MOT),
         "bootstrap_cum_9833": 100 * q(bc, "k1", ALPHA_MOT), "statsmodels_p": sm1, "statsmodels_can": 100 * smc1,
         "loai_can": "dưới"},
        {"gia_thuyet": "K2", "wilson_9833": float("nan"), "bootstrap_9833": q(bs, "k2_trung_vi_m", ALPHA_MOT),
         "bootstrap_cum_9833": q(bc, "k2_trung_vi_m", ALPHA_MOT), "statsmodels_p": sm2,
         "statsmodels_can": float("nan"), "loai_can": "dưới"},
        {"gia_thuyet": "K4", "wilson_9833": 100 * w4, "bootstrap_9833": 100 * q(bs, "k4", 1 - ALPHA_MOT),
         "bootstrap_cum_9833": 100 * q(bc, "k4", 1 - ALPHA_MOT), "statsmodels_p": sm4, "statsmodels_can": 100 * smc4,
         "loai_can": "trên"},
    ])


def mau_so(ten_mau: str) -> pd.DataFrame:
    """Sơ đồ luồng mẫu (H7.1): số truy vấn, có hành trình, không có hành trình theo tầng × cửa sổ, lịch chính."""
    tv = pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", ten_mau, LICH_CHINH))
    b = tv.groupby(["tang", "cua_so"], sort=True).agg(so_truy_van=("ma_truy_van", "size"),
                                                      co_hanh_trinh=("co_hanh_trinh", "sum")).reset_index()
    b["khong_hanh_trinh"] = b["so_truy_van"] - b["co_hanh_trinh"]
    thu_tu = {t: i for i, t in enumerate(["<5km", "5-15km", ">15km"])}
    b = b.sort_values(["tang", "cua_so"], key=lambda c: c.map(thu_tu) if c.name == "tang" else c, kind="mergesort")
    tong = pd.DataFrame([{"tang": "Tổng", "cua_so": "", **b[["so_truy_van", "co_hanh_trinh", "khong_hanh_trinh"]].sum()}])
    return pd.concat([b, tong], ignore_index=True)


def p3(fab: pd.DataFrame) -> pd.DataFrame:
    """F2 (P3): tỷ lệ B chậm gấp đôi F theo nhóm T*."""
    ra = []
    for ten, g in [("T* ≤ 900 s", fab[fab["T_sao"] <= 900]), ("T* > 900 s", fab[fab["T_sao"] > 900])]:
        k, n = int(g["b_cham_gap_doi"].sum()), len(g)
        ra.append({"nhom": ten, "n": n, "so_b_cham_gap_doi": k, "ty_le_pt": 100 * k / n if n else float("nan")})
    return pd.DataFrame(ra)


def theo_ngay(ten_mau: str, delta: float) -> pd.DataFrame:
    """Khám phá (tầng 3): K1, K2, K4 và KTC 95% hai phía trên đủ 5 lịch."""
    ra = []
    for ngay in NAM_LOAI_NGAY:
        fab = doc_fab(ten_mau, ngay)
        u = uoc_luong(fab, delta)
        n, k1, k4 = u["n"], u["so_a_khac_b"], u["so_k4"]
        chenh = fab.loc[~fab["a_trung_b"], "chenh_W_A_B"].to_numpy()
        lo2 = can_duoi_trung_vi(chenh, 0.025)
        hi2 = -can_duoi_trung_vi(-chenh, 0.025)
        ra.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá", "n": n,
                   "k1_pt": 100 * u["k1"], "k1_ktc95": f"{100 * cp_duoi(k1, n, 0.025):.1f}–{100 * cp_tren(k1, n, 0.025):.1f}",
                   "k2_trung_vi_m": u["k2_trung_vi_m"], "k2_ktc95_m": f"{lo2:.0f}–{hi2:.0f}", "so_cap_a_khac_b": len(chenh),
                   "k4_pt": 100 * u["k4"], "k4_ktc95": f"{100 * cp_duoi(k4, n, 0.025):.1f}–{100 * cp_tren(k4, n, 0.025):.1f}"})
    return pd.DataFrame(ra)


def _dinh_dang_p(p: float) -> str:
    return "< 0,001" if p < 0.001 else f"{p:.3g}".replace(".", ",")


def chay(ten_mau: str = "S2") -> bool:
    """Chạy F1, F2 và phần khám phá theo ngày; ghi bảng, số liệu. True nếu P3 đúng (nhóm T* > 900 s bằng 0)."""
    from src.du_lieu.lam_sach import _ghi_md
    _, nd = e3_fab.doc_dinh_nghia()
    delta = float(nd["delta_K2_m"])
    fab = doc_fab(ten_mau, LICH_CHINH)
    b = OUTPUTS / "bang"

    k = kiem_dinh(fab, delta)
    hien = k.copy()
    for c in ["uoc_luong", "can_9833", "nguong"]:
        hien[c] = [round(v, 1) if dv == "%" else round(v) for v, dv in zip(hien[c], hien["don_vi"])]
    hien["p_goc"] = hien["p_goc"].map(_dinh_dang_p)
    hien["p_holm"] = hien["p_holm"].map(_dinh_dang_p)
    k2 = k.set_index("gia_thuyet").loc["K2"]
    y_nghia = (f"K2 quy đổi: trung vị {k2.uoc_luong:.0f} m ≈ {k2.uoc_luong / TOC_DO_DI_BO / 60:.1f} phút đi bộ; "
               f"cận dưới {k2.can_9833:.0f} m ≈ {k2.can_9833 / TOC_DO_DI_BO / 60:.1f} phút; δ = {delta:.0f} m ≈ "
               f"{delta / TOC_DO_DI_BO / 60:.1f} phút (v = 1,33 m/s).")
    ghi_chu = (f"{ten_mau}, lịch {LICH_CHINH}, định nghĩa chốt {nd['dinh_nghia']['ma']}. Mẫu số chung: {len(fab)} truy vấn có "
               "F, A, B. Kết luận theo khoảng tin cậy đồng thời 98,33% một phía (cột can_9833); p sau Holm báo kèm. " + y_nghia)
    hien.to_csv(b / "F1_kiem_dinh_tang_1.csv", index=False, encoding="utf-8")
    _ghi_md(hien, b / "F1_kiem_dinh_tang_1.md", "Bảng 7.3. Kiểm định tầng 1: K1, K2, K4", ghi_chu)

    pl = phu_luc(fab, delta)
    plh = pl.copy()
    for c in ["wilson_9833", "bootstrap_9833", "bootstrap_cum_9833", "statsmodels_can"]:
        plh[c] = plh[c].round(1)
    plh["statsmodels_p"] = plh["statsmodels_p"].map(_dinh_dang_p)
    plh.to_csv(b / "F1_phu_luc.csv", index=False, encoding="utf-8")
    _ghi_md(plh, b / "F1_phu_luc.md", "F1, phụ lục: khoảng Wilson, bootstrap, bootstrap theo cụm trạm đi, kiểm chéo statsmodels",
            f"Mức 98,33% một phía như bản chính (% với K1, K4; mét với K2). Bootstrap {SO_BOOTSTRAP} lần, hạt giống "
            f"{HAT_GIONG_BOOTSTRAP} (bootstrap phân vị trước, bootstrap cụm sau, cùng một bộ sinh số). Cụm = trạm đi.")

    ms = mau_so(ten_mau)
    ms.to_csv(b / "F1_mau_so.csv", index=False, encoding="utf-8")
    _ghi_md(ms, b / "F1_mau_so.md", "Mẫu số của F1: truy vấn có và không có hành trình theo tầng × cửa sổ (lịch chính)",
            f"{ten_mau}, lịch {LICH_CHINH}. Dữ liệu cho sơ đồ luồng mẫu H7.1.")

    tp3 = p3(fab)
    tp3h = tp3.assign(ty_le_pt=tp3["ty_le_pt"].round(1))
    tp3h.to_csv(b / "F2_P3.csv", index=False, encoding="utf-8")
    _ghi_md(tp3h, b / "F2_P3.md", "Bảng 7.4. Tính chất P3: B chậm gấp đôi F theo nhóm T*",
            f"{ten_mau}, lịch {LICH_CHINH}, n = {len(fab)}. Không phải giả thuyết. Nhóm T* > 900 s phải bằng 0 theo chứng minh "
            "(sàn 15 phút: Ω chỉ chứa phương án có T ≤ T* + max(25% T*, 900 s) < 2 T* khi T* > 900 s).")

    tn = theo_ngay(ten_mau, delta)
    tnh = tn.assign(k1_pt=tn["k1_pt"].round(1), k4_pt=tn["k4_pt"].round(1), k2_trung_vi_m=tn["k2_trung_vi_m"].round(1))
    tnh.to_csv(b / "F1_theo_ngay.csv", index=False, encoding="utf-8")
    _ghi_md(tnh, b / "F1_theo_ngay.md", "K1, K2, K4 theo ngày (phân tích khám phá)",
            f"{ten_mau}, đủ 5 lịch. Lịch chính {LICH_CHINH} theo giao thức; bốn lịch còn lại là phân tích khám phá: chỉ báo ước "
            "lượng và KTC 95% hai phía (Clopper–Pearson; trung vị: thống kê thứ tự), không kết luận.")

    ghi_so_lieu({
        "F1_n": int(len(fab)), "F1_delta_K2_m": delta,
        **{f"F1_{r.gia_thuyet}_{c}": (bool(getattr(r, c)) if c.startswith("dat") else
                                       round(float(getattr(r, c)), 6) if c.startswith("p_") else
                                       round(float(getattr(r, c)), 3 if r.don_vi == "%" else 1))
           for r in k.itertuples() for c in ["uoc_luong", "can_9833", "p_goc", "p_holm", "dat_theo_ktc", "dat_theo_holm"]},
        "F1_K2_so_cap_a_khac_b": int(k2.n), "F2_P3_nhom_ngan_ty_le_pt": round(float(tp3.at[0, "ty_le_pt"]), 3),
        "F2_P3_nhom_dai_so": int(tp3.at[1, "so_b_cham_gap_doi"]),
        **{f"F1_kham_pha_{r.loai_ngay}_{c}": round(float(getattr(r, c)), 3) for r in tn.itertuples()
           for c in ["k1_pt", "k2_trung_vi_m", "k4_pt"]}})
    with pd.option_context("display.width", 250, "display.max_colwidth", 60):
        print(hien.drop(columns=["phat_bieu"]).to_string(index=False))
        print(plh.to_string(index=False))
        print(tp3h.to_string(index=False))
        print(tnh.to_string(index=False))
    if int(tp3.at[1, "so_b_cham_gap_doi"]) != 0:
        print("P3 SAI: có B chậm gấp đôi F khi T* > 900 s: lỗi code, dừng")
        return False
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S2") else 1)
