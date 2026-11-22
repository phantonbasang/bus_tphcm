"""A1. Đọc JSON eBMS đã lưu (09/10/2026), xuất bảng trung gian parquet, kiểm số lượng.

Không gọi API. Chạy: python -m src.du_lieu.doc_ebms
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from src.tien_ich import DATA_INTERIM, DATA_RAW, GOC, OUTPUTS, ghi_bang_bam, ghi_so_lieu

THU_MUC_EBMS = DATA_RAW / "ebms"

# Điều kiện đạt của A1 (Kế hoạch v5, mục III.1, bước A1)
SO_LUONG_KY_VONG = {
    "so_tuyen": 181,
    "so_chieu": 338,
    "so_lich": 368,
    "so_chuyen": 21570,
    "so_tram": 5906,
}


def _doc_json(tep: Path):
    """Đọc một tệp JSON UTF-8."""
    return json.loads(tep.read_text(encoding="utf-8"))


def _cac_tep(thu_muc: str) -> list[Path]:
    """Danh sách tệp JSON của một thư mục con, sắp theo tên."""
    return sorted((THU_MUC_EBMS / thu_muc).glob("*.json"))


def _chuan_hoa_kieu(df: pd.DataFrame) -> pd.DataFrame:
    """Cột object có nhiều kiểu (trừ None) thì đổi sang chuỗi để ghi parquet được."""
    df = df.copy()
    for cot in df.columns[df.dtypes == object]:
        kieu = {type(v) for v in df[cot] if v is not None and not (isinstance(v, float) and pd.isna(v))}
        if len(kieu) > 1 and not kieu <= {int, float}:
            df[cot] = df[cot].map(lambda v: None if v is None else str(v))
    return df


def doc_tuyen() -> pd.DataFrame:
    """Bảng tuyến: chi tiết từng tuyến (thư mục chi_tiet), một dòng một tuyến."""
    return pd.DataFrame([_doc_json(t) for t in _cac_tep("chi_tiet")])


def doc_danh_muc_tuyen() -> pd.DataFrame:
    """Danh mục tuyến (getallroute.json) để đối chiếu với chi_tiet."""
    return pd.DataFrame(_doc_json(THU_MUC_EBMS / "getallroute.json"))


def doc_chieu() -> pd.DataFrame:
    """Bảng chiều (lượt đi/về) của mọi tuyến."""
    return pd.DataFrame([d for t in _cac_tep("chieu") for d in (_doc_json(t) or [])])


def doc_lich() -> pd.DataFrame:
    """Bảng lịch chạy (timetable) của mọi tuyến."""
    return pd.DataFrame([d for t in _cac_tep("lich") for d in (_doc_json(t) or [])])


def doc_chuyen() -> pd.DataFrame:
    """Bảng chuyến; ghi kèm tên tệp nguồn (RouteId_TimeTableId)."""
    dong = []
    for t in _cac_tep("chuyen"):
        for d in _doc_json(t) or []:
            dong.append({**d, "tep_nguon": t.stem})
    return pd.DataFrame(dong)


def doc_tram_chieu() -> pd.DataFrame:
    """Trạm theo từng chiều, giữ thứ tự xe đi qua (thu_tu bắt đầu từ 1)."""
    dong = []
    for t in _cac_tep("tram"):
        ma_tuyen, ma_chieu = (int(p) for p in t.stem.split("_"))
        for thu_tu, d in enumerate(_doc_json(t) or [], start=1):
            dong.append({"RouteId": ma_tuyen, "RouteVarId": ma_chieu, "thu_tu": thu_tu, **d})
    return pd.DataFrame(dong)


def doc_duong_di() -> pd.DataFrame:
    """Đường đi (shape) theo chiều: mỗi dòng một điểm, giữ thứ tự."""
    dong = []
    for t in _cac_tep("duong_di"):
        ma_tuyen, ma_chieu = (int(p) for p in t.stem.split("_"))
        d = _doc_json(t) or {}
        for thu_tu, (lat, lng) in enumerate(zip(d.get("lat", []), d.get("lng", [])), start=1):
            dong.append({"RouteId": ma_tuyen, "RouteVarId": ma_chieu, "thu_tu": thu_tu, "Lat": lat, "Lng": lng})
    return pd.DataFrame(dong)


def kiem_so_luong(bang: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """So số lượng đọc được với điều kiện đạt của A1."""
    thuc_te = {
        "so_tuyen": len(bang["tuyen"]),
        "so_chieu": len(bang["chieu"]),
        "so_lich": len(bang["lich"]),
        "so_chuyen": len(bang["chuyen"]),
        "so_tram": bang["tram_chieu"]["StopId"].nunique(),
    }
    dong = [{"chi_so": k, "ky_vong": v, "thuc_te": thuc_te[k], "dat": thuc_te[k] == v}
            for k, v in SO_LUONG_KY_VONG.items()]
    return pd.DataFrame(dong)


def kiem_nhat_quan(bang: dict[str, pd.DataFrame]) -> dict:
    """Các phép kiểm phụ (không phải điều kiện đạt): khóa trùng, liên kết giữa bảng, tệp rỗng."""
    tuyen, chieu, lich, chuyen, tc = (bang[k] for k in ["tuyen", "chieu", "lich", "chuyen", "tram_chieu"])
    dm = bang["danh_muc"]
    so_chuyen_dem = chuyen.groupby(["RouteId", "TimeTableId"]).size().rename("dem")
    dc = lich.merge(so_chuyen_dem, on=["RouteId", "TimeTableId"], how="left").fillna({"dem": 0})
    return {
        "danh_muc_getallroute": len(dm),
        "routeid_chi_tiet_khop_danh_muc": set(tuyen["RouteId"]) == set(dm["RouteId"]),
        "routeid_trung_trong_chi_tiet": int(tuyen["RouteId"].duplicated().sum()),
        "chieu_trung_khoa_(RouteId,RouteVarId)": int(chieu.duplicated(["RouteId", "RouteVarId"]).sum()),
        "lich_trung_khoa_(RouteId,TimeTableId)": int(lich.duplicated(["RouteId", "TimeTableId"]).sum()),
        "chuyen_trung_khoa_(RouteId,TripId)": int(chuyen.duplicated(["RouteId", "TripId"]).sum()),
        "chuyen_trung_TripId_toan_mang": int(chuyen["TripId"].duplicated().sum()),
        "tuyen_khong_co_chieu": sorted(set(tuyen["RouteId"]) - set(chieu["RouteId"])),
        "tuyen_khong_co_lich": sorted(set(tuyen["RouteId"]) - set(lich["RouteId"])),
        "lich_khong_co_chuyen": int((dc["dem"] == 0).sum()),
        "lich_so_chuyen_khac_TotalTrip": int((dc["dem"] != dc["TotalTrip"]).sum()),
        "chuyen_khong_khop_lich": int(len(chuyen.merge(lich[["RouteId", "TimeTableId"]], how="left",
                                                       indicator=True).query("_merge == 'left_only'"))),
        "so_dong_tram_theo_chieu": len(tc),
        "chieu_co_tram": int(tc[["RouteId", "RouteVarId"]].drop_duplicates().shape[0]),
        "chieu_co_duong_di": int(bang["duong_di"][["RouteId", "RouteVarId"]].drop_duplicates().shape[0]),
        "so_tep": {d: len(_cac_tep(d)) for d in ["chi_tiet", "chieu", "lich", "chuyen", "tram", "duong_di"]},
    }


def chay() -> bool:
    """Đọc toàn bộ, ghi parquet + bảng kiểm, trả về True nếu đạt điều kiện A1."""
    bang = {
        "danh_muc": doc_danh_muc_tuyen(),
        "tuyen": doc_tuyen(),
        "chieu": doc_chieu(),
        "lich": doc_lich(),
        "chuyen": doc_chuyen(),
        "tram_chieu": doc_tram_chieu(),
        "duong_di": doc_duong_di(),
    }
    bang["tram"] = bang["tram_chieu"].drop_duplicates("StopId").drop(columns=["RouteId", "RouteVarId", "thu_tu"])

    DATA_INTERIM.mkdir(parents=True, exist_ok=True)
    tep_ra = []
    for ten in ["tuyen", "chieu", "lich", "chuyen", "tram", "tram_chieu", "duong_di"]:
        tep = DATA_INTERIM / f"{ten}.parquet"
        _chuan_hoa_kieu(bang[ten]).to_parquet(tep, index=False)
        tep_ra.append(tep)
    ghi_bang_bam(tep_ra, ghi_chu="A1 doc_ebms")

    kq = kiem_so_luong(bang)
    phu = kiem_nhat_quan(bang)
    (OUTPUTS / "bang").mkdir(parents=True, exist_ok=True)
    kq.to_csv(OUTPUTS / "bang" / "A1_kiem_so_luong.csv", index=False, encoding="utf-8")
    md = ["# A1. Kiểm số lượng dữ liệu eBMS (bản lưu 09/10/2026)", "",
          "| Chỉ số | Kỳ vọng | Thực tế | Đạt |", "|---|---:|---:|---|"]
    md += [f"| {r.chi_so} | {r.ky_vong} | {r.thuc_te} | {'Đạt' if r.dat else 'KHÔNG'} |" for r in kq.itertuples()]
    md += ["", "## Kiểm phụ (không phải điều kiện đạt)", ""]
    md += [f"- {k}: {v}" for k, v in phu.items()]
    (OUTPUTS / "bang" / "A1_kiem_so_luong.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (OUTPUTS / "log").mkdir(parents=True, exist_ok=True)
    (OUTPUTS / "log" / "A1_kiem_phu.json").write_text(json.dumps(phu, ensure_ascii=False, indent=1, default=str),
                                                      encoding="utf-8")
    ghi_so_lieu({f"A1_{r.chi_so}": int(r.thuc_te) for r in kq.itertuples()})

    print(kq.to_string(index=False))
    print("\nKiểm phụ:")
    for k, v in phu.items():
        print(f"  {k}: {v}")
    print("\nParquet:", ", ".join(p.relative_to(GOC).as_posix() for p in tep_ra))
    dat = bool(kq["dat"].all())
    print("\nA1:", "ĐẠT" if dat else "KHÔNG ĐẠT")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
