"""Mười bảy phép kiểm phần mềm (Brief thuật toán, mục B.2; đặc tả mục 9, 12.4) và ba phép kiểm phụ (Brief A1, A2, A3).

Mỗi hàm kiểm trả về {mã phép kiểm: [số ca, số ca sai, ví dụ lỗi]}. Hàm `chay` chạy đủ bộ (song song theo truy vấn, đủ 5 lịch
trên mẫu M0, hoặc S1 khi đã có) và ghi Bảng 7.1 vào outputs/bang/C_phep_kiem.{csv,md}. Pytest gọi cùng các hàm này trên
tập con (bản nhanh) hoặc đủ bộ (bản chậm).
Chạy đủ bộ: python -m src.dinh_tuyen.kiem_thuat_toan
"""
from __future__ import annotations

import dataclasses
import json
import sys
import time
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

from src.dinh_tuyen.chi_phi import chi_phi, chon_chi_phi_nho_nhat, tim_chi_phi_nho_nhat
from src.dinh_tuyen.chon import D1, DinhNghia, chon_phuong_an, omega
from src.dinh_tuyen.dijkstra import den_som_nhat, den_som_nhat_theo_so_chuyen
from src.dinh_tuyen.ho_tro import co_ho_tro
from src.dinh_tuyen.mang_nho import HAT_GIONG_PHEP_KIEM_16, sinh_mang, tao_lich
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import (VO_CUC, BangKhoangCach, ThamSo, giay_di_bo, kiem_hanh_trinh, met_di_bo,
                                    tinh_tieu_chi)
from src.dinh_tuyen.nhieu_nhan import pareto_ba_tieu_chi
from src.dinh_tuyen.phuong_an import tim_phuong_an
from src.dinh_tuyen.raptor import raptor
from src.dinh_tuyen.vet_can import lam_tron_pareto, vet_can
from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, NAM_LOAI_NGAY, LichChay
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_so_lieu

TEN_PHEP_KIEM = {
    "01": "RAPTOR = Dijkstra phụ thuộc thời gian (T* và giờ đến theo từng số chuyến)",
    "02": "McRAPTOR tắt đi bộ = RAPTOR",
    "03": "McRAPTOR = Dijkstra nhiều nhãn (tập giá trị Pareto)",
    "04": "Hàm ứng dụng = chọn từ tập Pareto đầy đủ (8 định nghĩa)",
    "05": "Mọi hành trình Pareto đi được theo lịch",
    "06": "Đi bộ đường phố ≥ đường thẳng; đối xứng; bất đẳng thức tam giác",
    "07": "Truy vấn tại tọa độ trạm = truy vấn trạm tới trạm",
    "08": "Không hành trình Pareto nào dùng lần chuyển bị hạn chế (quay đầu) rồi xuống sau q",
    "09": "F, A, B thuộc P; A, B thuộc Ω; B thuộc tập ứng viên",
    "10": "Cùng hạt giống, cùng dữ liệu: cùng kết quả",
    "11": "min C trên P = Dijkstra chi phí tổng quát (hệ số chờ 1)",
    "12": "Phát hiện đúng điểm không hỗ trợ trên ví dụ biết trước",
    "13": "Tập Pareto không đổi khi so W ở 1 m và 0,01 m",
    "14": "Mọi route pattern thỏa FIFO (5 lịch)",
    "15": "Ba quan hệ đơn điệu: bán kính 800 m, thêm chuyến, đi sớm hơn",
    "16": "500 mạng nhỏ: McRAPTOR = Dijkstra nhiều nhãn = liệt kê vét cạn",
    "17": "Bật và tắt quy tắc quay đầu cho cùng tập Pareto (5 lịch)",
    "P1": "Phụ (Brief A1): mô hình đi bộ một đoạn ≤ r trên mạng dựng tay",
    "P2": "Phụ (Brief A2): T, số chuyến, W tính lại từ các chặng khớp nhãn",
    "P3": "Phụ (Brief A3): các phần tử của tập Pareto không trội nhau",
}
CAC_DINH_NGHIA = [DinhNghia(), DinhNghia(phan_xu="B0"), DinhNghia(phan_xu="B2"), DinhNghia(h=None),
                  DinhNghia(c=None), DinhNghia(noi=0.0, san_giay=0), DinhNghia(noi=1.0, h=200.0, c=1, phan_xu="B2"), D1]
