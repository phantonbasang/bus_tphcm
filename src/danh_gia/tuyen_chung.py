"""Tuyến chung của các chặng xe trong F, A, B (giao_thuc/phu_luc_02.json; phân tích khám phá, thông tin hiển thị).

Với mỗi chặng xe c (tuyến R, trạm lên s, trạm xuống d): các mã tuyến R' ≠ R có route pattern cho lên tại s và cho xuống
tại d sau s; với mỗi R' lấy chuyến rời s sớm nhất kịp lên (giờ chạy ≥ giờ có mặt tại s + đệm lên xe). Chuyến đó "giữ
hành trình" nếu tới d không muộn hơn mốc m_c (kịp chặng xe kế, hoặc không muộn hơn chặng chính nếu c là chặng xe cuối).
Không đổi T, K, W hay F, A, B.

Chạy (sau khi phụ lục 02 đã chốt):
       python -s -m src.danh_gia.tuyen_chung S2          (đủ 5 lịch)
       python -s -m src.danh_gia.tuyen_chung S2 --lan2   (quy tắc 10: chạy lại và so)
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich, doc_mau
from src.dinh_tuyen.mo_hinh import ThamSo
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import GOC, OUTPUTS, ghi_bang_bam, ghi_so_lieu, sha256_tep

TEP_PHU_LUC = GOC / "giao_thuc" / "phu_luc_02.json"
_CHI_MUC: dict = {}


def kiem_phu_luc_da_chot() -> None:
    """Dừng nếu phụ lục 02 chưa chốt hoặc đã bị sửa sau khi chốt (khóa trước, chạy sau)."""
    if sha256_tep(TEP_PHU_LUC) not in e3_fab.NHAT_KY_CHOT.read_text(encoding="utf-8"):
        raise RuntimeError("phu_luc_02.json chưa chốt hoặc đã bị sửa sau khi chốt: dừng")


def chi_muc(lich) -> dict:
    """Trạm → danh sách (route pattern, vị trí) cho lên xe tại trạm đó."""
    if id(lich) not in _CHI_MUC:
        cm = defaultdict(list)
        for r, tram in enumerate(lich.tuyen_tram):
            for i, s in enumerate(tram):
                if lich.tuyen_len[r][i]:
                    cm[int(s)].append((r, i))
        _CHI_MUC[id(lich)] = (lich, cm)
    return _CHI_MUC[id(lich)][1]


def tuyen_chung_mot_chang(lich, r: int, s: int, d: int, t_san_sang: int, dem: int) -> list[dict]:
    """Các tuyến chung của chặng (r, s → d) khi có mặt tại s lúc t_san_sang: mỗi mã tuyến khác một chuyến sớm nhất."""
    R = str(lich.tuyen_route_id[r])
    tot = {}
    for r2, i in chi_muc(lich)[s]:
        R2 = str(lich.tuyen_route_id[r2])
        if R2 == R:
            continue
        tram = lich.tuyen_tram[r2]
        j = next((j for j in range(i + 1, len(tram)) if tram[j] == d and lich.tuyen_xuong[r2][j]), None)
        if j is None:
            continue
        di = lich.gio_di[r2][:, i]
        kip = np.nonzero(di >= t_san_sang + dem)[0]
        if len(kip) == 0:
            continue
        k = kip[np.lexsort((lich.gio_den[r2][kip, j], di[kip]))[0]]
        ung = (int(di[k]), int(lich.gio_den[r2][k, j]), int(r2), int(k), int(i), int(j))
        if R2 not in tot or ung < tot[R2]:
            tot[R2] = ung
    return [{"route_id": R2, "gio_len": u[0], "gio_xuong": u[1], "tuyen": u[2], "chuyen": u[3], "vi_tri_len": u[4],
             "vi_tri_xuong": u[5]} for R2, u in sorted(tot.items(), key=lambda x: (x[1][:2], x[0]))]


def cac_chang_xe(cac_chang: list, gio_truy_van: int, dem: int) -> list[dict]:
    """Mỗi chặng xe kèm giờ có mặt tại trạm lên và mốc giữ hành trình m_c."""
    gio, ra = gio_truy_van, []
    for k, c in enumerate(cac_chang):
        if c["loai"] == "xe":
            ra.append({"k": k, "c": c, "t_san_sang": gio})
            gio = c["gio_xuong"]
        else:
            gio = c["gio_ket_thuc"]
    for n, x in enumerate(ra):
        if n + 1 < len(ra):
            ke = ra[n + 1]
            bo = sum(c["gio_ket_thuc"] - c["gio_bat_dau"] for c in cac_chang[x["k"] + 1:ke["k"]] if c["loai"] == "bo")
            x["moc"] = ke["c"]["gio_len"] - dem - bo
        else:
            x["moc"] = x["c"]["gio_xuong"]
    return ra


def chang_mot_lich(lich, fab: pd.DataFrame, gio_truy_van: dict, ngay: str, ts: ThamSo = ThamSo()) -> pd.DataFrame:
    """Bảng chặng xe của F, A, B trên một lịch, kèm tuyến chung."""
    dong = []
    for q in fab.itertuples(index=False):
        for pa in ["F", "A", "B"]:
            cac = json.loads(getattr(q, f"cac_chang_{pa}"))
            xe = cac_chang_xe(cac, gio_truy_van[q.ma_truy_van], ts.dem_len_xe)
            for n, x in enumerate(xe):
                c = x["c"]
                r = int(c["tuyen"])
                s, d = int(lich.tuyen_tram[r][c["vi_tri_len"]]), int(lich.tuyen_tram[r][c["vi_tri_xuong"]])
                tc = tuyen_chung_mot_chang(lich, r, s, d, x["t_san_sang"], ts.dem_len_xe)
                for t in tc:
                    t["giu_hanh_trinh"] = t["gio_xuong"] <= x["moc"]
                    t["di_truoc_xe_chinh"] = t["gio_len"] < c["gio_len"]
                cuoi = n == len(xe) - 1
                dong.append({
                    "ngay": ngay, "ma_truy_van": q.ma_truy_van, "phuong_an": pa, "thu_tu_chang_xe": n, "la_chang_xe_cuoi": cuoi,
                    "route_id": c["route_id"], "tram_len": c["tram_len"], "tram_xuong": c["tram_xuong"],
                    "gio_san_sang": int(x["t_san_sang"]), "gio_len": int(c["gio_len"]), "gio_xuong": int(c["gio_xuong"]),
                    "moc_giu_hanh_trinh": int(x["moc"]), "so_tuyen_chung": len(tc),
                    "so_tuyen_chung_giu": sum(t["giu_hanh_trinh"] for t in tc),
                    "so_tuyen_chung_giu_di_truoc": sum(t["giu_hanh_trinh"] and t["di_truoc_xe_chinh"] for t in tc),
                    "toi_som_hon_chang_chinh": bool(cuoi and any(t["gio_xuong"] < c["gio_xuong"] for t in tc)),
                    "tuyen_chung": json.dumps(tc, ensure_ascii=False)})
    return pd.DataFrame(dong)


def tom_tat(ch: pd.DataFrame) -> pd.DataFrame:
    """Chỉ số theo (lịch, phương án) như phụ lục 02."""
    dong = []
    for (ngay, pa), g in ch.groupby(["ngay", "phuong_an"], sort=False):
        theo_pa = g.groupby("ma_truy_van")["so_tuyen_chung_giu"]
        dong.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá", "phuong_an": pa,
                     "so_phuong_an": int(g["ma_truy_van"].nunique()), "so_chang_xe": len(g),
                     "chang_co_tuyen_chung_pt": round(100 * float((g["so_tuyen_chung"] > 0).mean()), 1),
                     "chang_co_tuyen_chung_giu_pt": round(100 * float((g["so_tuyen_chung_giu"] > 0).mean()), 1),
                     "chang_co_tc_giu_di_truoc_pt": round(100 * float((g["so_tuyen_chung_giu_di_truoc"] > 0).mean()), 1),
                     "tuyen_chung_trung_binh": round(float(g["so_tuyen_chung"].mean()), 2),
                     "phuong_an_co_chang_giu_pt": round(100 * float((theo_pa.max() > 0).mean()), 1),
                     "phuong_an_moi_chang_giu_pt": round(100 * float((theo_pa.min() > 0).mean()), 1),
                     "so_ca_toi_som_hon_chang_chinh": int(g["toi_som_hon_chang_chinh"].sum())})
    return pd.DataFrame(dong)


def ten_tep(ten_mau: str, ngay: str, hau_to: str = "") -> str:
    return f"TC_chang_{ten_mau}{'' if ngay == LICH_CHINH else '_' + ngay}{hau_to}.parquet"


def chay(ten_mau: str = "S2", hau_to: str = "") -> bool:
    """Tuyến chung cho F, A, B của E3, E4 trên đủ 5 lịch; ghi bảng chặng và bảng tóm tắt."""
    from src.du_lieu.lam_sach import _ghi_md
    kiem_phu_luc_da_chot()
    gio = dict(zip(doc_mau(ten_mau)["ma_truy_van"], doc_mau(ten_mau)["gio_xuat_phat"].astype(int)))
    tat_ca = []
    for ngay in NAM_LOAI_NGAY:
        lich, _ = _lich(ngay)
        fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay))
        ch = chang_mot_lich(lich, fab, gio, ngay)
        tep = THU_MUC / ten_tep(ten_mau, ngay, hau_to)
        ch.to_parquet(tep, index=False)
        if not hau_to:
            ghi_bang_bam([tep], ghi_chu=f"Tuyến chung {ten_mau} {ngay}")
        tat_ca.append(ch)
        print(ngay, len(ch), "chặng xe", flush=True)
    bang = tom_tat(pd.concat(tat_ca, ignore_index=True))
    with pd.option_context("display.width", 250):
        print(bang.to_string(index=False))
    if hau_to:
        return True
    tep = OUTPUTS / "bang" / f"TC_tuyen_chung_{ten_mau}.csv"
    bang.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(bang, tep.with_suffix(".md"), f"Tuyến chung của các chặng xe trong F, A, B ({ten_mau}, 5 lịch)",
            "Phân tích khám phá theo giao_thuc/phu_luc_02.json; không đổi T, K, W, F, A, B. Tuyến chung: mã tuyến khác cho lên "
            "tại cùng trạm lên và xuống tại cùng trạm xuống; xét chuyến sớm nhất kịp lên (đệm 120 s). Giữ hành trình: tới trạm "
            "xuống kịp chặng xe kế (hoặc không muộn hơn chặng chính nếu là chặng xe cuối), nên T, K, W không đổi. Đi trước: rời "
            "trạm trước xe của phương án. so_ca_toi_som_hon_chang_chinh: phép kiểm nhất quán (chỉ có thể khác 0 khi quy tắc "
            "quay đầu cấm lần chuyển đó).")
    ghi_so_lieu({f"TC_{ten_mau}_{r.loai_ngay}_{r.phuong_an}_{c}": getattr(r, c) for r in bang.itertuples(index=False)
                 for c in ["chang_co_tuyen_chung_pt", "chang_co_tuyen_chung_giu_pt", "chang_co_tc_giu_di_truoc_pt",
                           "phuong_an_co_chang_giu_pt", "phuong_an_moi_chang_giu_pt", "so_ca_toi_som_hon_chang_chinh"]})
    return True


def so_lan2(ten_mau: str = "S2") -> bool:
    giong = True
    for ngay in NAM_LOAI_NGAY:
        g = pd.read_parquet(THU_MUC / ten_tep(ten_mau, ngay)).equals(pd.read_parquet(THU_MUC / ten_tep(ten_mau, ngay, "_lan2")))
        giong &= g
        print(ngay, "giống hệt" if g else "KHÁC")
    print("Tuyến chung hai lần giống hệt:", giong)
    return giong


if __name__ == "__main__":
    mau = sys.argv[1] if len(sys.argv) > 1 else "S2"
    if "--lan2" in sys.argv:
        sys.exit(0 if chay(mau, "_lan2") and so_lan2(mau) else 1)
    sys.exit(0 if chay(mau) else 1)
