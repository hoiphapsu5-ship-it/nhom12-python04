"""
Module: customer_view.py
Tab Quản lý Khách hàng & Hạng thành viên VIP (đồng bộ trực tiếp data/customers.json qua DuLieuC).
- 4 thẻ thống kê số lượng khách theo hạng: Standard (0%), Silver (-5%), Gold (-10%), Diamond (-15%).
- Tìm kiếm nhanh theo mã, họ tên hoặc SĐT.
- Form đăng ký khách hàng mới kiểm tra chuẩn Tên / SĐT / Email (Người B) và lưu ngay vào data/customers.json.
- Tự động cập nhật tổng chi tiêu & hạng VIP mỗi khi thanh toán hóa đơn ở tab Thực đơn & Gọi món.
"""
import os
import re
import sys
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from modules.quan_ly_khach_hang import Customer, CustomerType, VIPTier
from modules.views.du_lieu_c import DuLieuC


class CustomerView(tk.Frame):
    """Tab Khách hàng & Chính sách nâng hạng VIP tự động."""

    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self.du_lieu = DuLieuC()
        self._build_ui()
        self.lam_moi()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#ffffff", padx=20, pady=12, bd=1, relief="groove")
        header.pack(fill="x")

        tk.Label(
            header,
            text="QUẢN LÝ KHÁCH HÀNG & CHÍNH SÁCH ƯU ĐÃI VIP",
            font=("Segoe UI", 13, "bold"),
            bg="#ffffff",
            fg="#0f172a",
        ).pack(side="left")

        tk.Button(
            header, text="Tải lại", font=("Segoe UI", 9, "bold"),
            bg="#2563eb", fg="#ffffff", bd=0, padx=12, pady=5, cursor="hand2",
            command=self.lam_moi,
        ).pack(side="right")

        # 4 thẻ hạng thành viên
        cards_row = tk.Frame(self, bg="#f8fafc", padx=16, pady=12)
        cards_row.pack(fill="x")

        self.tier_labels = {}
        tier_specs = [
            (VIPTier.STANDARD, "STANDARD", "Giảm 0% • Dưới 5 triệu", "#64748b"),
            (VIPTier.SILVER, "SILVER", "Giảm 5% • Từ 5 triệu", "#475569"),
            (VIPTier.GOLD, "GOLD", "Giảm 10% • Từ 20 triệu", "#d97706"),
            (VIPTier.DIAMOND, "DIAMOND", "Giảm 15% • Từ 50 triệu", "#0284c7"),
        ]
        for idx, (tier, title, sub, color) in enumerate(tier_specs):
            card = tk.Frame(cards_row, bg=color, padx=14, pady=10)
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            tk.Label(card, text=title, font=("Segoe UI", 9, "bold"), bg=color, fg="#e2e8f0").pack(anchor="w")
            lbl_cnt = tk.Label(card, text="0 khách", font=("Segoe UI", 15, "bold"), bg=color, fg="#ffffff")
            lbl_cnt.pack(anchor="w", pady=(2, 2))
            tk.Label(card, text=sub, font=("Segoe UI", 8), bg=color, fg="#f1f5f9").pack(anchor="w")
            self.tier_labels[tier] = lbl_cnt
            cards_row.columnconfigure(idx, weight=1)

        # Thân chính: Trái = Bảng khách hàng | Phải = Form đăng ký khách mới
        body = tk.Frame(self, bg="#f8fafc", padx=16, pady=8)
        body.pack(fill="both", expand=True)

        left_card = tk.LabelFrame(
            body,
            text="Danh Sách Khách Hàng & Tích Lũy Chi Tiêu (data/customers.json)",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#0f172a",
            padx=12,
            pady=10,
        )
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 14))

        search_row = tk.Frame(left_card, bg="#ffffff")
        search_row.pack(fill="x", pady=(0, 8))
        tk.Label(search_row, text="Tìm khách (Mã / Tên / SĐT):", bg="#ffffff", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.ent_kw = tk.Entry(search_row, width=26, font=("Segoe UI", 9))
        self.ent_kw.pack(side="left", padx=8)
        self.ent_kw.bind("<KeyRelease>", lambda e: self._reload_table())

        table_wrap = tk.Frame(left_card, bg="#ffffff")
        table_wrap.pack(fill="both", expand=True)

        cols = ("ma", "ten", "sdt", "loai", "hang", "chitieu", "giamgia")
        self.tree = ttk.Treeview(table_wrap, columns=cols, show="headings")
        for c, t, w, anc in [
            ("ma", "Mã KH", 62, "center"),
            ("ten", "Họ và Tên", 165, "w"),
            ("sdt", "SĐT", 95, "center"),
            ("loai", "Loại khách", 82, "center"),
            ("hang", "Hạng VIP", 82, "center"),
            ("chitieu", "Tổng chi tiêu", 112, "e"),
            ("giamgia", "Ưu đãi", 62, "center"),
        ]:
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor=anc, stretch=(c == "ten"))

        sc = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sc.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")

        # Form thêm khách hàng mới
        right_card = tk.LabelFrame(
            body,
            text="Đăng Ký Khách Hàng Mới",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#0f172a",
            padx=14,
            pady=12,
            width=290,
        )
        right_card.pack(side="right", fill="y")
        right_card.pack_propagate(False)

        self.ent_name = self._tao_input(right_card, "Họ và tên khách hàng (*):")
        self.ent_phone = self._tao_input(right_card, "Số điện thoại (10 số, đầu 0) (*):")
        self.ent_email = self._tao_input(right_card, "Email (không bắt buộc):")

        tk.Label(right_card, text="Loại khách hàng:", bg="#ffffff", font=("Segoe UI", 9, "bold"), fg="#334155").pack(anchor="w", pady=(6, 2))
        self.cbo_type = ttk.Combobox(
            right_card, state="readonly",
            values=[ct.value for ct in CustomerType],
        )
        self.cbo_type.current(1)  # Vãng lai
        self.cbo_type.pack(fill="x", pady=(0, 8))

        self.ent_spend = self._tao_input(right_card, "Chi tiêu ban đầu (VNĐ):")
        self.ent_spend.insert(0, "0")

        tk.Button(
            right_card,
            text="+ THÊM KHÁCH HÀNG",
            font=("Segoe UI", 9, "bold"),
            bg="#10b981",
            fg="#ffffff",
            activebackground="#059669",
            activeforeground="#ffffff",
            bd=0,
            pady=9,
            cursor="hand2",
            command=self._them_khach_hang,
        ).pack(fill="x", pady=(12, 8))

        tk.Label(
            right_card,
            text="Mẹo: Khách mới đăng ký ở đây sẽ hiện ngay trong ô chọn Khách ở tab 'Thực Đơn & Gọi Món' và tự nâng hạng khi thanh toán!",
            font=("Segoe UI", 8, "italic"),
            bg="#f8fafc",
            fg="#475569",
            wraplength=250,
            justify="left",
            padx=8,
            pady=8,
        ).pack(fill="x", side="bottom")

    def _tao_input(self, parent, label_text):
        tk.Label(parent, text=label_text, bg="#ffffff", font=("Segoe UI", 9, "bold"), fg="#334155").pack(anchor="w", pady=(6, 2))
        ent = tk.Entry(parent, font=("Segoe UI", 9), bd=1, relief="solid")
        ent.pack(fill="x", ipady=4)
        return ent

    def lam_moi(self):
        """Đọc lại data/customers.json mỗi lần chuyển tab."""
        self.du_lieu.tai_lai()
        counts = {t: 0 for t in VIPTier}
        for c in self.du_lieu.customers:
            counts[c.vip_tier] = counts.get(c.vip_tier, 0) + 1
        for tier, lbl in self.tier_labels.items():
            lbl.config(text=f"{counts[tier]} khách")
        self._reload_table()

    def _reload_table(self):
        for r in self.tree.get_children():
            self.tree.delete(r)

        kw = self.ent_kw.get().strip().lower()
        ds = sorted(self.du_lieu.customers, key=lambda c: c.total_spent, reverse=True)
        for c in ds:
            if kw and kw not in c.name.lower() and kw not in c.phone.lower() and kw not in c.customer_id.lower():
                continue
            self.tree.insert(
                "", "end",
                values=(
                    c.customer_id,
                    c.name,
                    c.phone,
                    c.customer_type.value,
                    c.vip_tier.value,
                    f"{c.total_spent:,.0f}đ",
                    f"-{int(c.get_discount() * 100)}%",
                ),
            )

    def _ma_khach_moi(self) -> str:
        so = [int(m.group(1)) for c in self.du_lieu.customers if (m := re.fullmatch(r"KH(\d+)", c.customer_id))]
        return f"KH{(max(so) if so else len(self.du_lieu.customers)) + 1:02d}"

    def _them_khach_hang(self):
        ten = self.ent_name.get().strip()
        sdt = self.ent_phone.get().strip()
        email = self.ent_email.get().strip()
        loai_str = self.cbo_type.get()

        try:
            chi_tieu = float(self.ent_spend.get().strip() or "0")
            if chi_tieu < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi dữ liệu", "Chi tiêu ban đầu phải là số không âm!")
            return

        if any(c.phone == sdt for c in self.du_lieu.customers):
            messagebox.showwarning("Trùng SĐT", f"Số điện thoại {sdt} đã được đăng ký trước đó!")
            return

        new_id = self._ma_khach_moi()
        try:
            kh = Customer(new_id, ten, sdt, email, CustomerType(loai_str), chi_tieu)
        except ValueError as err:
            messagebox.showerror("Thông tin không hợp lệ", str(err))
            return

        self.du_lieu.customers.append(kh)
        self.du_lieu.luu_khach_hang()

        self.ent_name.delete(0, tk.END)
        self.ent_phone.delete(0, tk.END)
        self.ent_email.delete(0, tk.END)
        self.ent_spend.delete(0, tk.END)
        self.ent_spend.insert(0, "0")

        self.lam_moi()
        messagebox.showinfo(
            "Đăng ký thành công",
            f"Đã thêm khách hàng: {kh.name} ({kh.customer_id})\n"
            f"Hạng thành viên: {kh.vip_tier.value} (Giảm {int(kh.get_discount() * 100)}%)",
        )


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Quản lý Khách hàng VIP - Nhóm 12")
    root.geometry("1040x620")
    CustomerView(root).pack(fill="both", expand=True)
    root.mainloop()
