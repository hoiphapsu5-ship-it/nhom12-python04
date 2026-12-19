"""
Module: main_view.py
Cửa sổ chính hợp nhất trọn bộ 5 phân hệ A + B + C của RESTO MANAGER (Nhóm 12):
  1. Sơ Đồ Bàn (Phân khu theo phòng, kéo thả, Thêm/Xóa bàn, đổi trạng thái, nhảy gọi món)
  2. Đặt Bàn (Đồng bộ 20+ bàn thật từ JSON, hiển thị trạng thái, chặn đặt trùng & quá chỗ)
  3. Thực Đơn & Gọi Món (PR #4 nâng cấp: chỉ hiện bàn đã đặt/có khách, Voucher, Lịch sử HĐ)
  4. Khách Hàng VIP (4 hạng thẻ Standard/Silver/Gold/Diamond, tích lũy chi tiêu, đăng ký mới)
  5. Thống Kê (Chỉ Admin - PR #4: 4 thẻ KPI, Dashboard 4 biểu đồ matplotlib, xuất CSV/TXT)
Kèm trên Sidebar: Quản lý tài khoản (Admin), Đổi mật khẩu và Đăng xuất / Đổi tài khoản.
"""
import os
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from modules.nguoi_dung import Role, UserManager

try:
    from views.booking_view import BookingView
    from views.customer_view import CustomerView
    from views.order_view import OrderView
    from views.stats_view import StatsView
    from views.table_map_view import TableMapView
except ModuleNotFoundError:
    from modules.views.booking_view import BookingView
    from modules.views.customer_view import CustomerView
    from modules.views.order_view import OrderView
    from modules.views.stats_view import StatsView
    from modules.views.table_map_view import TableMapView


