"""Quy tắc 10 (CLAUDE.md): chạy lại một bước phải ra y hệt.

Dấu vân tay của tệp đầu ra:
- .parquet: so nội dung bảng sau khi sắp xếp (mã băm SHA-256 của bảng đã sắp theo mọi cột, đã chuẩn hóa NaN);
- .zip: mã băm từng tệp bên trong (bỏ qua thời điểm ghi trong zip);
- tệp khác: SHA-256 của nội dung.
Chạy: python -m src.kiem_lap_lai A1 A2 A3 A4   (chạy lại các bước đã có đầu ra, so với lần chạy trước)
"""
from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

import pandas as pd

from src.tien_ich import GOC, OUTPUTS, sha256_tep

# Đầu ra của từng bước (mẫu glob tính từ gốc dự án)
DAU_RA = {
    "A1": ["data/interim/*.parquet", "outputs/bang/A1_*", "outputs/log/A1_*"],
    "A2": ["data/interim/sach/*.parquet", "outputs/bang/A2_*", "outputs/bang/B_van_de_du_lieu.*",
           "outputs/log/kiem_noi_bo/A2_*"],
    "A3": ["data/processed/diem_dung.parquet", "data/processed/gio_den_tram.parquet",
           "data/processed/chieu_pham_vi.parquet", "outputs/bang/A3_*", "outputs/log/A3_*",
           "outputs/log/kiem_noi_bo/A3_*"],
    "A4": ["data/gtfs/*.txt", "data/gtfs_tphcm.zip", "outputs/bang/A4_*", "outputs/log/kiem_noi_bo/A4_*"],
    "A6": ["data/interim/osm_*", "data/processed/mang_di_bo.npz", "data/processed/di_bo_giua_tram_duong_pho.parquet",
           "outputs/bang/A6_*", "outputs/log/kiem_noi_bo/A6_*"],
    "A3b_FIFO": ["outputs/bang/A3b_*", "outputs/bang/FIFO_*"],
    # report.json/html của validator có ghi giờ chạy nên chỉ so bảng tóm tắt
    "A5": ["outputs/bang/A5_*", "outputs/gtfs_validator/system_errors.json"],
    "A7": ["data/processed/lich_chay_*.npz", "outputs/bang/A7_*", "outputs/log/kiem_noi_bo/A7_*"],
    "A9": ["outputs/bang/A9_*"],
    "A10": ["data/processed/tram_don_vi_hanh_chinh.csv", "outputs/bang/A10_*"],
    "D1": ["data/processed/mau/*.csv", "outputs/bang/D_*"],
}
# Tệp đầu ra có ghi thời gian chạy hoặc dấu thời gian nên không so (ghi rõ lý do)
BO_QUA = {"data/interim/osm_thong_tin.json": "có ghi số giây đọc pbf"}


def _ham_chay(buoc: str):
    """Hàm chay() của từng bước."""
    if buoc == "A1":
        from src.du_lieu.doc_ebms import chay
    elif buoc == "A2":
        from src.du_lieu.lam_sach import chay
    elif buoc == "A3":
        from src.du_lieu.noi_suy import chay
    elif buoc == "A4":
        from src.du_lieu.dong_goi_gtfs import chay
    elif buoc == "A6":
        from src.du_lieu.mang_di_bo import chay
    elif buoc == "A3b_FIFO":
        from src.du_lieu.kiem_lich_trinh import chay
    elif buoc == "A5":
        from src.du_lieu.kiem_gtfs import chay
    elif buoc == "A7":
        from src.du_lieu.lich_ngay import chay
    elif buoc == "A9":
        from src.du_lieu.chat_luong import chay
    elif buoc == "A10":
        from src.du_lieu.don_vi_hanh_chinh import chay
    elif buoc == "D1":
        from src.mau.kiem_mau import chay
    else:
        raise ValueError(buoc)
    return chay


def dau_van_tay(tep: Path) -> str:
    """Dấu vân tay nội dung của một tệp đầu ra."""
    if tep.suffix == ".parquet":
        df = pd.read_parquet(tep)
        df = df[sorted(df.columns)]
        df = df.sort_values(list(df.columns), kind="mergesort", na_position="last").reset_index(drop=True)
        return hashlib.sha256(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes()
                              + ",".join(df.columns).encode()).hexdigest()
    if tep.suffix in (".zip", ".npz"):   # .npz là zip, có ghi giờ ghi tệp: so nội dung từng mảng
        h = hashlib.sha256()
        with zipfile.ZipFile(tep) as z:
            for ten in sorted(z.namelist()):
                h.update(ten.encode() + hashlib.sha256(z.read(ten)).digest())
        return h.hexdigest()
    return sha256_tep(tep)


def chup(buoc: str) -> dict[str, str]:
    """Dấu vân tay mọi tệp đầu ra hiện có của một bước."""
    kq = {}
    for mau in DAU_RA[buoc]:
        for tep in sorted(GOC.glob(mau)):
            k = tep.relative_to(GOC).as_posix()
            if tep.is_file() and k not in BO_QUA:
                kq[k] = dau_van_tay(tep)
    return kq


def so_sanh(truoc: dict[str, str], sau: dict[str, str]) -> pd.DataFrame:
    """Bảng so hai lần chạy theo từng tệp."""
    dong = [(k, k in truoc, k in sau, truoc.get(k) == sau.get(k)) for k in sorted(set(truoc) | set(sau))]
    return pd.DataFrame(dong, columns=["tep", "co_lan_1", "co_lan_2", "giong_het"])


def kiem_buoc(buoc: str, chay_lan_1: bool = False) -> pd.DataFrame:
    """Chạy lại bước (lần 2) và so với đầu ra đang có (lần 1). chay_lan_1=True thì chạy cả lần 1 trước."""
    ham = _ham_chay(buoc)
    truoc = chup(buoc)
    if chay_lan_1 or not truoc:
        ham()
        truoc = chup(buoc)
    else:
        print(f"{buoc}: dùng đầu ra đang có làm lần 1 ({len(truoc)} tệp)")
    if buoc == "A6":   # xóa bảng đường đã lưu để lần 2 đọc lại pbf từ đầu, kiểm cả bước đọc OSM
        for tep in GOC.glob("data/interim/osm_*"):
            tep.unlink()
    ham()
    bang = so_sanh(truoc, chup(buoc))
    bang.insert(0, "buoc", buoc)
    (OUTPUTS / "log").mkdir(parents=True, exist_ok=True)
    bang.to_csv(OUTPUTS / "log" / f"lap_lai_{buoc}.csv", index=False, encoding="utf-8")
    return bang


if __name__ == "__main__":
    tong = []
    lan_1 = "--chay-lan-1" in sys.argv
    for b in [x for x in sys.argv[1:] if not x.startswith("--")]:
        print(f"\n===== Chạy lại {b} =====")
        bg = kiem_buoc(b, chay_lan_1=lan_1)
        tong.append(bg)
        print(f"{b}: {int(bg['giong_het'].sum())}/{len(bg)} tệp giống hệt")
        if not bg["giong_het"].all():
            print(bg[~bg["giong_het"]].to_string(index=False))
    if tong:
        t = pd.concat(tong).groupby("buoc", sort=False).agg(so_tep=("tep", "size"), giong_het=("giong_het", "sum"))
        print("\nTổng hợp:\n", t.to_string())
        sys.exit(0 if (t["so_tep"] == t["giong_het"]).all() else 1)
