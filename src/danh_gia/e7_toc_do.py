"""E7: đo tốc độ 11 thuật toán và phân tích loại bỏ thành phần (giao thức, thuc_nghiem.E7; AL1).

Mẫu do_toc_do: 260 truy vấn S2 có hành trình (thứ tự rút ghi trước E3). Chạy TUẦN TỰ, MỘT TIẾN TRÌNH, không chạy việc nặng khác.
Cách đo (chuẩn đo hiệu năng): mỗi thuật toán chạy một lần khởi động trên truy vấn đầu (không tính) mỗi khi tiến trình bắt
đầu; mỗi truy vấn đo 3 lần, lấy trung vị; các thuật toán xen kẽ theo truy vấn (giảm thiên lệch do máy nóng dần); tắt bộ dọn
rác của Python trong lúc bấm giờ (time.perf_counter_ns). Ghi cấu hình máy vào outputs/log/E7_may.json.
Lịch chính (giao thức): 11 thuật toán + 2 biến thể loại bỏ thành phần. Bốn lịch còn lại (khám phá): chỉ hàm ứng dụng.
Lưu từng lô 10 truy vấn ở outputs/thuc_nghiem/_tam/E7/<ngày>/; chạy lại thì bỏ qua lô đã xong.
Độ đúng: so (T, K, W) của F, A, B (khi thuật toán cho ra) với bản đầy đủ của E3, E4.

Chạy:  python -s -X utf8 -m src.danh_gia.e7_toc_do --uoc-luong
       python -s -X utf8 -m src.danh_gia.e7_toc_do *> outputs\\log\\E7.txt
"""
from __future__ import annotations

import gc
import json
import platform
import sys
import time
from os import cpu_count

import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich
from src.dinh_tuyen.can_duoi import can_duoi_toi_dich
from src.dinh_tuyen.chi_phi import tim_chi_phi_nho_nhat
from src.dinh_tuyen.chon import chon_phuong_an
from src.dinh_tuyen.dijkstra import den_som_nhat_theo_so_chuyen
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import VO_CUC, ThamSo
from src.dinh_tuyen.nhieu_nhan import pareto_ba_tieu_chi
from src.dinh_tuyen.phuong_an import tim_phuong_an
from src.dinh_tuyen.raptor import raptor
from src.dinh_tuyen.ung_vien import hanh_trinh_ung_vien, loc_pareto
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.mau.mau_phu import lay_mau_tu_S2
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS

SO_LAN = 3
KICH_LO = 10
SO_CHUYEN_TOI_DA_LOP = 10
THU_MUC_TAM = THU_MUC / "_tam" / "E7"


def _fab_tu_tap(T, S, W, dn) -> dict:
    T, S, W = np.asarray(T), np.asarray(S), np.asarray(W, float)
    c = chon_phuong_an(T, S, W, dn)
    return {f"{x}": (int(T[i]), int(S[i]) - 1, int(round(W[i]))) for x, i in c.items()}


def _ung_dung(ctx, q, **kw) -> dict:
    kq = tim_phuong_an(ctx["lich"], q[0], q[1], q[2], kw.pop("ts", ctx["ts"]), ctx["dn"], kc=ctx["kc"], **kw)
    if kq is None:
        return {}
    return {**{x: (kq[x]["T"], kq[x]["S"] - 1, int(round(kq[x]["W"]))) for x in "FAB"}, "so_nhan": kq["so_lieu"]["so_nhan"]}


def _raptor(ctx, q) -> dict:
    a, b, g = q
    rp = raptor(ctx["lich"], a, g, ctx["ts"], tram_den=b)
    p = rp.pareto(b)
    return {"F_T": int(p[-1][1] - g), "F_K": int(p[-1][0] - 1), "luot_xet_tuyen": rp.so_lan_xet_tuyen} if p else {}


def _dijkstra_lop(ctx, q) -> dict:
    a, b, g = q
    m = den_som_nhat_theo_so_chuyen(ctx["lich"], a, g, ctx["ts"], SO_CHUYEN_TOI_DA_LOP)
    cot = np.asarray(m)[:, b]
    if cot.min() >= VO_CUC:
        return {}
    k = int(np.argmin(cot))
    return {"F_T": int(cot[k] - g), "F_K": k - 1}


def _mcraptor_day_du(ctx, q, can_duoi=False) -> dict:
    a, b, g = q
    cd = can_duoi_toi_dich(ctx["lich"], b, ctx["ts"]) if can_duoi else None
    kq = mcraptor(ctx["lich"], a, b, g, ctx["ts"], kc=ctx["kc"], can_duoi=cd)
    tap = kq.pareto()
    if not tap:
        return {}
    return {**_fab_tu_tap([t[0] for t in tap], [t[1] for t in tap], [t[2] for t in tap], ctx["dn"]),
            "so_nhan": kq.so_nhan, "so_vong": kq.so_vong}


