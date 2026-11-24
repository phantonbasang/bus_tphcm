"""Kiểm thử web: kết quả trên web phải trùng tuyệt đối kết quả nghiên cứu, lỗi đầu vào rõ ràng, tốc độ đạt yêu cầu.

  W1  Trùng S2 (chế độ trạm): toàn bộ 1.200 truy vấn S2, lịch thứ Tư, gửi qua /api/tim với mã trạm. So (T, số lần chuyển K,
      quãng đi bộ W, dãy mã tuyến) của F, A, B với bảng FAB của E3; truy vấn không có hành trình phải không có ở cả hai.
      Đạt: 1.200/1.200.
  W2  Đúng lịch theo loại ngày: 5 lịch × 200 truy vấn đầu của S2, so với E3 (T4) và E4 (T2, T6, T7, CN). Đạt: 1.000/1.000.
  W3  Chế độ tọa độ: 200 truy vấn của mẫu tọa độ E9, so (T, K, W) của F, A, B (hoặc trạng thái không có trạm gần, không có
      hành trình) với TimTuToaDo.tim gọi thẳng từ src. Đạt: 200/200.
  W4  Đầu vào sai trả 422 kèm thông báo tiếng Việt. Đạt: mọi ca.
  W5  Tốc độ đầu-cuối qua HTTP thật (uvicorn cổng 8001), 100 truy vấn đầu của mẫu đo tốc độ (E7), tuần tự:
      P50 < 300 ms và P90 < 1 s (ngưỡng của hàm ứng dụng trong khóa luận).
W1–W4 chạy qua TestClient của FastAPI (cùng tiến trình, cùng mã xử lý yêu cầu như HTTP thật).

Chạy từ gốc dự án:  python -s -m web.tests.kiem_web W1 W2 W3 W4 W5
Kết quả: web/tests/ket_qua/<mã>.csv (từng ca), <mã>.md (tóm tắt), tong_hop.md.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

GOC = Path(__file__).resolve().parents[2]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

from src.danh_gia.e3_fab import doc_dinh_nghia, ten_tep  # noqa: E402
from src.dinh_tuyen.diem_toi_diem import TimTuToaDo  # noqa: E402
from src.dinh_tuyen.mo_hinh import ThamSo  # noqa: E402
from src.du_lieu.lich_ngay import NAM_LOAI_NGAY, LichChay  # noqa: E402
from src.du_lieu.mang_di_bo import TEP_MANG, MangDiBo  # noqa: E402

KET_QUA = GOC / "web" / "tests" / "ket_qua"
MAU = GOC / "data" / "processed" / "mau"
TN = GOC / "outputs" / "thuc_nghiem"


def gio_chuoi(giay: int) -> str:
    giay = int(giay)
    return f"{giay // 3600:02d}:{giay % 3600 // 60:02d}:{giay % 60:02d}"


def ghi(ma: str, bang: pd.DataFrame, dong: list[str], dat: bool) -> str:
    KET_QUA.mkdir(parents=True, exist_ok=True)
    bang.to_csv(KET_QUA / f"{ma}.csv", index=False, encoding="utf-8")
    nd = [f"# {ma}: {'ĐẠT' if dat else 'KHÔNG ĐẠT'}", "", *dong, "", f"Chạy lúc {time.strftime('%Y-%m-%d %H:%M')}. Chi tiết: `{ma}.csv`."]
    (KET_QUA / f"{ma}.md").write_text("\n".join(nd) + "\n", encoding="utf-8")
    print("\n".join(nd), flush=True)
    return dong[-1]


def tu_web(d: dict):
    """(T, K, W, dãy mã tuyến) của F, A, B trong kết quả /api/tim; None nếu không có hành trình."""
    if d.get("trang_thai") != "co_hanh_trinh":
        return None
    ra = {}
    for x in "FAB":
        p = d["phuong_an"][x]
        ra[x] = (int(p["giay"]), int(p["so_chuyen"]) - 1, int(round(p["di_bo_m"])),
                 tuple(c["route_id"] for c in p["cac_chang"] if c["loai"] == "xe"))
    return ra


def tu_fab(dong) -> dict | None:
    if dong is None:
        return None
    ra = {}
    for x in "FAB":
        chang = json.loads(dong[f"cac_chang_{x}"])
        ra[x] = (int(dong[f"T_{x}"]), int(dong[f"K_{x}"]), int(dong[f"W_{x}"]),
                 tuple(str(c["route_id"]) for c in chang if c["loai"] == "xe"))
    return ra


def _so_voi_fab(c, mau: pd.DataFrame, loai: str) -> pd.DataFrame:
    fab = pd.read_parquet(TN / ten_tep("FAB", "S2", loai)).set_index("ma_truy_van")
    dong = []
    for q in mau.itertuples():
        r = c.post("/api/tim", json={"vi_do_di": 0, "kinh_do_di": 0, "vi_do_den": 0, "kinh_do_den": 0,
                                     "ma_tram_di": str(q.ma_tram_di), "ma_tram_den": str(q.ma_tram_den),
                                     "gio": gio_chuoi(q.gio_xuat_phat), "loai_ngay": loai})
        d = r.json()
        web = tu_web(d) if r.status_code == 200 else "loi"
        nc = tu_fab(fab.loc[q.ma_truy_van] if q.ma_truy_van in fab.index else None)
        dong.append({"loai_ngay": loai, "ma_truy_van": q.ma_truy_van, "http": r.status_code,
                     "co_hanh_trinh": web not in (None, "loi"), "trung": web == nc,
                     "tu_kiem": d.get("thuat_toan", {}).get("tu_kiem_dat"), "web": str(web), "nghien_cuu": str(nc)})
    return pd.DataFrame(dong)


def w1(c) -> str:
    b = _so_voi_fab(c, pd.read_csv(MAU / "truy_van_S2.csv"), "T4")
    dat = bool(b["trung"].all())
    return ghi("W1", b, [f"- Toàn bộ S2, lịch thứ Tư, chế độ trạm: {len(b)} truy vấn; có hành trình {int(b['co_hanh_trinh'].sum())}, "
                         f"không có {int((~b['co_hanh_trinh']).sum())}",
                         "- So (T, K, W, dãy mã tuyến) của F, A, B với bảng FAB của E3",
                         f"- Trùng: **{int(b['trung'].sum())}/{len(b)}**"], dat) and dat


def w2(c, so: int = 200) -> bool:
    mau = pd.read_csv(MAU / "truy_van_S2.csv").head(so)
    b = pd.concat([_so_voi_fab(c, mau, loai) for loai in NAM_LOAI_NGAY], ignore_index=True)
    theo = b.groupby("loai_ngay", sort=False)["trung"].agg(["sum", "count"])
    dat = bool(b["trung"].all())
    ghi("W2", b, [f"- 5 lịch × {so} truy vấn đầu của S2; so với E3 (T4), E4 (T2, T6, T7, CN)",
                  *[f"- {k}: {int(v['sum'])}/{int(v['count'])}" for k, v in theo.iterrows()],
                  f"- Trùng: **{int(b['trung'].sum())}/{len(b)}**"], dat)
    return dat


def w3(c) -> bool:
    mau = pd.read_csv(MAU / "truy_van_phu_toa_do.csv")
    ts = ThamSo()
    dn, _ = doc_dinh_nghia()
    tim = TimTuToaDo(LichChay.nap(GOC / "data" / "processed" / "lich_chay_T4.npz"), MangDiBo.nap(TEP_MANG))
    dong = []
    for q in mau.itertuples():
        r = c.post("/api/tim", json={"vi_do_di": q.vi_do_di, "kinh_do_di": q.kinh_do_di, "vi_do_den": q.vi_do_den,
                                     "kinh_do_den": q.kinh_do_den, "gio": gio_chuoi(q.gio_xuat_phat), "loai_ngay": "T4"})
        d = r.json()
        ref = tim.tim(q.vi_do_di, q.kinh_do_di, q.vi_do_den, q.kinh_do_den, int(q.gio_xuat_phat), ts, dn)
        src = ({x: (int(ref[x]["T"]), int(ref[x]["S"]) - 1, int(round(ref[x]["W"]))) for x in "FAB"}
               if ref["trang_thai"] == "co_hanh_trinh" else ref["trang_thai"])
        web = ({x: (int(d["phuong_an"][x]["giay"]), int(d["phuong_an"][x]["so_chuyen"]) - 1,
                    int(round(d["phuong_an"][x]["di_bo_m"]))) for x in "FAB"}
               if d.get("trang_thai") == "co_hanh_trinh" and "trang_thai_mo_hinh" not in d
               else d.get("trang_thai_mo_hinh", d.get("trang_thai", f"http {r.status_code}")))
        dong.append({"ma_truy_van": q.ma_truy_van, "http": r.status_code, "trang_thai": d.get("trang_thai_mo_hinh", d.get("trang_thai")),
                     "co_lo_trinh_xa_tram": (d.get("mo_rong") or {}).get("ket_qua") == "doan_xa_tram",
                     "trung": web == src, "web": str(web), "src": str(src)})
    b = pd.DataFrame(dong)
    dat = bool(b["trung"].all())
    ghi("W3", b, [f"- Mẫu tọa độ E9: {len(b)} truy vấn, lịch thứ Tư; so với TimTuToaDo.tim của src",
                  "- Trạng thái: " + ", ".join(f"{k} {v}" for k, v in b["trang_thai"].value_counts().items()),
                  f"- Trùng: **{int(b['trung'].sum())}/{len(b)}**",
                  f"- Điểm ngoài 500 m mà web tìm thêm được lộ trình qua trạm gần nhất (đoạn xe ôm, ngoài mô hình, "
                  f"không tính vào phép so): {int(b['co_lo_trinh_xa_tram'].sum())}"], dat)
    return dat


CA_W4 = [
    ("Thiếu tọa độ điểm đến", {"vi_do_di": 10.8, "kinh_do_di": 106.7, "gio": "07:00"}),
    ("Giờ 25:00", {"vi_do_di": 10.8, "kinh_do_di": 106.7, "vi_do_den": 10.77, "kinh_do_den": 106.69, "gio": "25:00"}),
    ("Giờ chữ", {"vi_do_di": 10.8, "kinh_do_di": 106.7, "vi_do_den": 10.77, "kinh_do_den": 106.69, "gio": "bay gio"}),
    ("Loại ngày cũ 'ngay_thuong'", {"vi_do_di": 10.8, "kinh_do_di": 106.7, "vi_do_den": 10.77, "kinh_do_den": 106.69,
                                    "loai_ngay": "ngay_thuong"}),
    ("Tọa độ ngoài vùng (Hà Nội)", {"vi_do_di": 21.0285, "kinh_do_di": 105.8542, "vi_do_den": 10.77, "kinh_do_den": 106.69}),
    ("Mã trạm không có", {"vi_do_di": 0, "kinh_do_di": 0, "vi_do_den": 10.77, "kinh_do_den": 106.69, "ma_tram_di": "khong_co"}),
    ("Điểm đến trùng điểm đi", {"vi_do_di": 0, "kinh_do_di": 0, "vi_do_den": 0, "kinh_do_den": 0, "ma_tram_di": "266",
                                "ma_tram_den": "266"}),
    ("Vĩ độ chữ", {"vi_do_di": "abc", "kinh_do_di": 106.7, "vi_do_den": 10.77, "kinh_do_den": 106.69}),
]
CA_W4_GET = [("Tuyến không có", "/api/tuyen/khong_co"), ("Trạm không có", "/api/tram/khong_co"),
             ("Loại ngày sai ở trang tuyến", "/api/tuyen/41?loai_ngay=thu_hai"), ("Gợi ý thiếu q", "/api/goi_y")]


def w4(c) -> bool:
    dong = []
    for ten, body in CA_W4:
        r = c.post("/api/tim", json=body)
        dong.append((ten, r.status_code, r.json().get("detail")))
    for ten, url in CA_W4_GET:
        r = c.get(url)
        dong.append((ten, r.status_code, r.json().get("detail")))
    b = pd.DataFrame(dong, columns=["ca", "http", "thong_bao"])
    b["dat"] = (b["http"] == 422) & b["thong_bao"].map(lambda s: isinstance(s, str) and any(ch in s for ch in "ăâđêôơưạảãáàếềệ"))
    dat = bool(b["dat"].all())
    ghi("W4", b, ["| Ca | HTTP | Thông báo |", "|---|---|---|", *[f"| {r.ca} | {r.http} | {r.thong_bao} |" for r in b.itertuples()],
                  "", f"- Đạt (422 kèm thông báo tiếng Việt): **{int(b['dat'].sum())}/{len(b)}**"], dat)
    return dat


def w5(so: int = 100) -> bool:
    import httpx
    mau = pd.read_csv(MAU / "truy_van_phu_do_toc_do.csv").head(so)
    t0 = time.perf_counter()
    p = subprocess.Popen([sys.executable, "-s", "-m", "uvicorn", "web.backend.api:app", "--port", "8001", "--log-level", "warning"],
                         cwd=GOC, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    try:
        with httpx.Client(base_url="http://127.0.0.1:8001", timeout=60) as c:
            while True:
                try:
                    if c.get("/api/suc_khoe").status_code == 200:
                        break
                except httpx.TransportError:
                    pass
                if p.poll() is not None:
                    raise SystemExit("Back-end dừng khi khởi động.")
                time.sleep(0.5)
            khoi_dong = time.perf_counter() - t0
            dong = []
            for q in mau.itertuples():
                body = {"vi_do_di": 0, "kinh_do_di": 0, "vi_do_den": 0, "kinh_do_den": 0, "ma_tram_di": str(q.ma_tram_di),
                        "ma_tram_den": str(q.ma_tram_den), "gio": gio_chuoi(q.gio_xuat_phat), "loai_ngay": "T4"}
                t = time.perf_counter()
                r = c.post("/api/tim", json=body)
                ms = (time.perf_counter() - t) * 1000
                d = r.json()
                dong.append({"ma_truy_van": q.ma_truy_van, "tang": q.tang, "http": r.status_code, "ms": round(ms, 1),
                             "ms_xu_ly": d.get("ms_xu_ly"), "ms_thuat_toan": d.get("thuat_toan", {}).get("ms_thuat_toan")})
    finally:
        p.terminate()
        p.wait(timeout=30)
    b = pd.DataFrame(dong)
    p50, p90, p99 = (float(np.percentile(b["ms"], x)) for x in (50, 90, 99))
    dat = p50 < 300 and p90 < 1000
    ghi("W5", b, [f"- {len(b)} truy vấn đầu của mẫu đo tốc độ (E7), lịch thứ Tư, tuần tự qua HTTP (uvicorn cổng 8001)",
                  f"- Đầu-cuối: **P50 {p50:.0f} ms, P90 {p90:.0f} ms**, P99 {p99:.0f} ms",
                  f"- Trung vị theo tầng: " + ", ".join(f"{k} {v:.0f} ms" for k, v in b.groupby('tang')['ms'].median().items()),
                  f"- Riêng thuật toán (trung vị): {b['ms_thuat_toan'].median():.0f} ms; khởi động back-end: {khoi_dong:.1f} s",
                  "- Ngưỡng: P50 < 300 ms, P90 < 1 s"], dat)
    return dat


def main(cac: list[str]) -> int:
    kq = {}
    can_client = [m for m in cac if m in ("W1", "W2", "W3", "W4")]
    if can_client:
        from fastapi.testclient import TestClient
        from web.backend.api import app
        with TestClient(app) as c:
            for m in can_client:
                t = time.perf_counter()
                kq[m] = {"W1": w1, "W2": w2, "W3": w3, "W4": w4}[m](c)
                print(f"{m}: {'ĐẠT' if kq[m] else 'KHÔNG ĐẠT'} ({time.perf_counter() - t:.0f} s)", flush=True)
    if "W5" in cac:
        kq["W5"] = w5()
    tong = ["# Tổng hợp kiểm thử web", "", "| Mã | Kết quả |", "|---|---|"]
    for m in ("W1", "W2", "W3", "W4", "W5"):
        tep = KET_QUA / f"{m}.md"
        if tep.exists():
            tong.append(f"| [{m}]({m}.md) | {tep.read_text(encoding='utf-8').splitlines()[0].split(': ', 1)[1]} |")
    (KET_QUA / "tong_hop.md").write_text("\n".join(tong) + "\n", encoding="utf-8")
    return 0 if all(kq.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["W1", "W2", "W3", "W4", "W5"]))
