"""
Dữ liệu mẫu cho toàn hệ thống - Nhiệm vụ 3 (Người C)

Tạo đúng số lượng theo yêu cầu:
- 6 phòng (2 VIP, 1 hội nghị, 1 gia đình, 2 thường)
- 20 bàn các loại
- 5 khách hàng mẫu (đủ 3 loại khách + 4 hạng VIP)
- 30 món ăn (đủ 4 loại)
- 10 phiếu đặt bàn mẫu
- 7 hóa đơn (5 đã thanh toán, 2 đang phục vụ)

Chạy riêng:  python seed_data.py   -> in tóm tắt và lưu vào database/restaurant.db
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List

from modules.quan_ly_ban_phong import Area, BanPhongManager, Room, RoomType, Table, TableStatus
from modules.nguoi_dung import UserManager
from modules.quan_ly_khach_hang import Customer, CustomerType
from modules.dat_ban import Reservation, ReservationStatus
from modules.thuc_don import ThucDonManager, tao_thuc_don_mau
from modules.hoa_don import Order, DA_THANH_TOAN


@dataclass
class DuLieuHeThong:
    """Gom toàn bộ dữ liệu của 3 module A, B, C"""
    ban_phong: BanPhongManager
    users: UserManager
    thuc_don: ThucDonManager
    customers: List[Customer] = field(default_factory=list)
    reservations: List[Reservation] = field(default_factory=list)
    orders: List = field(default_factory=list)

    @property
    def tables(self) -> List[Table]:
        return list(self.ban_phong.tables.values())

    @property
    def rooms(self) -> List[Room]:
        return list(self.ban_phong.rooms.values())

    def tim_khach(self, customer_id: str):
        return next((c for c in self.customers if c.customer_id == customer_id), None)

    def tim_ban(self, table_id: str):
        return self.ban_phong.tables.get(table_id)

    def ma_hoa_don_moi(self) -> str:
        return f"HD{len(self.orders) + 1:03d}"


def _tao_ban_phong() -> BanPhongManager:
    """Khu vực, 6 phòng và 20 bàn (Người A)"""
    ql = BanPhongManager()
    ql.add_area(Area("A1", "Tầng 1"))
    ql.add_area(Area("A2", "Tầng 2"))

    # (mã phòng, tên, loại, sức chứa, khu vực, tiện nghi, số bàn, số chỗ/bàn)
    ds_phong = [
        ("P01", "Phòng VIP Hoàng Gia", RoomType.VIP, 12, "A2", ["Karaoke", "Máy lạnh", "TV"], 2, 6),
        ("P02", "Phòng VIP Ngọc Trai", RoomType.VIP, 10, "A2", ["Máy lạnh", "TV"], 2, 6),
        ("P03", "Phòng Hội nghị", RoomType.HOI_NGHI, 40, "A2", ["Máy chiếu", "Micro"], 3, 10),
        ("P04", "Phòng Gia đình", RoomType.GIA_DINH, 20, "A1", ["Ghế trẻ em"], 3, 6),
        ("P05", "Sảnh Thường 1", RoomType.THUONG, 24, "A1", [], 5, 4),
        ("P06", "Sảnh Thường 2", RoomType.THUONG, 24, "A1", [], 5, 4),
    ]
    viet_tat = {"P01": "VIP1", "P02": "VIP2", "P03": "HN", "P04": "GD", "P05": "T1", "P06": "T2"}

    ma_ban = 1
    for hang, (ma, ten, loai, suc_chua, khu, tien_nghi, so_ban, so_cho) in enumerate(ds_phong):
        phong = Room(ma, ten, loai, suc_chua, tien_nghi)
        ql.add_room(phong, khu)
        for i in range(so_ban):
            # Mỗi phòng một hàng trên sơ đồ TableWidget (ô 80x60)
            ban = Table(f"B{ma_ban:02d}", phong, f"{viet_tat[ma]}-{i + 1}", so_cho,
                        20 + i * 80, 20 + hang * 60)
            ql.add_table(ban)
            ma_ban += 1
    return ql


def _tao_khach_hang() -> List[Customer]:
    """5 khách: đủ 3 loại (VIP, Vãng lai, Đối tác) và 4 hạng (Standard -> Diamond)"""
    return [
        Customer("KH01", "Nguyễn Văn An", "0901234567", "an.nguyen@gmail.com", CustomerType.VIP, 62_000_000),       # Diamond
        Customer("KH02", "Trần Thị Bình", "0912345678", "binh.tran@gmail.com", CustomerType.VIP, 27_500_000),       # Gold
        Customer("KH03", "Công ty ABC (Lê Cường)", "0983456789", "ketoan@abc.com.vn", CustomerType.DOITAC, 9_800_000),  # Silver
        Customer("KH04", "Phạm Minh Dũng", "0354567890", "dung.pham@yahoo.com", CustomerType.VANGLAI, 1_200_000),   # Standard
        Customer("KH05", "Võ Thị Hoa", "0765678901", "hoa.vo@outlook.com", CustomerType.DOITAC, 3_500_000),         # Standard
    ]


def tao_du_lieu_mau() -> DuLieuHeThong:
    """Tạo toàn bộ dữ liệu mẫu, các module A, B, C liên kết với nhau"""
    ban_phong = _tao_ban_phong()
    khach = {c.customer_id: c for c in _tao_khach_hang()}
    data = DuLieuHeThong(ban_phong=ban_phong, users=UserManager(),
                         thuc_don=tao_thuc_don_mau(), customers=list(khach.values()))
    ban = ban_phong.tables
    hom_nay = datetime.now().replace(minute=0, second=0, microsecond=0)

    def luc(so_ngay: int, gio: int) -> datetime:
        return (hom_nay + timedelta(days=so_ngay)).replace(hour=gio)

    # --- 10 phiếu đặt bàn (Người B) ---
    # (mã, khách, bàn, ngày lệch so với hôm nay, giờ, số giờ, số khách, trạng thái)
    ds_dat = [
        ("DB01", "KH01", "B01", -13, 18, 3, 6, ReservationStatus.HOAN_THANH),
        ("DB02", "KH03", "B05", -11, 11, 3, 10, ReservationStatus.HOAN_THANH),
        ("DB03", "KH02", "B03", -8, 19, 2, 5, ReservationStatus.HOAN_THANH),
        ("DB04", "KH04", "B11", -8, 12, 1, 2, ReservationStatus.DA_HUY),
        ("DB05", "KH05", "B08", -5, 18, 2, 6, ReservationStatus.HOAN_THANH),
        ("DB06", "KH04", "B16", -3, 19, 2, 4, ReservationStatus.HOAN_THANH),
        ("DB07", "KH01", "B02", 0, hom_nay.hour, 3, 6, ReservationStatus.DA_XAC_NHAN),
        ("DB08", "KH02", "B04", 1, 19, 2, 6, ReservationStatus.DA_COC),
        ("DB09", "KH03", "B06", 2, 11, 3, 10, ReservationStatus.DA_XAC_NHAN),
        ("DB10", "KH05", "B12", 3, 18, 2, 4, ReservationStatus.CHO_XAC_NHAN),
    ]
    dat_ban = {}
    for ma, ma_kh, ma_ban, ngay, gio, so_gio, so_khach, trang_thai in ds_dat:
        r = Reservation(ma, khach[ma_kh], ban[ma_ban], luc(ngay, gio), so_gio, so_khach)
        r.status = trang_thai
        if trang_thai == ReservationStatus.DA_COC:
            r.deposit = 500_000  # Phòng VIP cọc trước (theo quy định của Người B)
        dat_ban[ma] = r
    data.reservations = list(dat_ban.values())

    # --- Trạng thái bàn hiện tại (đặt trực tiếp để không in thông báo) ---
    trang_thai_ban = {
        "B02": TableStatus.DANG_PHUC_VU,   # DB07 đang phục vụ
        "B13": TableStatus.DANG_PHUC_VU,   # Khách vãng lai đang ăn
        "B04": TableStatus.DA_DAT_COC,     # DB08 đã cọc
        "B06": TableStatus.DA_DAT,         # DB09 đã xác nhận
        "B20": TableStatus.BAO_TRI,
    }
    for ma_ban, tt in trang_thai_ban.items():
        ban[ma_ban].status = tt

    # --- Hóa đơn (Người C): món (mã món, số lượng) ---
    thuc_don = data.thuc_don
    ds_hoa_don = [
        ("HD001", "DB01", [("M03", 2), ("M15", 3), ("M13", 1), ("M20", 6), ("M25", 2)], True),
        ("HD002", "DB02", [("M01", 4), ("M10", 5), ("M12", 5), ("M18", 10), ("M28", 10)], True),
        ("HD003", "DB03", [("M02", 2), ("M14", 1), ("M07", 2), ("M19", 2), ("M26", 4)], True),
        ("HD004", "DB05", [("M05", 2), ("M08", 2), ("M09", 1), ("M16", 4), ("M29", 4)], True),
        ("HD005", "DB06", [("M04", 1), ("M11", 2), ("M06", 1), ("M17", 2), ("M24", 3)], True),
        ("HD006", "DB07", [("M01", 2), ("M15", 2), ("M25", 1)], False),
        ("HD007", None, [("M11", 2), ("M28", 2)], False),  # Khách lẻ ở bàn B13
    ]
    for ma, ma_dat, mon, da_tra in ds_hoa_don:
        if ma_dat:
            r = dat_ban[ma_dat]
            order = Order(ma, reservation=r)
            order.created_at = r.booking_datetime
        else:
            order = Order(ma, table=ban["B13"])
            order.created_at = hom_nay
        for ma_mon, so_luong in mon:
            order.add_item(thuc_don.get_item(ma_mon), so_luong, in_ra=False)
        if da_tra:
            # Tổng chi tiêu mẫu của khách đã tính sẵn các hóa đơn cũ, nên không cộng thêm
            order.pay(cap_nhat_khach=False, in_ra=False)
            order.paid_at = order.created_at + timedelta(hours=order.reservation.duration_hours)
        data.orders.append(order)
    return data


def luu_vao_database(data: DuLieuHeThong, db_path: str = "data"):
    """Lưu toàn bộ dữ liệu mẫu (A, B, C) ra các file JSON trong thư mục data/"""
    import json
    import os
    from modules.database_c import ThucDonDatabase
    try:
        from modules.database import DatabaseManager  # Module JSON của Người A
    except ImportError:
        DatabaseManager = None

    data_dir = os.path.dirname(db_path) if db_path.endswith((".db", ".sqlite", ".json")) else db_path
    data_dir = data_dir or "data"
    os.makedirs(data_dir, exist_ok=True)

    if DatabaseManager is not None:
        db_a = DatabaseManager(data_dir)
        for area in data.ban_phong.areas.values():
            db_a.save_area(area)
        for room in data.rooms:
            db_a.save_room(room)
        for table in data.tables:
            db_a.save_table(table)
        for user in data.users.users.values():
            db_a.save_user(user)
        db_a.close()

    # Lưu khách hàng & phiếu đặt bàn của Người B ra JSON trong cùng thư mục data/
    with open(os.path.join(data_dir, "customers.json"), "w", encoding="utf-8") as f:
        json.dump([
            {
                "customer_id": c.customer_id,
                "full_name": c.full_name,
                "phone": c.phone,
                "email": c.email,
                "customer_type": c.customer_type.value,
                "vip_tier": c.vip_tier.value,
                "total_spending": c.total_spending,
            }
            for c in data.customers
        ], f, ensure_ascii=False, indent=2)

    with open(os.path.join(data_dir, "reservations.json"), "w", encoding="utf-8") as f:
        json.dump([
            {
                "reservation_id": r.reservation_id,
                "customer_id": r.customer_id,
                "customer_name": r.customer_name,
                "phone": r.phone,
                "table_id": r.table.table_id,
                "table_name": r.table.name,
                "start_time": r.start_time.isoformat(timespec="seconds"),
                "end_time": r.end_time.isoformat(timespec="seconds"),
                "num_guests": r.num_guests,
                "status": r.status.value,
                "deposit_amount": r.deposit_amount,
            }
            for r in data.reservations
        ], f, ensure_ascii=False, indent=2)

    db_c = ThucDonDatabase(data_dir)
    db_c.save_menu(data.thuc_don.list_items())
    for order in data.orders:
        db_c.save_order(order)
    db_c.close()
    print(f"💾 Đã lưu toàn bộ dữ liệu mẫu dạng JSON vào thư mục {data_dir}/")


def in_tom_tat(data: DuLieuHeThong):
    from collections import Counter
    print("=" * 50)
    print("DỮ LIỆU MẪU HỆ THỐNG QUẢN LÝ NHÀ HÀNG")
    print("=" * 50)
    loai_phong = Counter(r.room_type.value for r in data.rooms)
    print(f"Phòng      : {len(data.rooms)}  {dict(loai_phong)}")
    print(f"Bàn        : {len(data.tables)}")
    print(f"Khách hàng : {len(data.customers)}  "
          f"{dict(Counter(c.customer_type.value for c in data.customers))}")
    print(f"Hạng VIP   : {dict(Counter(c.vip_tier.value for c in data.customers))}")
    print(f"Món ăn     : {len(data.thuc_don.items)}  "
          f"{dict(Counter(i.category.value for i in data.thuc_don.items.values()))}")
    print(f"Đặt bàn    : {len(data.reservations)}")
    print(f"Hóa đơn    : {len(data.orders)} "
          f"({sum(o.status == DA_THANH_TOAN for o in data.orders)} đã thanh toán)")


if __name__ == "__main__":
    du_lieu = tao_du_lieu_mau()
    in_tom_tat(du_lieu)
    luu_vao_database(du_lieu)
