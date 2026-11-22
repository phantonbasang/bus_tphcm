"""Phép kiểm nhanh cho E1 (McRAPTOR đầy đủ, lưu tập Pareto) và E2 (lưới định nghĩa, quy tắc chọn ghi trước)."""
import json

import pandas as pd
import pytest

from src.danh_gia import e1_pareto as e1
from src.danh_gia import e2_luoi as e2
from src.du_lieu.lich_ngay import NAM_LOAI_NGAY


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_e1_mot_truy_van(ngay):
    """Mỗi phần tử Pareto: T = trên xe + đi bộ + chờ, chờ ≥ 0, W là mét nguyên, tự kiểm 0 lỗi, chặng đọc được."""
    lich, kc = e1._lich(ngay)
    for q in e1.doc_mau("S1").head(2).itertuples():
        dong, tv, _ = e1.mot_truy_van(lich, kc, q, ngay)
        assert tv["so_loi_tu_kiem"] == 0 and tv["so_pareto"] == len(dong)
        for d in dong:
            assert d["T"] == d["giay_tren_xe"] + d["giay_di_bo"] + d["giay_cho"] and d["giay_cho"] >= 0
            assert d["K"] == d["so_chuyen"] - 1 and isinstance(d["W"], int)
            assert sum(c["loai"] == "xe" for c in json.loads(d["cac_chang"])) == d["so_chuyen"]


def test_e2_luoi_361():
    l = e2.luoi()
    assert len(l) == 361 and len({e2.nhan(d) for d in l}) == 361 and e2.nhan(l[-1]) == "D1"


def _bang(ds):
    """Bảng chỉ số giả: ds = [(phan_xu, h_m, c, k4, a_trung_b, b_cham)] với nới 25%, sàn 15 phút; thêm một dòng nới khác."""
    dong = [{"dinh_nghia": f"{p}_{h}_{c}", "phan_xu": p, "noi_pt": 25, "san_phut": 15, "h_m": h, "c": c, "n": 100,
             "k1_a_khac_b": 1 - a, "a_trung_b": a, "k4": k4, "b_cham_gap_doi": bc, "k2_trung_vi_m": 0.0, "dau_van": "x"}
            for p, h, c, k4, a, bc in ds]
    dong.append({**dong[0], "dinh_nghia": "khac_noi", "noi_pt": 50, "k4": 0.0, "a_trung_b": 0.0})
    return pd.DataFrame(dong)


def test_e2_quy_tac_chon_theo_thu_tu():
    """B0 đứng trước B1 dù B1 có k4 thấp hơn; trong cùng cách phân xử, h nhỏ trước, rồi c nhỏ trước; bỏ b_cham > 1%."""
    b = _bang([("B1", 1, 1, 0.00, 0.1, 0.0), ("B0", 100, 2, 0.04, 0.4, 0.0), ("B0", 100, 1, 0.04, 0.4, 0.02),
               ("B0", 200, 1, 0.01, 0.3, 0.0), ("B0", 50, "không giới hạn", 0.05, 0.5, 0.0)])
    dong, kl = e2.chon(b)
    assert kl == "đạt quy tắc" and dong["dinh_nghia"] == "B0_50_không giới hạn"


def test_e2_quy_tac_khong_dat():
    """Không định nghĩa nào đạt: lấy k4 thấp nhất trong các định nghĩa thỏa bước 1–2 (không lấy dòng nới khác)."""
    b = _bang([("B0", 1, 1, 0.20, 0.9, 0.0), ("B1", 50, 2, 0.08, 0.6, 0.0), ("B2", 100, 1, 0.08, 0.3, 0.0)])
    dong, kl = e2.chon(b)
    assert kl == "không đạt quy tắc" and dong["dinh_nghia"] == "B1_50_2"


def test_e2_kham_pha_khong_doi_dinh_nghia_chot(monkeypatch, tmp_path):
    """Phần khám phá đủ 5 lịch, lịch chính dùng lại đúng bảng đã chọn; không ghi vào giao_thuc."""
    from src.du_lieu.lich_ngay import LICH_CHINH
    monkeypatch.setattr(e2, "THU_MUC", tmp_path)
    goc = _bang([("B0", 50, 1, 0.01, 0.4, 0.0)]).assign(dau_van="x")
    goi = []
    monkeypatch.setattr(e2, "luoi_mot_lich", lambda m, ngay: goi.append(ngay) or goc)
    kp = e2.kham_pha_theo_ngay("S1", goc, "B0_50_1")
    assert kp["loai_ngay"].tolist() == NAM_LOAI_NGAY and LICH_CHINH not in goi and len(goi) == 4
    assert kp["trung_dn_chot"].all() and (tmp_path / "E2_luoi_5_lich_S1.parquet").exists()


