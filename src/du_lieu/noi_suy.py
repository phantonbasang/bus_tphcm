"""A3. Nội suy giờ đến trạm giữa theo quãng đường dọc đường đi (cách C); so với cách A, B.

- Cách A: chia đều thời gian chạy theo số trạm.
- Cách B: theo khoảng cách đường chim bay cộng dồn giữa các trạm liền kề.
- Cách C (dùng chính): theo quãng đường dọc đường đi (shape) của chiều.
Logic chuyển từ notebook cũ 3.stop_times.ipynb (F:\\Luan van new), bỏ đường dẫn cứng.

Phạm vi: tuyến nhóm phổ thông và tăng cường; chuyến của lịch dùng cho ngày tải
và lịch sắp có hiệu lực. Không bỏ lượt dừng: trạm đã hủy/tạm ngưng chỉ đánh dấu không đón trả khách.

Đầu vào: data/interim/sach/*.parquet (A2). Đầu ra: data/processed/diem_dung.parquet,
data/processed/gio_den_tram.parquet, outputs/bang/A3_*.{csv,md}.
Chạy: python -m src.du_lieu.noi_suy
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.du_lieu.lam_sach import KHOA_CHIEU, KHOA_LICH, TOC_DO_HOP_LY_KMH, _ghi_md, khoang_cach_met
from src.tien_ich import DATA_INTERIM, GOC, KIEM_NOI_BO, OUTPUTS, ghi_bang_bam, ghi_so_lieu

THU_MUC_SACH = DATA_INTERIM / "sach"
DATA_PROCESSED = GOC / "data" / "processed"
NHOM_GIU = ["pho_thong", "tang_cuong"]
VI_DO_GOC, M_MOI_DO = 10.8, 111320.0
# Ngưỡng sửa thứ tự trạm: lệch > 100 m khi buộc theo thứ tự eBMS nhưng < 30 m ở vị trí tự do
LECH_SAI_CHO_M, LECH_TU_DO_M = 100, 30

# Kiểm code (quy tắc 11): số tính từ dữ liệu cũ; chỉ dùng trong outputs/log/kiem_noi_bo
BAN_CU = {"so_tuyen": 166, "so_chieu": 311, "so_chuyen": 20382, "so_luot_dung": 13734,
          "so_dong_gio_den": 940907, "so_luot_dung_doi_thu_tu": 14, "so_chieu_doi_thu_tu": 5}


def doi_ra_met(lat_lng: np.ndarray) -> np.ndarray:
    """Đổi (vĩ độ, kinh độ) sang tọa độ phẳng (m), đủ chính xác trong phạm vi một thành phố."""
    return np.column_stack([lat_lng[:, 1] * M_MOI_DO * np.cos(np.radians(VI_DO_GOC)), lat_lng[:, 0] * M_MOI_DO])


def _hinh_chieu(xy_duong: np.ndarray, xy_tram: np.ndarray):
    """Với mỗi trạm và mỗi đoạn đường đi: tỷ lệ t của điểm gần nhất, độ lệch, độ dài đoạn, quãng cộng dồn."""
    dau, vec = xy_duong[:-1], xy_duong[1:] - xy_duong[:-1]
    dai = np.hypot(vec[:, 0], vec[:, 1])
    cong_don = np.concatenate([[0.0], np.cumsum(dai)])
    dai2 = np.where(dai > 0, dai ** 2, 1.0)
    hieu = xy_tram[:, None, :] - dau[None, :, :]
    t = np.clip((hieu * vec[None, :, :]).sum(axis=2) / dai2[None, :], 0.0, 1.0)
    chieu = dau[None, :, :] + t[:, :, None] * vec[None, :, :]
    lech = np.hypot(*(xy_tram[:, None, :] - chieu).transpose(2, 0, 1))
    return t, lech, dai, cong_don


def chieu_tram_len_duong(xy_duong: np.ndarray, xy_tram: np.ndarray):
    """Chiếu trạm lên đường đi: vị trí không lùi, tổng độ lệch nhỏ nhất (quy hoạch động).

    Trả về (quãng đường dọc tuyến m, độ lệch m, độ dài đường đi m).
    """
    t, lech, dai, cong_don = _hinh_chieu(xy_duong, xy_tram)
    so_tram, so_doan = lech.shape
    chi_so = np.arange(so_doan)
    truy_vet = np.zeros((so_tram, so_doan), dtype=int)
    chi_phi = lech[0].copy()
    for i in range(1, so_tram):
        nho_nhat = np.minimum.accumulate(chi_phi)
        truy_vet[i] = np.maximum.accumulate(np.where(chi_phi == nho_nhat, chi_so, 0))
        chi_phi = lech[i] + nho_nhat
    doan = np.zeros(so_tram, dtype=int)
    doan[-1] = int(np.argmin(chi_phi))
    for i in range(so_tram - 1, 0, -1):
        doan[i - 1] = truy_vet[i, doan[i]]
    hang = np.arange(so_tram)
    quang = cong_don[doan] + t[hang, doan] * dai[doan]
    return np.maximum.accumulate(quang), lech[hang, doan], cong_don[-1]


def vi_tri_gan_nhat(xy_duong: np.ndarray, xy_tram: np.ndarray):
    """Vị trí gần nhất của từng trạm trên đường đi khi không ràng buộc thứ tự."""
    t, lech, dai, cong_don = _hinh_chieu(xy_duong, xy_tram)
    doan = lech.argmin(axis=1)
    hang = np.arange(len(xy_tram))
    return cong_don[doan] + t[hang, doan] * dai[doan], lech[hang, doan]


def chon_pham_vi(b: dict[str, pd.DataFrame]):
    """Lọc tuyến, chiều, chuyến, lượt dừng thuộc phạm vi; xếp chiều vào nhóm nội suy."""
    tuyen, chieu, tc, lich, chuyen = (b[k] for k in ["tuyen", "chieu", "tram_theo_chieu", "lich", "chuyen"])
    tuyen = tuyen.assign(dua_vao_gtfs=tuyen["nhom_tuyen"].isin(NHOM_GIU))
    giu = set(tuyen.loc[tuyen["dua_vao_gtfs"], "route_id"])
    chieu = chieu[chieu["route_id"].isin(giu)].reset_index(drop=True)
    lich_xuat = lich.loc[lich["dung_ngay_tai"] | lich["chua_hieu_luc"], KHOA_LICH]
    chuyen = chuyen[chuyen["route_id"].isin(giu)].merge(lich_xuat, on=KHOA_LICH, how="inner").reset_index(drop=True)
    so_chuyen = chuyen.groupby(KHOA_CHIEU).size().rename("so_chuyen_xuat").reset_index()
    chieu = chieu.merge(so_chuyen, on=KHOA_CHIEU, how="left")
    chieu["so_chuyen_xuat"] = chieu["so_chuyen_xuat"].fillna(0).astype(int)
    dd = tc[tc["route_id"].isin(giu)].sort_values(KHOA_CHIEU + ["thu_tu"]).reset_index(drop=True)
    dd["cho_len_xuong"] = dd["dung_trong_gtfs"]
    dd["thu_tu_gtfs"] = dd.groupby(KHOA_CHIEU).cumcount() + 1
    chieu = chieu.merge(dd.groupby(KHOA_CHIEU).size().rename("so_diem_dung").reset_index(), on=KHOA_CHIEU, how="left")
    dk = [chieu["so_chuyen_xuat"] == 0, chieu["so_diem_dung"] <= 2, ~chieu["thoi_gian_chay_hop_ly"]]
    chieu["nhom_noi_suy"] = np.select(dk, ["Không có chuyến", "Chỉ có hai trạm", "Thời gian chạy cần soi"],
                                      default="Nội suy bình thường")
    return tuyen, chieu, chuyen, dd


def chieu_va_sua_thu_tu(dd: pd.DataFrame, tram: pd.DataFrame, duong_di: pd.DataFrame) -> pd.DataFrame:
    """Chiếu mọi lượt dừng lên đường đi; sửa thứ tự trạm mà eBMS xếp lệch chỗ so với đường đi."""
    duong = duong_di[~duong_di["trung_diem_truoc"]].sort_values(KHOA_CHIEU + ["thu_tu_diem"])
    nhom_duong = {k: g[["lat", "lng"]].to_numpy() for k, g in duong.groupby(KHOA_CHIEU)}
    dd = dd.merge(tram[["stop_id", "lat", "lng"]], on="stop_id", how="left")
    dd = dd.sort_values(KHOA_CHIEU + ["thu_tu_gtfs"]).reset_index(drop=True)
    kq = []
    for k, g in dd.groupby(KHOA_CHIEU):
        q, lech, dai = chieu_tram_len_duong(doi_ra_met(nhom_duong[k]), doi_ra_met(g[["lat", "lng"]].to_numpy()))
        kq.append(pd.DataFrame({"quang_duong_m": q, "lech_m": lech, "do_dai_duong_m": dai}, index=g.index))
    dd = dd.join(pd.concat(kq))
    dd["thu_tu_ebms"] = dd["thu_tu_gtfs"]
    dd["doi_thu_tu"] = False
    for k, g in dd.groupby(KHOA_CHIEU):
        if g["lech_m"].max() <= LECH_SAI_CHO_M:
            continue
        xy_d, xy_t = doi_ra_met(nhom_duong[k]), doi_ra_met(g[["lat", "lng"]].to_numpy())
        vt_tu_do, lech_tu_do = vi_tri_gan_nhat(xy_d, xy_t)
        sai = (g["lech_m"].to_numpy() > LECH_SAI_CHO_M) & (lech_tu_do < LECH_TU_DO_M)
        if not sai.any():
            continue
        vt, lech = vt_tu_do.copy(), lech_tu_do.copy()
        vt[~sai], lech[~sai], _ = chieu_tram_len_duong(xy_d, xy_t[~sai])
        moi = np.argsort(np.argsort(vt, kind="stable"), kind="stable") + 1
        dd.loc[g.index, "quang_duong_m"] = vt
        dd.loc[g.index, "lech_m"] = lech
        dd.loc[g.index, "thu_tu_gtfs"] = moi
        dd.loc[g.index, "doi_thu_tu"] = moi != g["thu_tu_gtfs"].to_numpy()
    dd = dd.sort_values(KHOA_CHIEU + ["thu_tu_gtfs"]).reset_index(drop=True)
    dd["ti_le_quang_duong"] = dd["quang_duong_m"] / dd["do_dai_duong_m"]
    return dd


def tinh_ti_le(dd: pd.DataFrame) -> pd.DataFrame:
    """Phần thời gian chạy đã trôi qua khi tới trạm (0 ở trạm đầu, 1 ở trạm cuối) theo cách A, B, C."""
    dd = dd.sort_values(KHOA_CHIEU + ["thu_tu_gtfs"]).reset_index(drop=True)
    khoa = [dd[c] for c in KHOA_CHIEU]
    nhom = dd.groupby(KHOA_CHIEU)
    dd["ti_le_a"] = (dd["thu_tu_gtfs"] - 1) / (nhom["thu_tu_gtfs"].transform("size") - 1)
    chim_bay = khoang_cach_met(nhom["lat"].shift(1), nhom["lng"].shift(1), dd["lat"], dd["lng"]).fillna(0)
    cong = chim_bay.groupby(khoa).cumsum()
    dd["ti_le_b"] = cong / cong.groupby(khoa).transform("max")
    dau, cuoi = nhom["quang_duong_m"].transform("first"), nhom["quang_duong_m"].transform("last")
    dd["ti_le_c"] = (dd["quang_duong_m"] - dau) / (cuoi - dau)
    return dd


def so_sanh_cach(dd: pd.DataFrame, chuyen: pd.DataFrame) -> pd.DataFrame:
    """Lệch của cách A, B so với C, đổi ra phút bằng thời gian chạy trung vị của chiều."""
    tg = chuyen.groupby(KHOA_CHIEU)["thoi_gian_chay_phut"].median().rename("tg_trung_vi")
    s = dd.merge(tg, on=KHOA_CHIEU, how="inner")
    kq = {}
    for ten, cot in [("A (chia đều theo trạm) so với C", "ti_le_a"), ("B (đường chim bay) so với C", "ti_le_b")]:
        x = ((s[cot] - s["ti_le_c"]) * s["tg_trung_vi"]).abs()
        kq[ten] = {"trung_vi_phut": x.median(), "p90_phut": x.quantile(0.9), "p99_phut": x.quantile(0.99),
                   "lon_nhat_phut": x.max(), "ti_le_lech_tren_2_phut_%": (x > 2).mean() * 100,
                   "ti_le_lech_tren_5_phut_%": (x > 5).mean() * 100, "so_luot_dung": len(x)}
    return pd.DataFrame(kq).T.round(2).rename_axis("so_sanh").reset_index()


def sinh_gio_den(dd: pd.DataFrame, chuyen: pd.DataFrame) -> pd.DataFrame:
    """Giờ đến từng trạm của từng chuyến theo cách C (giây từ 0 giờ, có thể > 24 giờ)."""
    c = chuyen[KHOA_CHIEU + ["timetable_id", "trip_id", "phut_xuat_ben", "phut_ve_ben", "thoi_gian_chay_phut"]].copy()
    c["ma_chuyen"] = c["route_id"].astype(str) + "_" + c["timetable_id"].astype(str) + "_" + c["trip_id"].astype(str)
    g = c.merge(dd[KHOA_CHIEU + ["thu_tu_gtfs", "stop_id", "ti_le_c", "quang_duong_m", "cho_len_xuong"]],
                on=KHOA_CHIEU, how="inner")
    g["giay_den_thuc"] = (g["phut_xuat_ben"] + g["ti_le_c"] * g["thoi_gian_chay_phut"]) * 60
    g["giay_den"] = g["giay_den_thuc"].round().astype(int)
    g = g.sort_values(["ma_chuyen", "thu_tu_gtfs"]).reset_index(drop=True)
    gio, du = g["giay_den"] // 3600, g["giay_den"] % 3600
    g["gio_den"] = gio.astype(str).str.zfill(2) + ":" + (du // 60).astype(str).str.zfill(2) + ":" \
        + (du % 60).astype(str).str.zfill(2)
    return g


def kiem_dieu_kien(g: pd.DataFrame, chieu: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Điều kiện đạt A3: giờ không giảm dọc chuyến; tốc độ đoạn trong 8–60 km/h. Trả về (bảng kiểm, đoạn vi phạm)."""
    nhom = g.groupby("ma_chuyen")
    buoc_s = nhom["giay_den"].diff()
    buoc_s_thuc = nhom["giay_den_thuc"].diff()
    buoc_m = nhom["quang_duong_m"].diff()
    doan = pd.DataFrame({"ma_chuyen": g["ma_chuyen"], "stop_id_den": g["stop_id"], "thu_tu_gtfs": g["thu_tu_gtfs"],
                         "dt_s": buoc_s_thuc, "dt_s_lam_tron": buoc_s, "dx_m": buoc_m}).dropna()
    co_tg = doan["dt_s"] > 0
    doan["toc_do_kmh"] = np.where(co_tg, doan["dx_m"] / doan["dt_s"] * 3.6, np.nan)
    ngoai = co_tg & ~doan["toc_do_kmh"].between(*TOC_DO_HOP_LY_KMH)
    # Đoạn có quãng đường > 0 mà thời gian = 0 (không thể xảy ra ở cách C nếu thời gian chạy > 0)
    vo_ly = (~co_tg) & (doan["dx_m"] > 0)
    so_dong_mong_doi = int((chieu["so_chuyen_xuat"] * chieu["so_diem_dung"]).sum())
    dau_cuoi = nhom.agg(giay_dau=("giay_den", "first"), giay_cuoi=("giay_den", "last"),
                        xb=("phut_xuat_ben", "first"), vb=("phut_ve_ben", "first"))
    kiem = pd.DataFrame([
        ("Giờ không giảm dọc chuyến (giây đã làm tròn)", int((buoc_s < 0).sum()), (buoc_s < 0).sum() == 0),
        ("Tốc độ đoạn trong 8–60 km/h (theo giờ nội suy chưa làm tròn)", int(ngoai.sum()), ngoai.sum() == 0),
        ("Không có đoạn dài > 0 m mà thời gian = 0", int(vo_ly.sum()), vo_ly.sum() == 0),
        ("Giờ ở trạm đầu = giờ xuất bến", int((dau_cuoi["giay_dau"] != dau_cuoi["xb"] * 60).sum()),
         bool((dau_cuoi["giay_dau"] == dau_cuoi["xb"] * 60).all())),
        ("Giờ ở trạm cuối = giờ về bến", int((dau_cuoi["giay_cuoi"] != dau_cuoi["vb"] * 60).sum()),
         bool((dau_cuoi["giay_cuoi"] == dau_cuoi["vb"] * 60).all())),
        ("Số dòng = số chuyến × số điểm dừng của chiều", abs(len(g) - so_dong_mong_doi), len(g) == so_dong_mong_doi),
    ], columns=["phep_kiem", "so_vi_pham", "dat"])
    kiem["dieu_kien_ke_hoach"] = [True, True, False, False, False, False]
    return kiem, doan[ngoai | vo_ly]