CAC_HE_SO = [(2.0, 10.0), (2.0, 15.0), (3.0, 30.0)]   # (m, P phút): OTP, Madrid, một điểm xa


def _them(kq, ma, sai, vi_du=None):
    kq[ma][0] += 1
    if sai:
        kq[ma][1] += 1
        if vi_du is not None and len(kq[ma][2]) < 3:
            kq[ma][2].append(vi_du)


def _moi():
    return defaultdict(lambda: [0, 0, []])


_LICH: dict = {}


def nap_lich(ngay: str) -> tuple[LichChay, BangKhoangCach]:
    """Lịch chạy và bảng khoảng cách của một loại ngày (nhớ trong tiến trình)."""
    if ngay not in _LICH:
        lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
        _LICH[ngay] = (lich, BangKhoangCach(lich))
    return _LICH[ngay]


def vi_pham_quay_dau(lich, cac_chang, ts: ThamSo) -> bool:
    """Viết độc lập với quay_dau.py: hành trình có dùng lần chuyển đủ sáu điều kiện rồi xuống u sau q không."""
    xe = [(i, c) for i, c in enumerate(cac_chang) if c["loai"] == "xe"]
    for (i1, t), (i2, u) in zip(xe[:-1], xe[1:]):
        if i2 - i1 > 2:
            continue
        r, v_len, i = t["tuyen"], t["vi_tri_len"], t["vi_tri_xuong"]
        r2, j, w = u["tuyen"], u["vi_tri_len"], u["vi_tri_xuong"]
        d_ij = met_di_bo(lich, cac_chang[i1 + 1]["tu"], cac_chang[i1 + 1]["den"]) if i2 - i1 == 2 else 0.0
        if v_len > i - 2 or w <= j + 1:
            continue
        p, q = int(lich.tuyen_tram[r][i - 1]), int(lich.tuyen_tram[r2][j + 1])
        d_pq = 0.0 if p == q else met_di_bo(lich, p, q)
        if d_pq > ts.ban_kinh_di_bo or d_pq > d_ij:
            continue
        if not (lich.tuyen_xuong[r][i - 1] and lich.tuyen_len[r2][j + 1]):
            continue
        if lich.gio_den[r][t["chuyen"], i - 1] + int(giay_di_bo(d_pq, ts)) + ts.dem_len_xe <= lich.gio_di[r2][u["chuyen"], j + 1]:
            return True
    return False


