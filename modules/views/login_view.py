import os
import sys
import tkinter as tk
from tkinter import messagebox

# Đảm bảo import được các module từ thư mục gốc dự án
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from modules.nguoi_dung import Role, UserManager


class LoginView(tk.Frame):
    """Màn hình Đăng nhập dạng Card kết nối xác thực thật với UserManager (SHA-256 + salt)"""
    def __init__(self, parent, on_login_success, user_manager=None):
        super().__init__(parent, bg="#0f172a")  # Nền tối Slate
        self.parent = parent
        self.on_login_success = on_login_success
        self.user_manager = user_manager or UserManager()
        self._build_ui()

    def _build_ui(self):
        # Card chính giữa màn hình
        card = tk.Frame(self, bg="#ffffff", padx=40, pady=40, relief="flat")
        card.place(relx=0.5, rely=0.5, anchor="center")

        # Header Logo & Title
        tk.Label(card, text="🍽️ RESTO MANAGER", font=("Segoe UI", 18, "bold"), bg="#ffffff", fg="#4f46e5").pack(pady=(0, 5))
        tk.Label(card, text="Đăng nhập hệ thống quản lý đặt bàn", font=("Segoe UI", 10), bg="#ffffff", fg="#64748b").pack(pady=(0, 25))

        # Input Username
        tk.Label(card, text="Tên đăng nhập", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#0f172a").pack(anchor="w", pady=(0, 4))
        self.txt_user = tk.Entry(card, font=("Segoe UI", 10), width=30, bd=1, relief="solid", highlightbackground="#cbd5e1")
        self.txt_user.pack(ipady=6, pady=(0, 15))
        self.txt_user.insert(0, "admin")

        # Input Password
        tk.Label(card, text="Mật khẩu", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#0f172a").pack(anchor="w", pady=(0, 4))
        self.txt_pass = tk.Entry(card, font=("Segoe UI", 10), width=30, show="•", bd=1, relief="solid", highlightbackground="#cbd5e1")
        self.txt_pass.pack(ipady=6, pady=(0, 15))
        self.txt_pass.insert(0, "admin123")

        # Remember me
        self.var_remember = tk.BooleanVar(value=True)
        tk.Checkbutton(card, text="Ghi nhớ đăng nhập", variable=self.var_remember, bg="#ffffff", fg="#64748b", activebackground="#ffffff", font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 20))

        # Submit Button
        btn_login = tk.Button(card, text="ĐĂNG NHẬP", font=("Segoe UI", 10, "bold"), bg="#4f46e5", fg="#ffffff", activebackground="#4338ca", activeforeground="#ffffff", bd=0, cursor="hand2", command=self._login)
        btn_login.pack(fill="x", ipady=8)

        # Gợi ý tài khoản mẫu
        tk.Label(card, text="Mẫu: admin / admin123  |  staff01 / staff123", font=("Segoe UI", 8), bg="#ffffff", fg="#94a3b8").pack(pady=(12, 0))

    def _login(self):
        u = self.txt_user.get().strip()
        p = self.txt_pass.get().strip()

        if not u or not p:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tên đăng nhập và mật khẩu!")
            return

        user = self.user_manager.login(u, p)
        if user is None:
            messagebox.showerror("Đăng nhập thất bại", "Sai tên đăng nhập hoặc mật khẩu!")
            return

        role = "Admin" if user.role == Role.ADMIN else "Nhân viên"
        messagebox.showinfo("Thành công", f"Xin chào {user.full_name or user.username} ({role})!")
        self.on_login_success(user.username, role, self.var_remember.get())


if __name__ == "__main__":
    from modules.views.main_view import MainView

    root = tk.Tk()
    root.title("Đăng nhập - Hệ thống Quản lý Nhà hàng")
    root.geometry("800x550")

    def mo_he_thong(username, role, remember):
        root.destroy()
        main_app = MainView(username=username, role=role)
        main_app.mainloop()

    app = LoginView(root, mo_he_thong)
    app.pack(fill="both", expand=True)
    root.mainloop()