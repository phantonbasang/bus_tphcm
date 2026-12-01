"""API của back-end (FastAPI) cho web tìm lộ trình xe buýt TP.HCM.

Các đường dẫn (giữ cùng dạng với front-end):
- GET  /api/suc_khoe          back-end đã nạp xong chưa, lịch nào, định nghĩa nào
- POST /api/tim               F, A, B giữa hai điểm (tọa độ hoặc mã trạm), kèm tần suất, đường vẽ, lộ trình cùng nghiệm
- GET  /api/goi_y             gợi ý khi gõ: trạm và địa điểm, tìm trên máy, không cần mạng
- GET  /api/tuyen             danh sách tuyến
- GET  /api/tuyen/{route_id}  chi tiết một tuyến theo loại ngày
- GET  /api/tram/{ma}         một trạm: tuyến qua trạm, các chuyến kế tiếp theo lịch
- GET  /api/tram_gan          các trạm quanh một tọa độ
- GET  /api/ten_diem          tên gọi cho một điểm bấm trên bản đồ
- GET  /api/thong_tin         định nghĩa đã khóa, mã băm, ngày dữ liệu, kết quả kiểm định chính của nghiên cứu

Lỗi đầu vào trả mã 422 kèm {"detail": "<lỗi gì và sửa thế nào>"} bằng tiếng Việt.
Chạy từ gốc dự án:  python -s -m uvicorn web.backend.api:app --port 8000      (hoặc web\\chay_web.bat)
Có web/frontend/dist (đã build) thì phục vụ luôn front-end ở cùng cổng.
"""
from __future__ import annotations

import json
import time
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from web.backend.dich_vu_dinh_tuyen import GOC, NGAY_DU_LIEU, TEN_LOAI_NGAY, THU_MUC_GTFS, DichVuDinhTuyen
from web.backend.goi_y_dia_diem import BoGoiYDiaDiem
from web.backend.goi_y_tram import BoGoiYTram
from web.backend.thong_tin_mang import ThongTinMang

TEP_DIA_DIEM = GOC / "web" / "backend" / "du_lieu" / "dia_diem_osm_tphcm.csv"
TRANG = GOC / "web" / "frontend" / "dist"
TEP_SO_LIEU = GOC / "outputs" / "so_lieu.json"
LoaiNgay = Literal["T2", "T4", "T6", "T7", "CN"]
# Làm nóng khi khởi động: 2 truy vấn đầu của S2 (mã trạm) và truy vấn đầu của mẫu tọa độ E9
LAM_NONG = [dict(vi_do_di=0, kinh_do_di=0, vi_do_den=0, kinh_do_den=0, ma_tram_di="266", ma_tram_den="2835", gio="06:20"),
            dict(vi_do_di=0, kinh_do_di=0, vi_do_den=0, kinh_do_den=0, ma_tram_di="3075", ma_tram_den="90", gio="09:19"),
            dict(vi_do_di=10.833067, kinh_do_di=106.622474, vi_do_den=10.840153, kinh_do_den=106.732031, gio="06:53")]

trang_thai: dict = {}


def bo_khoa_noi_bo(x):
    """Bỏ các khóa nội bộ (bắt đầu bằng '_') trước khi trả JSON."""
    if isinstance(x, dict):
        return {k: bo_khoa_noi_bo(v) for k, v in x.items() if not str(k).startswith("_")}
    if isinstance(x, list):
        return [bo_khoa_noi_bo(v) for v in x]
    return x


@asynccontextmanager
async def khoi_dong(app):
    t0 = time.perf_counter()
    dv = DichVuDinhTuyen(ghi=lambda s: print(f"[back-end] {s}", flush=True))
    trang_thai["dich_vu"] = dv
    trang_thai["goi_y_tram"] = BoGoiYTram.tu_dich_vu(dv, THU_MUC_GTFS)
    # Thiếu bảng địa điểm thì vẫn chạy (còn gợi ý trạm); /api/goi_y báo cần chạy web.backend.trich_dia_diem
    trang_thai["goi_y_dia_diem"] = BoGoiYDiaDiem(TEP_DIA_DIEM) if TEP_DIA_DIEM.exists() else None
    trang_thai["thong_tin"] = ThongTinMang(dv, THU_MUC_GTFS, trang_thai["goi_y_dia_diem"])
    t1 = time.perf_counter()
    for yc in LAM_NONG:
        try:
            trang_thai["thong_tin"].bo_sung_ket_qua(dv.tim(**yc, loai_ngay="T4"))
        except ValueError:
            pass
    trang_thai["giay_khoi_dong"] = round(time.perf_counter() - t0, 1)
    print(f"[back-end] Sẵn sàng sau {trang_thai['giay_khoi_dong']} giây (làm nóng {time.perf_counter() - t1:.1f} giây).",
          flush=True)
    yield
    trang_thai.clear()


app = FastAPI(title="Tìm lộ trình xe buýt TP.HCM (F, A, B)", version="1.0", lifespan=khoi_dong)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])