def chay() -> bool:
    """Chạy A3: phạm vi → chiếu trạm → tỷ lệ A, B, C → giờ đến (C) → kiểm điều kiện → ghi tệp."""
    b = {k: pd.read_parquet(THU_MUC_SACH / f"{k}.parquet")
         for k in ["tuyen", "chieu", "tram", "tram_theo_chieu", "lich", "chuyen", "duong_di"]}
    tuyen, chieu, chuyen, dd = chon_pham_vi(b)
    dd = tinh_ti_le(chieu_va_sua_thu_tu(dd, b["tram"], b["duong_di"]))
    ss = so_sanh_cach(dd, chuyen)
    g = sinh_gio_den(dd, chuyen)
    kiem, vi_pham = kiem_dieu_kien(g, chieu)

    # Tốc độ trung bình từng chuyến (ở cách C mọi đoạn của chuyến có cùng tốc độ này)
    dai_km = dd.groupby(KHOA_CHIEU)["quang_duong_m"].agg(lambda x: (x.iloc[-1] - x.iloc[0]) / 1000).rename("dai_km")
    td = chuyen.merge(dai_km.reset_index(), on=KHOA_CHIEU)
    td = td[td["thoi_gian_chay_phut"] > 0]
    td_kmh = td["dai_km"] / (td["thoi_gian_chay_phut"] / 60)

    pham_vi = chieu.groupby("nhom_noi_suy").agg(so_chieu=("route_var_id", "size"), so_chuyen=("so_chuyen_xuat", "sum"))
    doi = dd[dd["doi_thu_tu"]][KHOA_CHIEU + ["stop_id", "thu_tu_ebms", "thu_tu_gtfs", "quang_duong_m", "lech_m"]].round(1)
    so = {
        "so_tuyen": int(tuyen["dua_vao_gtfs"].sum()), "so_chieu": len(chieu), "so_chuyen": len(chuyen),
        "so_luot_dung": len(dd), "so_dong_gio_den": len(g), "so_luot_dung_doi_thu_tu": len(doi),
        "so_chieu_doi_thu_tu": int(doi[KHOA_CHIEU].drop_duplicates().shape[0]),
    }
    doi_chieu = pd.DataFrame([(k, v, BAN_CU[k], v == BAN_CU[k]) for k, v in so.items()],
                             columns=["chi_so", "thuc_te", "du_lieu_cu", "khop"])

    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    tep_dd, tep_g = DATA_PROCESSED / "diem_dung.parquet", DATA_PROCESSED / "gio_den_tram.parquet"
    dd.to_parquet(tep_dd, index=False)
    g[["ma_chuyen", "route_id", "route_var_id", "timetable_id", "trip_id", "thu_tu_gtfs", "stop_id", "giay_den",
       "gio_den", "quang_duong_m", "cho_len_xuong"]].to_parquet(tep_g, index=False)
    chieu.to_parquet(DATA_PROCESSED / "chieu_pham_vi.parquet", index=False)
    ghi_bang_bam([tep_dd, tep_g, DATA_PROCESSED / "chieu_pham_vi.parquet"], ghi_chu="A3 noi_suy")

    bang = OUTPUTS / "bang"
    kiem.to_csv(bang / "A3_kiem_dieu_kien.csv", index=False, encoding="utf-8")
    _ghi_md(kiem, bang / "A3_kiem_dieu_kien.md", "A3. Kiểm điều kiện nội suy (cách C)",
            "Điều kiện đạt theo kế hoạch: hai dòng có dieu_kien_ke_hoach = True. Các dòng còn lại là kiểm phụ.")
    ss.to_csv(bang / "A3_so_sanh_noi_suy.csv", index=False, encoding="utf-8")
    _ghi_md(ss, bang / "A3_so_sanh_noi_suy.md", "A3. Lệch giữa ba cách nội suy (so với cách C, phút)")
    KIEM_NOI_BO.mkdir(parents=True, exist_ok=True)
    doi_chieu.to_csv(KIEM_NOI_BO / "A3_doi_chieu_du_lieu_cu.csv", index=False, encoding="utf-8")
    doi.to_csv(bang / "A3_tram_doi_thu_tu.csv", index=False, encoding="utf-8")
    pham_vi.reset_index().to_csv(bang / "A3_pham_vi_noi_suy.csv", index=False, encoding="utf-8")
    vi_pham.to_csv(OUTPUTS / "log" / "A3_doan_vi_pham.csv", index=False, encoding="utf-8")

    ghi_so_lieu({f"A3_{k}": v for k, v in so.items()} | {
        "A3_lech_chieu_trung_vi_m": round(float(dd["lech_m"].median()), 2),
        "A3_lech_chieu_p99_m": round(float(dd["lech_m"].quantile(0.99)), 2),
        "A3_lech_chieu_max_m": round(float(dd["lech_m"].max()), 2),
        "A3_toc_do_chuyen_trung_vi_kmh": round(float(td_kmh.median()), 1),
        "A3_toc_do_chuyen_min_kmh": round(float(td_kmh.min()), 1),
        "A3_toc_do_chuyen_max_kmh": round(float(td_kmh.max()), 1),
        "A3_B_so_C_trung_vi_phut": float(ss.iloc[1]["trung_vi_phut"]),
        "A3_A_so_C_trung_vi_phut": float(ss.iloc[0]["trung_vi_phut"]),
    })

    with pd.option_context("display.width", 200):
        print("Phạm vi nội suy:\n", pham_vi.to_string())
        print("\nKiểm nội bộ (kiem_noi_bo):\n", doi_chieu.to_string(index=False))
        print("\nĐộ lệch chiếu trạm lên đường đi (m):", dd["lech_m"].describe(percentiles=[.5, .9, .99]).round(1).to_dict())
        print("Tốc độ trung bình chuyến (km/h): min", round(td_kmh.min(), 1), "| trung vị", round(td_kmh.median(), 1),
              "| max", round(td_kmh.max(), 1), "| ngoài 8–60:", int((~td_kmh.between(*TOC_DO_HOP_LY_KMH)).sum()))
        print("\nSo sánh ba cách:\n", ss.to_string(index=False))
        print("\nKiểm điều kiện:\n", kiem.to_string(index=False))
    dat = bool(kiem.loc[kiem["dieu_kien_ke_hoach"], "dat"].all())
    print("\nA3:", "ĐẠT" if dat else "KHÔNG ĐẠT", f"| kiểm phụ: {int(kiem['dat'].sum())}/{len(kiem)} | "
          f"kiểm nội bộ: {int(doi_chieu['khop'].sum())}/{len(doi_chieu)}")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
