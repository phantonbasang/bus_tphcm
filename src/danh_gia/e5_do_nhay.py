"""E5: độ nhạy (giao thức, thuc_nghiem.E5): 12 cấu hình + gốc trên mẫu do_nhay (300 truy vấn S2, thứ tự rút ghi trước E3).

Mỗi cấu hình: McRAPTOR đầy đủ với tham số mô hình đổi (v, r, đệm, đường thẳng, tắt quay đầu) hoặc dùng lại tập Pareto của cấu
hình gốc rồi chọn F, A, B với định nghĩa đổi (sàn). Báo K1, K2, K4 (ước lượng + KTC 95%) → H7.13. Lịch chính theo giao thức;
bốn lịch còn lại cùng bảng (khám phá). Chỉ cần giá trị T, K, W nên không tìm hành trình đại diện.
Cấu hình 11 (khoảng cách đường thẳng): dựng lại bảng đi bộ của lịch từ khoảng cách đường thẳng (≤ 800 m, mét nguyên) thay
quãng đường phố. Cấu hình 12: K1, K2, K4 phải bằng gốc (phép kiểm 17).
Chạy: python -s -m src.danh_gia.e5_do_nhay --uoc-luong | (không) | --lan2
"""
from __future__ import annotations

import dataclasses
import sys
import time
from multiprocessing import Pool
from os import cpu_count
from pathlib import Path

import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich
from src.danh_gia.f1_kiem_dinh import can_duoi_trung_vi, cp_duoi, cp_tren
from src.dinh_tuyen.chon import chon_phuong_an
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.mau.mau_phu import lay_mau_tu_S2
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import GOC, OUTPUTS, ghi_bang_bam, ghi_so_lieu

CAU_HINH = [  # (số, mô tả, tham số mô hình, sàn giây hoặc None = như định nghĩa chốt, dùng đường thẳng)
    (0, "Gốc", {}, None, False), (1, "v = 1,0 m/s", {"toc_do_di_bo": 1.0}, None, False),
    (2, "v = 1,2 m/s", {"toc_do_di_bo": 1.2}, None, False), (3, "r = 300 m", {"ban_kinh_di_bo": 300.0}, None, False),
    (4, "r = 800 m", {"ban_kinh_di_bo": 800.0}, None, False), (5, "Đệm 60 s", {"dem_len_xe": 60}, None, False),
    (6, "Đệm 180 s", {"dem_len_xe": 180}, None, False), (7, "Đệm 300 s", {"dem_len_xe": 300}, None, False),
    (8, "Sàn 0", {}, 0, False), (9, "Sàn 10 phút", {}, 600, False), (10, "Sàn 20 phút", {}, 1200, False),
    (11, "Khoảng cách đường thẳng thay đường phố", {}, None, True), (12, "Tắt quy tắc quay đầu", {"quay_dau": "tat"}, None, False),
]
CAN_CHAY = [c for c in CAU_HINH if c[3] is None]       # cấu hình sàn dùng lại tập Pareto của gốc
_LICH_THANG: dict = {}


def mau_do_nhay() -> pd.DataFrame:
    """300 truy vấn do_nhay: lấy theo thứ tự đã ghi trong các truy vấn S2 có hành trình ở lịch chính."""
    tv = pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", "S2", LICH_CHINH))
    ma = lay_mau_tu_S2("do_nhay", set(tv.loc[tv["co_hanh_trinh"], "ma_truy_van"]))
    s2 = pd.read_csv(THU_MUC_MAU / "truy_van_S2.csv").set_index("ma_truy_van")
    return s2.loc[ma].reset_index()


