"""H7.4 và H7.5: chọn định nghĩa trên S1 (mẫu chỉnh tham số), từ outputs/bang/E2_luoi_dinh_nghia.csv.

H7.4: bảng nhiệt k4 (%) với nới 25%, sàn 15 phút: hàng bậc đi bộ h, cột số chuyến cho thêm c, mỗi bảng con một cách phân xử;
ô ghi k4 và % A trùng B; viền đậm ô được chọn (dinh_nghia_chot.json); gạch chéo ô không đạt (k4 > 5% hoặc A trùng B > 50%).
H7.5: đánh đổi theo mức nới (cố định các tham số còn lại như định nghĩa chốt): % A ≠ B, trung vị W_A − W_B, % B chậm gấp
đôi F; vạch 25%. Chạy: python -s -m src.hinh.H7_4_5
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from src.hinh import kieu_hinh as kh
from src.tien_ich import GOC, OUTPUTS

H = [1.0, 50.0, 100.0, 200.0]
C = ["1", "2", "không giới hạn"]


def ve() -> None:
    l = pd.read_csv(OUTPUTS / "bang" / "E2_luoi_dinh_nghia.csv", dtype={"c": str})
    dn = json.loads((GOC / "giao_thuc" / "dinh_nghia_chot.json").read_text(encoding="utf-8"))
    chon = dn["dinh_nghia"]["ma"]
    g = l[(l["noi_pt"] == 25) & (l["san_phut"] == 15)]
    fig, truc = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
    for ax, px in zip(truc, ["B0", "B1", "B2"]):
        m = np.full((len(H), len(C)), np.nan)
        for i, h in enumerate(H):
            for j, c in enumerate(C):
                r = g[(g["phan_xu"] == px) & (g["h_m"] == h) & (g["c"] == c)].iloc[0]
                m[i, j] = r["k4_pt"]
                dat = r["k4_pt"] <= 5 and r["a_trung_b_pt"] <= 50
                ax.text(j, i, f"{r['k4_pt']:.1f}%\nA=B {r['a_trung_b_pt']:.0f}%".replace(".", ","), ha="center", va="center",
                        fontsize=7.5, color="white" if r["k4_pt"] > 10 else kh.MAU_CHU)
                if not dat:
                    ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, hatch="//", ec="0.6", lw=0))
                if r["dinh_nghia"] == chon:
                    ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec="black", lw=3))
        hm = ax.imshow(m, cmap="Oranges", vmin=0, vmax=20, aspect="auto")
        ax.set_xticks(range(len(C)), [f"c = {c}" if c != "không giới hạn" else "c không\ngiới hạn" for c in C], fontsize=8)
        ax.set_yticks(range(len(H)), ["h = 1 m (không làm tròn)", "h = 50 m", "h = 100 m", "h = 200 m"], fontsize=8)
        ax.set_title(f"Phân xử {px}", fontsize=10)
        ax.grid(False)
    fig.colorbar(hm, ax=truc, label="k4 (%)", shrink=0.8)
    fig.suptitle(f"Mẫu chỉnh tham số S1: định nghĩa đầu tiên đạt quy tắc theo thứ tự ghi trước là {chon} (viền đậm)",
                 fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.04, "Nới 25%, sàn 15 phút. Gạch chéo: không đạt (k4 > 5% hoặc A trùng B > 50%). Thứ tự xét: B0 → B1 → B2, "
             "trong mỗi cách h tăng dần, rồi c tăng dần.", fontsize=8, color=kh.MAU_MO)
    kh.luu(fig, "H7_4", g.drop(columns=["dau_van"]))

    d = dn["dinh_nghia"]
    h_m = 1.0 if d["h_m"] is None else float(d["h_m"])
    c = "không giới hạn" if d["c"] is None else str(d["c"])
    t = l[(l["phan_xu"] == d["phan_xu"]) & (l["san_phut"] == d["san_giay"] // 60) & (l["h_m"] == h_m) & (l["c"] == c)]
    t = t.sort_values("noi_pt")
    fig, truc = plt.subplots(1, 3, figsize=(12, 3.6))
    for ax, (cot, nhan) in zip(truc, [("k1_a_khac_b_pt", "% A ≠ B"), ("k2_trung_vi_m", "Trung vị W_A − W_B (m)"),
                                      ("b_cham_gap_doi_pt", "% B chậm gấp đôi F")]):
        ax.plot(t["noi_pt"], t[cot], "o-", color=kh.MAU_CHU)
        ax.axvline(25, color="#D55E00", ls="--", lw=1)
        ax.set_xlabel("Mức nới (%)")
        ax.set_title(nhan, fontsize=10)
    dau, cuoi = t.iloc[0], t.iloc[-1]
    fig.suptitle(f"Nới từ {dau['noi_pt']:.0f}% đến {cuoi['noi_pt']:.0f}%: A ≠ B tăng {kh.so(float(dau['k1_a_khac_b_pt']))}% → "
                 f"{kh.so(float(cuoi['k1_a_khac_b_pt']))}%, trung vị W_A − W_B {dau['k2_trung_vi_m']:.0f} → "
                 f"{cuoi['k2_trung_vi_m']:.0f} m; B chậm gấp đôi F: tối đa {kh.so(float(t['b_cham_gap_doi_pt'].max()))}%",
                 fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.05, f"S1 (mẫu chỉnh tham số). Các tham số khác như định nghĩa chốt: {d['phan_xu']}, sàn "
             f"{d['san_giay'] // 60} phút, h = {h_m:g} m, c = {c}. Vạch đứt: 25%.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_5", t.drop(columns=["dau_van"]))


if __name__ == "__main__":
    ve()