def kiem_truy_van(viec) -> dict:
    """Phép kiểm 1, 2, 3 (nếu yêu cầu), 4, 5, 8, 9, 13, P2, P3, 11 (nếu yêu cầu) cho một truy vấn trên một lịch."""
    ngay, ma, a, b, g, lam_03, lam_11 = viec
    lich, kc = nap_lich(ngay)
    ts = ThamSo()
    kq = _moi()
    # 01: RAPTOR và Dijkstra
    rp = raptor(lich, a, g, ts, tram_den=b)
    dj = den_som_nhat(lich, a, g, ts, tram_den=b)
    _them(kq, "01", int(rp.gio_den[b]) != int(dj.gio_den[b]), (ngay, ma, "T*"))
    if rp.gio_den[b] < VO_CUC:
        lop = den_som_nhat_theo_so_chuyen(lich, a, g, ts, rp.so_vong + 1)
        k_max = min(len(rp.tau), len(lop))
        _them(kq, "01", any(int(rp.tau[k][b]) != int(lop[k][b]) for k in range(k_max)) or int(lop[-1][b]) != int(rp.tau[-1][b]),
              (ngay, ma, "theo số chuyến"))
    # 02: tắt đi bộ
    ts0 = ThamSo(ban_kinh_di_bo=0.0)
    rp0 = raptor(lich, a, g, ts0, tram_den=b)
    mc0 = mcraptor(lich, a, b, g, ts0, kc=kc)
    _them(kq, "02", sorted((s, t + g) for t, s, w in mc0.gia_tri()) != sorted(rp0.pareto(b)), (ngay, ma))
    # McRAPTOR đầy đủ (mặc định: quy tắc quay đầu bật, W so ở 1 m)
    mc = mcraptor(lich, a, b, g, ts, kc=kc)
    tap = mc.pareto()
    gt = sorted(mc.gia_tri())
    # 03
    if lam_03:
        _them(kq, "03", gt != sorted(pareto_ba_tieu_chi(lich, a, b, g, ts)), (ngay, ma))
    # 05, 08, P2, P3
    for t, s, w, i in tap:
        cc = mc.hanh_trinh(i)
        loi = kiem_hanh_trinh(lich, cc, a, g, b, g + t, ts)
        _them(kq, "05", bool(loi), (ngay, ma, loi[:2]))
        _them(kq, "08", vi_pham_quay_dau(lich, cc, ts), (ngay, ma))
        t2, s2, w2 = tinh_tieu_chi(lich, cc, g)
        _them(kq, "P2", (t2, s2) != (t, s) or abs(w2 - w) > 1e-6, (ngay, ma))
    k = np.array([[x[0], x[1], round(x[2])] for x in tap])
    for x in range(len(k)):
        _them(kq, "P3", any((k[y] <= k[x]).all() and (k[y] < k[x]).any() for y in range(len(k)) if y != x), (ngay, ma))
    # 13: độ phân giải W
    mc001 = mcraptor(lich, a, b, g, ts, kc=kc, do_phan_giai_w=0.01)
    _them(kq, "13", gt != lam_tron_pareto([(t, s, w) for t, s, w, _ in mc001.pareto()], 1.0), (ngay, ma))
    # 04, 09: hàm ứng dụng và F, A, B
    if tap:
        T, S, W = (np.array([x[j] for x in tap]) for j in range(3))
        gia_tri_p = {(int(t), int(s), round(float(w))) for t, s, w in zip(T, S, W)}
        for dn in CAC_DINH_NGHIA:
            c = chon_phuong_an(T, S, W, dn)
            app = tim_phuong_an(lich, a, b, g, ts, dn, kc=kc)
            dung = app is not None and all((app[x]["T"], app[x]["S"], round(app[x]["W"])) ==
                                           (int(T[c[x]]), int(S[c[x]]), round(float(W[c[x]]))) for x in "FAB")
            _them(kq, "04", not dung, (ngay, ma, str(dn)))
            om = omega(T, dn)
            u = om if (dn.la_d1 or dn.c is None) else om & (S <= S[c["A"]] + dn.c)
            hop_le = app is not None and all((app[x]["T"], app[x]["S"], round(app[x]["W"])) in gia_tri_p for x in "FAB") \
                and om[c["A"]] and om[c["B"]] and u[c["B"]]
            _them(kq, "09", not hop_le, (ngay, ma, str(dn)))
    else:
        _them(kq, "04", tim_phuong_an(lich, a, b, g, ts, DinhNghia(), kc=kc) is not None, (ngay, ma, "không có P"))
    # 11: chi phí tổng quát (W chính xác, không làm tròn)
    if lam_11 and tap:
        mcx = mcraptor(lich, a, b, g, ts, kc=kc, do_phan_giai_w=None)
        T, S, W = (np.array([x[j] for x in mcx.pareto()]) for j in range(3))
        for m, p in CAC_HE_SO:
            i = chon_chi_phi_nho_nhat(T, S, W, m, p * 60, ts.toc_do_di_bo)
            c1 = float(chi_phi(T[i], S[i], W[i], m, p * 60, ts.toc_do_di_bo))
            c2 = tim_chi_phi_nho_nhat(lich, a, b, g, ts, m, p * 60)
            _them(kq, "11", c2 is None or abs(c1 - c2) > 1e-6, (ngay, ma, m, p, c1, c2))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_15(viec) -> dict:
    """Phép kiểm 15: ba quan hệ đơn điệu trên một truy vấn."""
    ngay, ma, a, b, g = viec
    lich, _ = nap_lich(ngay)
    ts = ThamSo()
    kq = _moi()
    rp = raptor(lich, a, g, ts, tram_den=b)
    t_sao = int(rp.gio_den[b])
    rp800 = raptor(lich, a, g, ThamSo(ban_kinh_di_bo=800.0), tram_den=b)
    _them(kq, "15", int(rp800.gio_den[b]) > t_sao, (ngay, ma, "800 m"))
    rp_som = raptor(lich, a, g - 300, ts, tram_den=b)
    _them(kq, "15", int(rp_som.gio_den[b]) > t_sao, (ngay, ma, "đi sớm hơn"))
    hj = rp.hanh_trinh(b) if t_sao < VO_CUC else None
    xe = [c for c in (hj or []) if c["loai"] == "xe"]
    if xe:
        r, c = xe[0]["tuyen"], xe[0]["chuyen"]
        them = lambda bang: np.vstack([bang, bang[c:c + 1] - 60])   # noqa: E731  thêm một chuyến sớm hơn 60 s
        gd, gn = list(lich.gio_di), list(lich.gio_den)
        gd[r], gn[r] = them(lich.gio_di[r]), them(lich.gio_den[r])
        lich2 = dataclasses.replace(lich, gio_di=gd, gio_den=gn)
        dj0 = den_som_nhat(lich, a, g, ts, tram_den=b)
        dj1 = den_som_nhat(lich2, a, g, ts, tram_den=b)
        _them(kq, "15", int(dj1.gio_den[b]) > int(dj0.gio_den[b]), (ngay, ma, "thêm chuyến"))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_06() -> dict:
    """Phép kiểm 6 trên toàn bảng đi bộ giữa trạm (A6); tính đối xứng kiểm trên bảng đi bộ của cả 5 lịch."""
    from src.du_lieu.mang_di_bo import toa_do_phang
    kq = _moi()
    bd = pd.read_parquet(DATA_PROCESSED / "di_bo_giua_tram_duong_pho.parquet")
    pho, thang = bd["khoang_cach_m"].to_numpy(), bd["khoang_cach_thang_m"].to_numpy()
    co = np.isfinite(pho)
    for x in np.nonzero(co)[0]:
        _them(kq, "06", pho[x] < thang[x] - 1e-5, ("đường phố < đường thẳng", bd.iloc[x]["tram_1"], bd.iloc[x]["tram_2"]))
    for ngay in NAM_LOAI_NGAY:
        lich, _ = nap_lich(ngay)
        for a in range(lich.so_tram):
            for b, m in zip(lich.di_bo_tram[a].tolist(), lich.di_bo_met[a].tolist()):
                _them(kq, "06", abs(met_di_bo(lich, b, a) - m) > 1e-3, ("không đối xứng", ngay, a, b))
    d = {}
    for a, b, m in zip(bd["tram_1"], bd["tram_2"], pho):
        if np.isfinite(m):
            d[(a, b)] = d[(b, a)] = m
    ke = defaultdict(list)
    for (a, b), m in d.items():
        ke[a].append((b, m))
    for bb, ds in ke.items():
        for i in range(len(ds)):
            for j in range(i + 1, len(ds)):
                (a, dab), (c, dbc) = ds[i], ds[j]
                if dab + dbc <= 800:
                    _them(kq, "06", d.get((a, c), np.inf) > dab + dbc + 1.0, ("tam giác", a, bb, c))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_14() -> dict:
    """Phép kiểm 14: FIFO trên mọi route pattern của 5 lịch."""
    kq = _moi()
    for ngay in NAM_LOAI_NGAY:
        lich, _ = nap_lich(ngay)
        for r in range(lich.so_tuyen):
            sai = bool((np.diff(lich.gio_den[r], axis=0) < 0).any() or (np.diff(lich.gio_di[r], axis=0) < 0).any())
            _them(kq, "14", sai, (ngay, r))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_12() -> dict:
    """Phép kiểm 12: ví dụ dựng tay có điểm lõm (không hỗ trợ) biết trước."""
    kq = _moi()
    # Hai tiêu chí (cột thứ ba hằng số): (0,1), (1,0) ở hai đầu; (0.4,0.4) dưới đường nối (hỗ trợ); (0.6,0.6) trên đường nối (lõm)
    diem = np.array([[0, 1, 5], [1, 0, 5], [0.4, 0.4, 5], [0.6, 0.6, 5]], float)
    for x, mong_doi in [(0, True), (1, True), (2, True)]:
        _them(kq, "12", co_ho_tro(diem[[0, 1, 2]], x) is not mong_doi, ("ví dụ 1", x))
    for x, mong_doi in [(0, True), (1, True), (2, False)]:
        _them(kq, "12", co_ho_tro(diem[[0, 1, 3]], x) is not mong_doi, ("ví dụ 2", x))
    # Ba tiêu chí: điểm giữa (0.5, 0.5, 0.5) so với ba đỉnh đơn vị: nằm trên mặt Σ = 1 → hỗ trợ; (0.6,0.6,0.6) → lõm
    dinh = np.eye(3)
    _them(kq, "12", co_ho_tro(np.vstack([dinh, [0.3, 0.3, 0.3]]), 3) is not True, ("ví dụ 3", "lồi"))
    _them(kq, "12", co_ho_tro(np.vstack([dinh, [0.4, 0.4, 0.4]]), 3) is not False, ("ví dụ 3", "lõm"))
    _them(kq, "12", co_ho_tro(diem[[0]], 0) is not None, ("một phần tử", 0))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_16(so_mang: int = 500) -> dict:
    """Phép kiểm 16: mạng nhỏ ngẫu nhiên, so với liệt kê vét cạn (tối đa 4 chuyến)."""
    kq = _moi()
    rng = np.random.default_rng(HAT_GIONG_PHEP_KIEM_16)
    for n in range(so_mang):
        lich, a, b, g = sinh_mang(rng)
        ts = ThamSo()
        vc = lam_tron_pareto(vet_can(lich, a, b, g, ts, 4), 1.0)
        for ten, s in (("McRAPTOR bật", sorted(mcraptor(lich, a, b, g, ts, so_vong_toi_da=4).gia_tri())),
                       ("McRAPTOR tắt", sorted(mcraptor(lich, a, b, g, ThamSo(quay_dau="tat"), so_vong_toi_da=4).gia_tri())),
                       ("Dijkstra nhiều nhãn", pareto_ba_tieu_chi(lich, a, b, g, ts, so_chuyen_toi_da=4))):
            _them(kq, "16", [tuple(x) for x in s] != [tuple(x) for x in vc], (n, ten))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_p1() -> dict:
    """Phép kiểm phụ P1 (Brief A1): a–b 400 m, b–c 400 m, a–c 700 m; r = 500 m không được đi a→b→c; r = 800 m đi a→c."""
    kq = _moi()
    toa_do = np.array([[0, 0], [1000, 0], [1400, 0], [1700, 0], [3000, 0]], float)
    kc = {(1, 2): 400.0, (2, 1): 400.0, (2, 3): 400.0, (3, 2): 400.0, (1, 3): 700.0, (3, 1): 700.0}
    tuyen = [{"tram": [0, 1], "gio_di": [[21600, 21900]]}, {"tram": [3, 4], "gio_di": [[23400, 24000]]}]
    lich = tao_lich(toa_do, tuyen, khoang_cach=kc)
    tau = 21000   # có mặt ở trạm 0 sớm hơn chuyến đầu (21600) quá đệm 120 s
    for r, mong_doi in [(500.0, []), (800.0, [(3000, 2, 700.0)])]:
        ts = ThamSo(ban_kinh_di_bo=r)
        for ten, s in (("McRAPTOR", sorted(mcraptor(lich, 0, 4, tau, ts).gia_tri())),
                       ("Dijkstra nhiều nhãn", pareto_ba_tieu_chi(lich, 0, 4, tau, ts)),
                       ("vét cạn", lam_tron_pareto(vet_can(lich, 0, 4, tau, ts)))):
            _them(kq, "P1", [tuple(x) for x in s] != mong_doi, (r, ten, s))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_10(mau: pd.DataFrame) -> dict:
    """Phép kiểm 10: sinh lại mẫu đang dùng (cùng hạt giống, cùng tập loại trừ) hai lần, phải trùng nhau và trùng tệp đã lưu;
    chạy lại 20 truy vấn đầu hai lần trên mỗi lịch trong 5 lịch, phải cho cùng hành trình."""
    from src.mau.sinh_mau import CAC_MAU, LOAI_TRU, cap_cua, sinh_mau
    kq = _moi()
    ten = str(mau["mau"].iloc[0])
    hg, so = CAC_MAU[ten]
    lich_t4, _ = nap_lich(LICH_CHINH)      # quần thể của mẫu xét trên lịch thứ Tư (giao thức, mục quan_the)
    loai = cap_cua(*LOAI_TRU[ten])
    m1, m2 = sinh_mau(lich_t4, ten, hg, so, loai), sinh_mau(lich_t4, ten, hg, so, loai)
    _them(kq, "10", not m1.equals(m2), "sinh mẫu")
    da_luu = mau[m1.columns].astype({"ma_tram_di": str, "ma_tram_den": str})
    _them(kq, "10", not m1.reset_index(drop=True).equals(da_luu.reset_index(drop=True)), "mẫu đã lưu")
    hj = lambda r: [(t, s, w, json.dumps(r.hanh_trinh(i))) for t, s, w, i in r.pareto()]   # noqa: E731
    for ngay in NAM_LOAI_NGAY:
        lich, kc = nap_lich(ngay)
        for q in mau.head(20).itertuples():
            r1 = mcraptor(lich, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat), ThamSo(), kc=kc)
            r2 = mcraptor(lich, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat), ThamSo(), kc=kc)
            _them(kq, "10", hj(r1) != hj(r2), (ngay, q.ma_truy_van))
    return {k2: list(v) for k2, v in kq.items()}


