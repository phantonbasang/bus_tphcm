"""E9: thẩm định trên ba mẫu phụ (giao thức, mục tham_dinh.E9; cách rút theo phụ lục 01): tọa độ (200, cửa tới cửa),
vùng ven (160), liên tỉnh (200). Báo tỷ lệ có hành trình và K1 (kèm K2, K4 để mô tả), KTC 95%.

Định nghĩa F, A, B lấy từ dinh_nghia_chot.json (kiểm mã băm). Mẫu tọa độ dùng TimTuToaDo (hai trạm ảo nối bằng mạng đi bộ
OSM); hai mẫu kia dùng hàm ứng dụng tim_phuong_an giữa hai trạm (E6: trùng bản đầy đủ ở mọi truy vấn S2). Lịch chính theo
giao thức; bốn lịch còn lại cùng bảng (khám phá). Chạy song song theo (mẫu × lịch).
Chạy: python -s -m src.danh_gia.e9_tham_dinh          (lần chính)
      python -s -m src.danh_gia.e9_tham_dinh --lan2   (quy tắc 10: chạy lại và so)
"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from os import cpu_count

import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich
from src.danh_gia.f1_kiem_dinh import can_duoi_trung_vi, cp_duoi, cp_tren
from src.dinh_tuyen.mo_hinh import ThamSo
from src.dinh_tuyen.phuong_an import tim_phuong_an
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_bang_bam, ghi_so_lieu

MAU = ["toa_do", "vung_ven", "lien_tinh"]


def _dong(q, ngay: str, kq: dict | None, trang_thai: str) -> dict:
    d = {"ngay": ngay, "ma_truy_van": q.ma_truy_van, "tang": q.tang, "cua_so": q.cua_so, "trang_thai": trang_thai}
    if kq is None:
        return d
    for x in "FAB":
        d.update({f"T_{x}": int(kq[x]["T"]), f"K_{x}": int(kq[x]["S"]) - 1, f"W_{x}": int(round(kq[x]["W"]))})
    return d


def mot_viec(viec: tuple[str, str]) -> list[dict]:
    ten, ngay = viec
    dn, _ = e3_fab.doc_dinh_nghia()
    ts = ThamSo()
    lich, kc = _lich(ngay)
    mau = pd.read_csv(THU_MUC_MAU / f"truy_van_phu_{ten}.csv")
    ra = []
    if ten == "toa_do":
        from src.dinh_tuyen.diem_toi_diem import TimTuToaDo
        from src.du_lieu.mang_di_bo import TEP_MANG, MangDiBo
        tim = TimTuToaDo(lich, MangDiBo.nap(TEP_MANG))
        for q in mau.itertuples():
            kq = tim.tim(q.vi_do_di, q.kinh_do_di, q.vi_do_den, q.kinh_do_den, int(q.gio_xuat_phat), ts, dn)
            ra.append(_dong(q, ngay, kq if kq["trang_thai"] == "co_hanh_trinh" else None, kq["trang_thai"]))
    else:
        for q in mau.itertuples():
            kq = tim_phuong_an(lich, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat), ts, dn, kc=kc)
            ra.append(_dong(q, ngay, kq, "co_hanh_trinh" if kq is not None else "khong_co_hanh_trinh"))
    return ra


def tom_tat(d: pd.DataFrame) -> dict:
    n = len(d)
    co = d[d["trang_thai"] == "co_hanh_trinh"].copy()
    m = len(co)
    ra = {"n": n, "co_hanh_trinh": m, "co_hanh_trinh_pt": 100 * m / n,
          "co_ktc95": f"{100 * cp_duoi(m, n, 0.025):.1f}–{100 * cp_tren(m, n, 0.025):.1f}",
          "khong_co_tram_gan": int((d["trang_thai"] == "khong_co_tram_gan").sum())}
    if m == 0:
        return ra
    khac = (co["T_A"] != co["T_B"]) | (co["K_A"] != co["K_B"]) | (co["W_A"] != co["W_B"])
    k1 = int(khac.sum())
    chenh = (co.loc[khac, "W_A"] - co.loc[khac, "W_B"]).to_numpy(float)
    dk = co["K_B"] - co["K_A"]
    k4 = int(((dk > 0) & ((co["W_A"] - co["W_B"]) / dk.where(dk > 0, 1) < 50)).sum())
    ra.update({"k1_pt": 100 * k1 / m, "k1_ktc95": f"{100 * cp_duoi(k1, m, 0.025):.1f}–{100 * cp_tren(k1, m, 0.025):.1f}",
               "k2_trung_vi_m": float(np.median(chenh)) if len(chenh) else np.nan,
               "k2_ktc95_m": (f"{can_duoi_trung_vi(chenh, 0.025):.0f}–{-can_duoi_trung_vi(-chenh, 0.025):.0f}"
                              if len(chenh) else ""),
               "k4_pt": 100 * k4 / m})
    return ra


def chay(hau_to: str = "") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    viec = [(t, n) for t in MAU for n in NAM_LOAI_NGAY]
    with Pool(min(len(viec), max(1, (cpu_count() or 2) - 1))) as pool:
        kq = pool.map(mot_viec, viec, chunksize=1)
    tat_ca = {t: [] for t in MAU}
    for (t, _), r in zip(viec, kq):
        tat_ca[t] += r
    dong = []
    for t in MAU:
        d = pd.DataFrame(tat_ca[t]).sort_values(["ngay", "ma_truy_van"], kind="mergesort").reset_index(drop=True)
        tep = THU_MUC / f"E9_{t}{hau_to}.parquet"
        d.to_parquet(tep, index=False)
        if not hau_to:
            ghi_bang_bam([tep], ghi_chu=f"E9 {t}")
        for ngay in NAM_LOAI_NGAY:
            dong.append({"mau": t, "loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá",
                         **tom_tat(d[d["ngay"] == ngay])})
    b = pd.DataFrame(dong)
    hien = b.round({"co_hanh_trinh_pt": 1, "k1_pt": 1, "k2_trung_vi_m": 0, "k4_pt": 1})
    print(hien.to_string(index=False))
    if hau_to:
        return True
    tep = OUTPUTS / "bang" / "E9_tham_dinh.csv"
    hien.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(hien, tep.with_suffix(".md"), "E9. Thẩm định trên ba mẫu phụ: tọa độ, vùng ven, liên tỉnh",
            "Cách rút mẫu theo phụ lục 01. Định nghĩa chốt; KTC 95% (Clopper–Pearson; trung vị: thống kê thứ tự). Lịch chính theo "
            "giao thức; bốn lịch còn lại là khám phá. khong_co_tram_gan: điểm (mẫu tọa độ) không có trạm nào trong bán kính đi "
            "bộ và hai điểm cách nhau quá bán kính. K2, K4 chỉ để mô tả.")
    ghi_so_lieu({f"E9_{r.mau}_{r.loai_ngay}_{c}": round(float(getattr(r, c)), 3) for r in b.itertuples()
                 for c in ["co_hanh_trinh_pt", "k1_pt"] if pd.notna(getattr(r, c))})
    return True


def so_lan2() -> bool:
    g = True
    for t in MAU:
        x = pd.read_parquet(THU_MUC / f"E9_{t}.parquet").equals(pd.read_parquet(THU_MUC / f"E9_{t}_lan2.parquet"))
        g &= x
        print(t, "giống hệt" if x else "KHÁC")
    print("E9 hai lần giống hệt:", g)
    return g


if __name__ == "__main__":
    if "--lan2" in sys.argv:
        sys.exit(0 if chay("_lan2") and so_lan2() else 1)
    sys.exit(0 if chay() else 1)
