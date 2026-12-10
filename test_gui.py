"""
Giao diện hoàn chỉnh minh họa toàn bộ chức năng Nhiệm vụ A (Người A - Nhóm 12):
- Đăng nhập & Phân quyền 2 cấp (Admin / Staff), SHA-256 + salt, đổi mật khẩu, CRUD tài khoản
- Quản lý Khu vực, 5 loại Phòng (5 mức phụ thu + tiện nghi), Bàn (5 trạng thái)
- Tìm kiếm & lọc bàn đa điều kiện (từ khóa, loại phòng, trạng thái)
- Custom Widget TableWidget kéo thả cập nhật tọa độ (x, y) & click xem chi tiết
- Lưu đồng bộ dữ liệu ra 4 tệp JSON trong thư mục data/
"""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from modules.database import DatabaseManager
from modules.nguoi_dung import Role, UserManager
from modules.quan_ly_ban_phong import (
    Area,
    BanPhongManager,
    Room,
    RoomType,
    Table,
    TableStatus,
)
from modules.table_widget import STATUS_COLORS, TableWidget


class UngDungNhiemVuA(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hệ thống Quản lý Nhà hàng — Bản Hoàn Chỉnh Nhiệm Vụ A (Nhóm 12)")
        self.geometry("1120x680")
        self.configure(bg="#f1f5f9")

        self.user_mgr = UserManager()
        self.user_mgr.login("admin", "admin123")  # Mặc định đăng nhập Admin để demo nhanh

        self.bp_mgr = self._khoi_tao_du_lieu_mau()
        self.selected_table = None

        self._xay_dung_giao_dien()
        self._nap_so_do(list(self.bp_mgr.tables.values()))
        self._cap_nhat_thanh_tai_khoan()

    def _khoi_tao_du_lieu_mau(self) -> BanPhongManager:
        mgr = BanPhongManager()
        mgr.add_area(Area("A1", "Tầng 1 - Sảnh chính"))
        mgr.add_area(Area("A2", "Tầng 2 - Khu VIP & Hội nghị"))
        mgr.add_area(Area("A3", "Khu ngoài trời"))

        r_vip = mgr.add_room(
            Room("P01", "Phòng VIP Hoàng Gia", RoomType.VIP, 12, ["Máy lạnh", "Karaoke", "TV 65\""]),
            area_id="A2",
        )
        r_hn = mgr.add_room(
            Room("P02", "Phòng Hội Nghị", RoomType.HOI_NGHI, 30, ["Máy chiếu", "Micro", "Loa"]),
            area_id="A2",
        )
        r_gd = mgr.add_room(
            Room("P03", "Phòng Gia Đình", RoomType.GIA_DINH, 16, ["Ghế trẻ em", "Máy lạnh"]),
            area_id="A1",
        )
        r_sv = mgr.add_room(
            Room("P04", "Khu Sân Vườn", RoomType.SAN_VUON, 20, ["Không gian mở", "Quạt phun sương"]),
            area_id="A3",
        )
        r_th = mgr.add_room(
            Room("P05", "Sảnh Thường", RoomType.THUONG, 24, ["Máy lạnh"]),
            area_id="A1",
        )

        ds_ban = [
            ("B01", r_vip, "VIP-1", 6, 40, 40, TableStatus.TRONG),
            ("B02", r_vip, "VIP-2", 6, 150, 40, TableStatus.DA_DAT_COC),
            ("B03", r_hn, "HN-1", 10, 280, 40, TableStatus.DA_DAT),
            ("B04", r_hn, "HN-2", 10, 390, 40, TableStatus.TRONG),
            ("B05", r_gd, "GD-1", 6, 40, 150, TableStatus.DANG_PHUC_VU),
            ("B06", r_gd, "GD-2", 6, 150, 150, TableStatus.TRONG),
            ("B07", r_sv, "SV-1", 4, 280, 150, TableStatus.TRONG),
            ("B08", r_sv, "SV-2", 4, 390, 150, TableStatus.BAO_TRI),
            ("B09", r_th, "T-1", 4, 40, 260, TableStatus.DANG_PHUC_VU),
            ("B10", r_th, "T-2", 4, 150, 260, TableStatus.TRONG),
            ("B11", r_th, "T-3", 4, 280, 260, TableStatus.DA_DAT),
            ("B12", r_th, "T-4", 6, 390, 260, TableStatus.TRONG),
        ]
        for ma, phong, ten, cho, x, y, tt in ds_ban:
            t = Table(ma, phong, ten, cho, x, y)
            t.status = tt
            mgr.add_table(t)
        return mgr

    def _xay_dung_giao_dien(self):
        # 1. Thanh tiêu đề & tài khoản phía trên
        topbar = tk.Frame(self, bg="#0f172a", padx=16, pady=10)
        topbar.pack(fill="x")

        tk.Label(
            topbar,
            text="QUẢN LÝ BÀN / PHÒNG & PHÂN QUYỀN — NHIỆM VỤ A",
            font=("Segoe UI", 13, "bold"),
            bg="#0f172a",
            fg="#ffffff",
        ).pack(side="left")

        right_bar = tk.Frame(topbar, bg="#0f172a")
        right_bar.pack(side="right")

        self.lbl_user = tk.Label(
            right_bar, text="", font=("Segoe UI", 9, "bold"), bg="#0f172a", fg="#fde047"
        )
        self.lbl_user.pack(side="left", padx=(0, 12))

        tk.Button(
            right_bar, text="Đổi tài khoản", bg="#334155", fg="white", bd=0,
            padx=10, pady=4, cursor="hand2", command=self._mo_dang_nhap
        ).pack(side="left", padx=3)

        tk.Button(
            right_bar, text="Đổi mật khẩu", bg="#334155", fg="white", bd=0,
            padx=10, pady=4, cursor="hand2", command=self._doi_mat_khau
        ).pack(side="left", padx=3)

        tk.Button(
            right_bar, text="Quản lý User (Admin)", bg="#4f46e5", fg="white", bd=0,
            padx=10, pady=4, cursor="hand2", command=self._mo_quan_ly_user
        ).pack(side="left", padx=3)

        tk.Button(
            right_bar, text="Lưu JSON", bg="#16a34a", fg="white", bd=0,
            padx=10, pady=4, cursor="hand2", command=self._luu_json
        ).pack(side="left", padx=3)

        # 2. Thanh tìm kiếm & lọc bàn
        filter_bar = tk.Frame(self, bg="#ffffff", padx=16, pady=8, bd=1, relief="groove")
        filter_bar.pack(fill="x")

        tk.Label(filter_bar, text="Từ khóa:", bg="#ffffff", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.ent_kw = tk.Entry(filter_bar, width=18, font=("Segoe UI", 9))
        self.ent_kw.pack(side="left", padx=(4, 12))

        tk.Label(filter_bar, text="Loại phòng:", bg="#ffffff", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.cbo_loai = ttk.Combobox(
            filter_bar, width=14, state="readonly",
            values=["Tất cả"] + [r.value for r in RoomType],
        )
        self.cbo_loai.current(0)
        self.cbo_loai.pack(side="left", padx=(4, 12))

        tk.Label(filter_bar, text="Trạng thái:", bg="#ffffff", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.cbo_tt = ttk.Combobox(
            filter_bar, width=14, state="readonly",
            values=["Tất cả"] + [s.value for s in TableStatus],
        )
        self.cbo_tt.current(0)
        self.cbo_tt.pack(side="left", padx=(4, 12))

        tk.Button(
            filter_bar, text="Tìm / Lọc", bg="#2563eb", fg="white", bd=0,
            padx=12, pady=4, cursor="hand2", command=self._loc_ban
        ).pack(side="left", padx=3)

        tk.Button(
            filter_bar, text="Hiện tất cả", bg="#64748b", fg="white", bd=0,
            padx=10, pady=4, cursor="hand2", command=self._hien_tat_ca
        ).pack(side="left", padx=3)

        tk.Button(
            filter_bar, text="+ Thêm bàn mới", bg="#0d9488", fg="white", bd=0,
            padx=10, pady=4, cursor="hand2", command=self._them_ban_moi
        ).pack(side="right")

        # 3. Phần nội dung chính: Trái = Sơ đồ TableWidget | Phải = Chi tiết & Điều khiển
        body = tk.Frame(self, bg="#f1f5f9", padx=14, pady=12)
        body.pack(fill="both", expand=True)

        left_frame = tk.LabelFrame(
            body,
            text="Sơ đồ bàn trực quan (Giữ chuột trái KÉO THẢ để sắp xếp — CLICK để xem chi tiết)",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            padx=10,
            pady=8,
        )
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 12))

        # Chú thích màu 5 trạng thái + VIP
        legend = tk.Frame(left_frame, bg="#ffffff")
        legend.pack(fill="x", pady=(0, 6))
        self._them_chu_thich(legend, "#FFD700", "★ VIP (Trống)")
        for st, color in STATUS_COLORS.items():
            self._them_chu_thich(legend, color, st.value)

        self.canvas = TableWidget(
            left_frame,
            on_table_select=self._chon_ban,
            bg="#f8fafc",
            highlightthickness=1,
            highlightbackground="#cbd5e1",
        )
        self.canvas.pack(fill="both", expand=True)

        # Khung chi tiết bên phải
        right_frame = tk.LabelFrame(
            body,
            text="Chi tiết & Thao tác nhanh",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            width=330,
            padx=14,
            pady=12,
        )
        right_frame.pack(side="right", fill="y")
        right_frame.pack_propagate(False)

        self.lbl_detail = tk.Label(
            right_frame,
            text="Hãy click vào một bàn trên sơ đồ\nđể xem thông tin chi tiết.",
            justify="left",
            anchor="nw",
            font=("Segoe UI", 10),
            bg="#f8fafc",
            fg="#0f172a",
            padx=10,
            pady=10,
            bd=1,
            relief="solid",
            height=11,
        )
        self.lbl_detail.pack(fill="x", pady=(0, 12))

        tk.Label(right_frame, text="Đổi trạng thái bàn:", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w")
        self.cbo_doi_tt = ttk.Combobox(
            right_frame, state="readonly", values=[s.value for s in TableStatus]
        )
        self.cbo_doi_tt.current(0)
        self.cbo_doi_tt.pack(fill="x", pady=(3, 6))

        tk.Button(
            right_frame, text="Cập nhật trạng thái", bg="#f59e0b", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
            command=self._cap_nhat_trang_thai
        ).pack(fill="x", pady=(0, 12))

        tk.Label(right_frame, text="Tính thử phụ thu trên hóa đơn (VNĐ):", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w")
        self.ent_bill = tk.Entry(right_frame, font=("Segoe UI", 9))
        self.ent_bill.insert(0, "1000000")
        self.ent_bill.pack(fill="x", pady=(3, 6))

        tk.Button(
            right_frame, text="Tính phụ thu phòng", bg="#2563eb", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
            command=self._tinh_phu_thu
        ).pack(fill="x", pady=(0, 12))

        tk.Button(
            right_frame, text="Xóa bàn đang chọn", bg="#ef4444", fg="white",
            font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
            command=self._xoa_ban
        ).pack(fill="x")

    def _them_chu_thich(self, parent, color, text):
        tk.Frame(parent, bg=color, width=14, height=14, bd=1, relief="solid").pack(side="left", padx=(8, 3))
        tk.Label(parent, text=text, font=("Segoe UI", 8), bg="#ffffff").pack(side="left")

    def _cap_nhat_thanh_tai_khoan(self):
        u = self.user_mgr.current_user
        if u:
            self.lbl_user.config(text=f"Tài khoản: {u.username} ({u.role.value.upper()})")
        else:
            self.lbl_user.config(text="Chưa đăng nhập")

    def _nap_so_do(self, tables):
        self.canvas.delete("all")
        self.canvas.tables.clear()
        self.canvas._table_map.clear()
        self.canvas._item_ids.clear()
        for t in tables:
            self.canvas.add_table(t)

    def _chon_ban(self, table: Table):
        self.selected_table = table
        room = table.room
        area_name = room.area.name if room.area else "Chưa gán"
        amenities = ", ".join(room.amenities) if room.amenities else "Cơ bản"
        surcharge_pct = int(room.surcharge_rate * 100)
        info = (
            f"Mã bàn:     {table.table_id}\n"
            f"Tên bàn:    {table.name}\n"
            f"Khu vực:    {area_name}\n"
            f"Phòng:      {room.name}\n"
            f"Loại phòng: {room.get_room_type()} (Phụ thu {surcharge_pct}%)\n"
            f"Tiện nghi:  {amenities}\n"
            f"Số chỗ:     {table.seats} chỗ\n"
            f"Trạng thái: {table.status.value}\n"
            f"Tọa độ:     {table.position}"
        )
        self.lbl_detail.config(text=info)
        self.cbo_doi_tt.set(table.status.value)

    def _cap_nhat_trang_thai(self):
        if not self.selected_table:
            messagebox.showwarning("Thông báo", "Hãy click chọn một bàn trên sơ đồ trước!")
            return
        new_status = TableStatus(self.cbo_doi_tt.get())
        self.bp_mgr.change_table_status(self.selected_table.table_id, new_status)
        self.canvas.refresh_table(self.selected_table)
        self._chon_ban(self.selected_table)

    def _tinh_phu_thu(self):
        if not self.selected_table:
            messagebox.showwarning("Thông báo", "Hãy click chọn một bàn trên sơ đồ trước!")
            return
        try:
            bill = float(self.ent_bill.get().replace(",", "").strip())
            surcharge = self.selected_table.room.get_surcharge(bill)
            pct = int(self.selected_table.room.surcharge_rate * 100)
            messagebox.showinfo(
                "Kết quả tính phụ thu",
                f"Phòng: {self.selected_table.room.name} ({self.selected_table.room.get_room_type()})\n"
                f"Tỷ lệ phụ thu: {pct}%\n"
                f"Hóa đơn: {bill:,.0f} đ\n"
                f"Tiền phụ thu: {surcharge:,.0f} đ\n"
                f"Tổng sau phụ thu: {bill + surcharge:,.0f} đ",
            )
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số tiền hợp lệ!")

    def _loc_ban(self):
        kw = self.ent_kw.get().strip()
        loai_str = self.cbo_loai.get()
        tt_str = self.cbo_tt.get()
        room_type = None if loai_str == "Tất cả" else RoomType(loai_str)
        status = None if tt_str == "Tất cả" else TableStatus(tt_str)
        kq = self.bp_mgr.search_tables(keyword=kw, room_type=room_type, status=status)
        self._nap_so_do(kq)

    def _hien_tat_ca(self):
        self.ent_kw.delete(0, "end")
        self.cbo_loai.current(0)
        self.cbo_tt.current(0)
        self._nap_so_do(list(self.bp_mgr.tables.values()))

    def _them_ban_moi(self):
        ten = simpledialog.askstring("Thêm bàn mới", "Nhập tên bàn mới (VD: VIP-3):", parent=self)
        if not ten or not ten.strip():
            return
        so_cho = simpledialog.askinteger("Thêm bàn mới", "Số chỗ ngồi:", initialvalue=4, minvalue=1, maxvalue=30, parent=self)
        if not so_cho:
            return
        ma = f"B{len(self.bp_mgr.tables) + 1:02d}"
        while ma in self.bp_mgr.tables:
            ma += "N"
        phong = self.selected_table.room if self.selected_table else list(self.bp_mgr.rooms.values())[0]
        ban_moi = Table(ma, phong, ten.strip(), so_cho, 40, 360)
        self.bp_mgr.add_table(ban_moi)
        self.canvas.add_table(ban_moi)
        self._chon_ban(ban_moi)
        messagebox.showinfo("Thành công", f"Đã thêm bàn {ten} vào {phong.name}!")

    def _xoa_ban(self):
        if not self.selected_table:
            messagebox.showwarning("Thông báo", "Hãy click chọn một bàn để xóa!")
            return
        ten = self.selected_table.name
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa bàn {ten}?"):
            self.bp_mgr.delete_table(self.selected_table.table_id)
            self.selected_table = None
            self.lbl_detail.config(text="Đã xóa bàn. Hãy chọn bàn khác.")
            self._loc_ban()

    def _mo_dang_nhap(self):
        u = simpledialog.askstring("Đăng nhập", "Tên đăng nhập (admin / staff01):", initialvalue="staff01", parent=self)
        if not u:
            return
        p = simpledialog.askstring("Đăng nhập", "Mật khẩu (admin123 / staff123):", show="*", parent=self)
        if p is None:
            return
        user = self.user_mgr.login(u.strip(), p)
        if user is None:
            messagebox.showerror("Thất bại", "Sai tên đăng nhập hoặc mật khẩu (SHA-256 + salt)!")
            return
        self._cap_nhat_thanh_tai_khoan()
        messagebox.showinfo("Thành công", f"Đã chuyển sang tài khoản {user.username} ({user.role.value.upper()})!")

    def _doi_mat_khau(self):
        u = self.user_mgr.current_user
        if not u:
            return
        cu = simpledialog.askstring("Đổi mật khẩu", f"Nhập mật khẩu cũ của {u.username}:", show="*", parent=self)
        if cu is None:
            return
        moi = simpledialog.askstring("Đổi mật khẩu", "Nhập mật khẩu mới:", show="*", parent=self)
        if not moi:
            return
        if self.user_mgr.change_password(u.username, cu, moi):
            messagebox.showinfo("Thành công", "Đổi mật khẩu thành công (đã sinh salt mới và băm SHA-256)!")
        else:
            messagebox.showerror("Thất bại", "Mật khẩu cũ không đúng!")

    def _mo_quan_ly_user(self):
        try:
            users = self.user_mgr.list_users()
        except PermissionError as e:
            messagebox.showerror("Không đủ quyền (Phân quyền)", str(e))
            return

        win = tk.Toplevel(self)
        win.title("Quản lý Tài khoản (Chỉ dành cho Admin)")
        win.geometry("460x340")

        lb = tk.Listbox(win, font=("Consolas", 10))
        lb.pack(fill="both", expand=True, padx=12, pady=10)

        def nap_lai():
            lb.delete(0, "end")
            for u in self.user_mgr.list_users():
                lb.insert("end", f"{u.username:<12} | {u.role.value.upper():<6} | {u.full_name}")

        def them_user():
            uname = simpledialog.askstring("Tạo user", "Tên đăng nhập mới:", parent=win)
            if not uname:
                return
            pwd = simpledialog.askstring("Tạo user", "Mật khẩu:", show="*", parent=win)
            if not pwd:
                return
            fname = simpledialog.askstring("Tạo user", "Họ và tên:", parent=win) or ""
            try:
                self.user_mgr.create_user(uname.strip(), pwd, Role.STAFF, fname.strip())
                nap_lai()
            except ValueError as err:
                messagebox.showerror("Lỗi", str(err), parent=win)

        nap_lai()
        tk.Button(win, text="+ Tạo tài khoản Staff mới", bg="#4f46e5", fg="white", bd=0, pady=6, command=them_user).pack(fill="x", padx=12, pady=(0, 10))

    def _luu_json(self):
        db = DatabaseManager("data")
        for a in self.bp_mgr.areas.values():
            db.save_area(a)
        for r in self.bp_mgr.rooms.values():
            db.save_room(r)
        for t in self.bp_mgr.tables.values():
            db.save_table(t)
        for u in self.user_mgr.users.values():
            db.save_user(u)
        db.close()
        messagebox.showinfo("Đã lưu JSON", "Đã lưu toàn bộ khu vực, phòng, bàn (gồm tọa độ mới) và tài khoản vào data/*.json!")


if __name__ == "__main__":
    app = UngDungNhiemVuA()
    app.mainloop()
