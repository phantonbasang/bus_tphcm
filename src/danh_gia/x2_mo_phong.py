"""X2 (E12): mô phỏng trễ (giao thức, thuc_nghiem.X2_E12; chi tiết thực thi và mẫu: nhat_ky_thay_doi.md, 22/11/2026).

Mẫu mo_phong_tre: theo thứ tự rút đã ghi, 20 truy vấn có hành trình mỗi ô tầng × cửa sổ; ô thiếu thì lấy cả số có (285).
Mô hình nhiễu: độ lệch tại trạm s của chuyến r = D_r + σ·√(d_s/L_r)·Z_{r,s}; D_r = max(σ·N, −60 s); Z ~ N(0, 1); d_s/L_r là tỷ
lệ thời gian chạy dọc chuyến; ép giờ không giảm dọc chuyến. 200 lịch nhiễu mỗi kịch bản; số ngẫu nhiên chung cho F, A, B và
mọi σ (default_rng([20261208, chỉ số loại ngày, i])).
Thực thi: đi đúng kế hoạch; kịp xe khi tới trạm không muộn hơn giờ xe chạy (đã nhiễu); lỡ thì lên chuyến chạy sớm nhất sau
đó của cùng route pattern; hết chuyến thì "không tới". Lỡ nối = lỡ ở chặng xe sau chặng đầu.
Kịch bản: lịch thứ Tư σ = 1, 3, 5 phút, cao điểm (σ = 3 phút × 1,5 cho cửa sổ 06:30, 17:00); bốn lịch còn lại σ = 3 phút.
H-R1 (tầng 2): σ = 3 phút, lịch thứ Tư; d = p_F − p_A; Wilcoxon một phía; trung vị d, rank-biserial r, KTC bootstrap.
Chạy: python -s -X utf8 -m src.danh_gia.x2_mo_phong [--lan2]
"""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from os import cpu_count

import numpy as np
import pandas as pd
from scipy import stats

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich
from src.danh_gia.f6_so_ghep import rank_biserial
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_bang_bam, ghi_so_lieu

HAT_GIONG = 20261208
HAT_GIONG_BOOTSTRAP = 20261209
SO_LICH = 200
MOI_O = 20
CAN_DUOI_D = -60.0
KICH_BAN = [("sigma_1", 60.0, False), ("sigma_3", 180.0, False), ("sigma_5", 300.0, False), ("cao_diem", 180.0, True)]
CUA_SO_CAO_DIEM = {"06:30", "17:00"}
SO_LO = 20


def mau_mo_phong() -> pd.DataFrame:
    """Lấy theo thứ tự đã ghi: tối đa 20 truy vấn có hành trình (lịch chính) mỗi ô; ô thiếu lấy cả số có."""
    tv = pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", "S2", LICH_CHINH))
    co = set(tv.loc[tv["co_hanh_trinh"], "ma_truy_van"])
    tt = pd.read_csv(THU_MUC_MAU / "thu_tu_tu_S2.csv")
    tt = tt[tt["mau"] == "mo_phong_tre"]
    ma = []
    for _, g in tt.groupby("nhom", sort=False):
        ma += [m for m in g.sort_values("thu_tu")["ma_truy_van"] if m in co][:MOI_O]
    return pd.read_csv(THU_MUC_MAU / "truy_van_S2.csv").set_index("ma_truy_van").loc[ma].reset_index()


def ke_hoach(ngay: str, ma: list) -> list[dict]:
    """F, A, B của các truy vấn trên một lịch: chặng (dict), giờ xuất phát, T theo kế hoạch."""
    fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", "S2", ngay)).set_index("ma_truy_van")
    s2 = pd.read_csv(THU_MUC_MAU / "truy_van_S2.csv").set_index("ma_truy_van")
    ra = []
    for m in ma:
        if m not in fab.index:
            continue
        r = fab.loc[m]
        ra.append({"ma": m, "cua_so": r["cua_so"], "g": int(s2.at[m, "gio_xuat_phat"]),
                   **{f"chang_{x}": json.loads(r[f"cac_chang_{x}"]) for x in "FAB"},
                   **{f"T_{x}": int(r[f"T_{x}"]) for x in "FAB"},
                   "a_trung_f": (r["T_A"], r["K_A"], r["W_A"]) == (r["T_F"], r["K_F"], r["W_F"])})
    return ra