def kiem_07(mau: pd.DataFrame, so_truy_van: int = 50) -> dict:
    """Phép kiểm 7: đặt điểm đúng tại tọa độ trạm đi và trạm đến, trên mỗi lịch trong 5 lịch."""
    from src.dinh_tuyen.diem_toi_diem import TimTuToaDo
    from src.du_lieu.mang_di_bo import TEP_MANG, MangDiBo
    kq = _moi()
    mang = MangDiBo.nap(TEP_MANG)
    ts, dn = ThamSo(), DinhNghia()
    for ngay in NAM_LOAI_NGAY:
        lich, kc = nap_lich(ngay)
        tim = TimTuToaDo(lich, mang)
        for q in mau.head(so_truy_van).itertuples():
            a, b, g = int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat)
            tram = tim_phuong_an(lich, a, b, g, ts, dn, kc=kc)
            diem = tim.tim(lich.vi_do[a], lich.kinh_do[a], lich.vi_do[b], lich.kinh_do[b], g, ts, dn)
            if tram is None:
                _them(kq, "07", diem["trang_thai"] == "co_hanh_trinh", (ngay, q.ma_truy_van, "chỉ một bên có hành trình"))
                continue
            sai = diem["trang_thai"] != "co_hanh_trinh" or any(
                (tram[x]["T"], tram[x]["S"], tram[x]["W"]) != (diem[x]["T"], diem[x]["S"], diem[x]["W"]) for x in "FAB")
            _them(kq, "07", sai, (ngay, q.ma_truy_van))
    return {k2: list(v) for k2, v in kq.items()}


