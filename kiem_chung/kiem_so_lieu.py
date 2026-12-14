"""Kiểm chứng số liệu trước giảng viên phản biện. Chỉ đọc dữ liệu, không ghi tệp nào.

  python kiem_chung\\kiem_so_lieu.py                 Tính lại các số chính, đặt cạnh số in trong khóa luận
  python kiem_chung\\kiem_so_lieu.py S2_0161         Chạy thuật toán ngay cho một truy vấn (gõ được nhiều mã)
  python kiem_chung\\kiem_so_lieu.py ngau_nhien 3    Máy bốc ngẫu nhiên 3 truy vấn rồi chạy

Phần tính lại không gọi hàm chọn phương án và hàm thống kê trong src: F, A, B được chọn lại từ tập Pareto đã lưu bằng
cách viết khác (sắp xếp bảng), để hai cách tính độc lập kiểm lẫn nhau.
"""
import random
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
TN = GOC / "outputs" / "thuc_nghiem"
LICH = {"T2": "Thứ Hai", "T4": "Thứ Ba đến thứ Năm", "T6": "Thứ Sáu", "T7": "Thứ Bảy", "CN": "Chủ nhật"}
TEN = {"F": "Nhanh nhất", "A": "Ít chuyển tuyến", "B": "Ít đi bộ"}


def so(x, le=0):
    """Viết số kiểu Việt Nam: 1.041 và 71,4."""
    return f"{x:,.{le}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def tep(loai, ngay):
    return TN / (f"E3_{loai}_S2.parquet" if ngay == "T4" else f"E4_{loai}_S2_{ngay}.parquet")


def chon_lai(pa):
    """Chọn F, A, B từ tập Pareto: nới 25%, tối thiểu 15 phút, bậc đi bộ 50 m, thêm tối đa 1 lần chuyển."""
    pa = pa[["ma_truy_van", "T", "K", "W"]].copy()
    g = pa.groupby("ma_truy_van")["T"].transform("min")
    f = pa.sort_values(["T", "K", "W"]).groupby("ma_truy_van").first()
    trong = pa[pa["T"] <= g + np.maximum(0.25 * g, 900)].copy()
    a = trong.sort_values(["K", "T", "W"]).groupby("ma_truy_van").first()
    trong["bac"] = trong["W"] // 50
    u = trong[trong["K"] <= trong["ma_truy_van"].map(a["K"]) + 1]
    b = u.sort_values(["bac", "K", "T", "W"]).groupby("ma_truy_van").first()[["T", "K", "W"]]
    return f.add_suffix("_F").join(a.add_suffix("_A")).join(b.add_suffix("_B"))


def ba_chi_so(d):
    khac = (d[["T_A", "K_A", "W_A"]].to_numpy() != d[["T_B", "K_B", "W_B"]].to_numpy()).any(axis=1)
    bot = (d["W_A"] - d["W_B"])[khac]
    them = d["K_B"] - d["K_A"]
    vi_pham = (them > 0) & ((d["W_A"] - d["W_B"]) < 50 * them)
    return len(d), int(khac.sum()), bot, int(vi_pham.sum())


def in_dong(ten, luan_van, tinh_lai, cho):
    dau = "KHỚP" if luan_van == tinh_lai else "KHÁC"
    print(f"  {ten:<50}{luan_van:>15}{tinh_lai:>15}   {dau}   {cho}")
    return luan_van == tinh_lai


