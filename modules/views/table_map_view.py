import os
import sys

# Tự động thêm thư mục gốc dự án vào sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import tkinter as tk
from tkinter import messagebox

from modules.database import DatabaseManager
from modules.dat_ban import load_reservations_from_json
from modules.quan_ly_ban_phong import TableStatus
from modules.table_widget import STATUS_COLORS, TableWidget


STATUS_MAP = {
    "Trống": TableStatus.TRONG,
    "Đã đặt": TableStatus.DA_DAT,
    "Đã xác nhận": TableStatus.DA_DAT,
    "Chờ xác nhận": TableStatus.DA_DAT,
    "Đang phục vụ": TableStatus.DANG_PHUC_VU,
    "Đã đặt cọc": TableStatus.DA_DAT_COC,
    "Bảo trì": TableStatus.BAO_TRI,
}


class TableMapView(tk.Frame):
    """Màn hình Sơ đồ bàn sử dụng trực tiếp Custom Widget TableWidget kéo thả của Người A"""

    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self.db = DatabaseManager("data")
        self.areas = {}
        self.rooms = {}
        self.tables = []
        self._build_ui()
        self._load_tables()

    def _build_ui(self):
        header = tk.Frame(self, bg="#ffffff", padx=20, pady=12, bd=1, relief="groove")
        header.pack(fill="x")

        tk.Label(
            header,
            text="SƠ ĐỒ BÀN ĂN TRỰC QUAN (KÉO THẢ & XEM CHI TIẾT)",
            font=("Segoe UI", 13, "bold"),
            bg="#ffffff",
            fg="#0f172a",
        ).pack(side="left")

        btn_bar = tk.Frame(header, bg="#ffffff")
        btn_bar.pack(side="right")

        tk.Button(
            btn_bar,
            text="Lưu vị trí (JSON)",
            font=("Segoe UI", 9, "bold"),
            bg="#16a34a",
            fg="#ffffff",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._save_positions,
        ).pack(side="left", padx=4)

        tk.Button(
            btn_bar,
            text="Tải lại",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._load_tables,
        ).pack(side="left", padx=4)

        # Thanh chú thích màu đủ 5 trạng thái + VIP
        legend = tk.Frame(self, bg="#ffffff", padx=20, pady=6)
        legend.pack(fill="x")
        tk.Label(
            legend,
            text="Giữ chuột trái để kéo thả bàn — Click vào bàn để xem chi tiết  |",
            font=("Segoe UI", 8, "italic"),
            bg="#ffffff",
            fg="#64748b",
        ).pack(side="left", padx=(0, 8))
        self._add_legend(legend, "#FFD700", "★ VIP (Trống)")
        for st, color in STATUS_COLORS.items():
            self._add_legend(legend, color, st.value)

        # Nhúng trực tiếp TableWidget (tk.Canvas kéo thả của Người A)
        self.table_widget = TableWidget(
            self,
            bg="#f8fafc",
            highlightthickness=1,
            highlightbackground="#cbd5e1",
        )
        self.table_widget.pack(fill="both", expand=True, padx=20, pady=16)

    def _add_legend(self, parent, color, text):
        box = tk.Frame(parent, bg=color, width=13, height=13, bd=1, relief="solid")
        box.pack(side="left", padx=(8, 3))
        tk.Label(parent, text=text, font=("Segoe UI", 8), bg="#ffffff", fg="#334155").pack(side="left")

    def _load_tables(self):
        # Xóa sạch Canvas trước khi nạp lại
        self.table_widget.delete("all")
        self.table_widget.tables.clear()
        self.table_widget._table_map.clear()
        self.table_widget._item_ids.clear()

        # Đọc danh sách khu vực, phòng, bàn từ JSON (data/tables.json)
        self.areas = self.db.load_all_areas()
        self.rooms = self.db.load_all_rooms(self.areas)
        loaded_tables = list(self.db.load_all_tables(self.rooms).values())

        # Nếu thư mục data/ chưa có tables.json thì tự khởi tạo từ seed_data
        if not loaded_tables:
            try:
                from seed_data import luu_vao_database, tao_du_lieu_mau
                du_lieu = tao_du_lieu_mau()
                luu_vao_database(du_lieu, "data")
                self.areas = self.db.load_all_areas()
                self.rooms = self.db.load_all_rooms(self.areas)
                loaded_tables = list(self.db.load_all_tables(self.rooms).values())
            except Exception:
                loaded_tables = []

        # Đồng bộ trạng thái bàn đang có phiếu đặt trong datban.json (nếu trùng mã bàn)
        reservations = load_reservations_from_json()
        active_status = {}
        for r in reservations:
            st_str = r.get("status", "")
            if st_str not in ("Đã hủy", "Hoàn thành"):
                tid = r.get("table_id")
                if isinstance(tid, list):
                    tid = tid[0] if tid else ""
                if tid and st_str in STATUS_MAP:
                    active_status[str(tid)] = STATUS_MAP[st_str]

        self.tables = loaded_tables
        for t in self.tables:
            if t.table_id in active_status:
                t.status = active_status[t.table_id]
            self.table_widget.add_table(t)

    def _save_positions(self):
        """Lưu lại tọa độ (x, y) mới sau khi kéo thả vào data/tables.json"""
        for t in self.tables:
            self.db.save_table(t)
        messagebox.showinfo("Đã lưu", "Đã lưu vị trí sơ đồ bàn mới vào data/tables.json!")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Sơ đồ bàn ăn kéo thả - Nhóm 12")
    root.geometry("950x600")
    app = TableMapView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
