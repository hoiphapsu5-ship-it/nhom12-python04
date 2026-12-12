import tkinter as tk
from tkinter import messagebox

try:
    from views.table_map_view import TableMapView
    from views.booking_view import BookingView
    from views.stats_view import StatsView
    from views.order_view import OrderView
except ModuleNotFoundError:
    from modules.views.table_map_view import TableMapView
    from modules.views.booking_view import BookingView
    from modules.views.stats_view import StatsView
    from modules.views.order_view import OrderView

class MainView(tk.Tk):
    """Cửa sổ chính với Sidebar Navigation bên trái sang trọng"""
    def __init__(self, username="admin", role="Admin"):
        super().__init__()
        self.title("Hệ Thống Quản Lý Đặt Bàn Nhà Hàng")
        self.geometry("1100x700")
        self.configure(bg="#f8fafc")
        self.username = username
        self.role = role

        self._build_layout()

    def _build_layout(self):
        # 1. SIDEBAR BÊN TRÁI
        sidebar = tk.Frame(self, bg="#0f172a", width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Brand Title
        tk.Label(sidebar, text="🍽️ RESTO", font=("Segoe UI", 16, "bold"), bg="#0f172a", fg="#ffffff").pack(pady=(25, 5))
        tk.Label(sidebar, text="BOOKING SYSTEM", font=("Segoe UI", 8, "bold"), bg="#0f172a", fg="#64748b").pack(pady=(0, 30))

        # Menu Navigation Buttons
        self._create_nav_btn(sidebar, "🗺️   Sơ Đồ Bàn", lambda: self.switch_view("map"))
        self._create_nav_btn(sidebar, "📋   Đặt Bàn", lambda: self.switch_view("booking"))
        self._create_nav_btn(sidebar, "🍽️   Thực Đơn & Gọi Món", lambda: self.switch_view("order"))

        if self.role == "Admin":
            self._create_nav_btn(sidebar, "📊   Thống Kê", lambda: self.switch_view("stats"))

        # User Info Profile Card ở đáy Sidebar
        user_card = tk.Frame(sidebar, bg="#1e293b", padx=12, pady=10)
        user_card.pack(side="bottom", fill="x", padx=10, pady=15)
        tk.Label(user_card, text=f"👤 {self.username}", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#ffffff").pack(anchor="w")
        tk.Label(user_card, text=f"Quyền: {self.role}", font=("Segoe UI", 8), bg="#1e293b", fg="#94a3b8").pack(anchor="w")

        # 2. KHUNG HIỂN THỊ CHÍNH (CONTAINER)
        self.container = tk.Frame(self, bg="#f8fafc")
        self.container.pack(side="right", fill="both", expand=True)

        # Khởi tạo các view con
        self.views = {
            "map": TableMapView(self.container),
            "booking": BookingView(self.container),
            "order": OrderView(self.container, role=self.role),
            "stats": StatsView(self.container) if self.role == "Admin" else None
        }

        self.switch_view("map")

    def _create_nav_btn(self, parent, text, cmd):
        btn = tk.Button(parent, text=text, font=("Segoe UI", 10, "bold"), bg="#0f172a", fg="#94a3b8", activebackground="#1e293b", activeforeground="#ffffff", bd=0, anchor="w", padx=20, cursor="hand2", command=cmd)
        btn.pack(fill="x", ipady=10, pady=2)

    def switch_view(self, view_name):
        for v in self.views.values():
            if v:
                v.pack_forget()
        view = self.views.get(view_name)
        if view:
            # Tab Thực đơn & Thống kê đọc lại data/*.json mỗi lần mở để số liệu luôn mới
            if hasattr(view, "lam_moi"):
                view.lam_moi()
            view.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = MainView(username="admin", role="Admin")
    app.mainloop()