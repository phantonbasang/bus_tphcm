"""Lọc các địa điểm có tên và các địa chỉ có số nhà trong khung TP.HCM từ tệp OpenStreetMap đã lưu của dự án
(data/raw/osm/vietnam-latest.osm.pbf, cùng tệp dựng mạng đi bộ A6; không tải mới). Không cần mạng.
Kết quả ghi vào web/backend/du_lieu/ (web không ghi vào data/ của phần nghiên cứu).

Điểm đón của địa điểm rộng: đường, vùng lấy tâm khung bao. Với vùng rộng (khung bao chéo trên 400 m: sân bay, khu đại học,
công viên lớn) tâm khung bao có thể nằm giữa khuôn viên, xa mọi trạm (ví dụ sân bay Tân Sơn Nhất: tâm nằm giữa đường băng,
không có trạm trong 500 m đi bộ). Khi đó, nếu có trạm xe buýt (GTFS) trong đa giác khuôn viên nới 100 m, lấy tọa độ một trạm làm điểm đón:
ưu tiên trạm trùng tên địa điểm (ít nhất 2 từ chung) có nhiều tuyến nhất, không có thì trạm gần tâm nhất (cột diem_don = mã trạm). Không có trạm như vậy thì giữ tâm khung bao.

Tệp OSM là bản đã lưu của dự án (thời điểm dữ liệu ghi trong data/raw/osm/_thong_tin.json); không tải lại vì bản đồ
OSM đổi hằng ngày. Cần thư viện osmium (pyosmium), đã có trong môi trường conda bus_tphcm.

Kết quả: web/backend/du_lieu/dia_diem_osm_tphcm.csv
(cột: osm_id, ten, so_nha, duong, phuong, quan, loai, vi_do, kinh_do, diem_don)
Chọn đối tượng:
  - có tên và một trong các khóa amenity, shop, tourism, leisure, office, healthcare, historic, aeroway, building
  - có tên và là nhà ga (railway thuộc GA_LAY) hoặc bến/ga (public_transport=station: bến xe liên tỉnh, ga metro)
  - điểm (node) có tên và khóa place
  - đường (way) có tên và highway thuộc DUONG_LAY
  - có số nhà và tên đường (addr:housenumber, addr:street)
  - bỏ trạm dừng xe buýt (highway=bus_stop, public_transport=platform/stop_position): trạm đã có trong GTFS của mình.
  - bỏ đường ray (railway=rail, proposed, construction...): là tuyến, không phải nơi đến.
Tọa độ của đường và vùng: tâm khung bao; vùng rộng đổi sang điểm đón như trên.
Dữ liệu © OpenStreetMap contributors, giấy phép ODbL.

Chạy từ gốc dự án:  python -s -m web.backend.trich_dia_diem
"""
import os
import sys
import time

import pandas as pd

from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from web.backend.goi_y_tram import bo_dau

THU_MUC_GOC = Path(__file__).resolve().parents[2]

try:
    import osmium
except ImportError:
    sys.exit("Chưa có thư viện osmium. Chạy:  pip install osmium")

TEP_PBF = THU_MUC_GOC / "data" / "raw" / "osm" / "vietnam-latest.osm.pbf"
TEP_KET_QUA = THU_MUC_GOC / "web" / "backend" / "du_lieu" / "dia_diem_osm_tphcm.csv"
TEP_TRAM = THU_MUC_GOC / "data" / "gtfs" / "stops.txt"
VUNG_RONG_M = 400.0       # khung bao chéo trên mức này thì coi là vùng rộng
NOI_KHUNG_M = 100.0
KHUNG = (10.30, 106.35, 11.50, 107.60)          # vĩ độ nhỏ nhất, kinh độ nhỏ nhất, vĩ độ lớn nhất, kinh độ lớn nhất
KHOA_DIA_DIEM = ["amenity", "shop", "tourism", "leisure", "office", "healthcare", "historic", "aeroway", "building"]
KHOA_LOAI = ["amenity", "shop", "tourism", "leisure", "office", "healthcare", "historic", "aeroway", "railway",
             "public_transport", "building", "place", "highway"]