def test_e3_ten_tep_theo_giao_thuc():
    """Lịch chính → E3_<loại>_S2.parquet; bốn lịch còn lại → E4_<loại>_S2_<ngày>.parquet."""
    from src.danh_gia import e3_fab as e3
    from src.du_lieu.lich_ngay import LICH_CHINH
    for ngay in NAM_LOAI_NGAY:
        ten = e3.ten_tep("FAB", "S2", ngay)
        assert ten == ("E3_FAB_S2.parquet" if ngay == LICH_CHINH else f"E4_FAB_S2_{ngay}.parquet")


def test_e3_doc_dinh_nghia_chot():
    from src.danh_gia import e3_fab as e3
    dn, nd = e3.doc_dinh_nghia()
    assert e2.nhan(dn) == nd["dinh_nghia"]["ma"]


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_e3_chon_fab(ngay):
    """Trên vài truy vấn S1 (không dùng S2): F, A, B đúng hàm chọn, thuộc P, Ω, U; cờ khớp giá trị."""
    from src.danh_gia import e3_fab as e3
    from src.dinh_tuyen.chon import chon_phuong_an
    dn, _ = e3.doc_dinh_nghia()
    lich, kc = e1._lich(ngay)
    pa, tv = [], []
    for q in e1.doc_mau("S1").head(4).itertuples():
        d, t, _ = e1.mot_truy_van(lich, kc, q, ngay)
        pa += d
        tv.append(t)
    pa = pd.DataFrame(pa).sort_values(["ma_truy_van", "K", "T", "W"], kind="mergesort").reset_index(drop=True)
    fab, loi = e3.chon_fab(pa, pd.DataFrame(tv), dn)
    assert loi == 0 and len(fab) == sum(t["co_hanh_trinh"] for t in tv)
    for r in fab.itertuples():
        g = pa[pa["ma_truy_van"] == r.ma_truy_van].reset_index(drop=True)
        c = chon_phuong_an(g["T"].to_numpy(), g["K"].to_numpy(), g["W"].to_numpy(dtype=float), dn)
        assert (r.T_A, r.K_A, r.W_A) == tuple(int(g.at[c["A"], x]) for x in ["T", "K", "W"])
        assert (r.T_B, r.K_B, r.W_B) == tuple(int(g.at[c["B"], x]) for x in ["T", "K", "W"])
        assert r.T_F == g["T"].min() and r.chenh_W_A_B == r.W_A - r.W_B
        assert r.a_trung_b == ((r.T_A, r.K_A, r.W_A) == (r.T_B, r.K_B, r.W_B))


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_tuyen_chung_thay_duoc(ngay):
    """Trên vài truy vấn S1 (không dùng S2): mỗi tuyến chung khác mã tuyến chính, kịp lên (đệm); thay chặng chính bằng
    tuyến chung "giữ hành trình" thì hành trình đi được theo lịch, K và W không đổi, T không lớn hơn."""
    from src.danh_gia import e3_fab as e3
    from src.danh_gia import tuyen_chung as tc
    from src.dinh_tuyen.mo_hinh import ThamSo, kiem_hanh_trinh, tinh_tieu_chi
    dn, _ = e3.doc_dinh_nghia()
    lich, kc = e1._lich(ngay)
    mau = e1.doc_mau("S1").head(12)
    pa, tv = [], []
    for q in mau.itertuples():
        d, t, _ = e1.mot_truy_van(lich, kc, q, ngay)
        pa += d
        tv.append(t)
    pa = pd.DataFrame(pa).sort_values(["ma_truy_van", "K", "T", "W"], kind="mergesort").reset_index(drop=True)
    fab, _ = e3.chon_fab(pa, pd.DataFrame(tv), dn)
    gio = dict(zip(mau["ma_truy_van"], mau["gio_xuat_phat"].astype(int)))
    ch = tc.chang_mot_lich(lich, fab, gio, ngay)
    assert (ch["gio_xuong"] <= ch["moc_giu_hanh_trinh"]).all() and (ch["gio_len"] >= ch["gio_san_sang"] + 120).all()
    q_theo_ma = {q.ma_truy_van: q for q in mau.itertuples()}
    chi_so = {str(m): i for i, m in enumerate(lich.ma_tram)}

    def noi_bo(c):
        return {**c, "tu": chi_so[c["tu"]], "den": chi_so[c["den"]]} if c["loai"] == "bo" else c

    so_thay = 0
    for r in ch.itertuples():
        f = fab[fab["ma_truy_van"] == r.ma_truy_van].iloc[0]
        cac = [noi_bo(c) for c in json.loads(f[f"cac_chang_{r.phuong_an}"])]
        vt = [k for k, c in enumerate(cac) if c["loai"] == "xe"][r.thu_tu_chang_xe]
        q = q_theo_ma[r.ma_truy_van]
        g, a, b = int(q.gio_xuat_phat), int(q.tram_di), int(q.tram_den)
        t0, k0, w0 = tinh_tieu_chi(lich, cac, g)
        for t in json.loads(r.tuyen_chung):
            assert t["route_id"] != r.route_id and t["gio_len"] >= r.gio_san_sang + 120
            assert t["giu_hanh_trinh"] == (t["gio_xuong"] <= r.moc_giu_hanh_trinh)
            if not t["giu_hanh_trinh"]:
                continue
            moi = [dict(c) for c in cac]
            moi[vt] = {**cac[vt], **{x: t[x] for x in ["route_id", "gio_len", "gio_xuong", "tuyen", "chuyen", "vi_tri_len",
                                                          "vi_tri_xuong"]}}
            gio_ht = t["gio_xuong"]          # chặng đi bộ ngay sau bắt đầu khi xuống xe tuyến chung
            for k in range(vt + 1, len(moi)):
                if moi[k]["loai"] == "xe":
                    break
                dai = moi[k]["gio_ket_thuc"] - moi[k]["gio_bat_dau"]
                moi[k]["gio_bat_dau"], moi[k]["gio_ket_thuc"] = gio_ht, gio_ht + dai
                gio_ht += dai
            t1, k1, w1 = tinh_tieu_chi(lich, moi, g)
            assert not kiem_hanh_trinh(lich, moi, a, g, b, g + t1, ThamSo())
            assert (k1, w1) == (k0, w0) and t1 <= t0 and (t1 == t0 or r.la_chang_xe_cuoi)
            so_thay += 1
    assert len(ch) > 0
    print(ngay, 'chặng', len(ch), 'thay được', so_thay)


