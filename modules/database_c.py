"""
Lưu trữ dữ liệu dạng JSON cho Nhiệm vụ 3 (Người C): menu_items.json và orders.json.
Dùng chung thư mục data/ với DatabaseManager của Người A và JSON của Người B.
"""
import json
import os
from typing import Dict, List

from modules.thuc_don import MenuItem, tao_mon


class ThucDonDatabase:
    """Lưu / đọc thực đơn và hóa đơn bằng file JSON"""

    def __init__(self, data_dir: str = "data"):
        self._in_memory = data_dir == ":memory:"
        if self._in_memory:
            self.data_dir = ":memory:"
            self._mem_store: Dict[str, List[dict]] = {"menu_items": [], "orders": []}
        else:
            if data_dir.endswith((".db", ".sqlite", ".json")):
                data_dir = os.path.dirname(data_dir) or "data"
            self.data_dir = data_dir
            os.makedirs(self.data_dir, exist_ok=True)
            self._mem_store = {}
        self.init_schema()

    def _file_path(self, name: str) -> str:
        return os.path.join(self.data_dir, f"{name}.json")

    def _read_json(self, name: str) -> List[dict]:
        if self._in_memory:
            return list(self._mem_store.get(name, []))
        path = self._file_path(name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write_json(self, name: str, records: List[dict]):
        if self._in_memory:
            self._mem_store[name] = list(records)
            return
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self._file_path(name), "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    def init_schema(self):
        """Khởi tạo 2 file menu_items.json và orders.json nếu chưa tồn tại"""
        if self._in_memory:
            return
        for name in ("menu_items", "orders"):
            if not os.path.exists(self._file_path(name)):
                self._write_json(name, [])

    # --- Thực đơn ---
    def save_menu_item(self, item: MenuItem, commit: bool = True):
        records = self._read_json("menu_items")
        records = [r for r in records if r.get("item_id") != item.item_id]
        records.append({
            "item_id": item.item_id,
            "name": item.name,
            "price": item.price,
            "category": item.category.value,
            "tax_rate": item.tax_rate(),
        })
        records.sort(key=lambda r: r["item_id"])
        self._write_json("menu_items", records)

    def save_menu(self, items: List[MenuItem]):
        records = [
            {
                "item_id": item.item_id,
                "name": item.name,
                "price": item.price,
                "category": item.category.value,
                "tax_rate": item.tax_rate(),
            }
            for item in sorted(items, key=lambda x: x.item_id)
        ]
        self._write_json("menu_items", records)

    def delete_menu_item(self, item_id: str):
        records = [r for r in self._read_json("menu_items") if r.get("item_id") != item_id]
        self._write_json("menu_items", records)

    def load_menu(self) -> List[MenuItem]:
        """Đọc thực đơn từ JSON, tạo lại đúng lớp con (Appetizer, MainCourse...)"""
        rows = sorted(self._read_json("menu_items"), key=lambda r: r["item_id"])
        return [tao_mon(r["item_id"], r["name"], r["price"], r["category"]) for r in rows]

    # --- Hóa đơn ---
    def save_order(self, order):
        """Lưu hóa đơn và các dòng món vào orders.json"""
        for oi in order.items:
            self.save_menu_item(oi.item, commit=False)
        records = [r for r in self._read_json("orders") if r.get("order_id") != order.order_id]
        records.append({
            "order_id": order.order_id,
            "table_id": getattr(order.table, "table_id", None),
            "customer_id": getattr(order.customer, "customer_id", None),
            "reservation_id": getattr(order.reservation, "reservation_id", None),
            "created_at": order.created_at.isoformat(timespec="seconds"),
            "paid_at": order.paid_at.isoformat(timespec="seconds") if order.paid_at else None,
            "status": order.status,
            "subtotal": order.get_subtotal(),
            "tax": order.get_tax(),
            "room_surcharge": order.get_room_surcharge(),
            "discount": order.get_discount(),
            "total": order.get_total(),
            "items": [
                {
                    "order_id": order.order_id,
                    "item_id": oi.item.item_id,
                    "quantity": oi.quantity,
                    "unit_price": oi.item.price,
                    "final_price": oi.item.get_final_price(),
                    "note": oi.note,
                }
                for oi in order.items
            ],
        })
        records.sort(key=lambda r: r["created_at"])
        self._write_json("orders", records)

    def load_orders(self) -> List[Dict]:
        """Đọc danh sách hóa đơn (dạng dict) kèm các dòng món"""
        return self._read_json("orders")

    def close(self):
        pass
