"""E2: lưới 361 định nghĩa F, A, B trên tập Pareto của S1 (lịch chính), chọn định nghĩa theo quy tắc ghi trước.

Theo giao thức (dinh_nghia.luoi, dinh_nghia.quy_tac_chon_tren_S1):
- Lưới: nới {0; 10; 25; 50; 100%} × sàn {0; 15 phút} × h {không làm tròn (1 m); 50; 100; 200 m} × c {1; 2; không giới hạn}
  × cách phân xử {B0; B1; B2} = 360, cộng D1. Chỉ chọn lại trên tập Pareto đã lưu ở E1, không chạy lại thuật toán.
- Với mỗi định nghĩa, trên các truy vấn có hành trình (mẫu số chung):
  k1 = tỷ lệ (T, K, W) của A khác B; k4 = tỷ lệ K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m;
  b_cham = tỷ lệ T_B ≥ 2·T_F; k2_trung_vi_m = trung vị W_A − W_B trên các cặp A ≠ B (mô tả).
- Quy tắc chọn: (1) loại định nghĩa có b_cham > 1%; (2) cố định nới 25%, sàn 15 phút; (3) xét B0 → B1 → B2, trong mỗi
  cách xét h không làm tròn → 50 → 100 → 200, trong mỗi h xét c 1 → 2 → không giới hạn; lấy định nghĩa đầu tiên có
  k4 ≤ 5% và tỷ lệ A trùng B (= 1 − k1) ≤ 50%; (4) không có: lấy k4 thấp nhất trong các định nghĩa thỏa (1)–(2)
  (bằng nhau thì theo thứ tự ở bước 3), ghi "không đạt quy tắc".
- Báo kèm: trong 360 định nghĩa, tỷ lệ có k1 > 50% và tỷ lệ có k4 ≤ 5% (H7.4b); số định nghĩa cho kết quả thật sự khác nhau.

- Khám phá (sau khi đã chọn): cùng lưới và quy tắc trên đủ 5 lịch; xem định nghĩa chọn có đổi theo ngày không.

Ghi: outputs/bang/E2_luoi_dinh_nghia.{csv,md}, outputs/bang/E2_dinh_nghia_chon.{csv,md}, giao_thuc/dinh_nghia_chot.json
(chốt bằng src.chot trước khi chạy S2), outputs/bang/E2_kham_pha_5_lich.{csv,md}.
Chạy: python -s -m src.danh_gia.e2_luoi S1
"""
from __future__ import annotations

import hashlib
import json
import sys

import numpy as np
import pandas as pd

from src.danh_gia.e1_pareto import THU_MUC, ten_tep
from src.dinh_tuyen.chon import D1, DinhNghia, chon_phuong_an
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import GOC, OUTPUTS, ghi_so_lieu, sha256_tep

NOI = [0.0, 0.10, 0.25, 0.50, 1.00]
SAN_GIAY = [0, 900]
H = [None, 50.0, 100.0, 200.0]          # None = không làm tròn (h = 1 m)
C = [1, 2, None]                         # None = không giới hạn
PHAN_XU = ["B0", "B1", "B2"]
NGUONG_K4, NGUONG_A_TRUNG_B, NGUONG_B_CHAM = 0.05, 0.50, 0.01
TEP_DINH_NGHIA = GOC / "giao_thuc" / "dinh_nghia_chot.json"


def luoi() -> list[DinhNghia]:
    """360 định nghĩa theo thứ tự phân xử → h → c → nới → sàn, rồi D1."""
    return [DinhNghia(noi=n, san_giay=s, h=h, c=c, phan_xu=p)
            for p in PHAN_XU for h in H for c in C for n in NOI for s in SAN_GIAY] + [D1]


def nhan(dn: DinhNghia) -> str:
    if dn.la_d1:
        return "D1"
    return (f"{dn.phan_xu}_noi{int(round(dn.noi * 100))}_san{dn.san_giay // 60}_h{'1' if dn.h is None else int(dn.h)}"
            f"_c{'vc' if dn.c is None else dn.c}")


def doc_pareto(ten_mau: str, ngay: str = LICH_CHINH) -> list[tuple[str, np.ndarray, np.ndarray, np.ndarray]]:
    """Tập Pareto từng truy vấn có hành trình của một lịch (mặc định lịch chính): (mã, T, K, W)."""
    pa = pd.read_parquet(THU_MUC / ten_tep("pareto", ten_mau, ngay))
    return [(ma, g["T"].to_numpy(), g["K"].to_numpy(), g["W"].to_numpy(dtype=np.float64))
            for ma, g in pa.groupby("ma_truy_van", sort=True)]


