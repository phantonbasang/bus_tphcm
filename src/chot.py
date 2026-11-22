"""Chốt một tệp và tạo bản lưu ở các mốc (CLAUDE.md, quy tắc 2 và 5).

- Chốt: tính SHA-256 của tệp, ghi tên tệp, mã băm, ngày giờ vào giao_thuc/nhat_ky_chot.md.
- Bản lưu: _ban_luu/<YYYYMMDD-HHMM>_<moc>.zip gồm giao_thuc/, src/, tests/, outputs/ (bỏ __pycache__, không gồm dữ liệu),
  ghi tên bản lưu và mã băm vào nhat_ky_chot.md và outputs/bang_bam.csv.
Chạy: python -s -m src.chot <moc> [tệp cần chốt ...]
  ví dụ: python -s -m src.chot chot_giao_thuc giao_thuc/giao_thuc_v2.json
"""
from __future__ import annotations

import sys
import zipfile
from datetime import datetime
from pathlib import Path

from src.tien_ich import GOC, ghi_bang_bam, sha256_tep

NHAT_KY = GOC / "giao_thuc" / "nhat_ky_chot.md"
THU_MUC_LUU = ["giao_thuc", "src", "tests", "outputs"]


def tao_ban_luu(moc: str, luc: datetime) -> Path:
    """Nén các thư mục của dự án (không gồm dữ liệu) thành _ban_luu/<YYYYMMDD-HHMM>_<moc>.zip."""
    tep = GOC / "_ban_luu" / f"{luc:%Y%m%d-%H%M}_{moc}.zip"
    tep.parent.mkdir(exist_ok=True)
    if tep.exists():
        raise FileExistsError(f"Đã có bản lưu {tep.name}")
    with zipfile.ZipFile(tep, "w", zipfile.ZIP_DEFLATED) as z:
        for thu_muc in THU_MUC_LUU:
            for p in sorted((GOC / thu_muc).rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    z.write(p, p.relative_to(GOC).as_posix())
    return tep


def chot(moc: str, cac_tep: list[Path]) -> None:
    """Băm các tệp cần chốt, tạo bản lưu, ghi nhật ký chốt và bảng băm."""
    luc = datetime.now()
    bam = [(t, sha256_tep(t)) for t in cac_tep]
    ban_luu = tao_ban_luu(moc, luc)
    bam_luu = sha256_tep(ban_luu)
    moi = not NHAT_KY.exists()
    with open(NHAT_KY, "a", encoding="utf-8") as f:
        if moi:
            f.write("# Nhật ký chốt\n\nMỗi mốc: tệp được chốt (mã băm SHA-256), thời điểm, bản lưu. Sau khi chốt không sửa các tệp đã chốt.\n")
        f.write(f"\n## {luc:%Y-%m-%d %H:%M:%S} — {moc}\n\n| Tệp | SHA-256 |\n|---|---|\n")
        for t, h in bam:
            f.write(f"| `{t.relative_to(GOC).as_posix()}` | `{h}` |\n")
        f.write(f"| Bản lưu `{ban_luu.relative_to(GOC).as_posix()}` | `{bam_luu}` |\n")
    ghi_bang_bam([*cac_tep, ban_luu], ghi_chu=f"mốc {moc}")
    for t, h in bam:
        print(f"Chốt {t.relative_to(GOC)}  SHA-256 {h}")
    print(f"Bản lưu {ban_luu.relative_to(GOC)}  SHA-256 {bam_luu}")
    print(f"Đã ghi {NHAT_KY.relative_to(GOC)}")


if __name__ == "__main__":
    chot(sys.argv[1], [GOC / a for a in sys.argv[2:]])
