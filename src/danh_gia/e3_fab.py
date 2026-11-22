"""E3, E4: McRAPTOR đầy đủ trên S2 và chọn F, A, B theo định nghĩa chốt (giao thức, mục thuc_nghiem.E3, E4).

- E3 (lịch chính, thứ Tư): outputs/thuc_nghiem/E3_pareto_S2.parquet, E3_FAB_S2.parquet (kèm E3_truy_van_S2, E3_thoi_gian_S2).
- E4 (T2, T6, T7, CN; "như E3"): E4_pareto_S2_<ngày>.parquet, E4_FAB_S2_<ngày>.parquet (kèm truy_van, thoi_gian).
- Định nghĩa F, A, B đọc từ giao_thuc/dinh_nghia_chot.json; trước khi chạy kiểm mã băm của tệp này có trong
  giao_thuc/nhat_ky_chot.md (khóa trước, chạy sau). Không chỉnh gì theo kết quả S2.
- Tập Pareto: cùng hàm của E1 (mot_truy_van, chay_lo, gop), cùng tự kiểm T, số chuyến, W tính lại từ chặng.
- Bảng FAB: mỗi truy vấn có hành trình một dòng: T, K, W, giờ chờ, danh sách chặng của F, A, B; T*, cỡ P, cỡ Ω;
  A trùng B, cờ k4 (K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m), cờ B chậm gấp đôi F, W_A − W_B.
  Kiểm định K1, K2, K4 làm ở F1; bảng tóm tắt ở đây chỉ mô tả.
- Tự kiểm (phép kiểm 9): F, A, B thuộc P; A, B thuộc Ω; B thuộc tập ứng viên U.
- Hành trình đại diện của mỗi giá trị Pareto theo quy tắc hòa của giao thức (dãy mã tuyến nhỏ nhất trong các hành trình
  cùng T, K, W; src/dinh_tuyen/dai_dien.py). Bảng tóm tắt đếm số giá trị đổi hành trình so với McRAPTOR và số ca vượt
  ngân sách tìm (giữ hành trình McRAPTOR).

Chạy:  python -s -m src.danh_gia.e3_fab S2 --uoc-luong   (20 truy vấn × 5 lịch: đo thời gian, so song song với tuần tự)
       python -s -m src.danh_gia.e3_fab S2                (chạy đủ 5 lịch)
       python -s -m src.danh_gia.e3_fab S2 --lan2         (quy tắc 10: chạy lại vào thư mục riêng và so)
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from os import cpu_count

import numpy as np
import pandas as pd

from src.danh_gia.e1_pareto import KICH_LO, THU_MUC, chay_lo, doc_mau, gop, uoc_luong
from src.dinh_tuyen.chon import DinhNghia, chon_phuong_an, omega
from src.dinh_tuyen.mo_hinh import SO_VONG_CHOT_AN_TOAN
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import GOC, OUTPUTS, ghi_bang_bam, ghi_so_lieu, sha256_tep

TEP_DINH_NGHIA = GOC / "giao_thuc" / "dinh_nghia_chot.json"
NHAT_KY_CHOT = GOC / "giao_thuc" / "nhat_ky_chot.md"


def doc_dinh_nghia() -> tuple[DinhNghia, dict]:
    """Định nghĩa chốt; dừng nếu tệp chưa chốt hoặc đã bị sửa sau khi chốt."""
    bam = sha256_tep(TEP_DINH_NGHIA)
    if bam not in NHAT_KY_CHOT.read_text(encoding="utf-8"):
        raise RuntimeError("dinh_nghia_chot.json chưa chốt hoặc đã bị sửa sau khi chốt: dừng")
    nd = json.loads(TEP_DINH_NGHIA.read_text(encoding="utf-8"))
    d = nd["dinh_nghia"]
    dn = DinhNghia(noi=d["noi"], san_giay=int(d["san_giay"]), h=None if d["h_m"] is None else float(d["h_m"]),
                   c=d["c"], phan_xu=d["phan_xu"])
    return dn, nd


def ten_tep(loai: str, ten_mau: str, ngay: str, hau_to: str = "") -> str:
    """Tên tệp theo giao thức: lịch chính thuộc E3 (không hậu tố ngày), bốn lịch còn lại thuộc E4."""
    if ngay == LICH_CHINH:
        return f"E3_{loai}_{ten_mau}{hau_to}.parquet"
    return f"E4_{loai}_{ten_mau}_{ngay}{hau_to}.parquet"


def chon_fab(pa: pd.DataFrame, tv: pd.DataFrame, dn: DinhNghia) -> tuple[pd.DataFrame, int]:
    """F, A, B của mọi truy vấn có hành trình trên một lịch. Trả về (bảng FAB, số lỗi phép kiểm 9)."""
    thong_tin = tv.set_index("ma_truy_van")
    dong, loi = [], 0
    for ma, g in pa.groupby("ma_truy_van", sort=True):
        g = g.reset_index(drop=True)
        T, K, W = g["T"].to_numpy(), g["K"].to_numpy(), g["W"].to_numpy(dtype=np.float64)
        c = chon_phuong_an(T, K, W, dn)
        f, a, b = c["F"], c["A"], c["B"]
        om = omega(T, dn)
        u = om if dn.c is None else om & (K <= K[a] + dn.c)
        loi += int(min(f, a, b) < 0 or not om[a] or not om[b] or not u[b])
        d = {"ngay": g.at[0, "ngay"], "ma_truy_van": ma, "tang": thong_tin.at[ma, "tang"],
             "cua_so": thong_tin.at[ma, "cua_so"], "so_pareto": len(g), "T_sao": int(T.min()), "so_omega": int(om.sum())}
        for ten, i in [("F", f), ("A", a), ("B", b)]:
            d.update({f"T_{ten}": int(T[i]), f"K_{ten}": int(K[i]), f"W_{ten}": int(W[i]),
                      f"giay_cho_{ten}": int(g.at[i, "giay_cho"]), f"cac_chang_{ten}": g.at[i, "cac_chang"]})
        d["a_trung_b"] = (T[a], K[a], W[a]) == (T[b], K[b], W[b])
        d["co_k4"] = bool(K[b] > K[a] and (W[a] - W[b]) / (K[b] - K[a]) < 50)
        d["b_cham_gap_doi"] = bool(T[b] >= 2 * T[f])
        d["chenh_W_A_B"] = int(W[a] - W[b])
        dong.append(d)
    return pd.DataFrame(dong), loi


def _tom_tat_mot_lich(fab: pd.DataFrame, tv: pd.DataFrame, loi_chon: int) -> dict:
    khac = fab[~fab["a_trung_b"]]
    return {"so_truy_van": len(tv), "co_hanh_trinh": int(tv["co_hanh_trinh"].sum()), "so_dong_pareto": int(fab["so_pareto"].sum()),
            "so_vong_lon_nhat": int(tv["so_vong"].max()), "so_loi_tu_kiem": int(tv["so_loi_tu_kiem"].sum()),
            "so_loi_phep_kiem_9": loi_chon,
            "a_khac_b_pt": round(100 * float((~fab["a_trung_b"]).mean()), 1),
            "k4_pt": round(100 * float(fab["co_k4"].mean()), 1),
            "b_cham_gap_doi_pt": round(100 * float(fab["b_cham_gap_doi"].mean()), 1),
            "trung_vi_W_A_tru_W_B_m": float(khac["chenh_W_A_B"].median()) if len(khac) else float("nan"),
            "so_cap_a_khac_b": len(khac)}


def chay(ten_mau: str = "S2", hau_to: str = "") -> bool:
    """Chạy E3 (lịch chính) và E4 (bốn lịch còn lại): tập Pareto rồi F, A, B. True nếu mọi tự kiểm đạt."""
    from src.du_lieu.lam_sach import _ghi_md
    dn, nd = doc_dinh_nghia()
    print("Định nghĩa chốt:", nd["dinh_nghia"]["ma"], dn, flush=True)
    thu_muc = THU_MUC / "_tam" / f"E3_{ten_mau}{hau_to}"
    n = len(doc_mau(ten_mau))
    viec = [(ngay, ten_mau, str(thu_muc), dau, True) for ngay in NAM_LOAI_NGAY for dau in range(0, n, KICH_LO)]
    t0 = time.perf_counter()
    with Pool(max(1, (cpu_count() or 2) - 1)) as pool:
        for i, _ in enumerate(pool.imap(chay_lo, viec, chunksize=1), 1):
            if i % 10 == 0 or i == len(viec):
                print(f"{i}/{len(viec)} lô, {time.perf_counter() - t0:.0f} s", flush=True)
    gop(ten_mau, thu_muc, hau_to, ten=ten_tep, nhan="E3/E4")

    tom = {}
    for ngay in NAM_LOAI_NGAY:
        pa = pd.read_parquet(THU_MUC / ten_tep("pareto", ten_mau, ngay, hau_to))
        tv = pd.read_parquet(THU_MUC / ten_tep("truy_van", ten_mau, ngay, hau_to))
        fab, loi = chon_fab(pa, tv, dn)
        tep = THU_MUC / ten_tep("FAB", ten_mau, ngay, hau_to)
        fab.to_parquet(tep, index=False)
        if not hau_to:
            ghi_bang_bam([tep], ghi_chu=f"E3/E4 FAB {ten_mau} {ngay}")
        tom[ngay] = {**_tom_tat_mot_lich(fab, tv, loi),
                     "dai_dien_doi_theo_quy_tac_hoa": int((pa["nguon_dai_dien"] == "quy_tac_hoa_doi").sum()),
                     "dai_dien_vuot_ngan_sach": int((pa["nguon_dai_dien"] == "mcraptor_vuot_ngan_sach").sum())}

    bang = pd.DataFrame([{"loai_ngay": k, "thuc_nghiem": "E3" if k == LICH_CHINH else "E4",
                          "vai_tro": "chính (giao thức)" if k == LICH_CHINH else "khám phá", **v} for k, v in tom.items()])
    dat = bool((bang["so_loi_tu_kiem"] == 0).all() and (bang["so_loi_phep_kiem_9"] == 0).all()
               and (bang["so_vong_lon_nhat"] < SO_VONG_CHOT_AN_TOAN).all())
    with pd.option_context("display.width", 250):
        print(bang.to_string(index=False))
    print("E3/E4", ten_mau, hau_to or "", ":", "ĐẠT" if dat else "KHÔNG ĐẠT",
          "(tự kiểm T/K/W từ chặng, hành trình đi được, F/A/B thuộc P, Ω, U, số vòng)")
    if hau_to:
        return dat
    tep = OUTPUTS / "bang" / f"E3_tom_tat_{ten_mau}.csv"
    bang.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(bang, tep.with_suffix(".md"), f"E3, E4. McRAPTOR đầy đủ và F, A, B trên {ten_mau}, 5 lịch",
            f"Định nghĩa chốt {nd['dinh_nghia']['ma']} (giao_thuc/dinh_nghia_chot.json). Lịch chính {LICH_CHINH} (E3) "
            "theo giao thức; bốn lịch còn lại (E4) là phân tích khám phá. Các tỷ lệ tính trên truy vấn có hành trình, chỉ "
            "để mô tả; kiểm định K1, K2, K4 ở F1. so_loi_phep_kiem_9: F, A, B không thuộc P, A hoặc B ngoài Ω, B ngoài U. "
            "dai_dien_doi_theo_quy_tac_hoa: số giá trị Pareto có hành trình đại diện theo quy tắc hòa (mã tuyến nhỏ hơn) khác "
            "hành trình McRAPTOR tìm thấy trước; dai_dien_vuot_ngan_sach: số giá trị giữ hành trình McRAPTOR vì tìm quá ngân sách.")
    ghi_so_lieu({f"E3_{ten_mau}_{k}_{c}": v for k, d in tom.items() for c, v in d.items()})
    return dat


def so_lan2(ten_mau: str = "S2") -> bool:
    """Quy tắc 10: so tệp pareto, truy_van, FAB của lần chính với lần _lan2 (nội dung đã sắp xếp)."""
    giong = True
    for ngay in NAM_LOAI_NGAY:
        for loai in ["pareto", "truy_van", "FAB"]:
            a = pd.read_parquet(THU_MUC / ten_tep(loai, ten_mau, ngay))
            b = pd.read_parquet(THU_MUC / ten_tep(loai, ten_mau, ngay, "_lan2"))
            g = a.equals(b)
            giong &= g
            print(f"{ngay} {loai}: {'giống hệt' if g else 'KHÁC'}")
    print("E3/E4 hai lần giống hệt:", giong)
    return giong


if __name__ == "__main__":
    mau = sys.argv[1] if len(sys.argv) > 1 else "S2"
    if "--uoc-luong" in sys.argv:
        doc_dinh_nghia()
        uoc_luong(mau, quy_tac_hoa=True)
        sys.exit(0)
    if "--lan2" in sys.argv:
        ok = chay(mau, "_lan2") and so_lan2(mau)
        sys.exit(0 if ok else 1)
    sys.exit(0 if chay(mau) else 1)