def danh_gia(dn: DinhNghia, du_lieu) -> dict:
    """Các chỉ số của một định nghĩa trên mọi truy vấn có hành trình."""
    a_khac_b = k4 = b_cham = 0
    chenh = []
    dau_van = hashlib.sha256()
    for ma, T, K, W in du_lieu:
        c = chon_phuong_an(T, K, W, dn)
        f, a, b = c["F"], c["A"], c["B"]
        dau_van.update(f"{a},{b};".encode())
        khac = (T[a], K[a], W[a]) != (T[b], K[b], W[b])
        a_khac_b += khac
        if khac:
            chenh.append(W[a] - W[b])
        k4 += bool(K[b] > K[a] and (W[a] - W[b]) / (K[b] - K[a]) < 50)
        b_cham += bool(T[b] >= 2 * T[f])
    n = len(du_lieu)
    return {"dinh_nghia": nhan(dn), "phan_xu": "D1" if dn.la_d1 else dn.phan_xu,
            "noi_pt": None if dn.la_d1 else int(round(dn.noi * 100)), "san_phut": None if dn.la_d1 else dn.san_giay // 60,
            "h_m": None if dn.la_d1 else (1 if dn.h is None else int(dn.h)),
            "c": None if dn.la_d1 else ("không giới hạn" if dn.c is None else dn.c),
            "n": n, "k1_a_khac_b": a_khac_b / n, "a_trung_b": 1 - a_khac_b / n, "k4": k4 / n, "b_cham_gap_doi": b_cham / n,
            "k2_trung_vi_m": float(np.median(chenh)) if chenh else float("nan"), "dau_van": dau_van.hexdigest()[:16]}


def chon(bang: pd.DataFrame) -> tuple[pd.Series, str]:
    """Quy tắc chọn trên S1 (giao thức). Trả về (dòng được chọn, 'đạt quy tắc' hoặc 'không đạt quy tắc')."""
    ung = bang[(bang["phan_xu"] != "D1") & (bang["b_cham_gap_doi"] <= NGUONG_B_CHAM)
               & (bang["noi_pt"] == 25) & (bang["san_phut"] == 15)].copy()
    thu_tu_c = {1: 0, 2: 1, "không giới hạn": 2}
    ung["_thu_tu"] = (ung["phan_xu"].map({"B0": 0, "B1": 1, "B2": 2}) * 100 + ung["h_m"].map({1: 0, 50: 1, 100: 2, 200: 3}) * 10
                      + ung["c"].map(thu_tu_c))
    ung = ung.sort_values("_thu_tu", kind="mergesort")
    dat = ung[(ung["k4"] <= NGUONG_K4) & (ung["a_trung_b"] <= NGUONG_A_TRUNG_B)]
    if len(dat):
        return dat.iloc[0].drop("_thu_tu"), "đạt quy tắc"
    if not len(ung):
        raise ValueError("Không định nghĩa nào thỏa bước 1–2 của quy tắc chọn")
    return ung.sort_values(["k4", "_thu_tu"], kind="mergesort").iloc[0].drop("_thu_tu"), "không đạt quy tắc"


def luoi_mot_lich(ten_mau: str, ngay: str) -> pd.DataFrame:
    """Bảng chỉ số 361 định nghĩa trên tập Pareto E1 của một lịch."""
    du_lieu = doc_pareto(ten_mau, ngay)
    return pd.DataFrame([danh_gia(dn, du_lieu) for dn in luoi()])


def bao_kem_360(bang: pd.DataFrame) -> dict:
    """H7.4b: trong 360 định nghĩa (bỏ D1), tỷ lệ có k1 > 50%, tỷ lệ có k4 ≤ 5%, số định nghĩa cho kết quả khác nhau."""
    l360 = bang[bang["phan_xu"] != "D1"]
    return {"ty_le_dinh_nghia_k1_tren_50": float((l360["k1_a_khac_b"] > 0.5).mean()),
            "ty_le_dinh_nghia_k4_duoi_5": float((l360["k4"] <= NGUONG_K4).mean()),
            "so_dinh_nghia_khac_nhau_trong_360": int(l360["dau_van"].nunique())}