class LichNhieu:
    """Một lịch nhiễu: số ngẫu nhiên chuẩn (N, Z) cho mọi route pattern cần dùng, sinh một lần; giờ nhiễu theo σ khi gọi."""

    def __init__(self, lich, cac_tuyen: list[int], rng):
        self.lich, self._goc, self._bo = lich, {}, {}
        for r in sorted(cac_tuyen):
            di, den = lich.gio_di[r].astype(float), lich.gio_den[r].astype(float)
            dai = den[:, -1] - di[:, 0]
            ty_le = np.clip((den - di[:, [0]]) / np.where(dai > 0, dai, 1)[:, None], 0, 1)
            self._goc[r] = (di, den, np.sqrt(ty_le), rng.standard_normal(di.shape[0]), rng.standard_normal(di.shape))

    def gio(self, r: int, sigma: float):
        k = (r, sigma)
        if k not in self._bo:
            di, den, can, n, z = self._goc[r]
            lech = np.maximum(sigma * n, CAN_DUOI_D)[:, None] + sigma * can * z
            den2 = np.maximum.accumulate(den + lech, axis=1)
            di2 = np.maximum.accumulate(np.maximum(di + lech, den2), axis=1)
            self._bo[k] = (di2, den2)
        return self._bo[k]


def thuc_thi(ln: LichNhieu, chang: list, g: int, sigma: float) -> tuple[bool, bool, bool, float]:
    """(lỡ chuyến đầu, lỡ nối, không tới, giờ tới thực tế)."""
    t = float(g)
    dau, lo_dau, lo_noi = True, False, False
    for c in chang:
        if c["loai"] == "bo":
            t += c["gio_ket_thuc"] - c["gio_bat_dau"]
            continue
        di, den = ln.gio(c["tuyen"], sigma)
        v, w, ch = c["vi_tri_len"], c["vi_tri_xuong"], c["chuyen"]
        if t <= di[ch, v]:
            t = den[ch, w]
        else:
            if dau:
                lo_dau = True
            else:
                lo_noi = True
            kip = np.nonzero(di[:, v] >= t)[0]
            if len(kip) == 0:
                return lo_dau, lo_noi, True, np.nan
            ch2 = kip[np.argmin(di[kip, v])]
            t = den[ch2, w]
        dau = False
    return lo_dau, lo_noi, False, t


def mot_lo(viec) -> list[dict]:
    """Một lô lịch nhiễu [i0, i1) của một loại ngày, mọi kịch bản áp cho ngày đó."""
    ngay, i0, i1, ma, cac_kb = viec
    lich, _ = _lich(ngay)
    kh = ke_hoach(ngay, ma)
    tuyen = {c["tuyen"] for k in kh for x in "FAB" for c in k[f"chang_{x}"] if c["loai"] == "xe"}
    ra = []
    for i in range(i0, i1):
        ln = LichNhieu(lich, list(tuyen), np.random.default_rng([HAT_GIONG, NAM_LOAI_NGAY.index(ngay), i]))
        for ten, sigma, cao in cac_kb:
            for k in kh:
                s = sigma * (1.5 if cao and k["cua_so"] in CUA_SO_CAO_DIEM else 1.0)
                for x in "FAB":
                    lo_dau, lo_noi, khong, t = thuc_thi(ln, k[f"chang_{x}"], k["g"], s)
                    ra.append({"ngay": ngay, "kich_ban": ten, "lich_nhieu": i, "ma_truy_van": k["ma"], "phuong_an": x,
                               "lo_chuyen_dau": lo_dau, "lo_noi": lo_noi, "khong_toi": khong,
                               "tre_giay": float(t - (k["g"] + k[f"T_{x}"])) if not khong else np.nan})
    return ra


def viec_chay(ma: list) -> list:
    v = []
    for ngay in NAM_LOAI_NGAY:
        kb = KICH_BAN if ngay == LICH_CHINH else [k for k in KICH_BAN if k[0] == "sigma_3"]
        v += [(ngay, i, min(i + SO_LO, SO_LICH), ma, kb) for i in range(0, SO_LICH, SO_LO)]
    return v


