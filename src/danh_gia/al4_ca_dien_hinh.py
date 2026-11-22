"""AL4: phân tích ca điển hình và ca lỗi (kế hoạch, mục AL4; H7.22 kèm đoạn thảo luận).

Không đổi định nghĩa, không chạy lại thuật toán: chỉ đọc E3, E4 (S2) và E2 (S1).
1. Mọi cặp vi phạm K4 trên lịch chính (K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m): bảng từng cặp (tuyến của A, B, ΔK,
   W_A − W_B, ΔT, bậc đi bộ ⌊W/h⌋), thống kê theo tầng, cửa sổ giờ, (K_A, K_B), mức W_A − W_B, chênh bậc; theo ngày (đủ 5
   lịch, khám phá).
2. Nguyên nhân K4 không đạt: quy tắc chọn trên S1 so ước lượng điểm k4 ≤ 5% (không có biên), còn tiêu chí kiểm định trên
   S2 là cận trên 98,33% < 5%; tính số cặp tối đa để cận trên < 5% với n của S2.
3. 10 cặp W_A − W_B lớn nhất; 10 truy vấn chậm nhất (thời gian McRAPTOR đo khi chạy song song ở E3, chỉ tham khảo).
4. Dữ liệu cho H7.22: 4 cặp vi phạm tiêu biểu (chọn tất định: với K_A = 0, 1, 2 lấy cặp có W_A − W_B gần trung vị nhóm
   nhất, cộng cặp có W_A − W_B nhỏ nhất).
Chạy: python -s -m src.danh_gia.al4_ca_dien_hinh S2
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC
from src.danh_gia.f1_kiem_dinh import ALPHA_MOT, cp_tren
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_so_lieu

THU_TU_TANG = {"<5km": 0, "5-15km": 1, ">15km": 2}


def tuyen(cac_chang: str) -> str:
    """Dãy mã tuyến của các chặng xe, nối bằng '→'."""
    return " → ".join(c["route_id"] for c in json.loads(cac_chang) if c["loai"] == "xe")


def vi_pham(fab: pd.DataFrame, h: float) -> pd.DataFrame:
    v = fab[fab["co_k4"]].copy()
    v["dK"] = v["K_B"] - v["K_A"]
    v["W_A_tru_W_B"] = v["W_A"] - v["W_B"]
    v["W_bot_moi_lan_chuyen"] = v["W_A_tru_W_B"] / v["dK"]
    v["T_B_tru_T_A"] = v["T_B"] - v["T_A"]
    v["bac_A"], v["bac_B"] = (v["W_A"] // h).astype(int), (v["W_B"] // h).astype(int)
    v["chenh_bac"] = v["bac_A"] - v["bac_B"]
    v["tuyen_A"], v["tuyen_B"] = v["cac_chang_A"].map(tuyen), v["cac_chang_B"].map(tuyen)
    v["B_hai_chang_cung_tuyen"] = v["tuyen_B"].map(lambda t: any(a == b for a, b in zip(t.split(" → "), t.split(" → ")[1:])))
    v["T_B_bang_T_A"] = v["T_B"] == v["T_A"]
    return v.sort_values(["tang", "cua_so", "ma_truy_van"], key=lambda c: c.map(THU_TU_TANG) if c.name == "tang" else c,
                         kind="mergesort")


def dem_theo(v: pd.DataFrame, fab: pd.DataFrame, cot: str) -> pd.DataFrame:
    """Số cặp vi phạm và tỷ lệ trong nhóm (mẫu số: truy vấn có hành trình của nhóm)."""
    tong = fab.groupby(cot).size()
    d = v.groupby(cot).size().reindex(tong.index, fill_value=0)
    return pd.DataFrame({"nhom": tong.index.astype(str), "so_vi_pham": d.to_numpy(), "n_nhom": tong.to_numpy(),
                         "ty_le_pt": (100 * d / tong).round(1).to_numpy()})


def chon_tieu_bieu(v: pd.DataFrame) -> list[str]:
    ra = []
    for ka in (0, 1, 2):
        g = v[v["K_A"] == ka]
        if len(g):
            ra.append(g.iloc[(g["W_A_tru_W_B"] - g["W_A_tru_W_B"].median()).abs().argsort(kind="mergesort").iloc[0]]["ma_truy_van"])
    nho = v.sort_values(["W_A_tru_W_B", "ma_truy_van"], kind="mergesort").iloc[0]["ma_truy_van"]
    return list(dict.fromkeys(ra + [nho]))


def chay(ten_mau: str = "S2") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    dn, nd = e3_fab.doc_dinh_nghia()
    h = 1.0 if dn.h is None else float(dn.h)
    b = OUTPUTS / "bang"
    fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, LICH_CHINH))
    n = len(fab)
    v = vi_pham(fab, h)
    cot = ["ma_truy_van", "tang", "cua_so", "tuyen_A", "K_A", "W_A", "T_A", "tuyen_B", "K_B", "W_B", "T_B", "W_A_tru_W_B",
           "T_B_tru_T_A", "bac_A", "bac_B"]
    v[cot].to_csv(b / "AL4_vi_pham_K4.csv", index=False, encoding="utf-8")
    _ghi_md(v[cot], b / "AL4_vi_pham_K4.md", f"AL4. Mọi cặp vi phạm K4 ({len(v)}/{n}, {ten_mau}, lịch {LICH_CHINH})",
            f"Vi phạm K4: K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m. T giây, W mét; bậc = ⌊W/{h:g}⌋ (h của định nghĩa chốt "
            f"{nd['dinh_nghia']['ma']}).")

    # thống kê
    nhom = []
    for ten, c in [("Tầng", "tang"), ("Cửa sổ giờ", "cua_so")]:
        d = dem_theo(v, fab, c)
        if c == "tang":
            d = d.sort_values("nhom", key=lambda s: s.map(THU_TU_TANG), kind="mergesort")
        nhom.append(d.assign(theo=ten))
    ka = v.groupby(["K_A", "K_B"]).size().reset_index(name="so_vi_pham")
    nhom.append(pd.DataFrame({"theo": "(K_A, K_B)", "nhom": [f"({a}, {c})" for a, c in zip(ka["K_A"], ka["K_B"])],
                              "so_vi_pham": ka["so_vi_pham"], "n_nhom": np.nan, "ty_le_pt": np.nan}))
    muc = pd.cut(v["W_bot_moi_lan_chuyen"], [0, 10, 25, 50], right=False, labels=["1–9 m", "10–24 m", "25–49 m"])
    mc = muc.value_counts().reindex(["1–9 m", "10–24 m", "25–49 m"], fill_value=0)
    nhom.append(pd.DataFrame({"theo": "W_A − W_B mỗi lần chuyển thêm", "nhom": mc.index, "so_vi_pham": mc.to_numpy(),
                              "n_nhom": np.nan, "ty_le_pt": np.nan}))
    them = pd.DataFrame({"theo": "Dạng khác", "nhom": ["B có hai chặng liền nhau cùng mã tuyến", "T_B = T_A", "T_B < T_A",
                                                        "T_B − T_A > 10 phút"],
                         "so_vi_pham": [int(v["B_hai_chang_cung_tuyen"].sum()), int(v["T_B_bang_T_A"].sum()),
                                        int((v["T_B_tru_T_A"] < 0).sum()), int((v["T_B_tru_T_A"] > 600).sum())],
                         "n_nhom": np.nan, "ty_le_pt": np.nan})
    nhom.append(them)
    cb = v["chenh_bac"].value_counts().sort_index()
    nhom.append(pd.DataFrame({"theo": "Chênh bậc đi bộ A − B", "nhom": cb.index.astype(str), "so_vi_pham": cb.to_numpy(),
                              "n_nhom": np.nan, "ty_le_pt": np.nan}))
    tk = pd.concat(nhom, ignore_index=True)[["theo", "nhom", "so_vi_pham", "n_nhom", "ty_le_pt"]]
    tk.to_csv(b / "AL4_thong_ke_K4.csv", index=False, encoding="utf-8")
    _ghi_md(tk, b / "AL4_thong_ke_K4.md", "AL4. Cặp vi phạm K4 theo nhóm",
            f"{ten_mau}, lịch {LICH_CHINH}, {len(v)} cặp vi phạm / {n} truy vấn có hành trình. ty_le_pt: % trong nhóm "
            "(mẫu số: truy vấn có hành trình của nhóm).")

    # theo ngày (khám phá)
    tn = []
    for ngay in NAM_LOAI_NGAY:
        f2 = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay))
        v2 = vi_pham(f2, h)
        tn.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá", "n": len(f2),
                   "so_vi_pham": len(v2), "ty_le_pt": round(100 * len(v2) / len(f2), 1),
                   "can_tren_9833_pt": round(100 * cp_tren(len(v2), len(f2), ALPHA_MOT), 1),
                   "vi_pham_dK_1_va_chenh_1_bac": int(((v2["dK"] == 1) & (v2["chenh_bac"] == 1)).sum())})
    tn = pd.DataFrame(tn)
    tn.to_csv(b / "AL4_theo_ngay.csv", index=False, encoding="utf-8")
    _ghi_md(tn, b / "AL4_theo_ngay.md", "AL4. Vi phạm K4 theo ngày (phân tích khám phá)",
            f"{ten_mau}, đủ 5 lịch, cùng định nghĩa chốt. can_tren_9833_pt: cận trên Clopper–Pearson một phía 98,33% như F1 "
            "(chỉ để so, không kiểm định trên bốn lịch khám phá).")

    # nguyên nhân: biên cần có
    k_toi_da = max(k for k in range(n + 1) if cp_tren(k, n, ALPHA_MOT) < 0.05) if cp_tren(0, n, ALPHA_MOT) < 0.05 else -1
    k4_s1 = nd["chi_so_tren_S1"]["k4"]
    n_s1 = nd["chi_so_tren_S1"]["n"]
    tron = int(((v["dK"] == 1) & (v["chenh_bac"] == 1)).sum())
    nguyen_nhan = pd.DataFrame([
        ("Số cặp vi phạm K4 trên S2 (lịch chính)", f"{len(v)}/{n} = {100 * len(v) / n:.1f}%"),
        ("Cận trên 98,33% trên S2", f"{100 * cp_tren(len(v), n, ALPHA_MOT):.1f}%"),
        ("k4 trên S1 (ước lượng điểm dùng ở quy tắc chọn, ngưỡng ≤ 5%)", f"{100 * k4_s1:.1f}% (n = {n_s1})"),
        ("Cận trên 98,33% nếu áp tiêu chí kiểm định cho S1", f"{100 * cp_tren(round(k4_s1 * n_s1), n_s1, ALPHA_MOT):.1f}%"),
        ("Số cặp tối đa để cận trên 98,33% < 5% với n của S2", f"{k_toi_da} (ước lượng điểm ≤ {100 * k_toi_da / n:.2f}%)"),
        ("Cặp vi phạm có ΔK = 1 và W_A, W_B ở hai bậc liền nhau", f"{tron}/{len(v)}"),
        ("Cặp vi phạm mà B có hai chặng liền nhau cùng mã tuyến", f"{int(v['B_hai_chang_cung_tuyen'].sum())}/{len(v)}"),
    ], columns=["chi_so", "gia_tri"])
    nguyen_nhan.to_csv(b / "AL4_nguyen_nhan_K4.csv", index=False, encoding="utf-8")
    _ghi_md(nguyen_nhan, b / "AL4_nguyen_nhan_K4.md", "AL4. Vì sao K4 không đạt",
            "Quy tắc chọn định nghĩa trên S1 so ước lượng điểm k4 ≤ 5%, không có biên so với tiêu chí kiểm định trên S2 (cận trên "
            "một phía 98,33% < 5%). Định nghĩa được chọn có k4 = "
            f"{100 * k4_s1:.1f}% trên S1, sát ngưỡng; với cỡ mẫu này, muốn đạt tiêu chí kiểm định thì ước lượng điểm phải không quá "
            f"khoảng {100 * k_toi_da / n:.1f}%. Cơ chế: B1 xếp theo bậc đi bộ ⌊W/h⌋ trước số lần chuyển, nên khi W_A và W_B nằm hai "
            f"bên một ranh giới bậc (h = {h:g} m), B nhận thêm một lần chuyển để bớt chỉ vài chục mét; {tron}/{len(v)} cặp vi phạm "
            "thuộc đúng dạng này. Không đổi định nghĩa, không chạy lại (quy tắc 3); kết quả báo đúng như ra.")

    # 10 cặp W_A − W_B lớn nhất, 10 truy vấn chậm nhất
    lon = fab.assign(W_A_tru_W_B=fab["W_A"] - fab["W_B"], tuyen_A=fab["cac_chang_A"].map(tuyen),
                     tuyen_B=fab["cac_chang_B"].map(tuyen))
    lon = lon.sort_values(["W_A_tru_W_B", "ma_truy_van"], ascending=[False, True], kind="mergesort").head(10)
    lon = lon[["ma_truy_van", "tang", "cua_so", "tuyen_A", "K_A", "W_A", "T_A", "tuyen_B", "K_B", "W_B", "T_B", "W_A_tru_W_B"]]
    lon.to_csv(b / "AL4_W_lon_nhat.csv", index=False, encoding="utf-8")
    _ghi_md(lon, b / "AL4_W_lon_nhat.md", "AL4. 10 cặp W_A − W_B lớn nhất", f"{ten_mau}, lịch {LICH_CHINH}. T giây, W mét.")
    tg = pd.read_parquet(THU_MUC / e3_fab.ten_tep("thoi_gian", ten_mau, LICH_CHINH))
    tv = pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", ten_mau, LICH_CHINH))
    cham = tg.merge(tv[["ma_truy_van", "tang", "cua_so", "co_hanh_trinh", "so_pareto", "so_vong", "so_nhan"]], on="ma_truy_van")
    cham = cham.sort_values(["ms", "ma_truy_van"], ascending=[False, True], kind="mergesort").head(10)
    cham = cham.assign(ms=cham["ms"].round(0))[["ma_truy_van", "tang", "cua_so", "co_hanh_trinh", "so_pareto", "so_vong",
                                                 "so_nhan", "ms"]]
    cham.to_csv(b / "AL4_cham_nhat.csv", index=False, encoding="utf-8")
    _ghi_md(cham, b / "AL4_cham_nhat.md", "AL4. 10 truy vấn chậm nhất (McRAPTOR đầy đủ)",
            f"{ten_mau}, lịch {LICH_CHINH}. ms đo khi chạy song song ở E3, chỉ để xếp hạng; tốc độ báo cáo lấy từ E7.")

    # dữ liệu H7.22
    tb = chon_tieu_bieu(v)
    v[v["ma_truy_van"].isin(tb)][["ma_truy_van", "tang", "cua_so", "tuyen_A", "K_A", "W_A", "T_A", "tuyen_B", "K_B", "W_B",
                                  "T_B", "W_A_tru_W_B", "cac_chang_A", "cac_chang_B"]].to_csv(
        OUTPUTS / "hinh" / "H7_22.csv", index=False, encoding="utf-8")

    ghi_so_lieu({"AL4_K4_so_vi_pham": len(v), "AL4_K4_k_toi_da_dat": int(k_toi_da),
                 "AL4_K4_ty_le_toi_da_dat_pt": round(100 * k_toi_da / n, 2), "AL4_K4_dK1_chenh_1_bac": tron,
                 "AL4_K4_W_bot_trung_vi_m": float(v["W_A_tru_W_B"].median()),
                 "AL4_K4_B_hai_chang_cung_tuyen": int(v["B_hai_chang_cung_tuyen"].sum()),
                 "AL4_K4_T_B_tru_T_A_tren_10_phut": int((v["T_B_tru_T_A"] > 600).sum()),
                 **{f"AL4_K4_theo_ngay_{r.loai_ngay}_so_vi_pham": int(r.so_vi_pham) for r in tn.itertuples()}})
    with pd.option_context("display.width", 250, "display.max_colwidth", 40):
        print(tk.to_string(index=False)); print(tn.to_string(index=False)); print(nguyen_nhan.to_string(index=False))
        print("Tiêu biểu:", tb)
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S2") else 1)
