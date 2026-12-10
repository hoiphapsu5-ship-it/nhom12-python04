"""
Module: stats_view.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

# Tự động thêm thư mục gốc dự án (nhom11-python04) vào sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from modules.dat_ban import load_reservations_from_json

# Fallback Chart Canvas nếu chưa có widget từ Người A
try:
    from views.widgets.stat_chart import StatChart
except (ImportError, ModuleNotFoundError):
    class StatChart(tk.Canvas):
        def __init__(self, parent, width=450, height=300, bg="#ffffff"):
            super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0)

        def draw_bar_chart(self, data_dict, title="Thống Kê"):
            self.delete("all")
            self.create_text(200, 20, text=title, font=("Segoe UI", 11, "bold"), fill="#0f172a")
            if not data_dict:
                return
            x = 50
            max_val = max(data_dict.values()) if data_dict.values() and max(data_dict.values()) > 0 else 1
            for k, v in data_dict.items():
                h = int((v / max_val) * 170)
                self.create_rectangle(x, 230 - h, x + 50, 230, fill="#4f46e5", outline="")
                self.create_text(x + 25, 220 - h, text=str(v), font=("Segoe UI", 9, "bold"), fill="#0f172a")
                self.create_text(x + 25, 245, text=str(k)[:8], font=("Segoe UI", 8), fill="#475569")
                x += 80


class StatsView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self._build_ui()
        self._load_stats_data()

    def _build_ui(self):
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(
            header,
            text="THỐNG KÊ LƯỢT ĐẶT BÀN THEO DỮ LIỆU JSON",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#0f172a"
        ).pack(side="left")

        body = tk.Frame(self, bg="#f8fafc", padx=25, pady=20)
        body.pack(fill="both", expand=True)

        chart_card = tk.LabelFrame(
            body, text="Lượt Đặt Bàn Theo Trạng Thái",
            font=("Segoe UI", 10, "bold"), bg="#ffffff", padx=15, pady=15
        )
        chart_card.pack(side="left", fill="both", expand=True, padx=(0, 15))

        self.chart = StatChart(chart_card, width=450, height=300, bg="#ffffff")
        self.chart.pack(fill="both", expand=True)

        table_card = tk.LabelFrame(
            body, text="Xếp Hạng Bàn Ăn Được Đặt Nhiều Nhất",
            font=("Segoe UI", 10, "bold"), bg="#ffffff", padx=15, pady=15
        )
        table_card.pack(side="right", fill="both", expand=True)

        self.tree_top = ttk.Treeview(table_card, columns=("rank", "ban", "luot"), show="headings")
        self.tree_top.heading("rank", text="HẠNG")
        self.tree_top.heading("ban", text="TÊN BÀN")
        self.tree_top.heading("luot", text="SỐ LƯỢT ĐẶT")

        self.tree_top.column("rank", width=60, anchor="center")
        self.tree_top.column("ban", width=150)
        self.tree_top.column("luot", width=100, anchor="center")
        self.tree_top.pack(fill="both", expand=True)

    def _load_stats_data(self):
        reservations = load_reservations_from_json()

        status_counts = {}
        table_counts = {}

        for r in reservations:
            st = r.get("status", "Khác")
            status_counts[st] = status_counts.get(st, 0) + 1

            tb = r.get("table_name", r.get("table_id", "Bàn không tên"))
            table_counts[tb] = table_counts.get(tb, 0) + 1

        if not status_counts:
            status_counts = {"Chờ xác nhận": 0, "Đã đặt cọc": 0, "Hoàn thành": 0}

        self.chart.draw_bar_chart(status_counts, title="Thống Kê Trạng Thái Đặt Bàn")

        sorted_tables = sorted(table_counts.items(), key=lambda x: x[1], reverse=True)
        for i, (tb_name, count) in enumerate(sorted_tables[:5], 1):
            self.tree_top.insert("", "end", values=(i, tb_name, count))


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Thống kê đặt bàn")
    root.geometry("950x550")
    app = StatsView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()