def kham_pha_theo_ngay(ten_mau: str, bang_chinh: pd.DataFrame, ma_chon: str) -> pd.DataFrame:
    """Khám phá (giao thức: bốn lịch ngoài thứ Tư chỉ dùng cho phân tích khám phá theo ngày).

    Trên đủ 5 lịch: chạy lưới 361, áp cùng quy tắc chọn, so với định nghĩa chọn trên lịch chính; báo chỉ số của định
    nghĩa chọn trên lịch chính khi áp sang từng lịch. Không dùng để chọn hay sửa định nghĩa chốt.
    Ghi lưới dài 5 lịch vào outputs/thuc_nghiem/E2_luoi_5_lich_<mẫu>.parquet."""
    cac_bang, dong = [], []
    for ngay in NAM_LOAI_NGAY:
        b = bang_chinh if ngay == LICH_CHINH else luoi_mot_lich(ten_mau, ngay)
        cac_bang.append(b.assign(loai_ngay=ngay))
        d_ngay, kl_ngay = chon(b)
        d_chinh = b.set_index("dinh_nghia").loc[ma_chon]
        dong.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá",
                     "n": int(d_chinh["n"]),
                     "k1_pt_dn_chot": round(100 * float(d_chinh["k1_a_khac_b"]), 1),
                     "k4_pt_dn_chot": round(100 * float(d_chinh["k4"]), 1),
                     "b_cham_pt_dn_chot": round(100 * float(d_chinh["b_cham_gap_doi"]), 1),
                     "k2_trung_vi_m_dn_chot": round(float(d_chinh["k2_trung_vi_m"]), 0),
                     "dn_chon_rieng_lich": d_ngay["dinh_nghia"], "ket_luan_rieng_lich": kl_ngay,
                     "trung_dn_chot": d_ngay["dinh_nghia"] == ma_chon,
                     **{k: (round(100 * v, 1) if k.startswith("ty_le") else v) for k, v in bao_kem_360(b).items()}})
    THU_MUC.mkdir(parents=True, exist_ok=True)
    dai = pd.concat(cac_bang, ignore_index=True)
    dai["c"] = dai["c"].map(lambda v: None if v is None or v != v else str(v))   # cột trộn số và chữ → chuỗi
    dai.to_parquet(THU_MUC / f"E2_luoi_5_lich_{ten_mau}.parquet", index=False)
    return pd.DataFrame(dong).rename(columns={"ty_le_dinh_nghia_k1_tren_50": "ty_le_dn_k1_tren_50_pt",
                                              "ty_le_dinh_nghia_k4_duoi_5": "ty_le_dn_k4_duoi_5_pt"})


