import os
import sys

# Tự động thêm thư mục gốc dự án (nhom11-python04) vào sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# Các thư viện GUI và dữ liệu bên dưới
import json
import tkinter as tk
from tkinter import ttk
from modules.dat_ban import load_reservations_from_json

PATH_BAN = "data/ban.json"

# Fallback Widget nếu chưa gộp tệp widget của Người A
try:
    from views.widgets.table_widget import TableWidget
except (ImportError, ModuleNotFoundError):
    class TableWidget(tk.Frame):
        def __init__(self, parent, ban_id, ten_ban, suc_chua, status="Trống"):
            bg_color = "#10b981" if status == "Trống" else "#f59e0b" if status in ["Đã đặt cọc", "Đã xác nhận"] else "#ef4444"
            super().__init__(parent, bg=bg_color, width=120, height=80, highlightthickness=1, highlightbackground="#0f172a")
            self.pack_propagate(False)
            tk.Label(self, text=ten_ban, font=("Segoe UI", 9, "bold"), bg=bg_color, fg="white").pack(pady=(12, 2))
            tk.Label(self, text=f"{suc_chua} chỗ | {status}", font=("Segoe UI", 8), bg=bg_color, fg="white").pack()


class TableMapView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self._build_ui()
        self._load_tables_from_json()

    def _build_ui(self):
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(
            header,
            text="SƠ ĐỒ BÀN ĂN TRỰC QUAN (CANVAS)",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#0f172a"
        ).pack(side="left")

        legend = tk.Frame(header, bg="#ffffff")
        legend.pack(side="right")
        self._add_legend(legend, "#10b981", "Trống")
        self._add_legend(legend, "#f59e0b", "Đã Đặt Cọc")
        self._add_legend(legend, "#ef4444", "Đang Phục Vụ")

        self.canvas = tk.Canvas(self, bg="#f8fafc", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=25, pady=20)

    def _add_legend(self, parent, color, text):
        box = tk.Frame(parent, bg=color, width=14, height=14)
        box.pack(side="left", padx=(10, 4))
        tk.Label(parent, text=text, font=("Segoe UI", 9), bg="#ffffff", fg="#475569").pack(side="left")

    def _load_tables_from_json(self):
        self.canvas.delete("all")

        reservations = load_reservations_from_json()
        active_tables = {}
        for r in reservations:
            if r.get("status") not in ["Đã hủy", "Hoàn thành"]:
                tid = r.get("table_id")
                if isinstance(tid, list):
                    tid = tid[0] if tid else ""
                if tid:
                    active_tables[str(tid)] = r.get("status")

        ban_path = PATH_BAN if os.path.exists(PATH_BAN) else "modules/data/ban.json"
        if not os.path.exists(ban_path):
            return

        with open(ban_path, "r", encoding="utf-8") as f:
            tables = json.load(f)

        for t in tables:
            t_id = t["table_id"]
            status = active_tables.get(t_id, "Trống")

            widget = TableWidget(
                self.canvas,
                ban_id=t_id,
                ten_ban=t["name"],
                suc_chua=t["seats"],
                status=status
            )

            self.canvas.create_window(
                t.get("pos_x", 50),
                t.get("pos_y", 50),
                window=widget,
                anchor="nw"
            )


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Sơ đồ bàn ăn")
    root.geometry("900x600")
    app = TableMapView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()