def bang_so():
    dat = []
    print(f"  {'':<50}{'Khóa luận':>15}{'Tính lại':>15}")

    print("\n1. DỮ LIỆU (đếm dòng trong data/gtfs và data/processed)")
    gtfs = GOC / "data" / "gtfs"
    for ten, t, lv in [("Tuyến", "routes", "166"), ("Trạm", "stops", "5.870"), ("Chuyến", "trips", "20.366"),
                       ("Dòng giờ dừng", "stop_times", "940.411")]:
        dat.append(in_dong(ten, lv, so(len(pd.read_csv(gtfs / f"{t}.txt", dtype=str, usecols=[0]))), "Bảng 4.3, tr. 44"))
    db = pd.read_parquet(GOC / "data" / "processed" / "di_bo_giua_tram_duong_pho.parquet")
    dat.append(in_dong("Cặp trạm cách ≤ 500 m, đường thẳng", "21.992", so((db["khoang_cach_thang_m"] <= 500).sum()), "Bảng 4.5, tr. 47"))
    dat.append(in_dong("Cặp trạm cách ≤ 500 m, theo đường phố", "16.551", so((db["khoang_cach_m"] <= 500).sum()), "Bảng 4.5, tr. 47"))

    print("\n2. BA GIẢ THUYẾT (chọn lại ba phương án từ tập Pareto, lịch thứ Ba đến thứ Năm)")
    d = chon_lai(pd.read_parquet(tep("pareto", "T4")))
    n, k1, bot, k3 = ba_chi_so(d)
    muc = 0.05 / 3
    x = np.sort(bot.to_numpy())
    r = int(stats.binom.ppf(muc, len(x), 0.5))          # số lớn nhất có P(Bin ≤ r − 1) ≤ mức
    c92 = "Bảng 7.2, tr. 92"
    dat += [in_dong("Truy vấn có lộ trình, trên 1.200", "1.041", so(n), c92),
            in_dong("GT1: số truy vấn A khác B", "743", so(k1), c92),
            in_dong("GT1: tỷ lệ (%)", "71,4", so(100 * k1 / n, 1), c92),
            in_dong("GT1: cận dưới 98,33% (%), cần trên 50", "68,3", so(100 * stats.beta.ppf(muc, k1, n - k1 + 1), 1), c92),
            in_dong("GT2: trung vị mét đi bộ bớt được", "229", so(np.median(x)), c92),
            in_dong("GT2: cận dưới 98,33% (m), cần trên 200", "210", so(x[r - 1]), c92),
            in_dong("GT3: số truy vấn vi phạm", "56", so(k3), c92),
            in_dong("GT3: tỷ lệ (%), cần dưới 5", "5,4", so(100 * k3 / n, 1), c92),
            in_dong("GT3: cận trên 98,33% (%)", "7,1", so(100 * stats.beta.ppf(1 - muc, k3 + 1, n - k3), 1), c92),
            in_dong("GT3: giá trị p", "0,741", so(stats.binom.cdf(k3, n, 0.05), 3), c92)]

    print("\n3. ĐỦ NĂM LỊCH (tỷ lệ A khác B | trung vị mét bớt | tỷ lệ vi phạm GT3)")
    for ngay, lv in {"T2": "71,1|230|5,3", "T4": "71,4|229|5,4", "T6": "71,4|229|5,4", "T7": "70,5|227,5|5,0",
                     "CN": "70,5|227|5,0"}.items():
        n2, a2, b2, c2 = ba_chi_so(chon_lai(pd.read_parquet(tep("pareto", ngay))))
        tv = float(np.median(b2))
        dat.append(in_dong(LICH[ngay], lv, f"{so(100 * a2 / n2, 1)}|{so(tv, 0 if tv == int(tv) else 1)}|{so(100 * c2 / n2, 1)}",
                           "Bảng 7.4, tr. 96"))

    print("\n4. SO GHÉP VÀ TỐC ĐỘ")
    dat.append(in_dong("Ít đi bộ so với ít chuyển tuyến: chậm hơn (phút)", "2,6", so(np.median(d["T_B"] - d["T_A"]) / 60, 1), "Bảng 7.3, tr. 94"))
    dat.append(in_dong("Ít đi bộ so với ít chuyển tuyến: đi bộ (m)", "-126", so(np.median(d["W_B"] - d["W_A"])), "Bảng 7.3, tr. 94"))
    td = pd.read_parquet(TN / "E7_toc_do.parquet")
    ms = td[(td["ngay"] == "T4") & (td["thuat_toan"] == "ung_dung")]["ms"]
    dat.append(in_dong("Thời gian truy vấn trung vị (ms), 260 truy vấn", "102,2", so(ms.median(), 1), "Bảng 7.7, tr. 100"))
    dat.append(in_dong("Truy vấn dưới 1 giây (%)", "98,8", so(100 * (ms < 1000).mean(), 1), "Bảng 7.7, tr. 100"))
    print(f"\n  KẾT QUẢ: {sum(dat)}/{len(dat)} số khớp khóa luận.")


def gio(giay):
    return f"{int(giay) // 3600:02d}:{int(giay) % 3600 // 60:02d}:{int(giay) % 60:02d}"


