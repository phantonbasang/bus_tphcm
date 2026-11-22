"""Tiện ích dùng chung: đường dẫn gốc dự án, mã băm, ghi số liệu."""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
DATA_RAW = GOC / "data" / "raw"
DATA_INTERIM = GOC / "data" / "interim"
OUTPUTS = GOC / "outputs"
TEP_BANG_BAM = OUTPUTS / "bang_bam.csv"
TEP_SO_LIEU = OUTPUTS / "so_lieu.json"
# Quy tắc 11: đối chiếu với dữ liệu cũ chỉ để kiểm code, chỉ ghi ở đây (không đưa vào bảng, số liệu của bài)
KIEM_NOI_BO = OUTPUTS / "log" / "kiem_noi_bo"


def sha256_tep(tep: Path, khoi: int = 1 << 20) -> str:
    """Tính mã băm SHA-256 của một tệp."""
    h = hashlib.sha256()
    with open(tep, "rb") as f:
        while chunk := f.read(khoi):
            h.update(chunk)
    return h.hexdigest()


def ghi_bang_bam(cac_tep: list[Path], ghi_chu: str = "") -> None:
    """Thêm/cập nhật mã băm của các tệp vào outputs/bang_bam.csv (khóa: đường dẫn tương đối)."""
    TEP_BANG_BAM.parent.mkdir(parents=True, exist_ok=True)
    cu: dict[str, dict] = {}
    if TEP_BANG_BAM.exists():
        with open(TEP_BANG_BAM, encoding="utf-8", newline="") as f:
            cu = {d["tep"]: d for d in csv.DictReader(f)}
    luc = datetime.now().isoformat(timespec="seconds")
    for tep in cac_tep:
        tuong_doi = tep.resolve().relative_to(GOC).as_posix()
        cu[tuong_doi] = {"tep": tuong_doi, "sha256": sha256_tep(tep),
                         "kich_thuoc_byte": tep.stat().st_size, "thoi_diem": luc, "ghi_chu": ghi_chu}
    with open(TEP_BANG_BAM, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["tep", "sha256", "kich_thuoc_byte", "thoi_diem", "ghi_chu"])
        w.writeheader()
        for k in sorted(cu):
            w.writerow(cu[k])


def ghi_so_lieu(cac_so: dict) -> None:
    """Gộp các số dùng trong bài vào outputs/so_lieu.json."""
    du_lieu = json.loads(TEP_SO_LIEU.read_text(encoding="utf-8")) if TEP_SO_LIEU.exists() else {}
    du_lieu.update(cac_so)
    TEP_SO_LIEU.write_text(json.dumps(du_lieu, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
