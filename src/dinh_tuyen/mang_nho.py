"""Mạng nhỏ dựng tay hoặc sinh ngẫu nhiên, ở đúng cấu trúc LichChay, cho các phép kiểm (phép kiểm 16, mô hình đi bộ).

Sinh ngẫu nhiên (đặc tả mục 3.5, hạt giống 20261213): 5–15 trạm trong ô 1,5 km × 1,5 km; khoảng cách đi bộ là khoảng cách
Euclid (thỏa bất đẳng thức tam giác như quãng đường ngắn nhất); 2–5 tuyến, mỗi tuyến 3–8 trạm, đôi khi kèm chiều ngược lại
(để có cơ hội quay đầu); mỗi tuyến 1–4 chuyến cùng thời gian chạy (thỏa FIFO); một số vị trí không cho lên hoặc không cho
xuống (để kiểm điều kiện 5, 6 của quy tắc quay đầu).
"""
from __future__ import annotations

import numpy as np

from src.du_lieu.lich_ngay import LichChay

HAT_GIONG_PHEP_KIEM_16 = 20261213
BAN_KINH_LUU = 800.0


def tao_lich(toa_do: np.ndarray, cac_tuyen: list[dict], ban_kinh_luu: float = BAN_KINH_LUU,
             khoang_cach: dict | None = None) -> LichChay:
    """Dựng LichChay từ tọa độ trạm (n × 2, mét) và danh sách tuyến.

    Mỗi tuyến: {"tram": [...], "gio_di": mảng (số chuyến × số trạm), "len": [...], "xuong": [...], "route_id": str}.
    khoang_cach: {(a, b): mét} để đặt tay quãng đi bộ (mặc định: Euclid ≤ ban_kinh_luu giữa mọi cặp).
    """
    n = len(toa_do)
    if khoang_cach is None:
        khoang_cach = {}
        for a in range(n):
            for b in range(n):
                d = float(np.hypot(*(toa_do[a] - toa_do[b])))
                if a != b and d <= ban_kinh_luu:
                    khoang_cach[(a, b)] = d
    di_bo_tram, di_bo_met = [], []
    for a in range(n):
        ke = sorted(((m, b) for (x, b), m in khoang_cach.items() if x == a))
        di_bo_tram.append(np.array([b for _, b in ke], dtype=np.int32))
        di_bo_met.append(np.rint(np.array([m for m, _ in ke], dtype=np.float64)).astype(np.float32))   # mét nguyên, như A7
    tuyen_tram, tuyen_len, tuyen_xuong, gio_di, ma_chuyen = [], [], [], [], []
    for r, t in enumerate(cac_tuyen):
        gd = np.asarray(t["gio_di"], dtype=np.int32)
        gd = gd[np.lexsort(gd.T[::-1])]
        tuyen_tram.append(np.asarray(t["tram"], dtype=np.int32))
        tuyen_len.append(np.asarray(t.get("len", [True] * len(t["tram"])), dtype=bool))
        tuyen_xuong.append(np.asarray(t.get("xuong", [True] * len(t["tram"])), dtype=bool))
        gio_di.append(gd)
        ma_chuyen.append(np.array([f"{r}_{c}" for c in range(len(gd))]))
    cap = [(int(p), r, v) for r, ts in enumerate(tuyen_tram) for v, p in enumerate(ts.tolist())]
    tram_tuyen = [np.array([(r, v) for p2, r, v in cap if p2 == p], dtype=np.int32).reshape(-1, 2) for p in range(n)]
    return LichChay(ngay="2026-10-14", ma_tram=np.array([str(i) for i in range(n)]),
                    vi_do=toa_do[:, 1] / 111320.0, kinh_do=toa_do[:, 0] / 111320.0,
                    tuyen_route_id=np.array([t.get("route_id", str(r)) for r, t in enumerate(cac_tuyen)]),
                    tuyen_huong=np.zeros(len(cac_tuyen), dtype=np.int8), tuyen_tram=tuyen_tram, tuyen_len=tuyen_len,
                    tuyen_xuong=tuyen_xuong, gio_den=[g.copy() for g in gio_di], gio_di=gio_di, ma_chuyen=ma_chuyen,
                    lech_ngay=[np.zeros(len(g), dtype=np.int8) for g in gio_di], tram_tuyen=tram_tuyen,
                    di_bo_tram=di_bo_tram, di_bo_met=di_bo_met)


def sinh_mang(rng: np.random.Generator):
    """Một mạng ngẫu nhiên và một truy vấn (lịch, trạm đi, trạm đến, giờ xuất phát)."""
    n = int(rng.integers(5, 16))
    toa_do = rng.uniform(0, 1500, size=(n, 2))
    cac_tuyen = []
    for r in range(int(rng.integers(2, 6))):
        L = int(rng.integers(3, min(8, n) + 1))
        tram = rng.choice(n, size=L, replace=False).tolist()
        doan = rng.integers(60, 301, size=L - 1)
        so_chuyen = int(rng.integers(1, 5))
        xuat = 6 * 3600 + rng.integers(0, 1800) + np.cumsum(np.r_[0, rng.integers(300, 901, size=so_chuyen - 1)])
        for chieu, ds in ((0, tram), (1, tram[::-1])):
            if chieu == 1 and rng.random() < 0.5:
                continue
            d = doan if chieu == 0 else doan[::-1]
            gd = xuat[:, None] + np.r_[0, np.cumsum(d)][None, :]
            if chieu == 1:
                gd = gd + int(rng.integers(0, 1800))
            cac_tuyen.append({"tram": ds, "gio_di": gd, "route_id": f"R{r}",
                              "len": (rng.random(L) > 0.15).tolist(), "xuong": (rng.random(L) > 0.15).tolist()})
    a, b = (int(x) for x in rng.choice(n, size=2, replace=False))
    return tao_lich(toa_do, cac_tuyen), a, b, 6 * 3600