def lich_duong_thang(ngay: str):
    """Lịch của ngày với bảng đi bộ thay bằng khoảng cách đường thẳng (≤ 800 m, làm tròn mét)."""
    if ngay not in _LICH_THANG:
        lich, _ = _lich(ngay)
        d = pd.read_parquet(GOC / "data" / "processed" / "di_bo_giua_tram_duong_pho.parquet")
        chi_so = {str(m): i for i, m in enumerate(lich.ma_tram)}
        a = d["tram_1"].astype(str).map(chi_so); b = d["tram_2"].astype(str).map(chi_so)
        met = np.rint(d["khoang_cach_thang_m"].to_numpy(float))
        giu = a.notna() & b.notna() & (met <= 800)
        a, b, met = a[giu].astype(int).to_numpy(), b[giu].astype(int).to_numpy(), met[giu.to_numpy()]
        u = np.concatenate([a, b]); v = np.concatenate([b, a]); m = np.concatenate([met, met])
        t = np.lexsort((v, m, u)); u, v, m = u[t], v[t], m[t]
        dau = np.searchsorted(u, np.arange(lich.so_tram + 1))
        tram = [v[dau[i]:dau[i + 1]].astype(lich.di_bo_tram[0].dtype) for i in range(lich.so_tram)]
        mm = [m[dau[i]:dau[i + 1]].astype(lich.di_bo_met[0].dtype) for i in range(lich.so_tram)]
        l2 = dataclasses.replace(lich, di_bo_tram=tram, di_bo_met=mm)
        _LICH_THANG[ngay] = (l2, BangKhoangCach(l2))
    return _LICH_THANG[ngay]


def pareto_mot(viec) -> list[dict]:
    """Tập Pareto (T, số chuyến, W) của một lô truy vấn cho một (cấu hình, ngày)."""
    so, ngay, cac_q = viec
    _, _, ts_doi, _, thang = next(c for c in CAU_HINH if c[0] == so)
    lich, kc = lich_duong_thang(ngay) if thang else _lich(ngay)
    ts = ThamSo(**ts_doi)
    ra = []
    for ma, a, b, g in cac_q:
        for t, sx, w, _ in mcraptor(lich, a, b, g, ts, kc=kc).pareto():
            ra.append({"cau_hinh": so, "ngay": ngay, "ma_truy_van": ma, "T": int(t), "K": int(sx) - 1, "W": int(round(w))})
    return ra


def chi_so(pa: pd.DataFrame, n: int, dn) -> dict:
    """K1, K2, K4 và KTC 95% trên các truy vấn có hành trình."""
    khac, chenh, k4 = 0, [], 0
    m = 0
    for _, g in pa.groupby("ma_truy_van", sort=True):
        g = g.sort_values(["K", "T", "W"], kind="mergesort")
        T, K, W = g["T"].to_numpy(), g["K"].to_numpy(), g["W"].to_numpy(float)
        c = chon_phuong_an(T, K, W, dn)
        a, b = c["A"], c["B"]
        m += 1
        if (T[a], K[a], W[a]) != (T[b], K[b], W[b]):
            khac += 1
            chenh.append(W[a] - W[b])
        k4 += bool(K[b] > K[a] and (W[a] - W[b]) / (K[b] - K[a]) < 50)
    chenh = np.array(chenh)
    return {"n": n, "co_hanh_trinh": m, "k1_pt": 100 * khac / m, "k1_duoi": 100 * cp_duoi(khac, m, 0.025),
            "k1_tren": 100 * cp_tren(khac, m, 0.025), "k2_m": float(np.median(chenh)),
            "k2_duoi": can_duoi_trung_vi(chenh, 0.025), "k2_tren": -can_duoi_trung_vi(-chenh, 0.025),
            "k4_pt": 100 * k4 / m, "k4_duoi": 100 * cp_duoi(k4, m, 0.025), "k4_tren": 100 * cp_tren(k4, m, 0.025)}


def _viec(mau: pd.DataFrame, lo: int = 25) -> list:
    q = [(r.ma_truy_van, int(r.tram_di), int(r.tram_den), int(r.gio_xuat_phat)) for r in mau.itertuples()]
    return [(c[0], ngay, q[i:i + lo]) for c in CAN_CHAY for ngay in NAM_LOAI_NGAY for i in range(0, len(q), lo)]


def uoc_luong(so: int = 10) -> None:
    mau = mau_do_nhay().head(so)
    tong = 0.0
    for c in CAN_CHAY:
        t0 = time.perf_counter()
        pareto_mot((c[0], LICH_CHINH, [(r.ma_truy_van, int(r.tram_di), int(r.tram_den), int(r.gio_xuat_phat))
                                        for r in mau.itertuples()]))
        g = (time.perf_counter() - t0) / so
        tong += g
        print(f"cấu hình {c[0]:2d} ({c[1]}): {g:.2f} s/truy vấn")
    n_tt = max(1, (cpu_count() or 2) - 1)
    print(f"Ước tính 300 truy vấn × {len(CAN_CHAY)} cấu hình cần chạy × 5 lịch trên {n_tt} tiến trình: "
          f"{tong * 300 * len(NAM_LOAI_NGAY) / n_tt / 60:.0f} phút (chỉ lịch chính: {tong * 300 / n_tt / 60:.0f} phút)")


