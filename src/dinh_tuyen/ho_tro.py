"""Điểm Pareto có hỗ trợ và không hỗ trợ (đặc tả mục 7.4; Marler & Arora 2010; Miettinen 1999).

Chuẩn hóa T, K, W về [0, 1] theo min–max trong tập Pareto của từng cặp. Điểm x có hỗ trợ khi tồn tại trọng số w ≥ 10⁻⁶,
Σw = 1, sao cho w·(f_j − f_x) ≥ 0 với mọi j trong P (x tối ưu theo tổng có trọng số w). Giải bằng quy hoạch tuyến tính
scipy.optimize.linprog, phương pháp "highs". Tập có một phần tử: không xét (trả None).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import linprog

W_NHO_NHAT = 1e-6


def chuan_hoa(diem: np.ndarray) -> np.ndarray:
    """Min–max từng cột về [0, 1]; cột hằng số thành 0."""
    diem = np.asarray(diem, float)
    lo, hi = diem.min(axis=0), diem.max(axis=0)
    rong = np.where(hi > lo, hi - lo, 1.0)
    return (diem - lo) / rong


def co_ho_tro(diem: np.ndarray, x: int) -> bool | None:
    """Điểm thứ x của tập Pareto `diem` (n × số tiêu chí) có hỗ trợ không. None nếu n = 1."""
    diem = np.asarray(diem, float)
    if len(diem) < 2:
        return None
    f = chuan_hoa(diem)
    d = f - f[x]                                   # w·d_j ≥ 0  ⇔  −d_j·w ≤ 0
    so_tc = f.shape[1]
    kq = linprog(c=np.zeros(so_tc), A_ub=-d, b_ub=np.zeros(len(d)), A_eq=np.ones((1, so_tc)), b_eq=[1.0],
                 bounds=[(W_NHO_NHAT, 1.0)] * so_tc, method="highs")
    return bool(kq.status == 0)
