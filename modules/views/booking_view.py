"""
Module: booking_view.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
Mô tả: Giao diện Đặt bàn chọn kết hợp 5 Loại phòng, Bàn ăn & Trạng thái đặt bàn.
"""

import os
import sys

# Tự động thêm thư mục gốc dự án vào sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import json
import re
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

from modules.quan_ly_khach_hang import validate_phone, validate_name
from modules.dat_ban import load_reservations_from_json, save_reservation_to_json

PATH_BAN = "data/ban.json"
PATH_DATBAN = "data/datban.json"

DEFAULT_TABLES = [
    {"table_id": "T01", "name": "Bàn 01", "seats": 4, "room_type": "Phòng thường", "surcharge_rate": 0.0},
    {"table_id": "T02", "name": "Bàn 02", "seats": 4, "room_type": "Phòng thường", "surcharge_rate": 0.0},
    {"table_id": "VIP01", "name": "Phòng VIP 1", "seats": 10, "room_type": "Phòng VIP", "surcharge_rate": 0.25},
    {"table_id": "HN01", "name": "Phòng Hội Nghị 1", "seats": 20, "room_type": "Phòng hội nghị", "surcharge_rate": 0.15},
    {"table_id": "GĐ01", "name": "Bàn Gia Đình 1", "seats": 6, "room_type": "Phòng gia đình", "surcharge_rate": 0.10},
    {"table_id": "SV01", "name": "Bàn Sân Vườn 1", "seats": 4, "room_type": "Phòng sân vườn", "surcharge_rate": 0.05}
]


