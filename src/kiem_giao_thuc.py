"""D0: kiểm giao_thuc_v2.json trước khi chốt (đủ sáu việc bắt buộc, khớp hằng số trong code, không nhắc bản trước).

Ghi outputs/bang/D0_kiem_giao_thuc.{csv,md}. Chạy: python -s -m src.kiem_giao_thuc
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from src.tien_ich import GOC, OUTPUTS

TEP = GOC / "giao_thuc" / "giao_thuc_v2.json"


def kiem() -> pd.DataFrame:
    """Trả bảng (phép kiểm, kết quả, đạt)."""
    from src.dinh_tuyen.mang_nho import HAT_GIONG_PHEP_KIEM_16
    from src.dinh_tuyen.mo_hinh import SO_VONG_CHOT_AN_TOAN, ThamSo
    from src.mau.sinh_mau import CAC_MAU, CUA_SO, TANG

    van_ban = TEP.read_text(encoding="utf-8")
    g = json.loads(van_ban)
    m, mh, dn, gt, tn = g["mau"], g["mo_hinh"], g["dinh_nghia"], g["gia_thuyet"], g["thuc_nghiem"]
    ts = ThamSo()
    dong = []

    def them(ten, kq, dat):
        dong.append({"phep_kiem": ten, "ket_qua": kq, "dat": bool(dat)})

    # Sáu việc bắt buộc (kế hoạch IX.6)
    cs = [(c["ten"], c["tu"], c["den"]) for c in m["cua_so_gio"]]
    them("1. Giờ xuất phát ngẫu nhiên đều trong cửa sổ ±30 phút quanh 06:30, 09:00, 12:00, 17:00, 21:00",
         "; ".join(f"{a}: {b}–{c}" for a, b, c in cs),
         [a for a, _, _ in cs] == ["06:30", "09:00", "12:00", "17:00", "21:00"] and "đều" in m["gio_xuat_phat"])
    them("2. Câu định nghĩa quần thể nghiên cứu", g["quan_the"]["cau_dinh_nghia"][:80] + "…",
         all(k in g["quan_the"]["cau_dinh_nghia"] for k in ["≥ 1 km", "Côn Đảo", "09/10/2026"]))
    k2 = gt["tang_1_chinh"]["K2"]
    them("3. K2: trung vị W_A − W_B trên các cặp A ≠ B, ngưỡng ≥ 200 m", k2["phat_bieu"],
         "A ≠ B" in k2["phat_bieu"] and "200 m" in k2["phat_bieu"])
    them("4. Phân cấp kết quả chính / phụ ghi trước / khám phá",
         f"chính {sorted(k for k in gt['tang_1_chinh'] if k.startswith('K'))}, phụ {sorted(k for k in gt['tang_2_phu_ghi_truoc'] if k != 'ghi_chu')}",
         {"K1", "K2", "K4"} <= set(gt["tang_1_chinh"]) and "Holm" in gt["tang_1_chinh"]["hieu_chinh"]
         and {"H-R1", "U1"} <= set(gt["tang_2_phu_ghi_truoc"]) and "tang_3_kham_pha" in gt)
    them("5. Mô hình đi bộ (một đoạn ≤ 500 m theo đường phố) và T gồm chờ ở trạm đầu", f"{mh['di_bo'][:60]}… | {mh['T']}",
         "500 m theo đường phố" in mh["di_bo"] and "chờ ở trạm đầu" in mh["T"])
    l108 = tn["E8"]["luoi_108"]
    them("6. Lưới 108 bộ, H-R1, mô hình nhiễu X2, biến X4",
         f"{len(l108['m'])} × {len(l108['P_phut'])} bộ; {len(tn['X4']['bien_doc_lap'])} biến X4",
         len(l108["m"]) * len(l108["P_phut"]) == 108 and "H-R1" in gt["tang_2_phu_ghi_truoc"]
         and "mo_hinh_nhieu" in tn["X2_E12"] and len(tn["X4"]["bien_doc_lap"]) == 7)

    # Khớp với code
    for ten in ["M0", "S1", "S2"]:
        hg, co = CAC_MAU[ten]
        gt_hg, gt_co = m[ten]["hat_giong"], m[ten].get("co_moi_tang", [m["phan_tang"]["co_moi_tang"]] * 3)
        them(f"Mẫu {ten}: hạt giống và cỡ mỗi tầng khớp src/mau/sinh_mau.py", f"{hg}, {co}", hg == gt_hg and co == gt_co)
    them("Cửa sổ giờ khớp sinh_mau.CUA_SO",
         ", ".join(n for n, _ in CUA_SO),
         all(n == c["ten"] and s == sum(int(x) * k for x, k in zip(c["tu"].split(":"), (3600, 60, 1)))
             for (n, s), c in zip(CUA_SO, m["cua_so_gio"])))
    them("Tầng khoảng cách khớp sinh_mau.TANG", ", ".join(t[0] for t in TANG),
         all(t[0] == p["ten"] and t[1] == p["tu_m"] and (t[2] == float("inf") if p["den_m"] is None else t[2] == p["den_m"])
             for t, p in zip(TANG, m["phan_tang"]["tang"])))
    them("Tham số mô hình khớp ThamSo (v, r, đệm, quay đầu)",
         f"v={ts.toc_do_di_bo}, r={ts.ban_kinh_di_bo}, đệm={ts.dem_len_xe}, quay_dau={ts.quay_dau}",
         (ts.toc_do_di_bo, ts.ban_kinh_di_bo, ts.dem_len_xe) == (mh["toc_do_di_bo_m_s"], mh["ban_kinh_di_bo_m"], mh["dem_chuyen_tuyen_giay"])
         and ts.quay_dau == "mo_rong_an_toan" and len(mh["quay_dau"]["dieu_kien_han_che"]) == 6)
    them("Chốt an toàn số vòng = 30", f"code: {SO_VONG_CHOT_AN_TOAN}", SO_VONG_CHOT_AN_TOAN == 30 and "30 vòng" in mh["so_vong"])
    l = dn["luoi"]
    so_dn = len(l["noi"]) * len(l["san_phut"]) * len(l["h_m"]) * len(l["c"]) * len(l["phan_xu"])
    them("Lưới định nghĩa 5 × 2 × 4 × 3 × 3 = 360, cộng D1", f"{so_dn} + D1", so_dn == 360 == l["so_dinh_nghia"] and l["cong_D1"])

    # Hạt giống
    hat = {x["ten"]: x["hat_giong"] for x in m["mau_phu"]} | {k: m[k]["hat_giong"] for k in ["S1", "S2", "M0"]}
    them("Hạt giống phép kiểm 16 khớp mang_nho", f"{HAT_GIONG_PHEP_KIEM_16}", hat["mang_nho_phep_kiem_16"] == HAT_GIONG_PHEP_KIEM_16)
    them("Mọi hạt giống khác nhau", f"{len(hat)} hạt giống", len(set(hat.values())) == len(hat))
    them("Hạt giống đúng bảng đặc tả (S1 20261121, S2 20261122, M0 20261212, mẫu phụ 20261201–20261211, 20261213)",
         ", ".join(str(v) for v in sorted(hat.values())),
         sorted(hat.values()) == sorted([20261121, 20261122, 20261212, 20261213] + list(range(20261201, 20261212))))
    c = {x["ten"]: x["co"] for x in m["mau_phu"]}
    them("Cỡ mẫu phụ đúng đặc tả mục 3.5",
         ", ".join(f"{k} {v}" for k, v in c.items() if v),
         [c[k] for k in ["quan_the_tham_chieu", "toa_do", "vung_ven", "lien_tinh", "google_maps", "doi_chieu_r5", "mo_phong_tre",
                         "do_nhay", "do_toc_do", "mang_nho_phep_kiem_16"]] == [1000000, 200, 160, 200, 30, 200, 300, 300, 260, 500])

    # Quy tắc 11
    tu_cam = ["bản cũ", "dự án cũ", "Sửa đổi 0", "Luan van new"]
    co = [t for t in tu_cam if t in van_ban]
    them("Không nhắc bản trước (quy tắc 11)", "không có" if not co else ", ".join(co), not co)
    return pd.DataFrame(dong)


def chay() -> bool:
    """Kiểm, ghi bảng D0, in kết quả; True nếu mọi phép kiểm đạt."""
    from src.du_lieu.lam_sach import _ghi_md
    df = kiem()
    tep = OUTPUTS / "bang" / "D0_kiem_giao_thuc.csv"
    df.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(df, tep.with_suffix(".md"), "D0. Kiểm giao thức trước khi chốt", "Nguồn: giao_thuc/giao_thuc_v2.json")
    print(df.to_string(index=False))
    print("ĐẠT" if df["dat"].all() else "KHÔNG ĐẠT")
    return bool(df["dat"].all())


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