@pytest.mark.parametrize("ngay", NAM_LOAI_NGAY)
def test_e7_cac_thuat_toan_dung(ngay):
    """Trên 2 truy vấn S1 (không dùng S2): các thuật toán đầy đủ, bản ứng dụng, Dijkstra nhiều nhãn, biến thể loại bỏ cho
    F, A, B trùng McRAPTOR đầy đủ; RAPTOR, Dijkstra nhiều lớp cho đúng T* của F."""
    from src.danh_gia import e3_fab as e3
    from src.danh_gia import e7_toc_do as e7
    from src.dinh_tuyen.mo_hinh import ThamSo
    dn, _ = e3.doc_dinh_nghia()
    lich, kc = e1._lich(ngay)
    ctx = {"lich": lich, "kc": kc, "ts": ThamSo(), "dn": dn}
    tt = {ma: ham for ma, _, ham, _ in e7.THUAT_TOAN}
    for r in e1.doc_mau("S1").head(2).itertuples():
        q = (int(r.tram_di), int(r.tram_den), int(r.gio_xuat_phat))
        goc = tt["mcraptor_day_du"](ctx, q)
        if not goc:
            continue
        for ma in ["ung_dung", "mcraptor_gioi_han", "dijkstra_nhan", "day_du_can_duoi", "ung_dung_tat_quay_dau"]:
            kq = tt[ma](ctx, q)
            assert all(kq[x] == goc[x] for x in "FAB"), ma
        for ma in ["raptor", "dijkstra_lop"]:
            assert tt[ma](ctx, q)["F_T"] == goc["F"][0], ma
        assert tt["cp_phat_30"](ctx, q)["chi_phi"] > 0