TEN_TRUONG = {"vi_do_di": "vĩ độ điểm đi", "kinh_do_di": "kinh độ điểm đi", "vi_do_den": "vĩ độ điểm đến",
              "kinh_do_den": "kinh độ điểm đến", "gio": "giờ đi", "loai_ngay": "loại ngày", "q": "nội dung tìm",
              "gioi_han": "số gợi ý", "vi_do": "vĩ độ", "kinh_do": "kinh độ", "ban_kinh": "bán kính", "so_chuyen": "số chuyến"}


@app.exception_handler(RequestValidationError)
async def loi_dau_vao(_: Request, e: RequestValidationError):
    cac = []
    for loi in e.errors():
        truong = str(loi.get("loc", ["", ""])[-1])
        ten = TEN_TRUONG.get(truong, truong)
        if loi.get("type") == "missing":
            cac.append(f"Thiếu {ten}.")
        elif truong == "loai_ngay":
            cac.append("Loại ngày phải là T2, T4 (thứ Ba, Tư, Năm), T6, T7 hoặc CN.")
        elif truong == "gio":
            cac.append("Giờ đi ghi theo dạng giờ:phút, ví dụ 07:30.")
        else:
            cac.append(f"Giá trị {ten} không hợp lệ: kiểm lại kiểu và khoảng cho phép.")
    return JSONResponse(status_code=422, content={"detail": " ".join(cac)})


class YeuCauTim(BaseModel):
    vi_do_di: float = Field(..., ge=-90, le=90, description="Vĩ độ điểm đi (bỏ qua nếu có ma_tram_di)")
    kinh_do_di: float = Field(..., ge=-180, le=180)
    vi_do_den: float = Field(..., ge=-90, le=90)
    kinh_do_den: float = Field(..., ge=-180, le=180)
    gio: str = Field("07:00", pattern=r"^\d{1,2}:\d{2}(:\d{2})?$", description="Giờ xuất phát HH:MM")
    loai_ngay: LoaiNgay = "T4"
    ma_tram_di: str | None = Field(None, description="Mã trạm (stop_id) nếu điểm đi là một trạm")
    ma_tram_den: str | None = None
    day_du: bool = Field(False, description="Trả kèm tập Pareto đầy đủ (chậm hơn)")
    tranh_tuyen: list[str] | None = Field(None, max_length=5, description="route_id không đi (lộ trình dự phòng tránh tuyến thưa chuyến)")

    model_config = {"json_schema_extra": {"examples": [{
        "vi_do_di": 10.822024, "kinh_do_di": 106.687569, "vi_do_den": 10.772661, "kinh_do_den": 106.699337,
        "gio": "07:00", "loai_ngay": "T4"}]}}


def kiem_vung(vi_do, kinh_do, ten):
    """Tọa độ phải nằm trong vùng có trạm xe buýt (khung các trạm GTFS nới 0,05°)."""
    v = trang_thai["dich_vu_vung"]
    if not (v[0] <= vi_do <= v[1] and v[2] <= kinh_do <= v[3]):
        raise HTTPException(422, f"Tọa độ {ten} ({vi_do}; {kinh_do}) nằm ngoài vùng có dữ liệu xe buýt. "
                                 "Chọn một điểm trong TP.HCM; ghi vĩ độ trước, kinh độ sau.")


@app.get("/api/suc_khoe")
def suc_khoe():
    dv = trang_thai.get("dich_vu")
    if dv is None:
        raise HTTPException(503, "Back-end đang nạp dữ liệu, thử lại sau ít giây.")
    dd = trang_thai.get("goi_y_dia_diem")
    return {"trang_thai": "ok", "giay_khoi_dong": trang_thai.get("giay_khoi_dong"),
            "dinh_nghia": dv.ma_dinh_nghia, "ngay_du_lieu": NGAY_DU_LIEU,
            "lich": {loai: {"ten": TEN_LOAI_NGAY[loai], "ngay": l.ngay, "so_tram": l.so_tram, "so_tuyen": l.so_tuyen,
                            "so_chuyen": l.so_chuyen} for loai, l in dv.lich.items()},
            "so_dia_diem": len(dd.dong) if dd else 0}


@app.post("/api/tim")
def tim(yeu_cau: YeuCauTim):
    # Hàm thường (không async): FastAPI chạy trong luồng riêng, một lần tìm lâu không chặn back-end
    dv = trang_thai["dich_vu"]
    yc = dict(yeu_cau)
    if yc["ma_tram_di"] is None:
        kiem_vung(yc["vi_do_di"], yc["kinh_do_di"], "điểm đi")
    if yc["ma_tram_den"] is None:
        kiem_vung(yc["vi_do_den"], yc["kinh_do_den"], "điểm đến")
    try:
        kq = dv.tim(**yc)
    except ValueError as loi:
        raise HTTPException(422, str(loi)) from None
    return bo_khoa_noi_bo(dv.them_gio_tram_len(dv.gan_doan_xa_tram(trang_thai["thong_tin"].bo_sung_ket_qua(kq))))


