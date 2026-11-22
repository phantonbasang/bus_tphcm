"""E6: hàm ứng dụng (phuong_an.tim_phuong_an) trên toàn S2, đủ 5 lịch: có trùng bản đầy đủ (E3, E4) không, thời gian.

Với mỗi truy vấn: chạy hàm ứng dụng với định nghĩa chốt; so (T, số chuyến, W) của F, A, B với bảng FAB của E3/E4
(McRAPTOR đầy đủ rồi chọn); truy vấn không có hành trình phải không có ở cả hai. Thời gian ghi riêng (đo khi chạy song
song nên chỉ để tham khảo; số đo tốc độ chính thức là E7, chạy tuần tự).
Đầu ra: outputs/thuc_nghiem/E6_ket_qua_S2[_<ngày>].parquet, outputs/bang/E6_ham_ung_dung_S2.{csv,md}.

Chạy:  python -s -m src.danh_gia.e6_ham_ung_dung S2 --uoc-luong
       python -s -m src.danh_gia.e6_ham_ung_dung S2
       python -s -m src.danh_gia.e6_ham_ung_dung S2 --lan2
"""
from __future__ import annotations

import sys
import time
from multiprocessing import Pool
from os import cpu_count
from pathlib import Path

import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import KICH_LO, THU_MUC, _lich, doc_mau
from src.dinh_tuyen.mo_hinh import ThamSo
from src.dinh_tuyen.phuong_an import tim_phuong_an
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_bang_bam, ghi_so_lieu

COT_SO = ["ngay", "ma_truy_van", "co_ung_dung", "co_day_du", "khop_F", "khop_A", "khop_B", "khop", "so_lan_tim", "so_nhan"]


def mot_truy_van(lich, kc, dn, q, fab_dong, ngay: str) -> dict:
    """Hàm ứng dụng cho một truy vấn và so với bản đầy đủ (fab_dong: dòng FAB hoặc None)."""
    kq = tim_phuong_an(lich, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat), ThamSo(), dn, kc=kc)
    d = {"ngay": ngay, "ma_truy_van": q.ma_truy_van, "co_ung_dung": kq is not None, "co_day_du": fab_dong is not None}
    for x in "FAB":
        if kq is None or fab_dong is None:
            d[f"khop_{x}"] = kq is None and fab_dong is None
        else:
            d[f"khop_{x}"] = ((kq[x]["T"], kq[x]["S"] - 1, int(round(kq[x]["W"])))
                              == (int(fab_dong[f"T_{x}"]), int(fab_dong[f"K_{x}"]), int(fab_dong[f"W_{x}"])))
    d["khop"] = d["khop_F"] and d["khop_A"] and d["khop_B"]
    d["so_lan_tim"] = 0 if kq is None else int(kq["so_lieu"]["so_lan_tim"])
    d["so_nhan"] = 0 if kq is None else int(kq["so_lieu"]["so_nhan"])
    d["ms"] = 0.0 if kq is None else 1000 * kq["so_lieu"]["giay_tong"]
    return d


def chay_lo(viec) -> int:
    """Một lô 50 truy vấn trên một lịch; bỏ qua nếu đã xong."""
    ngay, ten_mau, thu_muc, dau = viec
    tm = Path(thu_muc) / ngay
    tm.mkdir(parents=True, exist_ok=True)
    tep = tm / f"lo_{dau // KICH_LO:03d}.parquet"
    if tep.exists():
        return 0
    lich, kc = _lich(ngay)
    dn, _ = e3_fab.doc_dinh_nghia()
    fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay)).set_index("ma_truy_van")
    ra = []
    for q in doc_mau(ten_mau).iloc[dau:dau + KICH_LO].itertuples():
        ra.append(mot_truy_van(lich, kc, dn, q, fab.loc[q.ma_truy_van] if q.ma_truy_van in fab.index else None, ngay))
    pd.DataFrame(ra).to_parquet(tep, index=False)
    return len(ra)


def ten_tep(ten_mau: str, ngay: str, hau_to: str = "") -> str:
    return f"E6_ket_qua_{ten_mau}{'' if ngay == LICH_CHINH else '_' + ngay}{hau_to}.parquet"


def uoc_luong(ten_mau: str, so: int = 20) -> None:
    """Chạy thử so truy vấn mỗi lịch, tuần tự; báo thời gian ước tính cho cả mẫu trên số nhân − 1 tiến trình."""
    dn, _ = e3_fab.doc_dinh_nghia()
    tong = 0.0
    for ngay in NAM_LOAI_NGAY:
        lich, kc = _lich(ngay)
        fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay)).set_index("ma_truy_van")
        t0 = time.perf_counter()
        kq = [mot_truy_van(lich, kc, dn, q, fab.loc[q.ma_truy_van] if q.ma_truy_van in fab.index else None, ngay)
              for q in doc_mau(ten_mau).head(so).itertuples()]
        g = (time.perf_counter() - t0) / so
        tong += g
        print(ngay, f"{g:.3f} s/truy vấn, khớp {sum(x['khop'] for x in kq)}/{so}")
    n_tt = max(1, (cpu_count() or 2) - 1)
    print(f"Ước tính đủ {len(doc_mau(ten_mau))} truy vấn × 5 lịch trên {n_tt} tiến trình: khoảng "
          f"{tong * len(doc_mau(ten_mau)) / n_tt / 60:.0f} phút")


