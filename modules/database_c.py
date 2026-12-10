"""
Database SQLite cho Nhiệm vụ 3 (Người C): bảng menu_items, orders, order_items.
Dùng chung file database/restaurant.db với DatabaseManager của Người A.
"""
import os
import sqlite3
from typing import Dict, List

from modules.thuc_don import MenuItem, tao_mon

DUONG_DAN_SCHEMA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "database", "schema_c.sql")


class ThucDonDatabase:
    """Lưu / đọc thực đơn và hóa đơn trong SQLite"""

    def __init__(self, db_path: str = "database/restaurant.db"):
        if db_path != ":memory:":
            thu_muc = os.path.dirname(db_path)
            if thu_muc:
                os.makedirs(thu_muc, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.init_schema()

    def init_schema(self):
        """Tạo 3 bảng menu_items, orders, order_items từ file schema_c.sql"""
        with open(DUONG_DAN_SCHEMA, encoding="utf-8") as f:
            self.conn.executescript(f.read())
        self.conn.commit()

    # --- Thực đơn ---
    def save_menu_item(self, item: MenuItem, commit: bool = True):
        self.conn.execute(
            "INSERT OR REPLACE INTO menu_items (item_id, name, price, category, tax_rate) "
            "VALUES (?, ?, ?, ?, ?)",
            (item.item_id, item.name, item.price, item.category.value, item.tax_rate()),
        )
        if commit:
            self.conn.commit()

    def save_menu(self, items: List[MenuItem]):
        for item in items:
            self.save_menu_item(item, commit=False)
        self.conn.commit()

    def delete_menu_item(self, item_id: str):
        self.conn.execute("DELETE FROM menu_items WHERE item_id = ?", (item_id,))
        self.conn.commit()

    def load_menu(self) -> List[MenuItem]:
        """Đọc thực đơn, tạo lại đúng lớp con (Appetizer, MainCourse...) theo danh mục"""
        rows = self.conn.execute("SELECT * FROM menu_items ORDER BY item_id").fetchall()
        return [tao_mon(r["item_id"], r["name"], r["price"], r["category"]) for r in rows]

    # --- Hóa đơn ---
    def save_order(self, order):
        """Lưu hóa đơn và các dòng món (ghi đè nếu đã tồn tại)"""
        for oi in order.items:
            self.save_menu_item(oi.item, commit=False)
        self.conn.execute("DELETE FROM order_items WHERE order_id = ?", (order.order_id,))
        self.conn.execute(
            """INSERT OR REPLACE INTO orders
               (order_id, table_id, customer_id, reservation_id, created_at, paid_at, status,
                subtotal, tax, room_surcharge, discount, total)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                order.order_id,
                getattr(order.table, "table_id", None),
                getattr(order.customer, "customer_id", None),
                getattr(order.reservation, "reservation_id", None),
                order.created_at.isoformat(timespec="seconds"),
                order.paid_at.isoformat(timespec="seconds") if order.paid_at else None,
                order.status,
                order.get_subtotal(),
                order.get_tax(),
                order.get_room_surcharge(),
                order.get_discount(),
                order.get_total(),
            ),
        )
        self.conn.executemany(
            "INSERT INTO order_items (order_id, item_id, quantity, unit_price, final_price, note) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [(order.order_id, oi.item.item_id, oi.quantity, oi.item.price,
              oi.item.get_final_price(), oi.note) for oi in order.items],
        )
        self.conn.commit()

    def load_orders(self) -> List[Dict]:
        """Đọc danh sách hóa đơn (dạng dict) kèm các dòng món"""
        orders = []
        for row in self.conn.execute("SELECT * FROM orders ORDER BY created_at").fetchall():
            data = dict(row)
            data["items"] = [dict(r) for r in self.conn.execute(
                "SELECT * FROM order_items WHERE order_id = ?", (row["order_id"],)).fetchall()]
            orders.append(data)
        return orders

    def close(self):
        self.conn.close()