@app.get("/api/goi_y")
def goi_y(q: str = Query(..., max_length=100, description="Câu đang gõ, có dấu hay không dấu đều được"),
          gioi_han: int = Query(8, ge=1, le=20, description="Số gợi ý trạm tối đa"),
          dia_chi: bool = Query(True, description="Có gợi ý thêm địa điểm, địa chỉ không")):
    tram = trang_thai["goi_y_tram"].goi_y(q, gioi_han)
    cac_dia_chi, loi = [], None
    if dia_chi:
        bo = trang_thai["goi_y_dia_diem"]
        if bo is None:
            loi = "Chưa có bảng địa điểm: chạy python -s -m web.backend.trich_dia_diem"
        else:
            cac_dia_chi = bo.goi_y(q, 5)
    return {"q": q, "tram": tram, "dia_chi": cac_dia_chi, "loi_dia_chi": loi}


@app.get("/api/tuyen")
def danh_sach_tuyen():
    tt = trang_thai["thong_tin"]
    return {"cac_tuyen": tt.danh_sach_tuyen(), "nguon_tuyen_ho_tro": tt.nguon_tuyen_ho_tro}


@app.get("/api/tuyen/{route_id}")
def chi_tiet_tuyen(route_id: str, loai_ngay: LoaiNgay = "T4"):
    try:
        return trang_thai["thong_tin"].chi_tiet_tuyen(route_id, loai_ngay)
    except KeyError:
        raise HTTPException(422, f"Không có tuyến {route_id}. Chọn tuyến trong danh sách.") from None


@app.get("/api/tram/{ma}")
def thong_tin_tram(ma: str, gio: str = Query("07:00", pattern=r"^\d{1,2}:\d{2}$"), loai_ngay: LoaiNgay = "T4",
                   so_chuyen: int = Query(10, ge=1, le=40)):
    try:
        return trang_thai["thong_tin"].thong_tin_tram(ma, gio, loai_ngay, so_chuyen)
    except KeyError:
        raise HTTPException(422, f"Không có trạm mã {ma}. Tìm trạm bằng ô tìm kiếm.") from None
    except ValueError as loi:
        raise HTTPException(422, str(loi)) from None


@app.get("/api/tram_gan")
def tram_gan(vi_do: float = Query(..., ge=-90, le=90), kinh_do: float = Query(..., ge=-180, le=180),
             ban_kinh: int = Query(500, ge=50, le=3000), gioi_han: int = Query(8, ge=1, le=30)):
    return {"cac_tram": trang_thai["thong_tin"].tram_gan(vi_do, kinh_do, ban_kinh, gioi_han)}


@app.get("/api/ten_diem")
def ten_diem(vi_do: float = Query(..., ge=-90, le=90), kinh_do: float = Query(..., ge=-180, le=180)):
    return trang_thai["thong_tin"].ten_diem_gan(vi_do, kinh_do)


@app.get("/api/thong_tin")
def thong_tin():
    """Thông tin để đối chiếu với khóa luận: định nghĩa đã khóa, mã băm, tham số, kết quả kiểm định tầng 1 (F1)."""
    dv = trang_thai["dich_vu"]
    so = json.loads(TEP_SO_LIEU.read_text(encoding="utf-8")) if TEP_SO_LIEU.exists() else {}
    d = dv.nd_dinh_nghia["dinh_nghia"]
    return {"ngay_du_lieu": NGAY_DU_LIEU, "ma_dinh_nghia": dv.ma_dinh_nghia, "sha256_dinh_nghia_chot": dv.bam_dinh_nghia,
            "dinh_nghia": {"phan_xu": d["phan_xu"], "noi": d["noi"], "san_phut": d["san_giay"] // 60, "h_m": d["h_m"], "c": d["c"]},
            "tham_so": {"toc_do_di_bo_m_s": dv.ts.toc_do_di_bo, "ban_kinh_di_bo_m": dv.ts.ban_kinh_di_bo,
                        "dem_chuyen_tuyen_giay": dv.ts.dem_len_xe},
            "loai_ngay": TEN_LOAI_NGAY,
            "ket_qua_nghien_cuu": {k: so.get(k) for k in (
                "F1_n", "F1_K1_uoc_luong", "F1_K1_can_9833", "F1_K2_uoc_luong", "F1_K2_can_9833", "F1_K4_uoc_luong",
                "F1_K4_can_9833", "F1_K1_dat_theo_holm", "F1_K2_dat_theo_holm", "F1_K4_dat_theo_holm",
                "F7_ung_dung_p50_ms", "F7_ung_dung_duoi_300ms_pt")},
            "giay_khoi_dong": trang_thai.get("giay_khoi_dong"), "nguon_ban_do": "© OpenStreetMap contributors"}


@app.middleware("http")
async def _vung(request: Request, call_next):
    if "dich_vu_vung" not in trang_thai and "dich_vu" in trang_thai:
        lich = trang_thai["dich_vu"].lich["T4"]
        trang_thai["dich_vu_vung"] = (float(lich.vi_do.min()) - 0.05, float(lich.vi_do.max()) + 0.05,
                                      float(lich.kinh_do.min()) - 0.05, float(lich.kinh_do.max()) + 0.05)
    return await call_next(request)


if TRANG.exists():
    app.mount("/", StaticFiles(directory=TRANG, html=True), name="front_end")