class MainView(tk.Tk):
    """Cửa sổ chính với Sidebar Navigation bên trái, 5 tab đồng bộ JSON và phân quyền 2 cấp."""

    def __init__(self, username="admin", role="Admin", user_manager=None, on_logout=None):
        super().__init__()
        self.title("RESTO MANAGER — Hệ Thống Quản Lý Đặt Bàn & Vận Hành Nhà Hàng (Nhóm 12)")
        self.geometry("1200x700")
        self.configure(bg="#f8fafc")

        self.username = username
        self.role = role
        self.on_logout = on_logout
        self.user_manager = user_manager if user_manager is not None else UserManager()

        if self.user_manager.current_user is None and username in self.user_manager.users:
            self.user_manager.current_user = self.user_manager.users[username]

        self.nav_buttons = {}
        self._build_layout()

    def _build_layout(self):
        # 1. SIDEBAR BÊN TRÁI
        sidebar = tk.Frame(self, bg="#0f172a", width=230)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="🍽️ RESTO", font=("Segoe UI", 17, "bold"),
            bg="#0f172a", fg="#ffffff",
        ).pack(pady=(22, 2))
        tk.Label(
            sidebar, text="BOOKING SYSTEM", font=("Segoe UI", 8, "bold"),
            bg="#0f172a", fg="#f59e0b",
        ).pack(pady=(0, 22))

        # 5 Menu Navigation Buttons
        self._create_nav_btn(sidebar, "map", "🗺️   Sơ Đồ Bàn")
        self._create_nav_btn(sidebar, "booking", "📋   Đặt Bàn")
        self._create_nav_btn(sidebar, "order", "🍽️   Thực Đơn & Gọi Món")
        self._create_nav_btn(sidebar, "customers", "👑   Khách Hàng VIP")

        if self.role == "Admin":
            self._create_nav_btn(sidebar, "stats", "📊   Thống Kê")

        # Tiện ích tài khoản trên Sidebar
        tk.Frame(sidebar, bg="#1e293b", height=1).pack(fill="x", padx=14, pady=(14, 8))

        if self.role == "Admin":
            self._create_action_btn(sidebar, "👥   Quản Lý Tài Khoản", self._mo_quan_ly_user, fg="#fde047")

        self._create_action_btn(sidebar, "🔑   Đổi Mật Khẩu", self._doi_mat_khau)

        # User Info Profile Card + Nút Đăng xuất ở đáy Sidebar
        bottom_box = tk.Frame(sidebar, bg="#0f172a")
        bottom_box.pack(side="bottom", fill="x", padx=10, pady=12)

        user_card = tk.Frame(bottom_box, bg="#1e293b", padx=12, pady=10)
        user_card.pack(fill="x", pady=(0, 8))
        tk.Label(
            user_card, text=f"👤 {self.username}",
            font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#ffffff",
        ).pack(anchor="w")
        badge_color = "#38bdf8" if self.role == "Admin" else "#94a3b8"
        tk.Label(
            user_card, text=f"Quyền: {self.role}",
            font=("Segoe UI", 8, "bold"), bg="#1e293b", fg=badge_color,
        ).pack(anchor="w")

        tk.Button(
            bottom_box,
            text="🚪  Đăng xuất / Đổi tài khoản",
            font=("Segoe UI", 8, "bold"),
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
            bd=0,
            pady=7,
            cursor="hand2",
            command=self._dang_xuat,
        ).pack(fill="x")

        # 2. KHUNG HIỂN THỊ CHÍNH (CONTAINER)
        self.container = tk.Frame(self, bg="#f8fafc")
        self.container.pack(side="right", fill="both", expand=True)

        # Khởi tạo an toàn 5 view con đồng bộ qua data/*.json
        self.views = {
            "map": self._tao_view_an_toan(
                "Sơ Đồ Bàn",
                lambda: TableMapView(
                    self.container,
                    role=self.role,
                    on_open_order=self.mo_goi_mon_cho_ban,
                ),
            ),
            "booking": self._tao_view_an_toan("Đặt Bàn", lambda: BookingView(self.container)),
            "order": self._tao_view_an_toan(
                "Thực Đơn & Gọi Món",
                lambda: OrderView(self.container, role=self.role),
            ),
            "customers": self._tao_view_an_toan("Khách Hàng VIP", lambda: CustomerView(self.container)),
            "stats": (
                self._tao_view_an_toan("Thống Kê", lambda: StatsView(self.container))
                if self.role == "Admin"
                else None
            ),
        }

        self.switch_view("map")

    def _tao_view_an_toan(self, ten_tab: str, factory):
        try:
            return factory()
        except Exception as err:
            import traceback
            tb = traceback.format_exc()
            print(f"[LỖI TAB {ten_tab}]:\n{tb}")
            fallback = tk.Frame(self.container, bg="#ffffff", padx=24, pady=24)
            tk.Label(
                fallback, text=f"Lỗi khi tải tab '{ten_tab}': {err}",
                font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#dc2626",
            ).pack(anchor="w", pady=(0, 8))
            txt = tk.Text(fallback, font=("Consolas", 9), bg="#f8fafc", fg="#334155", height=16)
            txt.pack(fill="both", expand=True)
            txt.insert("1.0", tb)
            txt.config(state="disabled")
            return fallback

    def _create_nav_btn(self, parent, key, text):
        btn = tk.Button(
            parent, text=text, font=("Segoe UI", 10, "bold"),
            bg="#0f172a", fg="#94a3b8",
            activebackground="#1e293b", activeforeground="#ffffff",
            bd=0, anchor="w", padx=20, cursor="hand2",
            command=lambda k=key: self.switch_view(k),
        )
        btn.pack(fill="x", ipady=10, pady=2)
        self.nav_buttons[key] = btn

    def _create_action_btn(self, parent, text, cmd, fg="#cbd5e1"):
        btn = tk.Button(
            parent, text=text, font=("Segoe UI", 9),
            bg="#0f172a", fg=fg,
            activebackground="#1e293b", activeforeground="#ffffff",
            bd=0, anchor="w", padx=20, cursor="hand2",
            command=cmd,
        )
        btn.pack(fill="x", ipady=7, pady=1)

    def switch_view(self, view_name):
        for v in self.views.values():
            if v:
                v.pack_forget()
        for key, btn in self.nav_buttons.items():
            if key == view_name:
                btn.config(bg="#4f46e5", fg="#ffffff")
            else:
                btn.config(bg="#0f172a", fg="#94a3b8")

        view = self.views.get(view_name)
        if view:
            if hasattr(view, "lam_moi"):
                view.lam_moi()
            view.pack(fill="both", expand=True)

    def mo_goi_mon_cho_ban(self, table_id: str):
        """Nhảy thẳng từ Sơ đồ bàn sang tab Thực đơn & Gọi món với đúng bàn đã chọn."""
        for v in self.views.values():
            if v:
                v.pack_forget()
        for key, btn in self.nav_buttons.items():
            btn.config(bg="#4f46e5" if key == "order" else "#0f172a",
                       fg="#ffffff" if key == "order" else "#94a3b8")
        order_view = self.views.get("order")
        if order_view:
            if hasattr(order_view, "lam_moi"):
                order_view.lam_moi(chon_ma_ban=table_id)
            order_view.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # QUẢN LÝ TÀI KHOẢN (ADMIN), ĐỔI MẬT KHẨU & ĐĂNG XUẤT
    # ------------------------------------------------------------------
    def _doi_mat_khau(self):
        old_pw = simpledialog.askstring("Đổi mật khẩu", "Nhập mật khẩu hiện tại:", show="•", parent=self)
        if old_pw is None:
            return
        new_pw = simpledialog.askstring("Đổi mật khẩu", "Nhập mật khẩu mới:", show="•", parent=self)
        if not new_pw:
            return
        ok = self.user_manager.change_password(self.username, old_pw, new_pw)
        if ok:
            messagebox.showinfo(
                "Thành công",
                f"Đã đổi mật khẩu cho tài khoản '{self.username}' (băm SHA-256 + salt)!",
                parent=self,
            )
        else:
            messagebox.showerror("Thất bại", "Mật khẩu hiện tại không đúng!", parent=self)

    def _mo_quan_ly_user(self):
        if self.role != "Admin":
            messagebox.showerror("Từ chối truy cập", "Chỉ Admin mới có quyền quản lý tài khoản!", parent=self)
            return

        win = tk.Toplevel(self)
        win.title("Quản Lý Tài Khoản Nhân Sự (Admin)")
        win.geometry("580x380")
        win.configure(bg="#f8fafc")
        win.transient(self)

        tk.Label(
            win,
            text="DANH SÁCH TÀI KHOẢN HỆ THỐNG (MÃ HÓA SHA-256 + SALT)",
            font=("Segoe UI", 10, "bold"), bg="#0f172a", fg="#ffffff", pady=10,
        ).pack(fill="x")

        tree = ttk.Treeview(win, columns=("user", "name", "role"), show="headings")
        tree.heading("user", text="Tên đăng nhập")
        tree.heading("name", text="Họ tên")
        tree.heading("role", text="Vai trò")
        tree.column("user", width=130, anchor="center")
        tree.column("name", width=240)
        tree.column("role", width=120, anchor="center")
        tree.pack(fill="both", expand=True, padx=14, pady=10)

        def reload_users():
            for r in tree.get_children():
                tree.delete(r)
            for u in self.user_manager.list_users():
                tree.insert("", "end", iid=u.username, values=(u.username, u.full_name, u.role.value.upper()))

        reload_users()

        bar = tk.Frame(win, bg="#f8fafc", padx=14, pady=8)
        bar.pack(fill="x")

        def them_user():
            u = simpledialog.askstring("Thêm tài khoản", "Tên đăng nhập mới:", parent=win)
            if not u:
                return
            p = simpledialog.askstring("Thêm tài khoản", f"Mật khẩu cho '{u}':", show="•", parent=win)
            if not p:
                return
            fn = simpledialog.askstring("Thêm tài khoản", "Họ và tên:", parent=win) or u
            is_adm = messagebox.askyesno(
                "Chọn vai trò", "Cấp quyền ADMIN cho tài khoản này?\n(Yes = Admin, No = Staff)", parent=win
            )
            try:
                self.user_manager.create_user(u.strip(), p, Role.ADMIN if is_adm else Role.STAFF, fn.strip())
                reload_users()
                messagebox.showinfo("Thành công", f"Đã tạo tài khoản '{u.strip()}'!", parent=win)
            except Exception as ex:
                messagebox.showerror("Lỗi", str(ex), parent=win)

        def xoa_user():
            sel = tree.selection()
            if not sel:
                return
            uname = sel[0]
            if uname == self.username:
                messagebox.showwarning("Không thể xóa", "Không thể tự xóa tài khoản đang đăng nhập!", parent=win)
                return
            if messagebox.askyesno("Xác nhận xóa", f"Xóa tài khoản '{uname}'?", parent=win):
                try:
                    self.user_manager.delete_user(uname)
                    reload_users()
                except Exception as ex:
                    messagebox.showerror("Lỗi", str(ex), parent=win)

        tk.Button(
            bar, text="+ Thêm tài khoản", bg="#10b981", fg="#ffffff",
            font=("Segoe UI", 9, "bold"), bd=0, padx=14, pady=6, cursor="hand2", command=them_user,
        ).pack(side="left", padx=4)

        tk.Button(
            bar, text="Xóa tài khoản chọn", bg="#ef4444", fg="#ffffff",
            font=("Segoe UI", 9, "bold"), bd=0, padx=14, pady=6, cursor="hand2", command=xoa_user,
        ).pack(side="left", padx=4)

        tk.Button(
            bar, text="Đóng", bg="#64748b", fg="#ffffff",
            font=("Segoe UI", 9), bd=0, padx=14, pady=6, cursor="hand2", command=win.destroy,
        ).pack(side="right")

    def _dang_xuat(self):
        if messagebox.askyesno("Đăng xuất", f"Đăng xuất tài khoản '{self.username}' để chuyển người dùng khác?"):
            self.user_manager.logout()
            if callable(self.on_logout):
                self.on_logout()
            self.quit()
            self.destroy()


if __name__ == "__main__":
    app = MainView(username="admin", role="Admin")
    app.mainloop()
