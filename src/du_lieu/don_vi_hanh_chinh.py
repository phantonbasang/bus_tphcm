"""Gắn mỗi trạm vào đơn vị hành chính (cấp tỉnh, cấp xã) theo địa giới từ 01/07/2025.

Nguồn: ranh giới boundary=administrative trong tệp OSM đã lưu (data/raw/osm/vietnam-latest.osm.pbf, ngày dữ liệu ghi ở
data/raw/osm/_thong_tin.json); admin_level 4 = cấp tỉnh, admin_level 6 = cấp xã (xã, phường, đặc khu). Không tải dữ liệu mới.
Trạm thuộc một vùng khi tọa độ trạm nằm trong đa giác của vùng (shapely, phép 'within').
Loại cấp xã lấy từ chữ đầu của tên: "Phường", "Xã", "Đặc khu".

Ghi data/processed/tram_don_vi_hanh_chinh.csv (ma_tram, tinh, don_vi_cap_xa, loai_cap_xa) và
outputs/bang/A10_don_vi_hanh_chinh.{csv,md}. Chạy: python -s -m src.du_lieu.don_vi_hanh_chinh
"""
from __future__ import annotations

import numpy as np
import osmium
import pandas as pd
import shapely.wkb as wkb
from shapely import STRtree, points

from src.du_lieu.lich_ngay import DATA_PROCESSED, LichChay
from src.tien_ich import DATA_RAW, OUTPUTS, ghi_bang_bam, ghi_so_lieu

TEP_OSM = DATA_RAW / "osm" / "vietnam-latest.osm.pbf"
TEP_RA = DATA_PROCESSED / "tram_don_vi_hanh_chinh.csv"
TEN_TPHCM = "Thành phố Hồ Chí Minh"


def doc_ranh_gioi() -> tuple[list, np.ndarray, np.ndarray]:
    """Đa giác, tên, cấp (4 hoặc 6) của mọi vùng hành chính cấp tỉnh và cấp xã trong tệp OSM."""
    fab = osmium.geom.WKBFactory()
    hinh, ten, cap = [], [], []
    fp = osmium.FileProcessor(str(TEP_OSM)).with_areas(osmium.filter.TagFilter(("boundary", "administrative")))
    for o in fp:
        if o.is_area() and o.tags.get("admin_level") in ("4", "6"):
            try:
                g = wkb.loads(fab.create_multipolygon(o), hex=True)
            except Exception:     # đa giác không khép kín trong OSM: bỏ qua, số trạm không gắn được sẽ báo ở bảng
                continue
            hinh.append(g)
            ten.append(o.tags.get("name", ""))
            cap.append(o.tags.get("admin_level"))
    return hinh, np.array(ten, dtype=object), np.array(cap)


def gan(kinh_do, vi_do, hinh, ten, cap, muc: str) -> np.ndarray:
    """Tên vùng cấp `muc` chứa mỗi điểm ('' nếu không thuộc vùng nào; nhiều vùng thì lấy tên nhỏ nhất theo thứ tự từ điển)."""
    idx = np.nonzero(cap == muc)[0]
    cay = STRtree([hinh[i] for i in idx])
    a, b = cay.query(points(kinh_do, vi_do), predicate="within")
    kq = np.full(len(kinh_do), "", dtype=object)
    for i, j in sorted(zip(a, b), key=lambda x: (x[0], ten[idx[x[1]]]), reverse=True):
        kq[i] = ten[idx[j]]
    return kq


def chay() -> pd.DataFrame:
    """Gắn trạm của lịch thứ Tư vào tỉnh, xã/phường; ghi tệp và bảng tổng kết."""
    from src.du_lieu.lam_sach import _ghi_md
    lich = LichChay.nap(DATA_PROCESSED / "lich_chay_T4.npz")
    hinh, ten, cap = doc_ranh_gioi()
    df = pd.DataFrame({"ma_tram": lich.ma_tram.astype(str),
                       "tinh": gan(lich.kinh_do, lich.vi_do, hinh, ten, cap, "4"),
                       "don_vi_cap_xa": gan(lich.kinh_do, lich.vi_do, hinh, ten, cap, "6")})
    df["loai_cap_xa"] = df["don_vi_cap_xa"].map(lambda s: "Đặc khu" if s.startswith("Đặc khu") else s.split(" ")[0] if s else "")
    df.to_csv(TEP_RA, index=False, encoding="utf-8")
    tk = df.groupby(["tinh", "loai_cap_xa"]).agg(so_tram=("ma_tram", "size"), so_don_vi=("don_vi_cap_xa", "nunique")).reset_index()
    tk.insert(0, "trong_tphcm", tk["tinh"] == TEN_TPHCM)
    tk = tk.sort_values(["trong_tphcm", "so_tram"], ascending=False).reset_index(drop=True)
    tep = OUTPUTS / "bang" / "A10_don_vi_hanh_chinh.csv"
    tk.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(tk, tep.with_suffix(".md"), "A10. Trạm theo đơn vị hành chính (địa giới từ 01/07/2025)",
            f"Nguồn: ranh giới hành chính OpenStreetMap trong {TEP_OSM.name}; {int(cap.size)} vùng cấp tỉnh và cấp xã đọc được.")
    ghi_bang_bam([TEP_RA], ghi_chu="A10 đơn vị hành chính của trạm")
    trong = df["tinh"] == TEN_TPHCM
    ghi_so_lieu({"A10_so_tram_trong_tphcm": int(trong.sum()), "A10_so_tram_ngoai_tphcm": int((~trong).sum()),
                 "A10_so_tram_o_xa": int((trong & (df["loai_cap_xa"] == "Xã")).sum()),
                 "A10_so_tram_o_phuong": int((trong & (df["loai_cap_xa"] == "Phường")).sum()),
                 "A10_so_tram_khong_gan_duoc": int((df["tinh"] == "").sum() + (df["don_vi_cap_xa"] == "").sum())})
    print(tk.to_string(index=False))
    print("Trạm không gắn được tỉnh:", int((df["tinh"] == "").sum()), "| không gắn được cấp xã:", int((df["don_vi_cap_xa"] == "").sum()))
    return df


if __name__ == "__main__":
    chay()
