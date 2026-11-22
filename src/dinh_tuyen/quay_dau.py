"""Quy tắc U-turn mở rộng (giao thức v2, mục 12.4) và phép đếm số lần chuyển bị bỏ.

Ký hiệu: hành khách đi chuyến t (tuyến RAPTOR r, chuyến c), lên tại vị trí v_len, xuống tại vị trí i;
đi bộ d(i, j) (0 nếu cùng trạm) rồi lên chuyến u (tuyến r2) tại vị trí j.
p = trạm ở vị trí i−1 trên t, q = trạm ở vị trí j+1 trên u. Quy tắc (quyết định 20/11/2026), đủ sáu điều kiện:
  (1) v_len ≤ i − 2;  (2) d(p, q) ≤ r;  (3) giờ tới p của t + giây_đi_bộ(d(p, q)) + đệm ≤ giờ đi tại q của u;
  (4) d(p, q) ≤ d(i, j);  (5) p cho xuống trên t;  (6) q cho lên trên u.
Khi đủ: vẫn được lên u tại j nhưng chỉ được xuống tại q (mọi điểm xuống sau q bị bỏ).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo, giay_di_bo

BO = "bo"                     # bỏ hẳn lần lên xe này
CHI_XUONG_TAI_Q = "chi_q"     # (bản an toàn) được lên nhưng chỉ được xuống tại q


def xet_quay_dau(lich, ts: ThamSo, kc: BangKhoangCach, xe_truoc, d_ij: float, r2: int, j: int, u: int):
    """Xét lần lên chuyến u (tuyến r2, vị trí j) sau chặng xe xe_truoc = (r, c, v_len, i).

    Trả về None (không áp quy tắc), BO, hoặc CHI_XUONG_TAI_Q (chỉ ở chế độ mo_rong_an_toan).
    """
    if ts.quay_dau == "tat" or xe_truoc is None:
        return None
    r, c, v_len, i = xe_truoc
    if v_len > i - 2:                                                    # (1)
        return None
    p = int(lich.tuyen_tram[r][i - 1])
    q = int(lich.tuyen_tram[r2][j + 1])
    d_pq = kc.d(p, q)
    if d_pq > ts.ban_kinh_di_bo or d_pq > d_ij:                          # (2), (4)
        return None
    if int(lich.gio_den[r][c, i - 1]) + int(giay_di_bo(d_pq, ts)) + ts.dem_len_xe > int(lich.gio_di[r2][u, j + 1]):  # (3)
        return None
    if ts.quay_dau == "mo_rong":
        return BO
    # mo_rong_an_toan: J' phải đi được (xuống ở p, lên ở q) và không ghép hai chặng đi bộ
    if not (lich.tuyen_xuong[r][i - 1] and lich.tuyen_len[r2][j + 1]):
        return None
    return CHI_XUONG_TAI_Q


def dem_lan_chuyen_bi_bo(lich, ts: ThamSo) -> pd.DataFrame:
    """Đếm trên toàn lịch các lần chuyển (t, i) → (u, j) và số lần bị bỏ theo Witt nguyên bản và theo bản mở rộng.

    Tập lần chuyển (theo cách dựng của Witt 2015, Algorithm 1): với mỗi chuyến t, mỗi vị trí i ≥ 1 cho xuống, mỗi trạm j
    trong bán kính đi bộ (kể cả chính trạm đó, d = 0), mỗi tuyến r2 qua j tại vị trí cho lên (không phải trạm cuối):
    chuyến u sớm nhất kịp lên (giờ tới + giây đi bộ + đệm ≤ giờ đi). Bỏ trường hợp u chính là t.
    - Witt nguyên bản: p = q và giờ tới p + đệm ≤ giờ đi tại q (không có điều kiện (1), (4) vì d = 0).
    - Mở rộng: điều kiện (2)–(6) cho mọi chuyến; điều kiện (1) phụ thuộc chỗ lên xe của từng hành khách nên ở đây
      chỉ đòi i ≥ 2 (có ít nhất một chỗ lên thỏa (1)). Lần chuyển bị bỏ ở đây là bỏ mọi điểm xuống sau q.
    """
    kc = BangKhoangCach(lich)
    tong = witt = mo_rong = 0
    dem = ts.dem_len_xe
    for r in range(lich.so_tuyen):
        tram_r, den_r = lich.tuyen_tram[r], lich.gio_den[r]
        xuong_r = lich.tuyen_xuong[r]
        so_c = den_r.shape[0]
        for i in range(1, len(tram_r)):
            if not xuong_r[i]:
                continue
            s_i = int(tram_r[i])
            ke = [(s_i, 0.0)] + [(int(b), float(m)) for b, m in zip(lich.di_bo_tram[s_i], lich.di_bo_met[s_i])
                                 if m <= ts.ban_kinh_di_bo]
            p = int(tram_r[i - 1]) if i >= 1 else None
            for j_tram, d_ij in ke:
                toi = den_r[:, i].astype(np.int64) + int(giay_di_bo(d_ij, ts)) + dem
                for r2, j in lich.tram_tuyen[j_tram].tolist():
                    tram2 = lich.tuyen_tram[r2]
                    if j >= len(tram2) - 1 or not lich.tuyen_len[r2][j]:
                        continue
                    di2 = lich.gio_di[r2]
                    u = np.searchsorted(di2[:, j], toi, side="left")
                    co = u < di2.shape[0]
                    if r2 == r:
                        co &= u != np.arange(so_c)
                    n = int(co.sum())
                    if n == 0:
                        continue
                    tong += n
                    if i < 2 and p is None:
                        continue
                    q = int(tram2[j + 1])
                    d_pq = kc.d(p, q)
                    tp = den_r[:, i - 1].astype(np.int64)
                    dq = np.where(co, di2[np.minimum(u, di2.shape[0] - 1), j + 1], 0).astype(np.int64)
                    if p == q:
                        witt += int((co & (tp + dem <= dq)).sum())
                    if (i >= 2 and d_pq <= ts.ban_kinh_di_bo and d_pq <= d_ij
                            and xuong_r[i - 1] and lich.tuyen_len[r2][j + 1]):
                        mo_rong += int((co & (tp + int(giay_di_bo(d_pq, ts)) + dem <= dq)).sum())
    return pd.DataFrame([
        ("Tổng số lần chuyển (t, i) → (u, j) trên lịch", tong),
        ("Bị bỏ theo quy tắc Witt nguyên bản (p = q)", witt),
        ("Bị bỏ theo quy tắc U-turn mở rộng (điều kiện 2–6, i ≥ 2)", mo_rong),
    ], columns=["chi_so", "so_luong"])