def hr1(theo_cap: pd.DataFrame, a_trung_f: set) -> dict:
    """H-R1 trên bảng theo cặp (kịch bản σ = 3, lịch chính)."""
    p = theo_cap.pivot(index="ma_truy_van", columns="phuong_an", values="p_lo_noi")
    p = p[~p.index.isin(a_trung_f)]
    d = (p["F"] - p["A"]).to_numpy()
    khac0 = d[d != 0]
    w = stats.wilcoxon(khac0, alternative="greater") if len(khac0) else None
    rng = np.random.default_rng(HAT_GIONG_BOOTSTRAP)
    bs = [np.median(d[rng.integers(0, len(d), len(d))]) for _ in range(2000)]
    return {"so_cap": len(d), "so_cap_A_trung_F_bo": len(a_trung_f & set(theo_cap["ma_truy_van"])),
            "so_cap_d_bang_0": int((d == 0).sum()), "trung_vi_d": float(np.median(d)), "trung_binh_d": float(d.mean()),
            "ktc95_trung_vi": f"{np.quantile(bs, 0.025):.4f}–{np.quantile(bs, 0.975):.4f}",
            "rank_biserial_r": rank_biserial(d), "thong_ke_W": float(w.statistic) if w else np.nan,
            "p_mot_phia": float(w.pvalue) if w else np.nan, "ty_le_d_duong_pt": 100 * float((d > 0).mean()),
            "ty_le_d_am_pt": 100 * float((d < 0).mean())}


