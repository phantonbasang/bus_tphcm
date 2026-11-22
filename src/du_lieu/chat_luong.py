"""A9. Bảng chất lượng dữ liệu theo ISO/IEC 25012:2008 (Brief thuật toán, mục B.4; kế hoạch v5, VIII.3).

Năm đặc tính: Chính xác (Accuracy), Đầy đủ (Completeness), Nhất quán (Consistency), Cập nhật (Currentness),
Tuân thủ (Compliance). Mọi con số đọc từ tệp do code các bước A1–A7 sinh ra (outputs/so_lieu.json, outputs/bang,
data/), không nhập tay. Chỉ số chưa đo được (cần thực địa E11) ghi "chưa đo" kèm bước sẽ đo.
Chạy: python -m src.du_lieu.chat_luong
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from src.du_lieu.lich_ngay import NAM_LOAI_NGAY
from src.tien_ich import DATA_INTERIM, DATA_RAW, GOC, OUTPUTS, TEP_SO_LIEU, ghi_so_lieu

NGAY_BAO_VE = pd.Timestamp("2026-12-23")


def _pt(a: int, b: int) -> str:
    """'a/b (x,y%)'."""
    return f"{a}/{b} ({a / b * 100:.1f}%)".replace(".", ",")


def lap_bang() -> pd.DataFrame:
    """Dựng bảng chất lượng dữ liệu từ các đầu ra đã có."""
    so = json.loads(TEP_SO_LIEU.read_text(encoding="utf-8"))
    sach = DATA_INTERIM / "sach"
    tuyen, chieu, tram, lich = (pd.read_parquet(sach / f"{k}.parquet") for k in ["tuyen", "chieu", "tram", "lich"])
    tc = pd.read_parquet(sach / "tram_theo_chieu.parquet")
    dd = pd.read_parquet(sach / "duong_di.parquet")
    trips = pd.read_csv(GOC / "data" / "gtfs" / "trips.txt", dtype=str)
    feed = pd.read_csv(GOC / "data" / "gtfs" / "feed_info.txt", dtype=str).iloc[0]
    tai = json.loads((DATA_RAW / "ebms" / "_thong_tin_tai.json").read_text(encoding="utf-8"))["thoi_diem_tai"]
    osm = json.loads((DATA_RAW / "osm" / "_thong_tin.json").read_text(encoding="utf-8"))
    vd = pd.read_csv(OUTPUTS / "bang" / "B_van_de_du_lieu.csv")
    a2 = pd.read_csv(OUTPUTS / "bang" / "A2_kiem_toan_ven.csv")
    a4 = pd.read_csv(OUTPUTS / "bang" / "A4_kiem_tham_chieu.csv")
    a3 = pd.read_csv(OUTPUTS / "bang" / "A3_kiem_dieu_kien.csv")
    a7 = pd.read_csv(OUTPUTS / "bang" / "A7_kiem_cau_truc.csv") if (OUTPUTS / "bang" / "A7_kiem_cau_truc.csv").exists() else None
    cs = pd.read_csv(OUTPUTS / "bang" / "A3b_theo_cua_so.csv").set_index("cua_so")   # có cột loai_ngay
    v = vd.set_index("ma")["so_luong"]
    lich_co_chuyen = len(lich) - int(v["V09"])
    tram_hop_le = int(tram["toa_do_hop_le"].sum())
    chieu_co_shape = chieu.merge(dd[["route_id", "route_var_id"]].drop_duplicates(), on=["route_id", "route_var_id"]).shape[0]
    ngay_tai = pd.Timestamp(tai[:10])

    d = [
        # ---- Chính xác ----
        ("Chính xác (Accuracy)", "Độ lệch chiếu trạm lên mạng đường phố OSM (m): trung vị / P90 / P99 / lớn nhất",
         f"{so['A6_lech_chieu_trung_vi_m']} / {so['A6_lech_chieu_p90_m']} / {so['A6_lech_chieu_p99_m']} / {so['A6_lech_chieu_max_m']}",
         "A6"),
        ("Chính xác (Accuracy)", "Độ lệch chiếu trạm lên đường đi eBMS (m): trung vị / P99 / lớn nhất",
         f"{so['A3_lech_chieu_trung_vi_m']} / {so['A3_lech_chieu_p99_m']} / {so['A3_lech_chieu_max_m']}", "A3"),
        ("Chính xác (Accuracy)", "Lệch giờ nội suy giữa cách B (đường chim bay) và C (dọc đường đi), trung vị (phút)",
         str(so["A3_B_so_C_trung_vi_phut"]), "A3"),
        ("Chính xác (Accuracy)", "Thời gian chạy kế hoạch so với chuyến nhanh nhất cùng chiều, cửa sổ 06:30 / 12:00 / 17:00",
         "; ".join(f"{n}: " + " / ".join(f"{g.loc[c, 'ti_le_trung_binh']:.4f}" for c in ["06:30", "12:00", "17:00"])
                   for n, g in ((n, cs[cs["loai_ngay"] == n]) for n in NAM_LOAI_NGAY)),
         "A3b, 5 loại ngày (lịch gần như không kéo dài giờ cao điểm: hạn chế)"),
        ("Chính xác (Accuracy)", "Sai số giờ nội suy so với giờ xe thực tế tại trạm giữa", "chưa đo", "E11 (thực địa)"),
        # ---- Đầy đủ ----
        ("Đầy đủ (Completeness)", "Tuyến có chi tiết, chiều và lịch", _pt(len(tuyen), int(so["A1_so_tuyen"])), "A1, A2"),
        ("Đầy đủ (Completeness)", "Chiều có danh sách trạm và đường đi (shape)", _pt(chieu_co_shape, len(chieu)), "A2"),
        ("Đầy đủ (Completeness)", "Trạm có tọa độ hợp lệ", _pt(tram_hop_le, len(tram)), "A2"),
        ("Đầy đủ (Completeness)", "Lịch có ít nhất một chuyến", _pt(lich_co_chuyen, len(lich)), "A2"),
        ("Đầy đủ (Completeness)", "Chiều sẵn sàng nội suy (có chuyến, > 2 trạm, thời gian chạy hợp lý)",
         _pt(int(so["A2_so_chieu_san_sang_noi_suy"]), len(chieu)), "A2"),
        ("Đầy đủ (Completeness)", "Chuyến trong GTFS có shape", _pt(int(trips["shape_id"].notna().sum()), len(trips)), "A4"),
        ("Đầy đủ (Completeness)", "Trạm GTFS gắn được vào mạng đi bộ", _pt(int(so["A6_so_tram_gan_duoc"]), int(so["A4_so_tram"])),
         "A6"),
        # ---- Nhất quán ----
        ("Nhất quán (Consistency)", "Phép kiểm toàn vẹn khóa giữa các bảng eBMS đạt", _pt(int(a2["dat"].sum()), len(a2)), "A2"),
        ("Nhất quán (Consistency)", "Phép kiểm tham chiếu giữa các tệp GTFS đạt", _pt(int(a4["dat"].sum()), len(a4)), "A4"),
        ("Nhất quán (Consistency)", "Chuyến có giờ giảm dọc hành trình (sau nội suy)",
         str(int(a3.loc[a3["phep_kiem"].str.startswith("Giờ không giảm"), "so_vi_pham"].iloc[0])), "A3"),
        ("Nhất quán (Consistency)", "Đoạn có tốc độ ngoài 8–60 km/h (sau nội suy)",
         str(int(a3.loc[a3["phep_kiem"].str.startswith("Tốc độ đoạn"), "so_vi_pham"].iloc[0])), "A3"),
        ("Nhất quán (Consistency)", "Route pattern vi phạm FIFO (trước tách) / số cặp chuyến vượt nhau",
         "; ".join(f"{n}: {so[f'FIFO_{n}_so_pattern_vi_pham']}/{so[f'FIFO_{n}_so_pattern']} / {so[f'FIFO_{n}_so_cap_vuot']}"
                   for n in NAM_LOAI_NGAY), "FIFO, 5 loại ngày"),
        ("Nhất quán (Consistency)", "Route pattern vi phạm FIFO sau khi tách (5 loại ngày)",
         "chưa chạy A7" if a7 is None else str(int((~a7.loc[a7["phep_kiem"].str.contains("FIFO"), "dat"]).sum())), "A7"),
        ("Nhất quán (Consistency)", "Chiều thuộc tuyến có hai chiều ghi cùng một hướng (toàn bộ eBMS, trước khi lọc phạm vi)",
         str(int(v["V05"])), "A2"),
        ("Nhất quán (Consistency)", "Lượt dừng được xếp lại thứ tự cho khớp đường đi", f"{so['A3_so_luot_dung_doi_thu_tu']} lượt, "
         f"{so['A3_so_chieu_doi_thu_tu']} chiều", "A3"),
        # ---- Cập nhật ----
        ("Cập nhật (Currentness)", "Ngày tải dữ liệu eBMS", ngay_tai.date().isoformat(), "A1"),
        ("Cập nhật (Currentness)", "Khoảng hiệu lực của bộ GTFS", f"{feed['feed_start_date']}–{feed['feed_end_date']}", "A4"),
        ("Cập nhật (Currentness)", "Thời điểm dữ liệu OSM", str(osm.get("thoi_diem_du_lieu_osm")), "A6"),
        ("Cập nhật (Currentness)", "Số ngày từ ngày tải eBMS tới ngày bảo vệ", str((NGAY_BAO_VE - ngay_tai).days), "—"),
        ("Cập nhật (Currentness)", "Lịch chưa có hiệu lực / bị lịch mới thay thế vào ngày tải", f"{int(v['V08'])} / {int(v['V07'])}",
         "A2"),
        # ---- Tuân thủ ----
        ("Tuân thủ (Compliance)", "GTFS validator MobilityData: số ERROR / WARNING / INFO",
         f"{so['A5_so_error']} / {so['A5_so_warning']} / {so['A5_so_info']}", f"A5 (v{so['A5_phien_ban_validator']})"),
    ]
    return pd.DataFrame(d, columns=["dac_tinh_iso_25012", "chi_so", "gia_tri", "nguon_buoc"])


def chay() -> bool:
    """Ghi outputs/bang/A9_chat_luong_du_lieu.{csv,md}."""
    from src.du_lieu.lam_sach import _ghi_md

    bang = lap_bang()
    b = OUTPUTS / "bang"
    bang.to_csv(b / "A9_chat_luong_du_lieu.csv", index=False, encoding="utf-8")
    _ghi_md(bang, b / "A9_chat_luong_du_lieu.md", "A9. Chất lượng dữ liệu theo ISO/IEC 25012:2008",
            "Năm đặc tính theo Brief thuật toán B.4. Mọi giá trị đọc từ đầu ra của code; 'chưa đo' là chỉ số cần thực địa.")
    ghi_so_lieu({"A9_so_chi_so": len(bang), "A9_so_chi_so_chua_do": int((bang["gia_tri"] == "chưa đo").sum())})
    with pd.option_context("display.width", 230, "display.max_colwidth", 95):
        print(bang.to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
