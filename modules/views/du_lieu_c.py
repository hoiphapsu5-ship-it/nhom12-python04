"""
Module: du_lieu_c.py
Phụ trách: Người C (Nhiệm vụ 3)

Đọc / ghi dữ liệu JSON trong thư mục data/ cho giao diện Tkinter của phần C:
- Bàn, phòng (data/tables.json, rooms.json - Người A)
- Khách hàng (data/customers.json - Người B)
- Phiếu đặt bàn (data/reservations.json + data/datban.json - Người B)
- Thực đơn, hóa đơn (data/menu_items.json, orders.json - Người C)

File này KHÔNG dùng tkinter nên có thể kiểm thử riêng.
"""
import json
import os
import re
from datetime import datetime, timedelta
from types import SimpleNamespace
from typing import Dict, List, Optional

from modules.database import DatabaseManager
from modules.database_c import ThucDonDatabase
from modules.hoa_don import Order, CHUA_THANH_TOAN, DA_THANH_TOAN
from modules.quan_ly_ban_phong import TableStatus
from modules.quan_ly_khach_hang import Customer
from modules.thuc_don import ThucDonManager, tao_thuc_don_mau

THU_MUC_DATA = "data"


def _doc_json(ten_file: str, thu_muc: str = THU_MUC_DATA) -> list:
    try:
        with open(os.path.join(thu_muc, ten_file), "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _ghi_json(ten_file: str, records: list, thu_muc: str = THU_MUC_DATA):
    os.makedirs(thu_muc, exist_ok=True)
    with open(os.path.join(thu_muc, ten_file), "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def _doc_thoi_gian(s) -> Optional[datetime]:
    if not s:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(str(s), fmt)
        except ValueError:
            continue
    return None


class DuLieuC:
    """Gom toàn bộ dữ liệu hệ thống từ data/*.json cho tab Thực đơn, Gọi món và Thống kê"""

    def __init__(self, thu_muc: str = THU_MUC_DATA):
        self.thu_muc = thu_muc
        self.db_a = DatabaseManager(thu_muc)
        self.db_c = ThucDonDatabase(thu_muc)
        self.thuc_don = ThucDonManager()
        self.rooms: Dict = {}
        self.tables: Dict = {}
        self.customers: List = []
        self.orders: List[Order] = []
        self.tai_lai()

    # ------------------------------------------------------------------
    # Đọc dữ liệu
    # ------------------------------------------------------------------
    def tai_lai(self):
        """Đọc lại toàn bộ dữ liệu từ các file JSON"""
        areas = self.db_a.load_all_areas()
        self.rooms = self.db_a.load_all_rooms(areas)
        self.tables = self.db_a.load_all_tables(self.rooms)

        menu = self.db_c.load_menu()
        if not menu:  # Chưa có data/menu_items.json thì tạo từ 30 món mẫu
            menu = tao_thuc_don_mau().list_items()
            self.db_c.save_menu(menu)
        self.thuc_don = ThucDonManager(menu)

        self.customers = self._doc_khach_hang()
        self.orders = self._doc_hoa_don()

    def _doc_khach_hang(self) -> List:
        khach = []
        for row in _doc_json("customers.json", self.thu_muc):
            try:
                khach.append(Customer(
                    customer_id=row["customer_id"],
                    full_name=row.get("full_name") or row.get("name", ""),
                    phone=row.get("phone", ""),
                    email=row.get("email", ""),
                    customer_type=row.get("customer_type", "Vãng lai"),
                    vip_tier=row.get("vip_tier", "Standard"),
                    total_spending=row.get("total_spending", row.get("total_spent", 0.0)),
                ))
            except (KeyError, ValueError):
                continue  # Bỏ qua dòng dữ liệu hỏng, không làm sập giao diện
        return khach

    def _doc_hoa_don(self) -> List[Order]:
        """Dựng lại đối tượng Order từ orders.json để tính tiền và gọi món tiếp"""
        orders = []
        khach_theo_ma = {c.customer_id: c for c in self.customers}
        for row in _doc_json("orders.json", self.thu_muc):
            table = self.tables.get(row.get("table_id"))
            if table is None:
                table = SimpleNamespace(table_id=row.get("table_id"), name=row.get("table_id") or "?", room=None)
            order = Order(row["order_id"], table, khach_theo_ma.get(row.get("customer_id")))
            for line in row.get("items", []):
                mon = self.thuc_don.get_item(line.get("item_id"))
                if mon is not None:
                    order.add_item(mon, int(line.get("quantity", 1)), line.get("note", ""), in_ra=False)
            order.created_at = _doc_thoi_gian(row.get("created_at")) or datetime.now()
            order.paid_at = _doc_thoi_gian(row.get("paid_at"))
            order.status = row.get("status", CHUA_THANH_TOAN)
            order.reservation = SimpleNamespace(reservation_id=row["reservation_id"]) if row.get("reservation_id") else None
            orders.append(order)
        return orders

    def doc_phieu_dat(self) -> List:
        """Phiếu đặt bàn từ reservations.json (dữ liệu mẫu) và datban.json (đặt trên giao diện).
        Trả về đối tượng có đủ thuộc tính mà ThongKe và BaoCao cần."""
        phieu, da_co = [], set()
        khach_theo_ma = {c.customer_id: c for c in self.customers}

        def them(row, start, end):
            ma = row.get("reservation_id")
            if not ma or ma in da_co:
                return
            da_co.add(ma)
            start = start or datetime.now()
            end = end or start + timedelta(hours=2)
            table_id = row.get("table_id")
            if isinstance(table_id, list):
                table_id = table_id[0] if table_id else None
            ban = self.tables.get(table_id) or SimpleNamespace(
                table_id=table_id, name=row.get("table_name") or table_id or "?", room=None)
            khach = khach_theo_ma.get(row.get("customer_id")) or SimpleNamespace(
                name=row.get("customer_name", "N/A"), phone=row.get("phone", ""))
            phieu.append(SimpleNamespace(
                reservation_id=ma, customer=khach, table=ban,
                booking_datetime=start,
                duration_hours=round((end - start).total_seconds() / 3600, 1),
                num_guests=row.get("num_guests", 0),
                status=SimpleNamespace(value=row.get("status", "Chờ xác nhận")),
                deposit=float(row.get("deposit_amount", row.get("deposit", 0)) or 0),
            ))

        for row in _doc_json("reservations.json", self.thu_muc):
            them(row, _doc_thoi_gian(row.get("start_time")), _doc_thoi_gian(row.get("end_time")))
        for row in _doc_json("datban.json", self.thu_muc):
            bat_dau = _doc_thoi_gian(row.get("start_time")) or _doc_thoi_gian(row.get("created_at"))
            them(row, bat_dau, _doc_thoi_gian(row.get("end_time")))
        return phieu

    # ------------------------------------------------------------------
    # Tra cứu
    # ------------------------------------------------------------------
    def ds_ban(self) -> List:
        return sorted(self.tables.values(), key=lambda t: t.table_id)

    def tim_khach(self, customer_id: Optional[str]):
        return next((c for c in self.customers if c.customer_id == customer_id), None)

    def hoa_don_dang_mo(self, table_id: str) -> Optional[Order]:
        """Hóa đơn chưa thanh toán của bàn (nếu có)"""
        return next((o for o in self.orders
                     if o.status == CHUA_THANH_TOAN and getattr(o.table, "table_id", None) == table_id), None)

    def ma_hoa_don_moi(self) -> str:
        so = [int(m.group(1)) for o in self.orders if (m := re.fullmatch(r"HD(\d+)", o.order_id))]
        return f"HD{(max(so) if so else 0) + 1:03d}"

    def ma_mon_moi(self) -> str:
        so = [int(m.group(1)) for i in self.thuc_don.items if (m := re.fullmatch(r"M(\d+)", i))]
        return f"M{(max(so) if so else 0) + 1:02d}"

    # ------------------------------------------------------------------
    # Hóa đơn
    # ------------------------------------------------------------------
    def tao_hoa_don(self, table, customer=None) -> Order:
        order = Order(self.ma_hoa_don_moi(), table, customer)
        self.orders.append(order)
        if table.status in (TableStatus.TRONG, TableStatus.DA_DAT, TableStatus.DA_DAT_COC):
            table.status = TableStatus.DANG_PHUC_VU
            self.db_a.save_table(table)
        return order

    def luu_hoa_don(self, order: Order):
        self.db_c.save_order(order)

    def thanh_toan(self, order: Order) -> float:
        """Thanh toán, cộng chi tiêu cho khách (tự nâng hạng), trả bàn về Trống, lưu JSON"""
        tong = order.pay(in_ra=False)
        self.luu_hoa_don(order)
        if order.customer is not None:
            self.luu_khach_hang()
        table = order.table
        if isinstance(getattr(table, "status", None), TableStatus):
            table.status = TableStatus.TRONG
            self.db_a.save_table(table)
        return tong

    def huy_hoa_don(self, order: Order):
        """Hủy hóa đơn chưa thanh toán và trả bàn về Trống"""
        order.cancel()
        self.luu_hoa_don(order)
        table = order.table
        if getattr(table, "status", None) == TableStatus.DANG_PHUC_VU:
            table.status = TableStatus.TRONG
            self.db_a.save_table(table)

    def luu_khach_hang(self):
        """Ghi lại customers.json (giữ nguyên các dòng không đọc được)"""
        cu = {r.get("customer_id"): r for r in _doc_json("customers.json", self.thu_muc)}
        for c in self.customers:
            cu[c.customer_id] = {
                "customer_id": c.customer_id,
                "full_name": c.full_name,
                "phone": c.phone,
                "email": c.email,
                "customer_type": c.customer_type.value,
                "vip_tier": c.vip_tier.value,
                "total_spending": c.total_spending,
            }
        _ghi_json("customers.json", list(cu.values()), self.thu_muc)

    # ------------------------------------------------------------------
    # Thực đơn
    # ------------------------------------------------------------------
    def luu_thuc_don(self):
        self.db_c.save_menu(self.thuc_don.list_items())
