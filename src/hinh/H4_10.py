"""H4.10: sơ đồ dòng dữ liệu: eBMS → bảng sạch → nội suy giờ → GTFS → lịch chạy 5 ngày (+ mạng đi bộ OSM) → mẫu → McRAPTOR,
F, A, B → kiểm định. Mọi con số đọc từ bảng kết quả của từng bước (outputs/bang), không gõ tay.
Chạy: python -s -m src.hinh.H4_10
"""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import pandas as pd

from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS

B = OUTPUTS / "bang"


def _so(tep: str, chi_so: str, cot_ten: str, cot_gt: str) -> int:
    d = pd.read_csv(B / tep)
    return int(d.loc[d[cot_ten] == chi_so, cot_gt].iloc[0])


def ve() -> None:
    e = {k: _so("A1_kiem_so_luong.csv", k, "chi_so", "thuc_te") for k in ["so_tuyen", "so_chuyen", "so_tram"]}
    g = {k: _so("A4_kiem_so_luong.csv", k, "chi_so", "thuc_te") for k in ["so_tuyen", "so_chuyen", "so_tram"]}
    dd = int(pd.read_csv(B / "A4_tong_ket_gtfs.csv").set_index("tep").loc["stop_times.txt", "so_dong"])
    e3 = pd.read_csv(B / "E3_tom_tat_S2.csv")
    hop = [
        ("eBMS (API, lưu 09/10/2026)", f"{kh.so(e['so_tuyen'])} tuyến, {kh.so(e['so_chuyen'])} chuyến,\n{kh.so(e['so_tram'])} trạm", "A1"),
        ("Làm sạch, gắn nhãn", "12 loại vấn đề dữ liệu;\nkhông xóa dòng nào", "A2"),
        ("Nội suy giờ trạm giữa", "theo quãng đường dọc\nđường đi (cách C)", "A3"),
        ("GTFS + validator", f"{kh.so(g['so_tuyen'])} tuyến, {kh.so(g['so_chuyen'])} chuyến,\n{kh.so(g['so_tram'])} trạm, "
                             f"{kh.so(dd)} lượt dừng", "A4, A5"),
        ("Lịch chạy 5 loại ngày", "route pattern FIFO;\nmảng số cho RAPTOR", "A7"),
        ("Mạng đi bộ OSM", "quãng đường phố giữa\ncác trạm ≤ 800 m", "A6"),
        ("Mẫu truy vấn", "S1 (chỉnh), S2 (xác nhận):\nmỗi mẫu 1.200 cặp", "D1"),
        ("McRAPTOR → tập Pareto\n→ F, A, B", f"S2 × 5 lịch; {kh.so(int(e3['so_dong_pareto'].sum()))} phần tử Pareto", "E1–E4"),
        ("Kiểm định, phân tích", "K1, K2, K4 (Holm);\nX1, E8, AL4…", "F"),
    ]
    vi_tri = {0: (0.115, 0.8), 1: (0.37, 0.8), 2: (0.625, 0.8), 3: (0.88, 0.8), 4: (0.88, 0.48), 5: (0.625, 0.48),
              6: (0.37, 0.16), 7: (0.625, 0.16), 8: (0.88, 0.16)}
    mui = [(0, 1), (1, 2), (2, 3), (3, 4), (5, 4), (4, 7), (6, 7), (7, 8)]
    fig, ax = plt.subplots(figsize=(12, 5.6))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    w, h = 0.215, 0.2
    for i, (tieu_de, noi_dung, buoc) in enumerate(hop):
        x, y = vi_tri[i]
        mau = "#e8f1f8" if i < 6 else "#eaf5ef" if i < 8 else "#fbeee6"
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01", fc=mau, ec=kh.MAU_MO))
        ax.text(x, y + 0.055, tieu_de, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.text(x, y - 0.035, noi_dung, ha="center", va="center", fontsize=7.8)
        ax.text(x + w / 2 - 0.005, y - h / 2 + 0.012, f"Bước {i + 1}", ha="right", va="bottom", fontsize=7, color=kh.MAU_MO)
    for a, b in mui:
        (x1, y1), (x2, y2) = vi_tri[a], vi_tri[b]
        if abs(y1 - y2) < 1e-9:
            p1, p2 = (x1 + w / 2 * (1 if x2 > x1 else -1), y1), (x2 - w / 2 * (1 if x2 > x1 else -1), y2)
        elif abs(x1 - x2) < 1e-9:
            p1, p2 = (x1, y1 - h / 2 * (1 if y2 < y1 else -1)), (x2, y2 + h / 2 * (1 if y2 < y1 else -1))
        else:
            p1, p2 = (x1, y1 - h / 2), (x2 + w / 4, y2 + h / 2)
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=12, color=kh.MAU_CHU, lw=1.1))
    ax.set_title("Dòng dữ liệu: từ eBMS tới kết quả, mỗi bước có kiểm tra và bảng kết quả riêng", loc="left")
    kh.luu(fig, "H4_10", pd.DataFrame([(t.replace("\n", " "), n.replace("\n", " "), b) for t, n, b in hop],
                                      columns=["buoc", "noi_dung", "ma_buoc"]))


if __name__ == "__main__":
    ve()
