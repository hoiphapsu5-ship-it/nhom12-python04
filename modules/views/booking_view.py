"""
Module: booking_view.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B) — Nâng cấp đồng bộ toàn hệ thống.
- Đọc trực tiếp danh sách bàn thật từ data/tables.json & data/rooms.json (kể cả bàn mới thêm).
- Hiển thị rõ trạng thái từng bàn ngay trên hộp chọn ([TRỐNG], [ĐÃ ĐẶT], [ĐANG PHỤC VỤ]...)
  kèm ô tick "Chỉ hiện bàn còn trống".
- Tự động chặn đặt trùng bàn đang có khách/bảo trì và chặn nhập số khách vượt quá sức chứa bàn.
- Đặt bàn / Chuyển bàn / Hủy đặt tự động đồng bộ trạng thái sang data/tables.json ngay lập tức.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from modules.database import DatabaseManager
from modules.dat_ban import load_reservations_from_json, save_reservation_to_json
from modules.quan_ly_ban_phong import RoomType, TableStatus
from modules.quan_ly_khach_hang import validate_name, validate_phone

STATUS_ICON = {
    TableStatus.TRONG: "🟢",
    TableStatus.DA_DAT: "🟠",
    TableStatus.DA_DAT_COC: "🔵",
    TableStatus.DANG_PHUC_VU: "🔴",
    TableStatus.BAO_TRI: "⚪",
}

BOOKING_TO_TABLE_STATUS = {
    "Chờ xác nhận": TableStatus.DA_DAT,
    "Đã xác nhận": TableStatus.DA_DAT,
    "Đã đặt": TableStatus.DA_DAT,
    "Đã đặt cọc": TableStatus.DA_DAT_COC,
    "Đang phục vụ": TableStatus.DANG_PHUC_VU,
}


class BookingView(tk.Frame):
    """Giao diện Quản lý Đặt bàn đồng bộ 100% với Sơ đồ bàn & Thực đơn."""

    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self.db = DatabaseManager("data")
        self.tables = []          # Danh sách đối tượng Table thật từ data/tables.json
        self.filtered_tables = [] # Danh sách bàn khớp bộ lọc hiện tại

        self._build_ui()
        self.lam_moi()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#ffffff", padx=20, pady=12, bd=1, relief="groove")
        header.pack(fill="x")

        tk.Label(
            header,
            text="QUẢN LÝ ĐẶT BÀN & CHUYỂN BÀN (ĐỒNG BỘ SƠ ĐỒ BÀN THẬT)",
            font=("Segoe UI", 13, "bold"),
            bg="#ffffff",
            fg="#0f172a",
        ).pack(side="left")

        self.lbl_avail_badge = tk.Label(
            header,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg="#dcfce7",
            fg="#166534",
            padx=10,
            pady=4,
        )
        self.lbl_avail_badge.pack(side="right", padx=(8, 0))

        tk.Button(
            header,
            text="Tải lại",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
            command=self.lam_moi,
        ).pack(side="right")

        body = tk.Frame(self, bg="#f8fafc", padx=18, pady=14)
        body.pack(fill="both", expand=True)

        # Cột Trái - Form Nhập liệu
        form_card = tk.LabelFrame(
            body,
            text="Thông Tin Đặt Bàn",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#0f172a",
            padx=14,
            pady=12,
            width=325,
        )
        form_card.pack(side="left", fill="y", padx=(0, 16))
        form_card.pack_propagate(False)

        # 1. Lọc loại phòng
        tk.Label(form_card, text="1. Lọc theo Loại Phòng", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_phong = ttk.Combobox(
            form_card,
            state="readonly",
            values=["Tất cả loại phòng"] + [f"{r.value}" for r in RoomType],
        )
        self.cbo_phong.current(0)
        self.cbo_phong.pack(fill="x", pady=(0, 6))
        self.cbo_phong.bind("<<ComboboxSelected>>", self._cap_nhat_danh_sach_ban)

        # Ô tick mặc định BẬT: chỉ hiện bàn còn TRỐNG (ẩn hết bàn đã đặt / đang phục vụ / bảo trì)
        self.var_chi_trong = tk.BooleanVar(value=True)
        tk.Checkbutton(
            form_card,
            text="Chỉ hiện bàn còn TRỐNG (ẩn bàn đã đặt / có khách)",
            variable=self.var_chi_trong,
            bg="#ffffff",
            fg="#166534",
            activebackground="#ffffff",
            font=("Segoe UI", 8, "bold"),
            command=self._cap_nhat_danh_sach_ban,
        ).pack(anchor="w", pady=(0, 6))

        # 2. Chọn Bàn Ăn (chỉ hiện bàn còn trống)
        tk.Label(form_card, text="2. Chọn Bàn Ăn (bàn còn trống)", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_ban = ttk.Combobox(form_card, state="readonly")
        self.cbo_ban.pack(fill="x", pady=(0, 8))

        # 3. SĐT Khách
        tk.Label(form_card, text="3. SĐT Khách Hàng (10 số, đầu 0)", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.txt_sdt = tk.Entry(form_card, font=("Segoe UI", 9), bd=1, relief="solid")
        self.txt_sdt.pack(fill="x", ipady=4, pady=(0, 8))

        # 4. Tên Khách
        tk.Label(form_card, text="4. Tên Khách Hàng", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.txt_tenkhach = tk.Entry(form_card, font=("Segoe UI", 9), bd=1, relief="solid")
        self.txt_tenkhach.pack(fill="x", ipady=4, pady=(0, 8))

        # 5. Số khách
        tk.Label(form_card, text="5. Số Khách (tự kiểm tra sức chứa bàn)", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.spn_sokhach = tk.Spinbox(form_card, from_=1, to=40, font=("Segoe UI", 9))
        self.spn_sokhach.pack(fill="x", ipady=2, pady=(0, 8))

        # 6. Trạng thái đặt
        tk.Label(form_card, text="6. Trạng Thái Đặt", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 2))
        self.cbo_trangthai = ttk.Combobox(
            form_card,
            state="readonly",
            values=["Đã đặt", "Đã đặt cọc", "Đang phục vụ", "Chờ xác nhận"],
        )
        self.cbo_trangthai.current(0)
        self.cbo_trangthai.pack(fill="x", pady=(0, 14))

        # Nút thao tác
        tk.Button(
            form_card, text="➕  ĐẶT BÀN MỚI", bg="#4f46e5", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._dat_ban
        ).pack(fill="x", ipady=6, pady=3)

        tk.Button(
            form_card, text="🔄  CHUYỂN BÀN", bg="#f59e0b", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._chuyen_ban
        ).pack(fill="x", ipady=6, pady=3)

        tk.Button(
            form_card, text="❌  HỦY ĐẶT BÀN", bg="#ef4444", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2", command=self._huy_ban
        ).pack(fill="x", ipady=6, pady=3)

        # Cột Phải - Bảng danh sách phiếu đặt bàn
        table_card = tk.LabelFrame(
            body, text="Danh Sách Phiếu Đặt Bàn (Hiển thị đủ trạng thái & sức chứa)",
            font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0f172a", padx=10, pady=10
        )
        table_card.pack(side="right", fill="both", expand=True)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#f1f5f9", foreground="#0f172a", font=("Segoe UI", 9, "bold"))

        cols = ("id", "phong", "ban", "khach", "sdt", "sokhach", "trang_thai")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings")
        for cid, title, w, anc in [
            ("id", "MÃ", 54, "center"),
            ("phong", "LOẠI PHÒNG", 86, "center"),
            ("ban", "BÀN / PHÒNG", 165, "w"),
            ("khach", "KHÁCH HÀNG", 140, "w"),
            ("sdt", "SĐT", 92, "center"),
            ("sokhach", "KHÁCH", 56, "center"),
            ("trang_thai", "TRẠNG THÁI", 108, "center"),
        ]:
            self.tree.heading(cid, text=title)
            self.tree.column(cid, width=w, anchor=anc, stretch=(cid in ("ban", "khach")))

        sc_y = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sc_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sc_y.pack(side="right", fill="y")

    # ------------------------------------------------------------------
    # NẠP & ĐỒNG BỘ DỮ LIỆU TỪ data/tables.json & data/datban.json
    # ------------------------------------------------------------------
    def lam_moi(self):
        """Đọc lại danh sách bàn thật từ data/tables.json và danh sách phiếu đặt."""
        areas = self.db.load_all_areas()
        rooms = self.db.load_all_rooms(areas)
        self.tables = sorted(self.db.load_all_tables(rooms).values(), key=lambda t: (t.room.room_id, t.table_id))

        trong = sum(1 for t in self.tables if t.status == TableStatus.TRONG)
        self.lbl_avail_badge.config(text=f"Còn trống: {trong}/{len(self.tables)} bàn")

        self._cap_nhat_danh_sach_ban()
        self._reload_treeview()

    def _dinh_dang_ban(self, t) -> str:
        if t.status == TableStatus.TRONG:
            return f"{t.name} - {t.room.name} ({t.seats} chỗ · Trống)"
        return f"[{t.status.value}] {t.name} - {t.room.name} ({t.seats} chỗ)"

    def _cap_nhat_danh_sach_ban(self, event=None):
        loai_chon = self.cbo_phong.get()
        chi_trong = self.var_chi_trong.get()

        # Lấy thêm tập mã bàn đang có phiếu đặt hoạt động trong datban.json
        ban_dang_dat = set()
        for r in load_reservations_from_json():
            if r.get("status") not in ("Đã hủy", "Hoàn thành"):
                tid = r.get("table_id")
                if isinstance(tid, list):
                    tid = tid[0] if tid else ""
                if tid:
                    ban_dang_dat.add(str(tid))

        ds = []
        for t in self.tables:
            if loai_chon != "Tất cả loại phòng" and t.room.room_type.value != loai_chon:
                continue
            if chi_trong and (t.status != TableStatus.TRONG or t.table_id in ban_dang_dat):
                continue
            ds.append(t)

        self.filtered_tables = ds
        labels = [self._dinh_dang_ban(t) for t in ds]
        self.cbo_ban["values"] = labels
        if labels:
            # Ưu tiên tự chọn bàn đầu tiên đang Trống cho tiện đặt
            idx_trong = next((i for i, t in enumerate(ds) if t.status == TableStatus.TRONG), 0)
            self.cbo_ban.current(idx_trong)
        else:
            self.cbo_ban.set("Không có bàn phù hợp bộ lọc")

    def _reload_treeview(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        danh_sach = load_reservations_from_json()
        for item in danh_sach:
            self.tree.insert(
                "",
                "end",
                values=(
                    item.get("reservation_id", ""),
                    item.get("room_type", "Thường"),
                    item.get("table_name", item.get("table_id", "")),
                    item.get("customer_name", ""),
                    item.get("phone", ""),
                    item.get("num_guests", 1),
                    item.get("status", "Chờ xác nhận"),
                ),
            )

    def _lay_ban_dang_chon(self):
        idx = self.cbo_ban.current()
        if 0 <= idx < len(self.filtered_tables):
            return self.filtered_tables[idx]
        return None

    def _dat_ban(self):
        try:
            ban = self._lay_ban_dang_chon()
            if ban is None:
                raise ValueError("Vui lòng chọn một bàn ăn hợp lệ!")

            # Chặn đặt bàn không còn trống
            if ban.status != TableStatus.TRONG:
                raise ValueError(
                    f"Bàn '{ban.name}' hiện đang ở trạng thái '{ban.status.value}', không thể đặt trùng!\n"
                    "Vui lòng chọn bàn có nhãn 🟢 [TRỐNG]."
                )

            phone = self.txt_sdt.get().strip()
            ten_khach = self.txt_tenkhach.get().strip()
            so_khach = int(self.spn_sokhach.get())
            trang_thai = self.cbo_trangthai.get()

            if so_khach <= 0:
                raise ValueError("Số khách phải lớn hơn 0!")
            if so_khach > ban.seats:
                raise ValueError(
                    f"Bàn '{ban.name}' chỉ có tối đa {ban.seats} chỗ ngồi (bạn đang nhập {so_khach} khách)!\n"
                    "Vui lòng chọn bàn lớn hơn hoặc tách bàn."
                )

            validate_phone(phone)
            if not validate_name(ten_khach):
                raise ValueError("Họ tên không hợp lệ! Chỉ được chứa chữ cái và khoảng trắng.")

            danh_sach = load_reservations_from_json()
            new_id = f"R{len(danh_sach) + 1:03d}"

            new_booking = {
                "reservation_id": new_id,
                "table_id": ban.table_id,
                "table_name": f"{ban.name} - {ban.room.name}",
                "room_type": ban.room.room_type.value,
                "customer_name": ten_khach,
                "phone": phone,
                "num_guests": so_khach,
                "status": trang_thai,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            save_reservation_to_json(new_booking)

            # Đồng bộ ngay trạng thái bàn vào data/tables.json
            ban.status = BOOKING_TO_TABLE_STATUS.get(trang_thai, TableStatus.DA_DAT)
            self.db.save_table(ban)

            self.txt_sdt.delete(0, "end")
            self.txt_tenkhach.delete(0, "end")
            self.lam_moi()

            messagebox.showinfo(
                "Đặt bàn thành công",
                f"Đã tạo phiếu {new_id} cho khách '{ten_khach}' tại bàn {ban.name} ({ban.room.name})\n"
                f"Trạng thái bàn đã tự động chuyển sang '{ban.status.value}'!",
            )
        except Exception as e:
            messagebox.showerror("Không thể đặt bàn", str(e))

    def _chuyen_ban(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn 1 phiếu đặt trong bảng để chuyển bàn!")
            return

        ban_moi = self._lay_ban_dang_chon()
        if ban_moi is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn bàn đích muốn chuyển sang!")
            return
        if ban_moi.status != TableStatus.TRONG:
            messagebox.showerror(
                "Bàn đích không trống",
                f"Bàn '{ban_moi.name}' đang '{ban_moi.status.value}', không thể chuyển khách sang bàn này!",
            )
            return

        res_id = self.tree.item(selected)["values"][0]
        danh_sach = load_reservations_from_json()
        for item in danh_sach:
            if item.get("reservation_id") == res_id:
                if item.get("status") in ("Đã hủy", "Hoàn thành"):
                    messagebox.showwarning("Không thể chuyển", f"Phiếu {res_id} đã {item.get('status')}!")
                    return

                so_khach = int(item.get("num_guests", 1))
                if so_khach > ban_moi.seats:
                    messagebox.showerror(
                        "Vượt sức chứa",
                        f"Phiếu {res_id} có {so_khach} khách nhưng bàn '{ban_moi.name}' chỉ có {ban_moi.seats} chỗ!",
                    )
                    return

                old_tid = item.get("table_id")
                old_table = next((t for t in self.tables if t.table_id == old_tid), None)
                if old_table is not None:
                    old_table.status = TableStatus.TRONG
                    self.db.save_table(old_table)

                item["table_id"] = ban_moi.table_id
                item["table_name"] = f"{ban_moi.name} - {ban_moi.room.name}"
                item["room_type"] = ban_moi.room.room_type.value
                save_reservation_to_json(item)

                ban_moi.status = BOOKING_TO_TABLE_STATUS.get(item.get("status", "Đã đặt"), TableStatus.DA_DAT)
                self.db.save_table(ban_moi)
                break

        self.lam_moi()
        messagebox.showinfo("Chuyển bàn thành công", f"Đã chuyển phiếu {res_id} sang bàn {ban_moi.name} ({ban_moi.room.name})!")

    def _huy_ban(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn 1 phiếu đặt trong bảng để hủy!")
            return

        res_id = self.tree.item(selected)["values"][0]
        if messagebox.askyesno("Xác nhận hủy", f"Bạn có chắc chắn muốn hủy phiếu đặt {res_id}?"):
            danh_sach = load_reservations_from_json()
            for item in danh_sach:
                if item.get("reservation_id") == res_id:
                    old_tid = item.get("table_id")
                    item["status"] = "Đã hủy"
                    save_reservation_to_json(item)

                    old_table = next((t for t in self.tables if t.table_id == old_tid), None)
                    if old_table is not None:
                        old_table.status = TableStatus.TRONG
                        self.db.save_table(old_table)
                    break

            self.lam_moi()
            messagebox.showinfo("Thông báo", f"Đã hủy phiếu đặt {res_id} và trả bàn về trạng thái Trống!")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Đặt bàn đồng bộ - Nhóm 12")
    root.geometry("1120x660")
    app = BookingView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
