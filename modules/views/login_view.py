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
        super().__init__(parent, bg="#0f172a")
        self.parent = parent
        self.on_login_success = on_login_success
        self.user_manager = user_manager or UserManager()
        self._build_ui()

    def _build_ui(self):
        card = tk.Frame(self, bg="#ffffff", padx=40, pady=40, relief="flat")
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="🍽️ RESTO MANAGER", font=("Segoe UI", 18, "bold"), bg="#ffffff", fg="#4f46e5").pack(pady=(0, 5))
        tk.Label(card, text="Đăng nhập hệ thống quản lý đặt bàn", font=("Segoe UI", 10), bg="#ffffff", fg="#64748b").pack(pady=(0, 25))

        tk.Label(card, text="Tên đăng nhập", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#0f172a").pack(anchor="w", pady=(0, 4))
        self.txt_user = tk.Entry(card, font=("Segoe UI", 10), width=30, bd=1, relief="solid", highlightbackground="#cbd5e1")
        self.txt_user.pack(ipady=6, pady=(0, 15))
        self.txt_user.insert(0, "admin")

        tk.Label(card, text="Mật khẩu", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#0f172a").pack(anchor="w", pady=(0, 4))
        self.txt_pass = tk.Entry(card, font=("Segoe UI", 10), width=30, show="•", bd=1, relief="solid", highlightbackground="#cbd5e1")
        self.txt_pass.pack(ipady=6, pady=(0, 15))
        self.txt_pass.insert(0, "admin123")
        self.txt_pass.bind("<Return>", lambda e: self._login())

        self.var_remember = tk.BooleanVar(value=True)
        tk.Checkbutton(
            card, text="Ghi nhớ đăng nhập", variable=self.var_remember,
            bg="#ffffff", fg="#64748b", activebackground="#ffffff", font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 20))

        btn_login = tk.Button(
            card, text="ĐĂNG NHẬP", font=("Segoe UI", 10, "bold"),
            bg="#4f46e5", fg="#ffffff", activebackground="#4338ca", activeforeground="#ffffff",
            bd=0, cursor="hand2", command=self._login,
        )
        btn_login.pack(fill="x", ipady=8)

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


def chay_ung_dung():
    """Vòng đời Đăng nhập -> MainView -> Đăng xuất (tách sạch mainloop, không lồng nhau)."""
    from modules.views.main_view import MainView

    user_mgr = UserManager()

    while True:
        ket_qua = {"username": None, "role": None}

        root = tk.Tk()
        root.title("Đăng nhập - RESTO MANAGER (Nhóm 12)")
        root.geometry("800x550")

        def mo_he_thong(username, role, remember):
            ket_qua["username"] = username
            ket_qua["role"] = role
            root.quit()
            root.destroy()

        app = LoginView(root, mo_he_thong, user_manager=user_mgr)
        app.pack(fill="both", expand=True)
        root.mainloop()

        if not ket_qua["username"]:
            break

        muon_dang_xuat = {"flag": False}

        def khi_dang_xuat():
            muon_dang_xuat["flag"] = True

        main_app = MainView(
            username=ket_qua["username"],
            role=ket_qua["role"],
            user_manager=user_mgr,
            on_logout=khi_dang_xuat,
        )
        main_app.mainloop()

        if not muon_dang_xuat["flag"]:
            break


if __name__ == "__main__":
    chay_ung_dung()
