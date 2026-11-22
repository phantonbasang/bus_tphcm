"""E1: McRAPTOR đầy đủ trên một mẫu, lưu tập Pareto (giao thức, mục thuc_nghiem.E1).

- Lịch chính LICH_CHINH (thứ Tư, giao thức): outputs/thuc_nghiem/E1_pareto_<mẫu>.parquet, dùng cho E2.
  Bốn lịch còn lại (phân tích khám phá, không dùng để chọn định nghĩa): E1_pareto_<mẫu>_<loại ngày>.parquet.
- Mỗi dòng là một phần tử của tập Pareto: mã truy vấn, T (giây, gồm chờ ở trạm đầu), K (số lần chuyển = số chuyến − 1),
  số chuyến, W (mét nguyên), thời gian trên xe, đi bộ, chờ (giây; chờ = T − trên xe − đi bộ, gồm chờ ở trạm đầu và
  khi chuyển), số vòng của truy vấn, danh sách chặng (JSON: route_id, mã trạm lên/xuống, giờ).
- Bảng truy vấn E1_truy_van_<mẫu>[_<ngày>].parquet: mọi truy vấn, kể cả không có hành trình (mẫu số, sơ đồ luồng H7.1).
- Thời gian chạy (ms) ghi riêng ở E1_thoi_gian_<mẫu>[_<ngày>].parquet vì số đo không lặp lại được (quy tắc 10 so các tệp khác).
- Chạy song song theo lô 50 truy vấn × lịch (số tiến trình = số nhân − 1); lô lưu ở outputs/thuc_nghiem/_tam/, chạy lại thì
  bỏ qua lô đã xong. Tự kiểm: T, số chuyến, W tính lại từ chặng (mo_hinh.tinh_tieu_chi) và hành trình đi được theo lịch
  (mo_hinh.kiem_hanh_trinh); số vòng < chốt an toàn.
- Hành trình đại diện cho một giá trị (T, K, W) là hành trình McRAPTOR tìm thấy trước (tất định). Chỉ ảnh hưởng danh sách
  chặng, không ảnh hưởng T, K, W.

Chạy:  python -s -m src.danh_gia.e1_pareto S1 --uoc-luong   (20 truy vấn: đo thời gian, so song song với tuần tự)
       python -s -m src.danh_gia.e1_pareto S1                (chạy đủ 5 lịch; log outputs/log/E1_S1.txt nếu chuyển hướng)
       python -s -m src.danh_gia.e1_pareto S1 --lan2         (quy tắc 10: chạy lại vào thư mục riêng và so)
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from os import cpu_count

import numpy as np
import pandas as pd

from src.dinh_tuyen.can_duoi import can_duoi_toi_dich
from src.dinh_tuyen.dai_dien import dai_dien, khoa_tuyen
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import SO_VONG_CHOT_AN_TOAN, BangKhoangCach, ThamSo, kiem_hanh_trinh, tinh_tieu_chi
from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, NAM_LOAI_NGAY, LichChay
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_bang_bam, ghi_so_lieu

THU_MUC = OUTPUTS / "thuc_nghiem"
KICH_LO = 50
_LICH: dict = {}


def _lich(ngay: str):
    if ngay not in _LICH:
        lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
        _LICH[ngay] = (lich, BangKhoangCach(lich))
    return _LICH[ngay]


def doc_mau(ten_mau: str) -> pd.DataFrame:
    return pd.read_csv(THU_MUC_MAU / f"truy_van_{ten_mau}.csv")


def ten_tep(loai: str, ten_mau: str, ngay: str, hau_to: str = "") -> str:
    """Tên tệp đầu ra; lịch chính không có hậu tố ngày (giao thức: E1_pareto_S1.parquet)."""
    return f"E1_{loai}_{ten_mau}{'' if ngay == LICH_CHINH else '_' + ngay}{hau_to}.parquet"


def _chang_json(lich, cac_chang: list) -> str:
    """Danh sách chặng dạng JSON, kèm route_id và mã trạm để đọc được ngoài chương trình."""
    ra = []
    for c in cac_chang:
        if c["loai"] == "xe":
            r = c["tuyen"]
            ra.append({"loai": "xe", "tuyen": int(r), "route_id": str(lich.tuyen_route_id[r]), "chuyen": int(c["chuyen"]),
                       "tram_len": str(lich.ma_tram[lich.tuyen_tram[r][c["vi_tri_len"]]]),
                       "tram_xuong": str(lich.ma_tram[lich.tuyen_tram[r][c["vi_tri_xuong"]]]),
                       "vi_tri_len": int(c["vi_tri_len"]), "vi_tri_xuong": int(c["vi_tri_xuong"]),
                       "gio_len": int(c["gio_len"]), "gio_xuong": int(c["gio_xuong"])})
        else:
            ra.append({"loai": "bo", "tu": str(lich.ma_tram[c["tu"]]), "den": str(lich.ma_tram[c["den"]]),
                       "gio_bat_dau": int(c["gio_bat_dau"]), "gio_ket_thuc": int(c["gio_ket_thuc"])})
    return json.dumps(ra, ensure_ascii=False)


def mot_truy_van(lich, kc, q, ngay: str, quy_tac_hoa: bool = False) -> tuple[list[dict], dict, float]:
    """McRAPTOR đầy đủ cho một truy vấn: (các dòng Pareto, dòng truy vấn, ms).

    quy_tac_hoa: hành trình đại diện của mỗi giá trị lấy theo quy tắc hòa của giao thức (dai_dien.py: dãy mã tuyến nhỏ
    nhất trong các hành trình cùng T, K, W); vượt ngân sách tìm thì giữ hành trình của McRAPTOR và ghi cờ. ms chỉ đo McRAPTOR.
    """
    a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
    t0 = time.perf_counter()
    kq = mcraptor(lich, a, b, g, ThamSo(), kc=kc)
    ms = (time.perf_counter() - t0) * 1000
    cd = can_duoi_toi_dich(lich, b, ThamSo()) if quy_tac_hoa else None
    dong, loi = [], 0
    for t, so_xe, w, ma in kq.pareto():
        cac_chang = kq.hanh_trinh(ma)
        nguon = "mcraptor"
        if quy_tac_hoa:
            dd = dai_dien(lich, kc, a, b, g, int(t), int(so_xe), int(round(w)), ThamSo(), cd)
            if dd is None:
                nguon = "mcraptor_vuot_ngan_sach"
            else:
                nguon = "quy_tac_hoa" if khoa_tuyen(lich, dd) == khoa_tuyen(lich, cac_chang) else "quy_tac_hoa_doi"
                cac_chang = dd
        xe = sum(c["gio_xuong"] - c["gio_len"] for c in cac_chang if c["loai"] == "xe")
        bo = sum(c["gio_ket_thuc"] - c["gio_bat_dau"] for c in cac_chang if c["loai"] == "bo")
        t2, s2, w2 = tinh_tieu_chi(lich, cac_chang, g)
        loi += int((t2, s2, w2) != (int(t), int(so_xe), float(w)))
        loi += int(bool(kiem_hanh_trinh(lich, cac_chang, a, g, b, g + int(t), ThamSo())))
        dong.append({"ngay": ngay, "ma_truy_van": q.ma_truy_van, "T": int(t), "K": int(so_xe) - 1, "so_chuyen": int(so_xe),
                     "W": int(round(w)), "giay_tren_xe": int(xe), "giay_di_bo": int(bo), "giay_cho": int(t - xe - bo),
                     "cac_chang": _chang_json(lich, cac_chang),
                     **({"khoa_tuyen": "|".join(khoa_tuyen(lich, cac_chang)), "nguon_dai_dien": nguon} if quy_tac_hoa else {})})
    tv = {"ngay": ngay, "ma_truy_van": q.ma_truy_van, "tang": q.tang, "cua_so": q.cua_so, "co_hanh_trinh": bool(dong),
          "so_pareto": len(dong), "so_vong": int(kq.so_vong), "so_nhan": int(kq.so_nhan), "so_loi_tu_kiem": loi}
    return dong, tv, ms


def chay_lo(viec: tuple) -> int:
    """Một lô 50 truy vấn trên một lịch; ghi ba tệp tạm. Bỏ qua nếu lô đã xong.
    viec = (ngày, mẫu, thư mục, đầu lô[, quy_tac_hoa])."""
    from pathlib import Path
    ngay, ten_mau, thu_muc, dau = viec[:4]
    quy_tac_hoa = len(viec) > 4 and bool(viec[4])
    tm = Path(thu_muc) / ngay
    tm.mkdir(parents=True, exist_ok=True)
    tep = tm / f"lo_{dau // KICH_LO:03d}_pareto.parquet"
    if tep.exists():
        return 0
    lich, kc = _lich(ngay)
    pa, tv, ms = [], [], []
    for q in doc_mau(ten_mau).iloc[dau:dau + KICH_LO].itertuples():
        d, t, m = mot_truy_van(lich, kc, q, ngay, quy_tac_hoa)
        pa += d
        tv.append(t)
        ms.append({"ngay": ngay, "ma_truy_van": q.ma_truy_van, "ms": m})
    pd.DataFrame(tv).to_parquet(tm / f"lo_{dau // KICH_LO:03d}_truy_van.parquet", index=False)
    pd.DataFrame(ms).to_parquet(tm / f"lo_{dau // KICH_LO:03d}_ms.parquet", index=False)
    pd.DataFrame(pa).to_parquet(tep, index=False)     # ghi sau cùng: có tệp này nghĩa là lô đã xong trọn
    return len(tv)


def uoc_luong(ten_mau: str, so: int = 20, quy_tac_hoa: bool = False) -> pd.DataFrame:
    """Chạy thử `so` truy vấn đầu trên mỗi lịch: tuần tự (đo thời gian) và song song; hai cách phải ra giống hệt."""
    mau = doc_mau(ten_mau).head(so)
    dong = []
    for ngay in NAM_LOAI_NGAY:
        lich, kc = _lich(ngay)
        t0 = time.perf_counter()
        tuan_tu = [mot_truy_van(lich, kc, q, ngay, quy_tac_hoa)[:2] for q in mau.itertuples()]
        giay = time.perf_counter() - t0
        dong.append({"ngay": ngay, "giay_moi_truy_van": giay / so, "tuan_tu": tuan_tu})
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        song_song = pool.map(_mot_truy_van_song_song,
                             [(ngay, ten_mau, i, quy_tac_hoa) for ngay in NAM_LOAI_NGAY for i in range(so)])
    giong = [d["tuan_tu"] for d in dong] == [song_song[i * so:(i + 1) * so] for i in range(len(NAM_LOAI_NGAY))]
    n_mau, n_tt = len(doc_mau(ten_mau)), max(1, (cpu_count() or 2) - 1)
    bang = pd.DataFrame([{"ngay": d["ngay"], "giay_moi_truy_van": round(d["giay_moi_truy_van"], 3)} for d in dong])
    tong = bang["giay_moi_truy_van"].sum() * n_mau / n_tt / 60
    print(bang.to_string(index=False))
    print(f"Song song = tuần tự trên {so} truy vấn × 5 lịch: {giong}")
    print(f"Ước tính chạy đủ {n_mau} truy vấn × 5 lịch trên {n_tt} tiến trình: khoảng {tong:.0f} phút "
          f"(lịch chính riêng: {bang.set_index('ngay').loc[LICH_CHINH, 'giay_moi_truy_van'] * n_mau / n_tt / 60:.0f} phút)")
    if not giong:
        raise RuntimeError("Chạy song song khác chạy tuần tự: dừng, tìm nguyên nhân")
    return bang


def _mot_truy_van_song_song(viec):
    ngay, ten_mau, i, quy_tac_hoa = viec
    lich, kc = _lich(ngay)
    return mot_truy_van(lich, kc, next(doc_mau(ten_mau).iloc[i:i + 1].itertuples()), ngay, quy_tac_hoa)[:2]


def gop(ten_mau: str, thu_muc, hau_to: str = "", ten=None, nhan: str = "E1") -> dict:
    """Gộp các lô thành tệp đầu ra theo từng lịch; trả về số liệu tóm tắt theo lịch. ten: hàm đặt tên tệp (mặc định ten_tep)."""
    ten = ten or ten_tep
    THU_MUC.mkdir(parents=True, exist_ok=True)
    tom = {}
    for ngay in NAM_LOAI_NGAY:
        tm = thu_muc / ngay
        pa = pd.concat([pd.read_parquet(t) for t in sorted(tm.glob("lo_*_pareto.parquet"))], ignore_index=True)
        tv = pd.concat([pd.read_parquet(t) for t in sorted(tm.glob("lo_*_truy_van.parquet"))], ignore_index=True)
        ms = pd.concat([pd.read_parquet(t) for t in sorted(tm.glob("lo_*_ms.parquet"))], ignore_index=True)
        pa = pa.sort_values(["ma_truy_van", "K", "T", "W"], kind="mergesort").reset_index(drop=True)
        tv = tv.sort_values("ma_truy_van", kind="mergesort").reset_index(drop=True)
        cac_tep = []
        for loai, df in [("pareto", pa), ("truy_van", tv)]:
            tep = THU_MUC / ten(loai, ten_mau, ngay, hau_to)
            df.to_parquet(tep, index=False)
            cac_tep.append(tep)
        ms.to_parquet(THU_MUC / ten("thoi_gian", ten_mau, ngay, hau_to), index=False)
        if not hau_to:
            ghi_bang_bam(cac_tep, ghi_chu=f"{nhan} {ten_mau} {ngay}")
        tom[ngay] = {"so_truy_van": len(tv), "co_hanh_trinh": int(tv["co_hanh_trinh"].sum()), "so_dong_pareto": len(pa),
                     "pareto_trung_vi": float(tv.loc[tv["co_hanh_trinh"], "so_pareto"].median()),
                     "pareto_lon_nhat": int(tv["so_pareto"].max()), "so_vong_lon_nhat": int(tv["so_vong"].max()),
                     "so_vong_p99": float(np.percentile(tv["so_vong"], 99)), "K_lon_nhat": int(pa["K"].max()),
                     "so_loi_tu_kiem": int(tv["so_loi_tu_kiem"].sum()),
                     "ms_trung_vi_song_song": round(float(ms["ms"].median()), 1)}
    return tom


def chay(ten_mau: str = "S1", hau_to: str = "") -> bool:
    """Chạy E1 đủ 5 lịch; ghi đầu ra, bảng tóm tắt outputs/bang/E1_tom_tat_<mẫu>. True nếu tự kiểm đạt."""
    thu_muc = THU_MUC / "_tam" / f"E1_{ten_mau}{hau_to}"
    n = len(doc_mau(ten_mau))
    viec = [(ngay, ten_mau, str(thu_muc), dau) for ngay in NAM_LOAI_NGAY for dau in range(0, n, KICH_LO)]
    t0 = time.perf_counter()
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        for i, _ in enumerate(pool.imap(chay_lo, viec, chunksize=1), 1):
            if i % 10 == 0 or i == len(viec):
                print(f"{i}/{len(viec)} lô, {time.perf_counter() - t0:.0f} s", flush=True)
    return ghi_tom_tat(ten_mau, gop(ten_mau, thu_muc, hau_to), hau_to)


def ghi_tom_tat(ten_mau: str, tom: dict, hau_to: str = "") -> bool:
    """Bảng tóm tắt E1 theo lịch; với lần chính ghi outputs/bang/E1_tom_tat_<mẫu> và so_lieu. True nếu tự kiểm đạt."""
    from src.du_lieu.lam_sach import _ghi_md
    bang = pd.DataFrame([{"loai_ngay": k, "vai_tro": "chính (giao thức)" if k == LICH_CHINH else "khám phá", **v}
                         for k, v in tom.items()])
    dat = bool((bang["so_loi_tu_kiem"] == 0).all() and (bang["so_vong_lon_nhat"] < SO_VONG_CHOT_AN_TOAN).all())
    print(bang.to_string(index=False))
    print("E1", ten_mau, hau_to or "", ":", "ĐẠT" if dat else "KHÔNG ĐẠT", "(tự kiểm T/K/W từ chặng, hành trình đi được, số vòng)")
    if hau_to:
        return dat
    tep = OUTPUTS / "bang" / f"E1_tom_tat_{ten_mau}.csv"
    bang.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(bang, tep.with_suffix(".md"), f"E1. McRAPTOR đầy đủ trên {ten_mau}, 5 lịch",
            f"Lịch chính {LICH_CHINH} theo giao thức (dùng cho E2); bốn lịch còn lại là phân tích khám phá. "
            "so_loi_tu_kiem: số phần tử Pareto có T, số chuyến, W tính lại từ chặng khác kết quả, hoặc không đi được theo lịch. "
            "ms_trung_vi_song_song: thời gian mỗi truy vấn khi chạy song song kèm tự kiểm, chỉ để theo dõi; "
            "tốc độ báo cáo lấy từ E7 (chạy tuần tự).")
    ghi_so_lieu({f"E1_{ten_mau}_{k}_{c}": v for k, d in tom.items() for c, v in d.items() if c != "ms_trung_vi_song_song"})
    return dat


def so_lan2(ten_mau: str = "S1") -> bool:
    """Quy tắc 10: so tệp pareto và truy_van của lần chính với lần _lan2 (nội dung đã sắp xếp)."""
    giong = True
    for ngay in NAM_LOAI_NGAY:
        for loai in ["pareto", "truy_van"]:
            a = pd.read_parquet(THU_MUC / ten_tep(loai, ten_mau, ngay))
            b = pd.read_parquet(THU_MUC / ten_tep(loai, ten_mau, ngay, "_lan2"))
            g = a.equals(b)
            giong &= g
            print(f"{ngay} {loai}: {'giống hệt' if g else 'KHÁC'}")
    print("E1 hai lần giống hệt:", giong)
    return giong


if __name__ == "__main__":
    mau = sys.argv[1] if len(sys.argv) > 1 else "S1"
    if "--uoc-luong" in sys.argv:
        uoc_luong(mau)
        sys.exit(0)
    if "--lan2" in sys.argv:
        ok = chay(mau, "_lan2") and so_lan2(mau)
        sys.exit(0 if ok else 1)
    sys.exit(0 if chay(mau) else 1)
