import tkinter as tk
from tkinter import ttk
import sys, os

try:
    from widgets.stat_chart import StatChart
except ModuleNotFoundError:
    from modules.views.widgets.stat_chart import StatChart

class StatsView(tk.Frame):
    """Màn hình Thống kê & Báo cáo với biểu đồ Canvas"""
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(header, text="THỐNG KÊ & BÁO CÁO DOANH THU CỌC", font=("Segoe UI", 14, "bold"), bg="#ffffff", fg="#0f172a").pack(side="left")

        body = tk.Frame(self, bg="#f8fafc", padx=25, pady=20)
        body.pack(fill="both", expand=True)

        # Trái: Biểu đồ Canvas
        chart_card = tk.Frame(body, bg="#ffffff", padx=15, pady=15, highlightthickness=1, highlightbackground="#e2e8f0")
        chart_card.pack(side="left", fill="both", expand=True, padx=(0, 15))

        self.chart = StatChart(chart_card, width=450, height=320)
        self.chart.pack(fill="both", expand=True)
        self.chart.draw_bar_chart({"T9": 18, "T10": 28, "T11": 35, "T12": 42}, title="Số Lượt Đặt Bàn Theo Tháng")

        # Phải: Top 5 bàn hot nhất
        rank_card = tk.LabelFrame(body, text="Top Bàn Được Đặt Nhiều Nhất", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0f172a", padx=10, pady=10, highlightthickness=1, highlightbackground="#e2e8f0")
        rank_card.pack(side="right", fill="both", expand=True)

        self.tree_rank = ttk.Treeview(rank_card, columns=("stt", "ban", "luot"), show="headings")
        self.tree_rank.heading("stt", text="STT")
        self.tree_rank.heading("ban", text="TÊN BÀN")
        self.tree_rank.heading("luot", text="LƯỢT ĐẶT")

        self.tree_rank.insert("", "end", values=("1", "Bàn VIP 01", "54 lượt"))
        self.tree_rank.insert("", "end", values=("2", "Bàn 04 (Sân Vườn)", "41 lượt"))
        self.tree_rank.insert("", "end", values=("3", "Bàn 02", "35 lượt"))
        self.tree_rank.pack(fill="both", expand=True)

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("950x600")
    app = StatsView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()