def _dijkstra_nhan(ctx, q, gioi_han=False) -> dict:
    a, b, g = q
    toi_da = 30
    if gioi_han:   # giới hạn số chuyến như hàm ứng dụng: max(k_A + c, k_F) tính từ RAPTOR
        rp = raptor(ctx["lich"], a, g, ctx["ts"], tram_den=b)
        p = rp.pareto(b)
        if not p:
            return {}
        t_sao = p[-1][1] - g
        moc = g + t_sao + max(ctx["dn"].noi * t_sao, ctx["dn"].san_giay)
        k_a = next(k for k, gio in p if gio <= moc)
        toi_da = max(k_a + (ctx["dn"].c or 30), p[-1][0])
    tap = pareto_ba_tieu_chi(ctx["lich"], a, b, g, ctx["ts"], so_chuyen_toi_da=toi_da)
    if not tap:
        return {}
    return _fab_tu_tap([t[0] for t in tap], [t[1] for t in tap], [t[2] for t in tap], ctx["dn"])


def _ung_vien(ctx, q) -> dict:
    a, b, g = q
    uv = loc_pareto(hanh_trinh_ung_vien(ctx["lich"], a, b, g, ctx["ts"]))
    uv = [u for u in uv if u["S"] > 0]
    if not uv:
        return {}
    return _fab_tu_tap([u["T"] for u in uv], [u["S"] for u in uv], [u["W"] for u in uv], ctx["dn"])


def _chi_phi(ctx, q, m, p) -> dict:
    a, b, g = q
    c = tim_chi_phi_nho_nhat(ctx["lich"], a, b, g, ctx["ts"], m, p)
    return {} if c is None else {"chi_phi": float(c)}


# (mã, tên, hàm, nhóm): nhóm "11" là 11 thuật toán so sánh; "loai_bo" là biến thể chỉ dùng cho phân tích loại bỏ thành phần
THUAT_TOAN = [
    ("raptor", "RAPTOR (chỉ F)", _raptor, "11"),
    ("dijkstra_lop", "Dijkstra nhiều lớp (chỉ F)", _dijkstra_lop, "11"),
    ("cp_phat_30", "Chi phí tổng quát, phạt lên xe 30 phút", lambda c, q: _chi_phi(c, q, 1.0, 1800.0), "11"),
    ("cp_di_bo_4", "Chi phí tổng quát, đi bộ ×4", lambda c, q: _chi_phi(c, q, 4.0, 0.0), "11"),
    ("mcraptor_day_du", "McRAPTOR đầy đủ", _mcraptor_day_du, "11"),
    ("mcraptor_gioi_han", "McRAPTOR giới hạn (hai giai đoạn, không cận dưới)",
     lambda c, q: _ung_dung(c, q, dung_can_duoi=False), "11"),
    ("ung_dung", "McRAPTOR giới hạn + cận dưới (bản ứng dụng)", _ung_dung, "11"),
    ("gan_dung_100m", "McRAPTOR gần đúng (W so ở bậc 100 m) + giới hạn + cận dưới",
     lambda c, q: _ung_dung(c, q, do_phan_giai_w=100.0), "11"),
    ("dijkstra_nhan", "Dijkstra nhiều nhãn", _dijkstra_nhan, "11"),
    ("dijkstra_nhan_gioi_han", "Dijkstra nhiều nhãn, giới hạn số chuyến", lambda c, q: _dijkstra_nhan(c, q, True), "11"),
    ("ung_vien", "Ứng viên từ RAPTOR", _ung_vien, "11"),
    ("day_du_can_duoi", "Loại bỏ: tắt giới hạn Ω / hai giai đoạn (McRAPTOR đầy đủ + cận dưới)",
     lambda c, q: _mcraptor_day_du(c, q, True), "loai_bo"),
    ("ung_dung_tat_quay_dau", "Loại bỏ: bản ứng dụng, tắt quy tắc quay đầu",
     lambda c, q: _ung_dung(c, q, ts=ThamSo(quay_dau="tat")), "loai_bo"),
]


def mau_toc_do() -> pd.DataFrame:
    tv = pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", "S2", LICH_CHINH))
    ma = lay_mau_tu_S2("do_toc_do", set(tv.loc[tv["co_hanh_trinh"], "ma_truy_van"]))
    return pd.read_csv(THU_MUC_MAU / "truy_van_S2.csv").set_index("ma_truy_van").loc[ma].reset_index()


def _bam_gio(ham, ctx, q):
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        kq = ham(ctx, q)
        t1 = time.perf_counter_ns()
    finally:
        gc.enable()
    return (t1 - t0) / 1e6, kq


def cau_hinh_may() -> dict:
    d = {"he_dieu_hanh": platform.platform(), "cpu": platform.processor(), "so_nhan_logic": cpu_count(),
         "python": platform.python_version(), "numpy": np.__version__, "thoi_diem": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        import ctypes

        class M(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                        ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong), ("c", ctypes.c_ulonglong),
                        ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong), ("f", ctypes.c_ulonglong)]
        m = M(); m.dwLength = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        d["ram_gb"] = round(m.ullTotalPhys / 2 ** 30, 1)
    except Exception:
        pass
    return d