class BookingView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self.all_tables = []
        self._load_tables_data()
        self._build_ui()
        self._reload_treeview()

    def _load_tables_data(self):
        if os.path.exists(PATH_BAN):
            try:
                with open(PATH_BAN, "r", encoding="utf-8") as f:
                    self.all_tables = json.load(f)
            except Exception:
                self.all_tables = DEFAULT_TABLES
        else:
            self.all_tables = DEFAULT_TABLES

    def _build_ui(self):
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(
            header,
            text="QUẢN LÝ ĐẶT BÀN & CHUYỂN BÀN",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#0f172a"
        ).pack(side="left")

        body = tk.Frame(self, bg="#f8fafc", padx=25, pady=20)
        body.pack(fill="both", expand=True)

        # Cột Trái - Form Nhập liệu
        form_card = tk.LabelFrame(
            body,
            text="Thông Tin Đặt Bàn",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#0f172a",
            padx=15,
            pady=15,
            highlightthickness=1,
            highlightbackground="#e2e8f0"
        )
        form_card.pack(side="left", fill="y", padx=(0, 20))

        # 1. Chọn Loại phòng
        tk.Label(form_card, text="1. Chọn Loại Phòng", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_phong = ttk.Combobox(
            form_card, width=24, state="readonly",
            values=[
                "Tất cả loại phòng",
                "Phòng thường (Phụ thu 0%)",
                "Phòng VIP (Phụ thu 25%)",
                "Phòng hội nghị (Phụ thu 15%)",
                "Phòng gia đình (Phụ thu 10%)",
                "Phòng sân vườn (Phụ thu 5%)"
            ]
        )
        self.cbo_phong.current(0)
        self.cbo_phong.pack(pady=(0, 8))
        self.cbo_phong.bind("<<ComboboxSelected>>", self._on_phong_changed)

        # 2. Chọn Bàn ăn
        tk.Label(form_card, text="2. Chọn Bàn Ăn", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_ban = ttk.Combobox(form_card, width=24, state="readonly")
        self.cbo_ban.pack(pady=(0, 8))
        self._on_phong_changed()

        # 3. SĐT Khách
        tk.Label(form_card, text="3. SĐT Khách Hàng", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.txt_sdt = tk.Entry(form_card, font=("Segoe UI", 9), width=26, bd=1, relief="solid")
        self.txt_sdt.pack(ipady=3, pady=(0, 8))

        # 4. Tên Khách
        tk.Label(form_card, text="4. Tên Khách Hàng", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.txt_tenkhach = tk.Entry(form_card, font=("Segoe UI", 9), width=26, bd=1, relief="solid")
        self.txt_tenkhach.pack(ipady=3, pady=(0, 8))

        # 5. Số khách
        tk.Label(form_card, text="5. Số Khách", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.spn_sokhach = tk.Spinbox(form_card, from_=1, to=30, width=25)
        self.spn_sokhach.pack(pady=(0, 8))

        # 6. THÊM MỚI: Chọn Trạng Thái Đặt Bàn
        tk.Label(form_card, text="6. Trạng Thái Đặt", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_trangthai = ttk.Combobox(
            form_card, width=24, state="readonly",
            values=["Chờ xác nhận", "Đã đặt cọc", "Đã xác nhận", "Đang phục vụ"]
        )
        self.cbo_trangthai.current(0)  # Mặc định là 'Chờ xác nhận'
        self.cbo_trangthai.pack(pady=(0, 15))

        # Nút bấm thao tác
        tk.Button(
            form_card, text="➕ ĐẶT BÀN MỚI", bg="#4f46e5", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._dat_ban
        ).pack(fill="x", ipady=5, pady=2)

        tk.Button(
            form_card, text="🔄 CHUYỂN BÀN", bg="#f59e0b", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._chuyen_ban
        ).pack(fill="x", ipady=5, pady=2)

        tk.Button(
            form_card, text="❌ HỦY ĐẶT BÀN", bg="#ef4444", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._huy_ban
        ).pack(fill="x", ipady=5, pady=2)

        # Cột Phải - Bảng Treeview
        table_card = tk.LabelFrame(
            body, text="Danh Sách Phiếu Đặt Bàn (Phòng & Bàn ăn)",
            font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0f172a", padx=10, pady=10
        )
        table_card.pack(side="right", fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", rowheight=28, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#f1f5f9", foreground="#0f172a", font=("Segoe UI", 9, "bold"))

        self.tree = ttk.Treeview(
            table_card,
            columns=("id", "phong", "ban", "khach", "sdt", "sokhach", "trang_thai"),
            show="headings"
        )
        self.tree.heading("id", text="MÃ ĐẶT")
        self.tree.heading("phong", text="LOẠI PHÒNG")
        self.tree.heading("ban", text="VỊ TRÍ BÀN")
        self.tree.heading("khach", text="KHÁCH HÀNG")
        self.tree.heading("sdt", text="SỐ ĐIỆN THOẠI")
        self.tree.heading("sokhach", text="SỐ KHÁCH")
        self.tree.heading("trang_thai", text="TRẠNG THÁI")

        self.tree.column("id", width=65, anchor="center")
        self.tree.column("phong", width=110)
        self.tree.column("ban", width=110)
        self.tree.column("khach", width=130)
        self.tree.column("sdt", width=100, anchor="center")
        self.tree.column("sokhach", width=65, anchor="center")
        self.tree.column("trang_thai", width=100, anchor="center")

        self.tree.pack(fill="both", expand=True)

    def _on_phong_changed(self, event=None):
        selected_phong = self.cbo_phong.get()
        filtered_tables = []
        for b in self.all_tables:
            room_type = b.get("room_type", "Phòng thường")
            if "Tất cả" in selected_phong or room_type in selected_phong:
                filtered_tables.append(f"{b['table_id']} - {b['name']} ({room_type})")

        self.cbo_ban["values"] = filtered_tables
        if filtered_tables:
            self.cbo_ban.current(0)
        else:
            self.cbo_ban.set("Không có bàn trong phòng này")

    def _reload_treeview(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        danh_sach = load_reservations_from_json()
        for item in danh_sach:
            self.tree.insert("", "end", values=(
                item.get("reservation_id", ""),
                item.get("room_type", "Phòng thường"),
                item.get("table_name", item.get("table_id", "")),
                item.get("customer_name", ""),
                item.get("phone", ""),
                item.get("num_guests", 1),
                item.get("status", "Chờ xác nhận")
            ))

    def _dat_ban(self):
        try:
            ban_str = self.cbo_ban.get().strip()
            phone = self.txt_sdt.get().strip()
            ten_khach = self.txt_tenkhach.get().strip()
            so_khach = int(self.spn_sokhach.get())
            trang_thai = self.cbo_trangthai.get()  # Lấy giá trị được chọn từ Combobox

            if not ban_str or "Không có bàn" in ban_str:
                raise ValueError("Vui lòng chọn một bàn ăn hợp lệ!")

            validate_phone(phone)
            if not validate_name(ten_khach):
                raise ValueError("Họ tên không hợp lệ! Chỉ được chứa chữ cái và khoảng trắng.")

            table_id = ban_str.split(" - ")[0]
            room_type = "Phòng thường"
            for b in self.all_tables:
                if b["table_id"] == table_id:
                    room_type = b.get("room_type", "Phòng thường")
                    break

            danh_sach = load_reservations_from_json()
            new_id = f"R{len(danh_sach) + 1:03d}"

            new_booking = {
                "reservation_id": new_id,
                "table_id": table_id,
                "table_name": ban_str.split(" (")[0],
                "room_type": room_type,
                "customer_name": ten_khach,
                "phone": phone,
                "num_guests": so_khach,
                "status": trang_thai,  # Ghi nhận trạng thái chọn từ giao diện
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            save_reservation_to_json(new_booking)
            self._reload_treeview()

            messagebox.showinfo("Thành công", f"Đã lưu phiếu {new_id} với trạng thái '{trang_thai}'!")
            self.txt_sdt.delete(0, "end")
            self.txt_tenkhach.delete(0, "end")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def _chuyen_ban(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn 1 phiếu đặt trong bảng để chuyển bàn!")
            return

        res_id = self.tree.item(selected)["values"][0]
        ban_moi_str = self.cbo_ban.get()

        table_id = ban_moi_str.split(" - ")[0]
        room_type = "Phòng thường"
        for b in self.all_tables:
            if b["table_id"] == table_id:
                room_type = b.get("room_type", "Phòng thường")
                break

        danh_sach = load_reservations_from_json()
        for item in danh_sach:
            if item["reservation_id"] == res_id:
                item["table_id"] = table_id
                item["table_name"] = ban_moi_str.split(" (")[0]
                item["room_type"] = room_type
                save_reservation_to_json(item)
                break

        self._reload_treeview()
        messagebox.showinfo("Thành công", f"Đã chuyển phiếu đặt {res_id} sang bàn {table_id} ({room_type})!")

    def _huy_ban(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn 1 phiếu đặt trong bảng để hủy!")
            return

        res_id = self.tree.item(selected)["values"][0]
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc chắn muốn hủy phiếu đặt {res_id}?"):
            danh_sach = load_reservations_from_json()
            for item in danh_sach:
                if item["reservation_id"] == res_id:
                    item["status"] = "Đã hủy"
                    save_reservation_to_json(item)
                    break

            self._reload_treeview()
            messagebox.showinfo("Thông báo", f"Đã hủy phiếu đặt {res_id} thành công!")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Đặt bàn theo 5 Loại Phòng & Bàn ăn")
    root.geometry("1100x680")
    app = BookingView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()