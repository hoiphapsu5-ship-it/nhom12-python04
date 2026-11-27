import tkinter as tk
from tkinter import ttk, messagebox

class BookingView(tk.Frame):
    """Giao diện Đặt bàn thiết kế 2 cột kèm Bảng Treeview hiện đại"""
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(header, text="QUẢN LÝ ĐẶT BÀN & CHUYỂN BÀN", font=("Segoe UI", 14, "bold"), bg="#ffffff", fg="#0f172a").pack(side="left")

        # Container chia 2 phần (Trái: Form nhập | Phải: Bảng dữ liệu)
        body = tk.Frame(self, bg="#f8fafc", padx=25, pady=20)
        body.pack(fill="both", expand=True)

        # Cột Trái - Form Nhập liệu
        form_card = tk.LabelFrame(body, text="Thông Tin Đặt Bàn", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0f172a", padx=15, pady=15, highlightthickness=1, highlightbackground="#e2e8f0")
        form_card.pack(side="left", fill="y", padx=(0, 15))

        tk.Label(form_card, text="Khu vực", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_khuvuc = ttk.Combobox(form_card, values=["Khu VIP", "Tầng 1", "Sân vườn"], width=22)
        self.cbo_khuvuc.pack(pady=(0, 10))

        tk.Label(form_card, text="Chọn Bàn", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_ban = ttk.Combobox(form_card, values=["Bàn 01", "Bàn 02", "Bàn 03"], width=22)
        self.cbo_ban.pack(pady=(0, 10))

        tk.Label(form_card, text="SĐT Khách Hàng", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.txt_sdt = tk.Entry(form_card, font=("Segoe UI", 9), width=24, bd=1, relief="solid")
        self.txt_sdt.pack(ipady=4, pady=(0, 10))

        tk.Label(form_card, text="Số Khách", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.spn_sokhach = tk.Spinbox(form_card, from_=1, to=20, width=23)
        self.spn_sokhach.pack(pady=(0, 20))

        # Nút bấm thao tác
        tk.Button(form_card, text="➕ ĐẶT BÀN MỚI", bg="#4f46e5", fg="white", font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._dat_ban).pack(fill="x", ipady=6, pady=3)
        tk.Button(form_card, text="🔄 CHUYỂN BÀN", bg="#f59e0b", fg="white", font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._chuyen_ban).pack(fill="x", ipady=6, pady=3)
        tk.Button(form_card, text="❌ HỦY ĐẶT BÀN", bg="#ef4444", fg="white", font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._huy_ban).pack(fill="x", ipady=6, pady=3)

        # Cột Phải - Bảng Treeview
        table_card = tk.LabelFrame(body, text="Danh Sách Phiếu Đặt Bàn", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0f172a", padx=10, pady=10, highlightthickness=1, highlightbackground="#e2e8f0")
        table_card.pack(side="right", fill="both", expand=True)

        # Custom ttk Style cho Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", rowheight=28, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#f1f5f9", foreground="#0f172a", font=("Segoe UI", 9, "bold"))

        self.tree = ttk.Treeview(table_card, columns=("id", "ban", "khach", "sdt", "trang_thai"), show="headings")
        self.tree.heading("id", text="MÃ ĐẶT")
        self.tree.heading("ban", text="VỊ TRÍ BÀN")
        self.tree.heading("khach", text="KHÁCH HÀNG")
        self.tree.heading("sdt", text="SỐ ĐIỆN THOẠI")
        self.tree.heading("trang_thai", text="TRẠNG THÁI")

        # Mockup data
        self.tree.insert("", "end", values=("R001", "Bàn VIP 01", "Nguyễn Văn Phát", "0912345678", "Đã Đặt Cọc"))
        self.tree.insert("", "end", values=("R002", "Bàn 02", "Trần Thị B", "0987654321", "Chờ Xác Nhận"))

        self.tree.pack(fill="both", expand=True)

    def _dat_ban(self):
        messagebox.showinfo("Thành công", "Đã ghi nhận thông tin đặt bàn mới.")

    def _chuyen_ban(self):
        messagebox.showinfo("Thông báo", "Đã thực hiện chuyển bàn.")

    def _huy_ban(self):
        if messagebox.askyesno("Xác nhận", "Bạn có muốn hủy phiếu đặt bàn này?"):
            messagebox.showinfo("Đã hủy", "Hủy phiếu đặt thành công.")

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("950x600")
    app = BookingView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()