def gop(cac_kq: list[dict]) -> dict:
    """Cộng dồn kết quả nhiều lần kiểm."""
    tong = _moi()
    for kq in cac_kq:
        for ma, (n, s, vd) in kq.items():
            tong[ma][0] += n
            tong[ma][1] += s
            tong[ma][2] += vd[: max(0, 3 - len(tong[ma][2]))]
    return tong


def doc_mau() -> tuple[str, pd.DataFrame]:
    """Mẫu dùng để kiểm: S1 nếu đã sinh (sau khi chốt), nếu chưa thì M0."""
    tep = THU_MUC_MAU / "truy_van_S1.csv"
    if tep.exists():
        return "S1", pd.read_csv(tep)
    return "M0", pd.read_csv(THU_MUC_MAU / "truy_van_M0.csv")


def viec_bang_7_1(ten_mau: str, mau: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Danh sách (lịch, truy vấn) cho các phép kiểm theo truy vấn của Bảng 7.1, kiểm theo phần khác biệt.

    - Lịch đại diện LICH_CHINH: mọi truy vấn của mẫu; phép kiểm 3 và 11 (đắt) trên 1/12 mẫu, lấy cách đều theo thứ tự.
    - Bốn lịch còn lại: (a) mọi truy vấn của mẫu có tập Pareto khác lịch đại diện (lấy từ kết quả phép kiểm 17 của mẫu,
      outputs/log/C17_ket_qua_<mẫu>.parquet), phép kiểm 3 và 11 trên mọi truy vấn này; (b) nhóm đối chứng: 200 truy vấn
      của M0 (hạt giống trong giao thức), phép kiểm 3 và 11 trên một nửa, lấy cách đều.
    Nếu mẫu là M0 hoặc chưa có kết quả phép kiểm 17: mọi truy vấn trên cả 5 lịch.
    Ghi danh sách ra outputs/log/C_bang_7_1_viec.csv. Trả về (bảng việc, câu mô tả cho Bảng 7.1)."""
    cot = ["ma_truy_van", "tram_di", "tram_den", "gio_xuat_phat"]
    tep17 = OUTPUTS / "log" / f"C17_ket_qua_{ten_mau}.parquet"
    if ten_mau == "M0" or not tep17.exists():
        ds = pd.concat([mau[cot].assign(ngay=n, nhom="mọi truy vấn", kiem_3_11=(np.arange(len(mau)) % 2 == 0))
                        for n in NAM_LOAI_NGAY], ignore_index=True)
        mo_ta = f"Mẫu {ten_mau} ({len(mau)} truy vấn) trên 5 lịch; phép kiểm 3 và 11 trên một nửa số truy vấn mỗi lịch."
    else:
        p = pd.read_parquet(tep17).pivot(index="ma_truy_van", columns="ngay", values="pareto_tat")
        m0 = pd.read_csv(THU_MUC_MAU / "truy_van_M0.csv")
        phan = [mau[cot].assign(ngay=LICH_CHINH, nhom="lịch đại diện, mọi truy vấn",
                                kiem_3_11=(np.arange(len(mau)) % 12 == 0))]
        so_khac = {}
        for n in NAM_LOAI_NGAY:
            if n == LICH_CHINH:
                continue
            khac = set(p.index[p[n] != p[LICH_CHINH]])
            so_khac[n] = len(khac)
            phan.append(mau.loc[mau["ma_truy_van"].isin(khac), cot].assign(ngay=n, nhom="khác lịch đại diện", kiem_3_11=True))
            phan.append(m0[cot].assign(ngay=n, nhom="đối chứng M0", kiem_3_11=(np.arange(len(m0)) % 2 == 0)))
        ds = pd.concat(phan, ignore_index=True)
        mo_ta = (f"Kiểm theo phần khác biệt. Lịch đại diện {LICH_CHINH}: mọi truy vấn {ten_mau} ({len(mau)}). "
                 "Bốn lịch còn lại: mọi truy vấn có tập Pareto khác lịch đại diện ("
                 + ", ".join(f"{n}: {k}" for n, k in so_khac.items())
                 + f") và 200 truy vấn đối chứng M0. Phép kiểm 3 và 11: 1/12 mẫu trên lịch đại diện, mọi truy vấn khác "
                 "lịch đại diện, một nửa nhóm đối chứng.")
    ds = ds[["ngay", "nhom", "kiem_3_11", *cot]]
    ds.to_csv(OUTPUTS / "log" / "C_bang_7_1_viec.csv", index=False, encoding="utf-8")
    print(mo_ta, "| Số việc:", len(ds), ds.groupby(["ngay", "nhom"], sort=False).size().to_dict(), flush=True)
    return ds, mo_ta


def chay(so_tien_trinh: int | None = None) -> bool:
    """Chạy đủ bộ, ghi Bảng 7.1 (phép kiểm 17 lấy từ outputs/bang/C17_phep_kiem_17.csv). True nếu mọi phép kiểm đạt."""
    from os import cpu_count

    from src.du_lieu.lam_sach import _ghi_md
    ten_mau, mau = doc_mau()
    so_tt = so_tien_trinh or max(1, (cpu_count() or 2) - 1)
    t0 = time.perf_counter()
    ds_viec, mo_ta = viec_bang_7_1(ten_mau, mau)
    viec = [tuple(v) for v in ds_viec[["ngay", "ma_truy_van", "tram_di", "tram_den", "gio_xuat_phat", "kiem_3_11",
                                       "kiem_3_11"]].itertuples(index=False)]
    viec = [(n, m, int(a), int(b), int(g), bool(k3), bool(k11)) for n, m, a, b, g, k3, k11 in viec]
    with Pool(so_tt) as pool:
        kq_tv = pool.map(kiem_truy_van, viec, chunksize=4)
        kq_15 = pool.map(kiem_15, [v[:5] for v in viec], chunksize=8)
    print(f"Kiểm theo truy vấn ({len(viec)} việc, {so_tt} tiến trình): {time.perf_counter() - t0:.0f} s", flush=True)
    kq_khac = [kiem_06(), kiem_14(), kiem_12(), kiem_16(), kiem_p1(), kiem_10(mau), kiem_07(mau)]
    tong = gop(kq_tv + kq_15 + kq_khac)
    c17 = pd.read_csv(OUTPUTS / "bang" / ("C17_phep_kiem_17.csv" if ten_mau == "M0" else f"C17_phep_kiem_17_{ten_mau}.csv"))
    tong["17"] = [int(c17["so_truy_van"].sum()), int((c17["so_truy_van"] - c17["pareto_bat_bang_tat"]).sum()), []]
    bang = pd.DataFrame([{"ma": ma, "phep_kiem": TEN_PHEP_KIEM[ma], "so_ca": tong[ma][0], "so_ca_sai": tong[ma][1],
                          "dat": tong[ma][1] == 0 and tong[ma][0] > 0} for ma in TEN_PHEP_KIEM])
    loi = {ma: [str(x) for x in tong[ma][2]] for ma in TEN_PHEP_KIEM if tong[ma][1]}
    (OUTPUTS / "log").mkdir(parents=True, exist_ok=True)
    (OUTPUTS / "log" / "C_phep_kiem_loi.json").write_text(json.dumps(loi, ensure_ascii=False, indent=1), encoding="utf-8")
    bang.to_csv(OUTPUTS / "bang" / "C_phep_kiem.csv", index=False, encoding="utf-8")
    _ghi_md(bang, OUTPUTS / "bang" / "C_phep_kiem.md", "Bảng 7.1. Mười bảy phép kiểm phần mềm và ba phép kiểm phụ",
            f"{mo_ta} Phép kiểm 7: 50 truy vấn mỗi lịch; phép kiểm 10: 20 truy vấn mỗi lịch; phép kiểm 14: mọi route "
            f"pattern của 5 lịch; phép kiểm 17: {ten_mau}, mọi truy vấn × 5 lịch; phép kiểm 16: 500 mạng nhỏ (hạt giống 20261213). "
            "Danh sách việc: outputs/log/C_bang_7_1_viec.csv.")
    ghi_so_lieu({f"C_phep_kiem_{ma}_so_ca": int(tong[ma][0]) for ma in TEN_PHEP_KIEM}
                | {f"C_phep_kiem_{ma}_so_sai": int(tong[ma][1]) for ma in TEN_PHEP_KIEM}
                | {"C_phep_kiem_dat_tat_ca": bool(bang["dat"].all())})
    with pd.option_context("display.width", 200, "display.max_colwidth", 90):
        print(bang.to_string(index=False))
    if loi:
        print("Ví dụ lỗi:", json.dumps(loi, ensure_ascii=False)[:2000])
    print(f"Tổng thời gian: {time.perf_counter() - t0:.0f} s")
    return bool(bang["dat"].all())


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
