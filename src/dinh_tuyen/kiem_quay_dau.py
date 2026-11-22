"""Phép kiểm 17, phép đếm lần chuyển bị bỏ (mục 12.4) và phép đo số vòng (mục 12.2) trên mẫu M0 hoặc S1.

1. Phép kiểm 17, cho đủ 5 lịch (T2, T4, T6, T7, CN): mỗi truy vấn chạy McRAPTOR khi tắt và khi bật quy tắc quay đầu
   (bản chốt, sáu điều kiện); tập giá trị Pareto (T, K, W) phải bằng nhau tuyệt đối. Năm lịch chạy song song,
   mỗi lịch một tiến trình; kết quả lưu theo lô 50 truy vấn, chạy lại thì bỏ qua lô đã xong.
2. Đếm lần chuyển bị bỏ trên từng lịch: theo quy tắc Witt nguyên bản (p = q) và theo quy tắc U-turn mở rộng.
3. Đo số vòng (100 truy vấn đầu trên mỗi lịch trong 5 lịch, tuần tự một tiến trình, sau khi phần song song xong):
   chạy đến khi hội tụ và giới hạn cố định 30 vòng, mỗi cấu hình 3 lần xen kẽ, lấy trung vị.
Bảng: M0 ghi outputs/bang/C17_phep_kiem_17, C12_so_vong, C_quay_dau_dem; mẫu khác thêm hậu tố _<mẫu> (ví dụ _S1),
để báo cả hai lần (đặc tả mục 3.6).
Chạy: python -m src.dinh_tuyen.kiem_quay_dau M0 | S1 [hậu tố lần chạy]
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo
from src.dinh_tuyen.quay_dau import dem_lan_chuyen_bi_bo
from src.du_lieu.lich_ngay import DATA_PROCESSED, NAM_LOAI_NGAY, LichChay
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_so_lieu

KICH_LO = 50
SO_TRUY_VAN_DO = 100


def _gia_tri(kq) -> str:
    """Tập giá trị Pareto (T, K, W làm tròn 3 chữ số) dạng chuỗi JSON đã sắp xếp."""
    return json.dumps(sorted((int(t), int(k), round(float(w), 3)) for t, k, w, _ in kq.pareto()))


def _doc_mau(ten_mau: str) -> pd.DataFrame:
    return pd.read_csv(THU_MUC_MAU / f"truy_van_{ten_mau}.csv")


_LICH: dict = {}


def _lich(ngay: str):
    """Lịch và bảng khoảng cách của một loại ngày (nhớ trong tiến trình)."""
    if ngay not in _LICH:
        lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
        _LICH[ngay] = (lich, BangKhoangCach(lich))
    return _LICH[ngay]


def kiem_mot_lo(viec: tuple[str, str, str, int]) -> pd.DataFrame:
    """Phép kiểm 17 trên một lô 50 truy vấn của một lịch. viec = (loại ngày, tên mẫu, thư mục lô, vị trí đầu lô).
    Lô đã có tệp thì đọc lại (chạy tiếp được sau khi bị ngắt)."""
    from pathlib import Path
    ngay, ten_mau, thu_muc, dau = viec
    thu_muc = Path(thu_muc) / ngay
    thu_muc.mkdir(parents=True, exist_ok=True)
    tep = thu_muc / f"lo_{dau // KICH_LO:03d}.parquet"
    if tep.exists():
        return pd.read_parquet(tep)
    lich, kc = _lich(ngay)
    dong = []
    for q in _doc_mau(ten_mau).iloc[dau:dau + KICH_LO].itertuples():
        a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
        tat = mcraptor(lich, a, b, g, ThamSo(quay_dau="tat"), kc=kc)
        bat = mcraptor(lich, a, b, g, ThamSo(), kc=kc)
        dong.append({"ngay": ngay, "ma_truy_van": q.ma_truy_van, "tang": q.tang, "cua_so": q.cua_so,
                     "pareto_tat": _gia_tri(tat), "pareto_bat": _gia_tri(bat),
                     "so_vong_tat": tat.so_vong, "so_vong_bat": bat.so_vong,
                     "so_lan_han_che": bat.so_lan_han_che_quay_dau})
    lo = pd.DataFrame(dong)
    lo.to_parquet(tep, index=False)
    return lo


def dem_mot_lich(ngay: str) -> dict:
    """Đếm lần chuyển bị bỏ trên một lịch (quy tắc Witt nguyên bản và quy tắc U-turn mở rộng)."""
    dem = dem_lan_chuyen_bi_bo(_lich(ngay)[0], ThamSo()).set_index("chi_so")["so_luong"]
    return {"ngay": ngay, "tong_lan_chuyen": int(dem.iloc[0]), "bo_witt": int(dem.iloc[1]), "bo_mo_rong": int(dem.iloc[2])}


def truy_van_khac_tren_lich(ngay: str) -> list[str]:
    """Phép kiểm 17 cho pytest: các truy vấn (S1 nếu có, nếu không M0) mà Pareto khi bật quy tắc khác khi tắt."""
    tep = THU_MUC_MAU / "truy_van_S1.csv"
    mau = pd.read_csv(tep if tep.exists() else THU_MUC_MAU / "truy_van_M0.csv")
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
    kc = BangKhoangCach(lich)
    khac = []
    for q in mau.itertuples():
        a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
        if mcraptor(lich, a, b, g, ThamSo(quay_dau="tat"), kc=kc).gia_tri() != mcraptor(lich, a, b, g, ThamSo(), kc=kc).gia_tri():
            khac.append(q.ma_truy_van)
    return khac


def do_so_vong(ten_mau: str) -> pd.DataFrame:
    """Đo thời gian chạy đến khi hội tụ và giới hạn 30 vòng trên 5 lịch (tuần tự)."""
    return pd.concat([_do_so_vong_mot_lich(ten_mau, ngay) for ngay in NAM_LOAI_NGAY], ignore_index=True)


def _do_so_vong_mot_lich(ten_mau: str, ngay: str) -> pd.DataFrame:
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
    kc = BangKhoangCach(lich)
    ts = ThamSo()
    dong = []
    for q in _doc_mau(ten_mau).head(SO_TRUY_VAN_DO).itertuples():
        a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
        do = {"hoi_tu": [], "30": []}
        pa = {}
        for _ in range(3):
            for nhan, sv in (("hoi_tu", None), ("30", 30)):
                t0 = time.perf_counter()
                kq = mcraptor(lich, a, b, g, ts, so_vong_toi_da=sv, kc=kc)
                do[nhan].append((time.perf_counter() - t0) * 1000)
                pa[nhan] = _gia_tri(kq)
        dong.append({"ngay": ngay, "ma_truy_van": q.ma_truy_van, "ms_hoi_tu": float(np.median(do["hoi_tu"])),
                     "ms_30": float(np.median(do["30"])), "giong_nhau": pa["hoi_tu"] == pa["30"]})
    return pd.DataFrame(dong)


def chay(ten_mau: str = "M0", nhan_lan: str = "") -> bool:
    """Phép kiểm 17 (song song theo lô × lịch, số tiến trình = số nhân − 1), phép đếm, đo số vòng (tuần tự).
    Lần chính (nhan_lan rỗng): ghi bảng outputs/bang/C17_*, C12_*, C_quay_dau_* và số liệu.
    Lần chạy lại (nhan_lan khác rỗng, quy tắc 10): chỉ tính lại phép kiểm 17, ghi parquet để so; không đo thời gian
    (số đo ms không lặp lại được) và không ghi đè bảng. True nếu phép kiểm 17 đạt ở mọi lịch."""
    from os import cpu_count

    from src.du_lieu.lam_sach import _ghi_md

    thu_muc = OUTPUTS / "log" / f"C17_lo_{ten_mau}{nhan_lan}"
    n = len(_doc_mau(ten_mau))
    viec = [(ngay, ten_mau, str(thu_muc), dau) for ngay in NAM_LOAI_NGAY for dau in range(0, n, KICH_LO)]
    t0 = time.perf_counter()
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        kq = pd.concat(pool.map(kiem_mot_lo, viec, chunksize=1), ignore_index=True)
        dem = pd.DataFrame(pool.map(dem_mot_lich, NAM_LOAI_NGAY)) if not nhan_lan else None
    print(f"Phép kiểm 17 + phép đếm, {len(viec)} lô song song: {time.perf_counter() - t0:.0f} s", flush=True)
    kq.to_parquet(OUTPUTS / "log" / f"C17_ket_qua_{ten_mau}{nhan_lan}.parquet", index=False)
    k17 = kq.assign(bang=kq["pareto_tat"] == kq["pareto_bat"], co_hanh_trinh=kq["pareto_tat"] != "[]").groupby(
        "ngay", sort=False).agg(so_truy_van=("ma_truy_van", "size"), co_hanh_trinh=("co_hanh_trinh", "sum"),
                                pareto_bat_bang_tat=("bang", "sum"), so_lan_len_xe_bi_han_che=("so_lan_han_che", "sum"),
                                so_vong_lon_nhat=("so_vong_bat", "max")).reset_index()
    k17["dat"] = k17["so_truy_van"] == k17["pareto_bat_bang_tat"]
    dat = bool(k17["dat"].all())
    if nhan_lan:
        print(k17.to_string(index=False))
        print("\nPhép kiểm 17 trên", ten_mau, f"(lần chạy lại {nhan_lan}):", "ĐẠT cả 5 lịch" if dat else "KHÔNG ĐẠT")
        return dat

    t0 = time.perf_counter()
    do = do_so_vong(ten_mau)
    print(f"Đo số vòng (tuần tự): {time.perf_counter() - t0:.0f} s", flush=True)
    do.to_parquet(OUTPUTS / "log" / f"C12_do_so_vong_{ten_mau}.parquet", index=False)
    dem["ti_le_bo_witt_%"] = (dem["bo_witt"] / dem["tong_lan_chuyen"] * 100).round(2)
    dem["ti_le_bo_mo_rong_%"] = (dem["bo_mo_rong"] / dem["tong_lan_chuyen"] * 100).round(2)
    sv = kq["so_vong_bat"]
    kmax = kq["pareto_bat"].map(lambda s: max([x[1] for x in json.loads(s)], default=-1))
    theo_ngay = do.groupby("ngay", sort=False).agg(so=("ma_truy_van", "size"), hoi_tu=("ms_hoi_tu", "median"),
                                                   gioi_han=("ms_30", "median"), giong=("giong_nhau", "sum"))
    tv = pd.DataFrame(
        [(f"{n}: số truy vấn đo / trung vị hội tụ (ms) / trung vị giới hạn 30 (ms) / tỷ lệ / Pareto giống nhau",
          f"{int(r.so)} / {r.hoi_tu:.1f} / {r.gioi_han:.1f} / {r.hoi_tu / r.gioi_han:.3f} / {int(r.giong)}")
         for n, r in theo_ngay.iterrows()] + [
        ("Số truy vấn đo thời gian (5 lịch × 100; mỗi cấu hình 3 lần xen kẽ, lấy trung vị)", len(do)),
        ("Trung vị thời gian, chạy đến khi hội tụ (ms, 5 lịch)", round(float(do["ms_hoi_tu"].median()), 1)),
        ("Trung vị thời gian, giới hạn cố định 30 vòng (ms, 5 lịch)", round(float(do["ms_30"].median()), 1)),
        ("Tỷ lệ trung vị hội tụ / giới hạn 30 (5 lịch)", round(float(do["ms_hoi_tu"].median() / do["ms_30"].median()), 3)),
        ("Tỷ lệ lớn nhất trong 5 lịch", round(float((theo_ngay["hoi_tu"] / theo_ngay["gioi_han"]).max()), 3)),
        ("Số truy vấn tập Pareto hội tụ = giới hạn 30", int(do["giong_nhau"].sum())),
        ("Số vòng thực tế: lớn nhất (5 lịch)", int(sv.max())),
        ("Số vòng thực tế: P99 (5 lịch)", float(np.percentile(sv, 99))),
        ("Số vòng thực tế: trung vị (5 lịch)", float(sv.median())),
        ("Số chuyến xe lớn nhất trong hành trình Pareto (K + 1)", int(kmax.max())),  # pareto_bat lưu số chuyến (K + 1)
    ], columns=["chi_so", "gia_tri"])

    vai_tro = "chỉ để kiểm code và đo thời gian" if ten_mau == "M0" else "chạy lại trước E1"
    ghi_chu = (f"Mẫu {ten_mau} ({kq['ma_truy_van'].nunique()} truy vấn; đặc tả mục 3.6, {vai_tro}). "
               "Quy tắc quay đầu: bản chốt sáu điều kiện (nhat_ky_thay_doi.md, 20/11/2026).")
    hau_to = "" if ten_mau == "M0" else f"_{ten_mau}"
    for ten, df, td in [("C17_phep_kiem_17", k17, "Phép kiểm 17: Pareto khi bật = khi tắt quy tắc quay đầu, 5 lịch"),
                        ("C_quay_dau_dem", dem, "Số lần chuyển bị bỏ: quy tắc Witt nguyên bản và quy tắc U-turn mở rộng"),
                        ("C12_so_vong", tv, "Số vòng: chạy đến khi hội tụ so với giới hạn cố định 30 vòng")]:
        df.to_csv(OUTPUTS / "bang" / f"{ten}{hau_to}.csv", index=False, encoding="utf-8")
        _ghi_md(df, OUTPUTS / "bang" / f"{ten}{hau_to}.md", td, ghi_chu)
    ghi_so_lieu({f"C17_{ten_mau}_dat_5_lich": bool(k17["dat"].all()),
                 **{f"C17_{ten_mau}_{r.ngay}_bang_nhau": int(r.pareto_bat_bang_tat) for r in k17.itertuples()},
                 f"C12_{ten_mau}_ti_le_trung_vi_hoi_tu_so_30": round(float(do["ms_hoi_tu"].median() / do["ms_30"].median()), 3),
                 **{f"C12_{ten_mau}_{n}_ti_le_trung_vi_hoi_tu_so_30": round(float(r.hoi_tu / r.gioi_han), 3)
                    for n, r in theo_ngay.iterrows()},
                 f"C12_{ten_mau}_so_vong_lon_nhat": int(sv.max()),
                 **{f"C_quay_dau_{r.ngay}_{c}": int(getattr(r, c)) for r in dem.itertuples()
                    for c in ["tong_lan_chuyen", "bo_witt", "bo_mo_rong"]}})
    with pd.option_context("display.width", 220, "display.max_colwidth", 80):
        for ten, df in [("Phép kiểm 17", k17), ("Đếm lần chuyển bị bỏ", dem), ("Số vòng", tv)]:
            print(f"\n{ten}:\n", df.to_string(index=False))
    print("\nPhép kiểm 17 trên", ten_mau, ":", "ĐẠT cả 5 lịch" if dat else "KHÔNG ĐẠT")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "M0", sys.argv[2] if len(sys.argv) > 2 else "") else 1)
