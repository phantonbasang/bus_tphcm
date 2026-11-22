"""H4.7: làm sạch và chọn phạm vi bỏ đi bao nhiêu: thác nước cho tuyến, trạm, chuyến (eBMS thô → GTFS).

Mỗi bậc là một lý do, tính từ dữ liệu sạch (A2) theo đúng các bước lọc của A3 (noi_suy.chon_pham_vi) và A4 (lịch hết hạn
trước ngày đầu bộ dữ liệu). Kiểm: số cuối trùng số dòng của routes.txt, stops.txt, trips.txt.
Chạy: python -s -m src.hinh.H4_7
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.du_lieu.lam_sach import KHOA_LICH
from src.du_lieu.noi_suy import NHOM_GIU, THU_MUC_SACH
from src.hinh import kieu_hinh as kh
from src.tien_ich import GOC, OUTPUTS, ghi_so_lieu

GTFS = GOC / "data" / "gtfs"
TEN_NHOM = {"du_lich": "du lịch", "duong_song": "đường sông", "hoc_sinh": "học sinh", "metro": "metro"}


def cac_bac() -> pd.DataFrame:
    b = {k: pd.read_parquet(THU_MUC_SACH / f"{k}.parquet") for k in ["tuyen", "tram", "lich", "chuyen", "tram_theo_chieu"]}
    tuyen, tram, lich, chuyen, tc = b["tuyen"], b["tram"], b["lich"], b["chuyen"], b["tram_theo_chieu"]
    routes = pd.read_csv(GTFS / "routes.txt", dtype=str)
    stops = pd.read_csv(GTFS / "stops.txt", dtype=str)
    trips = pd.read_csv(GTFS / "trips.txt", dtype=str)
    dong = [("Tuyến", "eBMS thô", len(tuyen))]
    bo = tuyen[~tuyen["nhom_tuyen"].isin(NHOM_GIU)]
    for nhom, g in bo.groupby("nhom_tuyen"):
        dong.append(("Tuyến", f"Bỏ: tuyến {TEN_NHOM.get(nhom, nhom)}", -len(g)))
    dong.append(("Tuyến", "GTFS", len(tuyen) - len(bo)))
    assert len(tuyen) - len(bo) == len(routes)

    giu = set(tuyen.loc[tuyen["nhom_tuyen"].isin(NHOM_GIU), "route_id"])
    trong = set(stops["stop_id"])
    ngoai = tram[~tram["stop_id"].astype(str).isin(trong)]
    tram_pham_vi = set(tc.loc[tc["route_id"].isin(giu), "stop_id"].astype(str))
    ly_do = ngoai.apply(lambda r: "Bỏ: ga metro" if r["la_ga_metro"] else
                        "Bỏ: không có chuyến nào đi qua" if not r["co_chuyen_di_qua"] else
                        "Bỏ: chỉ có tuyến ngoài phạm vi đi qua" if str(r["stop_id"]) not in tram_pham_vi else "Bỏ: khác", axis=1)
    dong.append(("Trạm", "eBMS thô", len(tram)))
    for t, n in ly_do.value_counts().sort_index().items():
        dong.append(("Trạm", t, -int(n)))
    dong.append(("Trạm", "GTFS", len(tram) - len(ngoai)))
    assert len(tram) - len(ngoai) == len(stops)

    dong.append(("Chuyến", "eBMS thô", len(chuyen)))
    c1 = chuyen[chuyen["route_id"].isin(giu)]
    dong.append(("Chuyến", "Bỏ: thuộc tuyến ngoài phạm vi", len(c1) - len(chuyen)))
    lich_xuat = lich.loc[lich["dung_ngay_tai"] | lich["chua_hieu_luc"], KHOA_LICH]
    c2 = c1.merge(lich_xuat, on=KHOA_LICH, how="inner")
    dong.append(("Chuyến", "Bỏ: lịch không dùng cho ngày tải", len(c2) - len(c1)))
    het_han = int(pd.read_csv(OUTPUTS / "bang" / "A4_lich_het_han_bi_bo.csv")["so_chuyen_bo"].sum())
    dong.append(("Chuyến", "Bỏ: lịch hết hạn trước ngày đầu bộ GTFS", -het_han))
    dong.append(("Chuyến", "GTFS", len(c2) - het_han))
    assert len(c2) - het_han == len(trips)
    return pd.DataFrame(dong, columns=["doi_tuong", "buoc", "so_luong"])


def ve() -> None:
    d = cac_bac()
    fig, truc = plt.subplots(1, 3, figsize=(13, 3.8))
    for ax, (dt, g) in zip(truc, d.groupby("doi_tuong", sort=False)):
        g = g.reset_index(drop=True)
        dau = int(g.iloc[0]["so_luong"])
        muc = dau
        for i, r in g.iterrows():
            v = int(r["so_luong"])
            if i == 0 or i == len(g) - 1:
                ax.barh(i, v, color=kh.MAU_CHINH, alpha=0.8)
                ax.text(v, i, f" {kh.so(v)}", va="center", fontsize=8)
            else:
                ax.barh(i, v, left=muc, color="#D55E00", alpha=0.8)
                ax.text(muc, i, f" {kh.so(v)}", va="center", fontsize=8)
                muc += v
        ax.set_yticks(range(len(g)), g["buoc"], fontsize=8)
        ax.invert_yaxis()
        cuoi = int(g.iloc[-1]["so_luong"])
        ax.set_xlim(cuoi * 0.9 if dt != "Tuyến" else 0, dau * 1.06)
        ax.set_title(f"{dt}: giữ {kh.so(cuoi)}/{kh.so(dau)} ({kh.so(100 * cuoi / dau)}%)", fontsize=10)
        ax.grid(axis="y", visible=False)
    fig.suptitle("Phần bị bỏ chủ yếu nằm ngoài phạm vi xe buýt thường (du lịch, học sinh, metro, đường sông), không phải dữ liệu lỗi", fontweight="bold", x=0.01,
                 ha="left")
    fig.tight_layout()
    kh.luu(fig, "H4_7", d)
    ma = {"Tuyến": "tuyen", "Trạm": "tram", "Chuyến": "chuyen"}
    ghi_so_lieu({f"H4_7_{ma[r.doi_tuong]}_{i}": int(r.so_luong) for i, r in d.iterrows()})


if __name__ == "__main__":
    ve()
