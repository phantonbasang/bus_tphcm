"""A5. Kiểm bộ GTFS bằng GTFS validator của MobilityData (bản dòng lệnh, Java 17 trong môi trường conda).

Điều kiện đạt (Kế hoạch v5, III.1, A5): 0 lỗi ERROR; mỗi WARNING có giải thích.
Đầu vào: data/gtfs_tphcm.zip, cong_cu/gtfs_validator/gtfs-validator-8.0.1-cli.jar.
Đầu ra: outputs/gtfs_validator/{report.html,report.json,system_errors.json}, outputs/bang/A5_validator.{csv,md}.
Chạy: python -m src.du_lieu.kiem_gtfs
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src.tien_ich import GOC, OUTPUTS, ghi_so_lieu

TEP_JAR = GOC / "cong_cu" / "gtfs_validator" / "gtfs-validator-8.0.1-cli.jar"
TEP_ZIP = GOC / "data" / "gtfs_tphcm.zip"
THU_MUC_RA = OUTPUTS / "gtfs_validator"
JAVA = Path(sys.prefix) / "Library" / "bin" / "java.exe"   # OpenJDK 17 cài trong môi trường conda

# Giải thích cho từng mã thông báo (WARNING bắt buộc có giải thích)
GIAI_THICH = {
    "mixed_case_recommended_field": (
        "Tên viết toàn chữ hoa hoặc toàn chữ thường, chép nguyên từ eBMS (biển hiệu chuyến lấy từ tên trạm cuối "
        "của chiều; tên trạm; số hiệu '08_TC'). Chỉ ảnh hưởng cách hiển thị, không ảnh hưởng tìm đường. "
        "Giữ nguyên để bộ GTFS khớp dữ liệu nguồn eBMS."),
    "trip_headsign_matches_intermediate_stop": (
        "Biển hiệu chuyến trùng tên một trạm giữa hành trình: thường gặp ở tuyến vòng hoặc khi nhiều trạm cùng tên "
        "(3.891 trạm trùng tên với trạm khác). Mức INFO, không phải lỗi."),
}


def chay_validator() -> dict:
    """Chạy validator, trả về nội dung report.json."""
    if THU_MUC_RA.exists():
        shutil.rmtree(THU_MUC_RA)
    kq = subprocess.run([str(JAVA), "-jar", str(TEP_JAR), "-i", str(TEP_ZIP), "-o", str(THU_MUC_RA), "-c", "vn"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if kq.returncode != 0:
        raise RuntimeError(f"Validator lỗi (mã {kq.returncode}):\n{kq.stderr[-2000:]}")
    return json.loads((THU_MUC_RA / "report.json").read_text(encoding="utf-8"))


def tom_tat(report: dict) -> pd.DataFrame:
    """Bảng: mức độ, mã, số lượng, phân bố theo tệp/trường (trong các mẫu), giải thích."""
    dong = []
    for n in report["notices"]:
        mau = n.get("sampleNotices", [])
        theo = pd.Series([f"{m.get('filename')}:{m.get('fieldName')}" for m in mau if m.get("filename")]).value_counts()
        dong.append({"muc_do": n["severity"], "ma": n["code"], "so_luong": n["totalNotices"],
                     "theo_tep_truong_trong_mau": "; ".join(f"{k} ({v})" for k, v in theo.items()),
                     "giai_thich": GIAI_THICH.get(n["code"], "CHƯA CÓ GIẢI THÍCH")})
    df = pd.DataFrame(dong, columns=["muc_do", "ma", "so_luong", "theo_tep_truong_trong_mau", "giai_thich"])
    thu_tu = {"ERROR": 0, "WARNING": 1, "INFO": 2}
    return df.sort_values(["muc_do", "ma"], key=lambda c: c.map(thu_tu) if c.name == "muc_do" else c).reset_index(drop=True)


def chay() -> bool:
    """Chạy A5. True nếu 0 ERROR, 0 lỗi hệ thống và mọi WARNING có giải thích."""
    from src.du_lieu.lam_sach import _ghi_md

    report = chay_validator()
    loi_he_thong = json.loads((THU_MUC_RA / "system_errors.json").read_text(encoding="utf-8"))["notices"]
    df = tom_tat(report)
    so = {m: int(df.loc[df["muc_do"] == m, "so_luong"].sum()) for m in ["ERROR", "WARNING", "INFO"]}
    canh_bao_chua_giai_thich = int(((df["muc_do"] == "WARNING") & (df["giai_thich"] == "CHƯA CÓ GIẢI THÍCH")).sum())
    dk = pd.DataFrame([
        ("Số lỗi ERROR", 0, so["ERROR"], so["ERROR"] == 0),
        ("Số lỗi hệ thống của validator", 0, len(loi_he_thong), len(loi_he_thong) == 0),
        ("Loại WARNING chưa có giải thích", 0, canh_bao_chua_giai_thich, canh_bao_chua_giai_thich == 0),
    ], columns=["chi_so", "ky_vong", "thuc_te", "dat"])
    b = OUTPUTS / "bang"
    df.to_csv(b / "A5_validator.csv", index=False, encoding="utf-8")
    _ghi_md(df, b / "A5_validator.md", "A5. Kết quả GTFS validator (MobilityData v8.0.1)",
            f"Bộ dữ liệu: data/gtfs_tphcm.zip. Báo cáo đầy đủ: outputs/gtfs_validator/report.html. "
            f"Tổng: {so['ERROR']} ERROR, {so['WARNING']} WARNING, {so['INFO']} INFO.")
    dk.to_csv(b / "A5_kiem_dieu_kien.csv", index=False, encoding="utf-8")
    _ghi_md(dk, b / "A5_kiem_dieu_kien.md", "A5. Điều kiện đạt")
    ghi_so_lieu({"A5_so_error": so["ERROR"], "A5_so_warning": so["WARNING"], "A5_so_info": so["INFO"],
                 "A5_phien_ban_validator": report["summary"]["validatorVersion"]})
    with pd.option_context("display.width", 220, "display.max_colwidth", 70):
        print(dk.to_string(index=False))
        print("\n", df[["muc_do", "ma", "so_luong", "theo_tep_truong_trong_mau"]].to_string(index=False))
    dat = bool(dk["dat"].all())
    print("\nA5:", "ĐẠT" if dat else "KHÔNG ĐẠT")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