def chay_lich(ngay: str, mau: pd.DataFrame, cac_tt: list, so_lan: int = SO_LAN, luu: bool = True) -> pd.DataFrame:
    lich, kc = _lich(ngay)
    dn, _ = e3_fab.doc_dinh_nghia()
    ctx = {"lich": lich, "kc": kc, "ts": ThamSo(), "dn": dn}
    tm = THU_MUC_TAM / ngay
    tm.mkdir(parents=True, exist_ok=True)
    q0 = (int(mau.iloc[0]["tram_di"]), int(mau.iloc[0]["tram_den"]), int(mau.iloc[0]["gio_xuat_phat"]))
    da_khoi_dong = False
    tat_ca = []
    for dau in range(0, len(mau), KICH_LO):
        tep = tm / f"lo_{dau // KICH_LO:03d}.parquet"
        if luu and tep.exists():
            tat_ca.append(pd.read_parquet(tep))
            continue
        if not da_khoi_dong:
            for _, _, ham, _ in cac_tt:
                _bam_gio(ham, ctx, q0)
            da_khoi_dong = True
        dong = []
        for r in mau.iloc[dau:dau + KICH_LO].itertuples():
            q = (int(r.tram_di), int(r.tram_den), int(r.gio_xuat_phat))
            for ma, _, ham, _ in cac_tt:
                lan = [_bam_gio(ham, ctx, q) for _ in range(so_lan)]
                kq = lan[0][1]
                d = {"ngay": ngay, "ma_truy_van": r.ma_truy_van, "tang": r.tang, "thuat_toan": ma,
                     **{f"ms_{i}": m for i, (m, _) in enumerate(lan)}, "ms": float(np.median([m for m, _ in lan]))}
                for x in "FAB":
                    if x in kq:
                        d[f"T_{x}"], d[f"K_{x}"], d[f"W_{x}"] = kq[x]
                if "F_T" in kq:
                    d["T_F"], d["K_F"] = kq["F_T"], kq["F_K"]
                for k in ("so_nhan", "so_vong", "luot_xet_tuyen", "chi_phi"):
                    if k in kq:
                        d[k] = kq[k]
                dong.append(d)
        lo = pd.DataFrame(dong)
        if luu:
            lo.to_parquet(tep, index=False)
        tat_ca.append(lo)
        print(f"{ngay}: {min(dau + KICH_LO, len(mau))}/{len(mau)} truy vấn, {time.strftime('%H:%M:%S')}", flush=True)
    return pd.concat(tat_ca, ignore_index=True)


def uoc_luong(so: int = 3) -> None:
    mau = mau_toc_do().head(so + 1)
    kq = chay_lich(LICH_CHINH, mau.iloc[1:].reset_index(drop=True), THUAT_TOAN, so_lan=1, luu=False)
    tb = kq.groupby("thuat_toan")["ms"].mean()
    for ma, ten, _, _ in THUAT_TOAN:
        print(f"{ten}: trung bình {tb[ma]:.0f} ms/lần")
    ud = float(tb["ung_dung"])
    gio_chinh = tb.sum() * (SO_LAN * 260 + len(THUAT_TOAN)) / 1000 / 3600
    gio_phu = ud * SO_LAN * 260 * (len(NAM_LOAI_NGAY) - 1) / 1000 / 3600
    print(f"Ước tính (rất thô, {so} truy vấn): lịch chính {gio_chinh:.1f} giờ; 4 lịch còn lại (chỉ hàm ứng dụng) {gio_phu:.2f} giờ")


def chay() -> bool:
    mau = mau_toc_do()
    tep_mau = THU_MUC_MAU / "truy_van_phu_do_toc_do.csv"
    mau.to_csv(tep_mau, index=False, encoding="utf-8")
    (OUTPUTS / "log").mkdir(parents=True, exist_ok=True)
    (OUTPUTS / "log" / "E7_may.json").write_text(json.dumps(cau_hinh_may(), ensure_ascii=False, indent=1), encoding="utf-8")
    phan = [chay_lich(LICH_CHINH, mau, THUAT_TOAN)]
    ud = [t for t in THUAT_TOAN if t[0] == "ung_dung"]
    for ngay in NAM_LOAI_NGAY:
        if ngay != LICH_CHINH:
            phan.append(chay_lich(ngay, mau, ud))
    kq = pd.concat(phan, ignore_index=True)
    kq.to_parquet(THU_MUC / "E7_toc_do.parquet", index=False)
    print("Xong E7:", len(kq), "dòng ->", THU_MUC / "E7_toc_do.parquet")
    return True


if __name__ == "__main__":
    if "--uoc-luong" in sys.argv:
        uoc_luong()
        sys.exit(0)
    sys.exit(0 if chay() else 1)