GA_LAY = {"station", "halt", "subway_entrance", "tram_stop"}         # railway: chỉ lấy nhà ga, bỏ đường ray
TRAM_DUNG_BO = {"platform", "stop_position"}                          # public_transport: chỗ đứng chờ, đã có trong GTFS
DUONG_LAY = {"primary", "secondary", "tertiary", "trunk", "residential", "unclassified", "living_street",
             "primary_link", "secondary_link"}


def bo_qua(the):
    """Trạm dừng xe buýt và chỗ đứng chờ: đã có trong GTFS nên không lấy.
    Giữ public_transport=station (bến xe Miền Tây, Miền Đông, ga metro...): đó là nơi đến, không phải trạm dừng."""
    return the.get("highway") == "bus_stop" or the.get("public_transport") in TRAM_DUNG_BO


def can_lay(the, kieu):
    """kieu: 'n' điểm, 'w' đường/vùng từ way, 'r' vùng từ relation."""
    if bo_qua(the):
        return False
    if "name" in the:
        if any(k in the for k in KHOA_DIA_DIEM):
            return True
        if the.get("railway") in GA_LAY or the.get("public_transport") == "station":
            return True
        if kieu == "n" and "place" in the:
            return True
        if kieu == "w" and the.get("highway") in DUONG_LAY:
            return True
    return "addr:housenumber" in the and "addr:street" in the


def loai_cua(the):
    for khoa in KHOA_LOAI:
        if khoa == "railway" and the.get("railway") not in GA_LAY:
            continue                                # đường ray không dùng làm loại (vd vừa là building vừa là rail)
        if khoa in the:
            return f"{khoa}:{the[khoa]}"
    return "dia_chi:so_nha"


def tam_khung_bao(cac_diem):
    """Tâm và khung bao (vĩ độ nhỏ, kinh độ nhỏ, vĩ độ lớn, kinh độ lớn) của các điểm (kinh độ, vĩ độ); None nếu rỗng."""
    kd = [p[0] for p in cac_diem]
    vd = [p[1] for p in cac_diem]
    if not kd:
        return None
    return (min(vd) + max(vd)) / 2, (min(kd) + max(kd)) / 2, (min(vd), min(kd), max(vd), max(kd))


def trong_khung(vi_do, kinh_do):
    return KHUNG[0] <= vi_do <= KHUNG[2] and KHUNG[1] <= kinh_do <= KHUNG[3]


def ngay_du_lieu(tep):
    """Thời điểm chụp dữ liệu ghi trong đầu tệp (Geofabrik có ghi), để ghi vào khóa luận."""
    try:
        doc = osmium.io.Reader(str(tep), osmium.osm.osm_entity_bits.NOTHING)
        ngay = doc.header().get("osmosis_replication_timestamp", "")
        doc.close()
        return ngay or "không ghi trong tệp"
    except Exception:                               # chỉ để thông tin, lỗi thì bỏ qua
        return "không đọc được"