def chay(hau_to: str = "") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    mau = mau_mo_phong()
    ma = mau["ma_truy_van"].tolist()
    if not hau_to:
        tep = THU_MUC_MAU / "truy_van_phu_mo_phong_tre.csv"
        mau.to_csv(tep, index=False, encoding="utf-8")
        ghi_bang_bam([tep], ghi_chu="Mẫu mo_phong_tre (X2), lấy từ S2 theo thứ tự ghi trước")
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        kq = pool.map(mot_lo, viec_chay(ma), chunksize=1)
    d = pd.DataFrame([x for l in kq for x in l]).sort_values(["ngay", "kich_ban", "ma_truy_van", "phuong_an", "lich_nhieu"],
                                                             kind="mergesort").reset_index(drop=True)
    tep = THU_MUC / f"X2_mo_phong{hau_to}.parquet"
    d.to_parquet(tep, index=False)
    if hau_to:
        return True
    ghi_bang_bam([tep], ghi_chu="X2 mô phỏng trễ")
    theo_cap = d.groupby(["ngay", "kich_ban", "ma_truy_van", "phuong_an"]).agg(
        p_lo_noi=("lo_noi", "mean"), p_lo_dau=("lo_chuyen_dau", "mean"), p_khong_toi=("khong_toi", "mean"),
        tre_trung_vi_giay=("tre_giay", "median")).reset_index()
    theo_cap.to_parquet(THU_MUC / "X2_theo_cap.parquet", index=False)
    a_trung_f = {k["ma"] for k in ke_hoach(LICH_CHINH, ma) if k["a_trung_f"]}
    h = hr1(theo_cap[(theo_cap["ngay"] == LICH_CHINH) & (theo_cap["kich_ban"] == "sigma_3")], a_trung_f)
    kham = []
    for ngay in NAM_LOAI_NGAY:
        if ngay != LICH_CHINH:
            af = {k["ma"] for k in ke_hoach(ngay, ma) if k["a_trung_f"]}
            kham.append({"loai_ngay": ngay, **hr1(theo_cap[(theo_cap["ngay"] == ngay) & (theo_cap["kich_ban"] == "sigma_3")], af)})
    rng = np.random.default_rng(HAT_GIONG_BOOTSTRAP)
    mo_ta = []
    for (ngay, kb, pa), g in theo_cap.groupby(["ngay", "kich_ban", "phuong_an"]):
        x = g["p_lo_noi"].to_numpy()
        bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(2000)]
        tre = d[(d["ngay"] == ngay) & (d["kich_ban"] == kb) & (d["phuong_an"] == pa)]["tre_giay"].dropna() / 60
        mo_ta.append({"loai_ngay": ngay, "kich_ban": kb, "phuong_an": pa, "n_cap": len(x), "p_lo_noi_tb_pt": 100 * x.mean(),
                      "ktc95_duoi_pt": 100 * np.quantile(bs, 0.025), "ktc95_tren_pt": 100 * np.quantile(bs, 0.975),
                      "khong_toi_pt": 100 * g["p_khong_toi"].mean(), "tre_trung_vi_phut": float(tre.median()),
                      "tre_p90_phut": float(tre.quantile(0.9))})
    mo_ta = pd.DataFrame(mo_ta)
    b = OUTPUTS / "bang"
    mh = mo_ta.round(2)
    mh.to_csv(b / "X2_mo_ta.csv", index=False, encoding="utf-8")
    mh.to_csv(OUTPUTS / "hinh" / "H7_16.csv", index=False, encoding="utf-8")
    _ghi_md(mh, b / "X2_mo_ta.md", "X2. Mô phỏng trễ: tỷ lệ lỡ nối và độ trễ theo kịch bản",
            f"Mẫu mo_phong_tre ({len(mau)} truy vấn S2; ô > 15 km × 21:00 chỉ có 5). {SO_LICH} lịch nhiễu mỗi kịch bản, số ngẫu nhiên chung. "
            "p_lo_noi_tb_pt: trung bình theo cặp của tỷ lệ lỡ nối; KTC bootstrap 95% theo cặp (hạt giống 20261209). Độ trễ = giờ tới "
            "thực tế − giờ tới theo kế hoạch, gộp mọi cặp × lịch nhiễu (bỏ lần không tới). Kịch bản hiệu chỉnh từ thực địa chờ E11.")
    hb = pd.DataFrame([{"loai_ngay": LICH_CHINH, "vai_tro": "kiểm định tầng 2", **h},
                       *[{**k, "vai_tro": "khám phá"} for k in kham]]).round(4)
    from src.danh_gia.f1_kiem_dinh import _dinh_dang_p
    hb["p_mot_phia"] = [_dinh_dang_p(x["p_mot_phia"]) for x in [h, *kham]]
    hb.to_csv(b / "X2_H_R1.csv", index=False, encoding="utf-8")
    _ghi_md(hb, b / "X2_H_R1.md", "H-R1: tỷ lệ lỡ nối của A thấp hơn của F (σ = 3 phút)",
            "d = p_F − p_A theo cặp; loại cặp A = F; Wilcoxon dấu hạng một phía (d > 0), bỏ d = 0. Kết quả tầng 2: báo p riêng, "
            "không gộp vào kết luận chính. Bốn lịch ngoài lịch chính là khám phá.")
    d[(d["ngay"] == LICH_CHINH) & (d["kich_ban"] == "sigma_3")][["ma_truy_van", "phuong_an", "lich_nhieu", "tre_giay"]].to_parquet(
        THU_MUC / "X2_tre_sigma3.parquet", index=False)
    ghi_so_lieu({"X2_co_mau": len(mau), **{f"X2_HR1_{k}": v for k, v in h.items() if not isinstance(v, str)},
                 **{f"X2_{r.loai_ngay}_{r.kich_ban}_{r.phuong_an}_p_lo_noi_pt": round(float(r.p_lo_noi_tb_pt), 3)
                    for r in mo_ta.itertuples()}})
    with pd.option_context("display.width", 250):
        print(mh[mh["loai_ngay"] == LICH_CHINH].to_string(index=False)); print(hb.to_string(index=False))
    return True


def so_lan2() -> bool:
    g = pd.read_parquet(THU_MUC / "X2_mo_phong.parquet").equals(pd.read_parquet(THU_MUC / "X2_mo_phong_lan2.parquet"))
    print("X2 hai lần giống hệt:", g)
    return g


if __name__ == "__main__":
    if "--lan2" in sys.argv:
        sys.exit(0 if chay("_lan2") and so_lan2() else 1)
    sys.exit(0 if chay() else 1)