def chay(hau_to: str = "") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    dn0, _ = e3_fab.doc_dinh_nghia()
    mau = mau_do_nhay()
    if not hau_to:
        tep_mau = THU_MUC_MAU / "truy_van_phu_do_nhay.csv"
        mau.to_csv(tep_mau, index=False, encoding="utf-8")
        ghi_bang_bam([tep_mau], ghi_chu="Mẫu do_nhay (E5), lấy từ S2 theo thứ tự ghi trước")
    viec = _viec(mau)
    t0 = time.perf_counter()
    kq = []
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        for i, r in enumerate(pool.imap(pareto_mot, viec, chunksize=1), 1):
            kq += r
            if i % 20 == 0 or i == len(viec):
                print(f"{i}/{len(viec)} lô, {time.perf_counter() - t0:.0f} s", flush=True)
    pa = pd.DataFrame(kq).sort_values(["cau_hinh", "ngay", "ma_truy_van", "K", "T", "W"], kind="mergesort").reset_index(drop=True)
    tep = THU_MUC / f"E5_pareto_do_nhay{hau_to}.parquet"
    pa.to_parquet(tep, index=False)
    dong = []
    for so, mo_ta, _, san, _ in CAU_HINH:
        dn = dn0 if san is None else dataclasses.replace(dn0, san_giay=san)
        nguon = so if san is None else 0
        for ngay in NAM_LOAI_NGAY:
            g = pa[(pa["cau_hinh"] == nguon) & (pa["ngay"] == ngay)]
            dong.append({"cau_hinh": so, "mo_ta": mo_ta, "loai_ngay": ngay,
                         "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá", **chi_so(g, len(mau), dn)})
    b = pd.DataFrame(dong)
    print(b[b["loai_ngay"] == LICH_CHINH].round(1).to_string(index=False))
    if hau_to:
        return True
    ghi_bang_bam([tep], ghi_chu="E5 tập Pareto do_nhay")
    hien = b.round(1)
    t = OUTPUTS / "bang" / "E5_do_nhay.csv"
    hien.to_csv(t, index=False, encoding="utf-8")
    hien.to_csv(OUTPUTS / "hinh" / "H7_13.csv", index=False, encoding="utf-8")
    _ghi_md(hien, t.with_suffix(".md"), "E5. Độ nhạy: K1, K2, K4 qua 13 cấu hình",
            f"Mẫu do_nhay (300 truy vấn S2, thứ tự rút ghi trước E3). Định nghĩa chốt; KTC 95% (Clopper–Pearson; trung vị: thống "
            "kê thứ tự). Lịch chính theo giao thức; bốn lịch còn lại là khám phá. Cấu hình 8–10 dùng lại tập Pareto của gốc.")
    goc = b[(b["cau_hinh"] == 0)].set_index("loai_ngay")
    q12 = b[(b["cau_hinh"] == 12)].set_index("loai_ngay")
    khop = bool(((goc[["k1_pt", "k2_m", "k4_pt"]] - q12[["k1_pt", "k2_m", "k4_pt"]]).abs() < 1e-9).all().all())
    print("Cấu hình 12 (tắt quay đầu) trùng gốc ở cả 5 lịch:", khop)
    ghi_so_lieu({f"E5_{r.cau_hinh}_{r.loai_ngay}_{c}": round(float(getattr(r, c)), 3) for r in b.itertuples()
                 for c in ["k1_pt", "k2_m", "k4_pt"]} | {"E5_cau_hinh_12_trung_goc": khop})
    return khop


def so_lan2() -> bool:
    a = pd.read_parquet(THU_MUC / "E5_pareto_do_nhay.parquet")
    b = pd.read_parquet(THU_MUC / "E5_pareto_do_nhay_lan2.parquet")
    g = a.equals(b)
    print("E5 hai lần giống hệt:", g)
    return g


if __name__ == "__main__":
    if "--uoc-luong" in sys.argv:
        uoc_luong()
        sys.exit(0)
    if "--lan2" in sys.argv:
        sys.exit(0 if chay("_lan2") and so_lan2() else 1)
    sys.exit(0 if chay() else 1)