def doc_dia_diem(ten_tep):
    """Đọc tệp .pbf (tên tệp tương đối, thư mục hiện hành đã là thư mục chứa tệp), trả về danh sách dòng và số đếm."""
    # with_areas: dựng vùng từ relation dạng multipolygon (sân bay, khuôn viên trường...), tự bật bộ nhớ tọa độ điểm.
    # KeyFilter: chỉ đưa lên Python các đối tượng có tên hoặc số nhà (bộ lọc chạy sau khi đã lưu tọa độ và dựng vùng).
    xu_ly = (osmium.FileProcessor(ten_tep)
             .with_areas()
             .with_filter(osmium.filter.KeyFilter("name", "addr:housenumber")))
    dong_bang = []
    dem = {"n": 0, "w": 0, "r": 0}
    for o in xu_ly:
        if o.is_node():
            kieu, ma = "n", o.id
        elif o.is_way():
            kieu, ma = "w", o.id
        elif o.is_area() and not o.from_way():      # vùng từ way kín đã lấy ở nhánh way, chỉ lấy vùng từ relation
            kieu, ma = "r", o.orig_id()
        else:
            continue
        the = {t.k: t.v for t in o.tags}
        if not can_lay(the, kieu):
            continue
        khung = None
        if kieu == "n":
            if not o.location.valid():
                continue
            vi_do, kinh_do = o.location.lat, o.location.lon
        else:
            vong = ([list(o.nodes)] if kieu == "w" else [list(v) for v in o.outer_rings()])
            nut = [n for v in vong for n in v]
            tam = tam_khung_bao([(n.lon, n.lat) for n in nut if n.location.valid()])
            if tam is None:
                continue
            vi_do, kinh_do, khung = tam
            # giữ đa giác (các vòng ngoài khép kín) của vùng rộng để chọn điểm đón ở gan_diem_don
            if khung is not None and (khung[2] - khung[0]) * 111_320 + (khung[3] - khung[1]) * 109_350 > VUNG_RONG_M:
                vong = [[(n.lon, n.lat) for n in v if n.location.valid()] for v in vong]
                khung = (khung, [v for v in vong if len(v) >= 4 and v[0] == v[-1]])
        if not trong_khung(vi_do, kinh_do):
            continue
        so_nha, duong = the.get("addr:housenumber", ""), the.get("addr:street", "")
        ten = the.get("name:vi") or the.get("name") or f"{so_nha} {duong}".strip()
        dong_bang.append({
            "osm_id": f"{kieu}{ma}", "ten": ten, "so_nha": so_nha, "duong": duong,
            "phuong": the.get("addr:ward") or the.get("addr:subdistrict") or the.get("addr:quarter") or "",
            "quan": the.get("addr:district") or the.get("addr:city") or "",
            "loai": loai_cua(the), "vi_do": round(vi_do, 6), "kinh_do": round(kinh_do, 6), "khung": khung})
        dem[kieu] += 1
    return dong_bang, dem


def gan_diem_don(bang):
    """Vùng rộng: đổi tọa độ thành một trạm trong đa giác khuôn viên nới 100 m (xem docstring đầu tệp)."""
    tram = pd.read_csv(TEP_TRAM, dtype={"stop_id": str})
    # số tuyến qua mỗi trạm (stop_times + trips của GTFS): trạm nhiều tuyến là cổng chính của khuôn viên
    st = pd.read_csv(TEP_TRAM.parent / "stop_times.txt", usecols=["trip_id", "stop_id"], dtype=str).drop_duplicates()
    tr = pd.read_csv(TEP_TRAM.parent / "trips.txt", usecols=["trip_id", "route_id"], dtype=str)
    so_tuyen = st.merge(tr, on="trip_id").groupby("stop_id")["route_id"].nunique()
    tram["so_tuyen"] = tram["stop_id"].map(so_tuyen).fillna(0).astype(int).to_numpy()
    vd_t, kd_t = tram["stop_lat"].to_numpy(), tram["stop_lon"].to_numpy()
    m_vd, m_kd = 111_320.0, 111_320.0 * np.cos(np.radians(10.8))
    bang["diem_don"] = ""
    doi = 0
    for i, kv in bang["khung"].items():
        if not (isinstance(kv, tuple) and len(kv) == 2) or bang.at[i, "loai"].startswith("highway"):
            continue
        k, vong = kv
        if not vong or np.hypot((k[2] - k[0]) * m_vd, (k[3] - k[1]) * m_kd) <= VUNG_RONG_M:
            continue
        n_vd, n_kd = NOI_KHUNG_M / m_vd, NOI_KHUNG_M / m_kd
        trong = np.flatnonzero((vd_t >= k[0] - n_vd) & (vd_t <= k[2] + n_vd) & (kd_t >= k[1] - n_kd) & (kd_t <= k[3] + n_kd))
        if len(trong) == 0:
            continue
        # chỉ giữ trạm nằm trong đa giác thật của khuôn viên, nới 100 m (khung bao chữ nhật chứa cả đường bên ngoài)
        vung = unary_union([Polygon(v) for v in vong]).buffer(NOI_KHUNG_M / m_kd)
        trong = np.array([t for t in trong if vung.contains(Point(kd_t[t], vd_t[t]))], dtype=np.int64)
        if len(trong) == 0:
            continue
        kc = np.hypot((vd_t[trong] - bang.at[i, "vi_do"]) * m_vd, (kd_t[trong] - bang.at[i, "kinh_do"]) * m_kd)
        # trạm trùng tên địa điểm (ít nhất 2 từ chung, không dấu): lấy trạm nhiều tuyến nhất trong số đó;
        # không có thì lấy trạm gần tâm nhất (trạm nhiều tuyến nhất thường nằm trên đường lớn bao quanh khuôn viên)
        tu_dd = set(bo_dau(bang.at[i, "ten"]).split())
        chung = np.array([len(tu_dd & set(bo_dau(tram["stop_name"].iloc[t]).split())) for t in trong])
        so_tuyen = tram["so_tuyen"].to_numpy()[trong]
        if (chung >= 2).any():
            j = trong[int(np.lexsort((kc, -so_tuyen, (chung < 2).astype(int)))[0])]
        else:
            j = trong[int(np.argmin(kc))]
        bang.at[i, "vi_do"], bang.at[i, "kinh_do"] = round(float(vd_t[j]), 6), round(float(kd_t[j]), 6)
        bang.at[i, "diem_don"] = str(tram["stop_id"].iloc[j])
        doi += 1
    print(f"Vùng rộng đổi điểm đón sang trạm xe buýt trong khuôn viên: {doi} địa điểm")
    return bang.drop(columns=["khung"])


