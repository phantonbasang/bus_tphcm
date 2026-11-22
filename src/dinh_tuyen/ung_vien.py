"""Sinh tập hành trình ứng viên giữa hai trạm bằng RAPTOR, có chọn trạm lên và trạm xuống (thuật toán so sánh ở E7).

Khách xuất phát tại tram_di, muốn tới tram_den; có thể lên xe ngay tại tram_di hoặc đi bộ tới trạm khác trong bán kính, và
xuống xe tại tram_den hoặc ở trạm gần đó rồi đi bộ. Với mỗi trạm lên chạy RAPTOR một lần; với mỗi trạm xuống và mỗi số
chuyến xe lấy hành trình đến sớm nhất. Mỗi hành trình đều có thật trong lịch chạy. Tập này chứa hành trình nhanh nhất và
hành trình ít chuyến nhất, nhưng quãng đi bộ khi chuyển tuyến chưa được tối thiểu hóa, nên không bảo đảm chứa B.
Chuyển từ code của đề tài, giữ nguyên cách tính; W là mét nguyên như bảng đi bộ của lịch.
"""
from __future__ import annotations

import numpy as np

from src.dinh_tuyen.mo_hinh import giay_di_bo
from src.dinh_tuyen.raptor import raptor


def tram_gan(lich, tram, tham_so) -> dict[int, float]:
    """Các trạm đi bộ tới được từ một trạm trong bán kính: {trạm: mét}, gồm chính nó với 0 mét."""
    trong = lich.di_bo_met[tram] <= tham_so.ban_kinh_di_bo
    gan = {int(i): float(m) for i, m in zip(lich.di_bo_tram[tram][trong], lich.di_bo_met[tram][trong])}
    gan[int(tram)] = 0.0
    return gan


def met_di_bo(lich, tu, den) -> float:
    return float(lich.di_bo_met[tu][np.nonzero(lich.di_bo_tram[tu] == den)[0][0]])


def chang_di_bo(tu, den, gio_bat_dau, met, tham_so) -> dict:
    return {"loai": "bo", "tu": int(tu), "den": int(den), "gio_bat_dau": int(gio_bat_dau),
            "gio_ket_thuc": int(gio_bat_dau + giay_di_bo(met, tham_so))}


def hanh_trinh_ung_vien(lich, tram_di, tram_den, gio_xuat_phat, tham_so) -> list[dict]:
    """Danh sách ứng viên: dict T (giây), S (số chuyến xe), W (mét), cac_chang."""
    tram_len = tram_gan(lich, tram_di, tham_so)
    tram_xuong = tram_gan(lich, tram_den, tham_so)
    ra = []
    if tram_den in tram_len and tram_den != tram_di:
        met = tram_len[tram_den]
        c = chang_di_bo(tram_di, tram_den, gio_xuat_phat, met, tham_so)
        ra.append({"T": c["gio_ket_thuc"] - gio_xuat_phat, "S": 0, "W": met, "cac_chang": [c]})
    for a, met_a in tram_len.items():
        dau = [] if a == tram_di else [chang_di_bo(tram_di, a, gio_xuat_phat, met_a, tham_so)]
        gio_tai_a = dau[0]["gio_ket_thuc"] if dau else gio_xuat_phat
        kq = raptor(lich, a, gio_tai_a, tham_so, di_bo_tu_tram_di=False)
        for e, met_e in tram_xuong.items():
            for so_chuyen, gio_xuong in kq.xuong_xe(e):
                giua = kq.hanh_trinh(e, so_chuyen, ket_thuc_bang_xe=True)
                cuoi = [] if e == tram_den else [chang_di_bo(e, tram_den, gio_xuong, met_e, tham_so)]
                met_chuyen = sum(met_di_bo(lich, c["tu"], c["den"]) for c in giua if c["loai"] == "bo")
                gio_den = cuoi[0]["gio_ket_thuc"] if cuoi else gio_xuong
                ra.append({"T": gio_den - gio_xuat_phat, "S": so_chuyen, "W": met_a + met_chuyen + met_e,
                           "cac_chang": dau + giua + cuoi})
    return ra


def loc_pareto(ung_vien: list[dict]) -> list[dict]:
    """Bỏ ứng viên bị trội hoặc trùng giá trị (T, S, W)."""
    gt = {(u["T"], u["S"], u["W"]): u for u in sorted(ung_vien, key=lambda u: (u["T"], u["S"], u["W"]))}
    k = list(gt)
    return [gt[x] for x in k if not any(y != x and y[0] <= x[0] and y[1] <= x[1] and y[2] <= x[2] for y in k)]