def chay_truy_van(cac_ma):
    """Chạy McRAPTOR từ lịch xe ngay lúc này, rồi so với kết quả đã lưu khi làm thực nghiệm."""
    from src.dinh_tuyen.mcraptor import mcraptor
    from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo
    from src.du_lieu.lich_ngay import LichChay

    print("Đang nạp lịch xe thứ Ba đến thứ Năm...", flush=True)
    lich = LichChay.nap(GOC / "data" / "processed" / "lich_chay_T4.npz")
    kc = BangKhoangCach(lich)
    tuyen = pd.read_csv(GOC / "data" / "gtfs" / "routes.txt", dtype=str).set_index("route_id")["route_short_name"]
    tram = pd.read_csv(GOC / "data" / "gtfs" / "stops.txt", dtype=str).set_index("stop_id")["stop_name"]
    mau = pd.read_csv(GOC / "data" / "processed" / "mau" / "truy_van_S2.csv").set_index("ma_truy_van")
    luu = pd.read_parquet(tep("pareto", "T4"))
    fab = pd.read_parquet(tep("FAB", "T4")).set_index("ma_truy_van")
    for ma in cac_ma:
        if ma not in mau.index:
            print(f"\nKhông có mã {ma}. Mã hợp lệ: S2_0000 đến S2_1199.")
            continue
        q = mau.loc[ma]
        t0 = time.perf_counter()
        kq = mcraptor(lich, int(q["tram_di"]), int(q["tram_den"]), int(q["gio_xuat_phat"]), ThamSo(), kc=kc)
        ms = (time.perf_counter() - t0) * 1000
        print(f"\n=== {ma}: {tram[str(q['ma_tram_di'])]} -> {tram[str(q['ma_tram_den'])]}, xuất phát {gio(q['gio_xuat_phat'])}, "
              f"cách {so(q['khoang_cach_m'])} m đường chim bay ===")
        moi = []
        for t, s, w, nhan in kq.pareto():
            xe = [str(tuyen[str(lich.tuyen_route_id[c["tuyen"]])]) for c in kq.hanh_trinh(nhan) if c["loai"] == "xe"]
            moi.append({"ma_truy_van": ma, "T": int(t), "K": int(s) - 1, "W": int(round(w)), "tuyen": " > ".join(xe)})
        cu = luu[luu["ma_truy_van"] == ma]
        if not moi:
            print(f"Không có lộ trình. Kết quả đã lưu cũng không có: {'KHỚP' if cu.empty else 'KHÁC'}")
            continue
        moi = pd.DataFrame(moi).sort_values(["T", "K", "W"]).reset_index(drop=True)
        c = chon_lai(moi).iloc[0]
        t_sao = moi["T"].min()
        gioi_han = t_sao + max(0.25 * t_sao, 900)
        print(f"Giới hạn thời gian: {so(t_sao / 60, 1)} + max(25% của {so(t_sao / 60, 1)}; 15) = {so(gioi_han / 60, 1)} phút")
        print(f"{'Phút':>7}{'Chuyển':>8}{'Đi bộ':>8}{'Bậc 50 m':>10}  Đủ nhanh  Vai trò")
        for h in moi.itertuples():
            vai = ", ".join(TEN[p] for p in "FAB" if (h.T, h.K, h.W) == (c[f"T_{p}"], c[f"K_{p}"], c[f"W_{p}"]))
            print(f"{so(h.T / 60, 1):>7}{h.K:>8}{h.W:>6} m{h.W // 50:>10}  {'Có' if h.T <= gioi_han else 'Không':<9} {vai}")
        for p in "FAB":
            h = moi[(moi["T"] == c[f"T_{p}"]) & (moi["K"] == c[f"K_{p}"]) & (moi["W"] == c[f"W_{p}"])].iloc[0]
            print(f"  {TEN[p]:<16} tuyến {h['tuyen']}, tới lúc {gio(q['gio_xuat_phat'] + h['T'])}")
        khop_tap = set(zip(moi["T"], moi["K"], moi["W"])) == set(zip(cu["T"], cu["K"], cu["W"]))
        khop_fab = all(c[f"{x}_{p}"] == fab.at[ma, f"{x}_{p}"] for p in "FAB" for x in "TKW")
        print(f"So với kết quả đã lưu: tập Pareto {'KHỚP' if khop_tap else 'KHÁC'}, ba phương án {'KHỚP' if khop_fab else 'KHÁC'}. "
              f"McRAPTOR đầy đủ chạy {so(ms)} ms.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ts = sys.argv[1:]
    if not ts:
        bang_so()
    elif ts[0] == "ngau_nhien":
        chay_truy_van([f"S2_{i:04d}" for i in random.sample(range(1200), int(ts[1]) if len(ts) > 1 else 3)])
    else:
        chay_truy_van([t.upper() for t in ts])
