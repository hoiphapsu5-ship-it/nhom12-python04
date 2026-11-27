import tkinter as tk
from tkinter import messagebox

class LoginView(tk.Frame):
    """Màn hình Đăng nhập dạng Card thiết kế hiện đại"""
    def __init__(self, parent, on_login_success):
        super().__init__(parent, bg="#0f172a") # Nền tối Slate
        self.parent = parent
        self.on_login_success = on_login_success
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
        self.txt_pass.insert(0, "123456")

        # Remember me
        self.var_remember = tk.BooleanVar(value=True)
        tk.Checkbutton(card, text="Ghi nhớ đăng nhập", variable=self.var_remember, bg="#ffffff", fg="#64748b", activebackground="#ffffff", font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 20))

        # Submit Button
        btn_login = tk.Button(card, text="ĐĂNG NHẬP", font=("Segoe UI", 10, "bold"), bg="#4f46e5", fg="#ffffff", activebackground="#4338ca", activeforeground="#ffffff", bd=0, cursor="hand2", command=self._login)
        btn_login.pack(fill="x", ipady=8)

    def _login(self):
        u = self.txt_user.get().strip()
        p = self.txt_pass.get().strip()

        if not u or not p:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tên đăng nhập và mật khẩu!")
            return

        role = "Admin" if u == "admin" else "Nhân viên"
        messagebox.showinfo("Thành công", f"Đăng nhập thành công với vai trò: {role}")
        self.on_login_success(u, role, self.var_remember.get())

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("800x550")
    app = LoginView(root, lambda u, r, rem: print(u, r))
    app.pack(fill="both", expand=True)
    root.mainloop()