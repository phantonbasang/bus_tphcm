"""H4.9: mẫu có phủ khắp thành phố không: bản đồ trạm đi của S1, S2 trên nền mọi trạm; trạm ở xã (vùng ven, phụ lục 01) tô
đậm hơn để thấy ranh vùng ven. Kiểu bản đồ như kieu_hinh (không nền tải về; không vẽ Côn Đảo).
Chạy: python -s -m src.hinh.H4_9
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, LichChay
from src.hinh import kieu_hinh as kh
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import GOC


def ve() -> None:
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{LICH_CHINH}.npz")
    tram = pd.DataFrame({"ma_tram": lich.ma_tram.astype(str), "vi_do": lich.vi_do, "kinh_do": lich.kinh_do})
    dv = pd.read_csv(GOC / "data" / "processed" / "tram_don_vi_hanh_chinh.csv", dtype={"ma_tram": str})
    tram = tram.merge(dv, on="ma_tram", how="left")
    tram = tram[tram["vi_do"] > kh.VI_DO_CON_DAO]
    fig, ax = plt.subplots(figsize=(8, 7.5))
    pho = tram[tram["loai_cap_xa"] == "Phường"]
    xa = tram[tram["loai_cap_xa"] != "Phường"]
    ax.scatter(pho["kinh_do"], pho["vi_do"], s=1.5, color="#d9d8d3", linewidths=0, label="Trạm ở phường")
    ax.scatter(xa["kinh_do"], xa["vi_do"], s=1.5, color="#a8a6a0", linewidths=0, label="Trạm ở xã hoặc ngoài TP.HCM (vùng ven)")
    du = []
    for ten, mau, hinh in [("S1", "#56B4E9", "o"), ("S2", "#000000", "^")]:
        m = pd.read_csv(THU_MUC_MAU / f"truy_van_{ten}.csv", dtype={"ma_tram_di": str})
        t = tram[tram["ma_tram"].isin(set(m["ma_tram_di"]))]
        ax.scatter(t["kinh_do"], t["vi_do"], s=6, marker=hinh, facecolors="none", edgecolors=mau, linewidths=0.6,
                   label=f"Trạm đi {ten} ({kh.so(len(t))} trạm)")
        du.append(t.assign(mau=ten)[["mau", "ma_tram", "kinh_do", "vi_do", "loai_cap_xa"]])
    kh.truc_ban_do(ax)
    d = pd.concat(du)
    ty_xa = {m: 100 * float((d[d["mau"] == m]["loai_cap_xa"] != "Phường").mean()) for m in ("S1", "S2")}
    ax.set_title(f"Trạm đi của S1, S2 rải khắp mạng lưới, cả vùng ven ({kh.so(ty_xa['S1'])}% và {kh.so(ty_xa['S2'])}% trạm đi ở xã hoặc ngoài TP.HCM)")
    ax.legend(fontsize=8, loc="upper right", markerscale=2)
    kh.ghi_chu(ax, "Không vẽ trạm ở Côn Đảo (ngoài quần thể nghiên cứu).")
    kh.luu(fig, "H4_9", d)


if __name__ == "__main__":
    ve()
