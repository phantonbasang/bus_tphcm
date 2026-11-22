"""H5.4: quay đầu vô ích trông thế nào: một ví dụ thật, hai hành trình trước và sau quy tắc quay đầu.

Tìm tất định: duyệt S1 theo mã truy vấn trên lịch chính; với mỗi truy vấn chạy McRAPTOR tắt quy tắc quay đầu, lấy hành trình
Pareto đầu tiên có một lần chuyển mà quy tắc (mo_rong_an_toan) bỏ hoặc hạn chế rồi xuống sau q; đặt cạnh hành trình cùng
(T, K, W) khi bật quy tắc (phép kiểm 17: tập Pareto như nhau). Bản đồ nhỏ theo kiểu kieu_hinh (không nền tải về).
Chạy: python -s -m src.hinh.H5_4
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.danh_gia.e1_pareto import _lich, doc_mau
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import ThamSo
from src.dinh_tuyen.quay_dau import BO, CHI_XUONG_TAI_Q, xet_quay_dau
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.hinh import mau_sac as ms
from src.tien_ich import ghi_so_lieu

SO_TOI_DA = 400


def vi_pham(lich, kc, cac_chang, ts) -> int | None:
    """Chỉ số chặng xe vi phạm quy tắc quay đầu (bị bỏ, hoặc bị hạn chế mà xuống sau q); None nếu không có."""
    xe, d = None, 0.0
    for k, c in enumerate(cac_chang):
        if c["loai"] == "bo":
            d = kc.d(int(c["tu"]), int(c["den"]))
            continue
        kq = xet_quay_dau(lich, ts, kc, xe, d, c["tuyen"], c["vi_tri_len"], c["chuyen"])
        if kq == BO or (kq == CHI_XUONG_TAI_Q and c["vi_tri_xuong"] != c["vi_tri_len"] + 1):
            return k
        xe, d = (c["tuyen"], c["chuyen"], c["vi_tri_len"], c["vi_tri_xuong"]), 0.0
    return None


def tim_vi_du():
    lich, kc = _lich(LICH_CHINH)
    bat, tat = ThamSo(), ThamSo(quay_dau="tat")
    for q in doc_mau("S1").head(SO_TOI_DA).itertuples():
        a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
        kt = mcraptor(lich, a, b, g, tat, kc=kc)
        for t, sx, w, ma in kt.pareto():
            ct = kt.hanh_trinh(ma)
            k = vi_pham(lich, kc, ct, bat)
            if k is None:
                continue
            kb = mcraptor(lich, a, b, g, bat, kc=kc)
            cb = next(kb.hanh_trinh(m2) for t2, s2, w2, m2 in kb.pareto() if (t2, s2, round(w2)) == (t, sx, round(w)))
            return lich, q.ma_truy_van, (int(t), int(sx), int(round(w))), ct, cb, k
    raise RuntimeError("Không tìm thấy ví dụ trong số truy vấn đã duyệt")


def _toa_do(lich, cac_chang):
    ra = []
    for c in cac_chang:
        tram = lich.tuyen_tram[c["tuyen"]][c["vi_tri_len"]:c["vi_tri_xuong"] + 1] if c["loai"] == "xe" else [c["tu"], c["den"]]
        ra.append((lich.kinh_do[tram], lich.vi_do[tram], c))
    return ra


def ve() -> None:
    lich, ma, (t, sx, w), ct, cb, k = tim_vi_du()
    xe_truoc = [c for c in ct[:k] if c["loai"] == "xe"][-1]
    u = ct[k]
    r, i_vt = xe_truoc["tuyen"], xe_truoc["vi_tri_xuong"]
    tram = {"p": int(lich.tuyen_tram[r][i_vt - 1]), "i": int(lich.tuyen_tram[r][i_vt]),
            "j": int(lich.tuyen_tram[u["tuyen"]][u["vi_tri_len"]]), "q": int(lich.tuyen_tram[u["tuyen"]][u["vi_tri_len"] + 1])}
    x0 = np.array([lich.kinh_do[v] for v in tram.values()]); y0 = np.array([lich.vi_do[v] for v in tram.values()])
    le = max(np.ptp(x0), np.ptp(y0), 0.002) * 0.9
    khung = (x0.min() - le, x0.max() + le, y0.min() - le, y0.max() + le)
    fig, truc = plt.subplots(1, 2, figsize=(11, 5))
    du = []
    for ax, cac, ten, mau in [(truc[0], ct, "Tắt quy tắc", "#D55E00"), (truc[1], cb, "Bật quy tắc", ms.F)]:
        trong = ((lich.kinh_do > khung[0]) & (lich.kinh_do < khung[1]) & (lich.vi_do > khung[2]) & (lich.vi_do < khung[3]))
        ax.scatter(lich.kinh_do[trong], lich.vi_do[trong], s=8, color="0.82", zorder=0)
        for n, (x, y, c) in enumerate(_toa_do(lich, cac)):
            loi = cac is ct and n == k
            rid = str(lich.tuyen_route_id[c["tuyen"]]) if c["loai"] == "xe" else ""
            ax.plot(x, y, color="#000000" if loi else mau, lw=3 if c["loai"] == "xe" else 1.6,
                    ls="-" if c["loai"] == "xe" else "--", marker="o", ms=4, zorder=2,
                    label=(f"tuyến {rid}" + (" (lần chuyển bị bỏ)" if loi else "")) if c["loai"] == "xe" else "đi bộ")
            du.append({"phien_ban": ten, "chang": n, "loai": c["loai"], "route_id": rid, "chang_vi_pham": loi})
        for nhan, v in tram.items():
            ax.annotate(nhan, (lich.kinh_do[v], lich.vi_do[v]), xytext=(6, 6) if nhan in "jq" else (6, -16), textcoords="offset points", fontsize=12,
                        fontweight="bold", zorder=5)
        ax.set_xlim(khung[0], khung[1]); ax.set_ylim(khung[2], khung[3])
        kh.truc_ban_do(ax)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
        handles, labels = ax.get_legend_handles_labels()
        uniq = dict(zip(labels, handles))
        ax.legend(uniq.values(), uniq.keys(), fontsize=7.5, loc="lower left")
        tuyen = " → ".join(str(lich.tuyen_route_id[c["tuyen"]]) for c in cac if c["loai"] == "xe")
        ax.set_title(f"{ten}: {tuyen}", fontsize=10)
    fig.suptitle(f"Quay đầu vô ích ({ma}): đi tới i rồi lên chuyến chiều về ở j để qua q, trong khi xuống ở p rồi lên ở q "
                 f"không tệ hơn;\nquy tắc bỏ lần chuyển đó, tập Pareto không đổi (T = {t / 60:.1f} phút, {sx} chuyến, W = {w} m)"
                 .replace(".", ",", 1), fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.02, "Phóng to quanh lần chuyển: p là trạm ngay trước i trên chuyến đang đi; q là trạm ngay sau j trên "
             "chuyến mới. Nét đen: lần chuyển bị quy tắc bỏ. Lịch chính, mẫu S1.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H5_4", pd.DataFrame(du))
    ghi_so_lieu({"H5_4_ma_truy_van": ma})


if __name__ == "__main__":
    ve()