def chay(ten_mau: str = "S1") -> bool:
    """Chạy lưới, chọn định nghĩa, ghi bảng và giao_thuc/dinh_nghia_chot.json; sau đó phần khám phá 5 lịch."""
    from src.du_lieu.lam_sach import _ghi_md
    du_lieu = doc_pareto(ten_mau)
    bang = pd.DataFrame([danh_gia(dn, du_lieu) for dn in luoi()])
    dong, ket_luan = chon(bang)
    bao_kem = bao_kem_360(bang)
    so_khac_nhau = bao_kem["so_dinh_nghia_khac_nhau_trong_360"]
    print(f"Mẫu số (truy vấn có hành trình, lịch {LICH_CHINH}): {len(du_lieu)}")
    print("Định nghĩa chọn:", dong["dinh_nghia"], "|", ket_luan)
    print(dong.to_string())
    print(bao_kem)

    b = OUTPUTS / "bang"
    hien = bang.copy()
    for cot in ["k1_a_khac_b", "a_trung_b", "k4", "b_cham_gap_doi"]:
        hien[cot] = (hien[cot] * 100).round(1)
    hien["k2_trung_vi_m"] = hien["k2_trung_vi_m"].round(0)
    hien = hien.rename(columns={"k1_a_khac_b": "k1_a_khac_b_pt", "a_trung_b": "a_trung_b_pt", "k4": "k4_pt",
                                "b_cham_gap_doi": "b_cham_gap_doi_pt"})
    hien.to_csv(b / "E2_luoi_dinh_nghia.csv", index=False, encoding="utf-8")
    ghi_chu = (f"{ten_mau}, lịch {LICH_CHINH}, n = {len(du_lieu)} truy vấn có hành trình. Tỷ lệ tính bằng %. "
               f"Số định nghĩa cho kết quả thật sự khác nhau trong 360 (cùng cặp A, B ở mọi truy vấn thì tính là một): {so_khac_nhau}.")
    _ghi_md(hien, b / "E2_luoi_dinh_nghia.md", "E2. Lưới 361 định nghĩa F, A, B", ghi_chu)
    chon_bang = pd.DataFrame([{"chi_so": k, "gia_tri": v} for k, v in dong.drop("dau_van").items()]
                             + [{"chi_so": "ket_luan_quy_tac", "gia_tri": ket_luan}]
                             + [{"chi_so": k, "gia_tri": v} for k, v in bao_kem.items()])
    chon_bang.to_csv(b / "E2_dinh_nghia_chon.csv", index=False, encoding="utf-8")
    _ghi_md(chon_bang, b / "E2_dinh_nghia_chon.md", "E2. Định nghĩa được chọn theo quy tắc ghi trước", ghi_chu)

    h_m = int(dong["h_m"])
    dinh_nghia = {
        "ten": "Định nghĩa F, A, B chốt trên S1",
        "chon_bang": "Quy tắc chọn ghi trước trong giao_thuc/giao_thuc_v2.json (dinh_nghia.quy_tac_chon_tren_S1)",
        "ket_luan_quy_tac": ket_luan,
        "dinh_nghia": {"ma": dong["dinh_nghia"], "phan_xu": dong["phan_xu"], "noi": int(dong["noi_pt"]) / 100,
                       "san_giay": int(dong["san_phut"]) * 60, "h_m": None if h_m == 1 else h_m,
                       "h_ghi_chu": "None = không làm tròn (h = 1 m)",
                       "c": None if dong["c"] == "không giới hạn" else int(dong["c"]), "c_ghi_chu": "None = không giới hạn"},
        "delta_K2_m": max(200, 2 * h_m),
        "chi_so_tren_S1": {"n": int(dong["n"]), "k1_a_khac_b": float(dong["k1_a_khac_b"]), "a_trung_b": float(dong["a_trung_b"]),
                           "k4": float(dong["k4"]), "b_cham_gap_doi": float(dong["b_cham_gap_doi"]),
                           "k2_trung_vi_m": float(dong["k2_trung_vi_m"])},
        "bao_kem_360": bao_kem,
        "nguon": {"giao_thuc_v2.json": sha256_tep(GOC / "giao_thuc" / "giao_thuc_v2.json"),
                  "phu_luc_01.json": sha256_tep(GOC / "giao_thuc" / "phu_luc_01.json"),
                  ten_tep("pareto", ten_mau, LICH_CHINH): sha256_tep(THU_MUC / ten_tep("pareto", ten_mau, LICH_CHINH))},
    }
    TEP_DINH_NGHIA.write_text(json.dumps(dinh_nghia, ensure_ascii=False, indent=2), encoding="utf-8")
    ghi_so_lieu({"E2_dinh_nghia_chon": dong["dinh_nghia"], "E2_ket_luan_quy_tac": ket_luan, "E2_n": int(dong["n"]),
                 "E2_k1_S1": round(float(dong["k1_a_khac_b"]), 4), "E2_k4_S1": round(float(dong["k4"]), 4),
                 "E2_delta_K2_m": max(200, 2 * h_m), **{f"E2_{k}": v for k, v in bao_kem.items()}})
    print("Đã ghi", TEP_DINH_NGHIA)

    # Khám phá theo ngày: chạy sau khi định nghĩa chốt đã ghi, không ảnh hưởng định nghĩa chốt.
    kp = kham_pha_theo_ngay(ten_mau, bang, dong["dinh_nghia"])
    kp.to_csv(b / "E2_kham_pha_5_lich.csv", index=False, encoding="utf-8")
    _ghi_md(kp, b / "E2_kham_pha_5_lich.md", "E2 (khám phá). Lưới định nghĩa và quy tắc chọn trên từng lịch",
            f"{ten_mau}. Định nghĩa chốt ({dong['dinh_nghia']}) chọn trên lịch chính {LICH_CHINH} theo giao thức; bốn lịch còn "
            "lại là phân tích khám phá theo ngày, không dùng để chọn hay sửa định nghĩa. Cột _dn_chot: chỉ số của định nghĩa "
            "chốt áp trên lịch đó (%). dn_chon_rieng_lich: định nghĩa mà cùng quy tắc chọn sẽ cho nếu áp riêng trên lịch đó. "
            f"Lưới đầy đủ: outputs/thuc_nghiem/E2_luoi_5_lich_{ten_mau}.parquet.")
    ghi_so_lieu({f"E2_kham_pha_{r.loai_ngay}_{c}": (bool(v) if isinstance(v, (bool, np.bool_)) else
                                                    v.item() if hasattr(v, "item") else v)
                 for r in kp.itertuples(index=False) for c, v in r._asdict().items() if c not in ("loai_ngay", "vai_tro")})
    with pd.option_context("display.width", 250):
        print(kp.to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S1") else 1)