def chay(ten_mau: str = "S2", hau_to: str = "") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    thu_muc = THU_MUC / "_tam" / f"E6_{ten_mau}{hau_to}"
    n = len(doc_mau(ten_mau))
    viec = [(ngay, ten_mau, str(thu_muc), dau) for ngay in NAM_LOAI_NGAY for dau in range(0, n, KICH_LO)]
    t0 = time.perf_counter()
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        for i, _ in enumerate(pool.imap(chay_lo, viec, chunksize=1), 1):
            if i % 10 == 0 or i == len(viec):
                print(f"{i}/{len(viec)} lô, {time.perf_counter() - t0:.0f} s", flush=True)
    dong = []
    for ngay in NAM_LOAI_NGAY:
        kq = pd.concat([pd.read_parquet(t) for t in sorted((thu_muc / ngay).glob("lo_*.parquet"))], ignore_index=True)
        kq = kq.sort_values("ma_truy_van", kind="mergesort").reset_index(drop=True)
        tep = THU_MUC / ten_tep(ten_mau, ngay, hau_to)
        kq.to_parquet(tep, index=False)
        if not hau_to:
            ghi_bang_bam([tep], ghi_chu=f"E6 {ten_mau} {ngay}")
        co = kq[kq["co_ung_dung"]]
        dong.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá",
                     "so_truy_van": len(kq), "co_hanh_trinh_ung_dung": int(kq["co_ung_dung"].sum()),
                     "co_hanh_trinh_day_du": int(kq["co_day_du"].sum()), "khop_ca_F_A_B": int(kq["khop"].sum()),
                     "lech": int((~kq["khop"]).sum()), "tim_lai_pt": round(100 * float((co["so_lan_tim"] > 1).mean()), 1),
                     "ms_trung_vi_song_song": round(float(co["ms"].median()), 1),
                     "ms_p90_song_song": round(float(np.percentile(co["ms"], 90)), 1)})
    bang = pd.DataFrame(dong)
    dat = bool((bang["lech"] == 0).all())
    print(bang.to_string(index=False))
    print("E6", ten_mau, hau_to, ":", "ĐẠT (trùng bản đầy đủ ở mọi truy vấn)" if dat else "KHÔNG ĐẠT")
    if hau_to:
        return dat
    tep = OUTPUTS / "bang" / f"E6_ham_ung_dung_{ten_mau}.csv"
    bang.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(bang, tep.with_suffix(".md"), f"E6. Hàm ứng dụng trên toàn {ten_mau}, 5 lịch",
            "So (T, K, W) của F, A, B với bản đầy đủ (E3, E4: McRAPTOR đầy đủ rồi chọn); khop_ca_F_A_B: cả ba trùng (hoặc cả hai "
            "không có hành trình). tim_lai_pt: % truy vấn phải nới giới hạn và tìm lại. Thời gian đo khi chạy song song, chỉ "
            "tham khảo; tốc độ báo cáo lấy từ E7.")
    ghi_so_lieu({f"E6_{ten_mau}_{r.loai_ngay}_{c}": getattr(r, c) for r in bang.itertuples()
                 for c in ["so_truy_van", "khop_ca_F_A_B", "lech", "tim_lai_pt"]})
    return dat


def so_lan2(ten_mau: str = "S2") -> bool:
    giong = True
    for ngay in NAM_LOAI_NGAY:
        a = pd.read_parquet(THU_MUC / ten_tep(ten_mau, ngay))[COT_SO]
        b = pd.read_parquet(THU_MUC / ten_tep(ten_mau, ngay, "_lan2"))[COT_SO]
        g = a.equals(b)
        giong &= g
        print(ngay, "giống hệt (trừ cột thời gian)" if g else "KHÁC")
    print("E6 hai lần giống hệt:", giong)
    return giong


if __name__ == "__main__":
    mau = sys.argv[1] if len(sys.argv) > 1 else "S2"
    if "--uoc-luong" in sys.argv:
        uoc_luong(mau)
        sys.exit(0)
    if "--lan2" in sys.argv:
        sys.exit(0 if chay(mau, "_lan2") and so_lan2(mau) else 1)
    sys.exit(0 if chay(mau) else 1)