def main(tep_pbf=TEP_PBF):
    if not tep_pbf.exists():
        sys.exit(f"Chưa có tệp {tep_pbf} (tệp OSM đã lưu của dự án, xem data/raw/osm/_thong_tin.json).")
    if not tep_pbf.name.isascii():
        sys.exit(f"Tên tệp {tep_pbf.name} có dấu; đổi tên thành vietnam-latest.osm.pbf")
    # osmium (thư viện C++) mở tệp bằng đường dẫn kiểu cũ của Windows, không đọc được thư mục có dấu như "Luận văn".
    # Cách xử lý: chuyển thư mục hiện hành vào thư mục chứa tệp rồi mở bằng tên tệp (không dấu), xong thì quay về.
    thu_muc_cu = os.getcwd()
    os.chdir(tep_pbf.parent)
    try:
        print(f"Tệp: {tep_pbf}  ({tep_pbf.stat().st_size / 1e6:.0f} MB), dữ liệu tính đến: {ngay_du_lieu(tep_pbf.name)}")
        print("Đang đọc (đọc hai lượt để dựng vùng từ relation; tệp cả nước mất vài phút) ...")
        t0 = time.perf_counter()
        dong_bang, dem = doc_dia_diem(tep_pbf.name)
    finally:
        os.chdir(thu_muc_cu)
    print(f"Đọc xong sau {time.perf_counter() - t0:.0f} giây: {dem['n']} điểm, {dem['w']} đường/vùng từ way, "
          f"{dem['r']} vùng từ relation trong khung TP.HCM")

    bang = pd.DataFrame(dong_bang)
    so_dau = len(bang)
    bang = bang.drop_duplicates("osm_id")
    # Đường: mỗi đoạn đường là một đối tượng riêng; gộp các đoạn cùng tên nằm gần nhau (ô khoảng 2 km) thành một gợi ý
    la_duong = bang["loai"].str.startswith("highway:")
    duong = bang[la_duong].assign(o_vd=lambda d: (d["vi_do"] / 0.02).round(), o_kd=lambda d: (d["kinh_do"] / 0.02).round())
    duong = duong.drop_duplicates(["ten", "o_vd", "o_kd"]).drop(columns=["o_vd", "o_kd"])
    bang = pd.concat([bang[~la_duong], duong], ignore_index=True)
    bang = bang[bang["ten"].str.strip() != ""].reset_index(drop=True)
    bang = gan_diem_don(bang)
    TEP_KET_QUA.parent.mkdir(parents=True, exist_ok=True)
    bang.to_csv(TEP_KET_QUA, index=False, encoding="utf-8-sig")
    print(f"\n{so_dau} dòng thô -> {len(bang)} địa điểm sau khi bỏ trùng và gộp đoạn đường")
    print("Theo nhóm:", bang["loai"].str.split(":").str[0].value_counts().to_dict())
    print("Có số nhà + tên đường:", int(((bang['so_nha'] != '') & (bang['duong'] != '')).sum()))
    print("Đã lưu:", TEP_KET_QUA)


if __name__ == "__main__":
    main()