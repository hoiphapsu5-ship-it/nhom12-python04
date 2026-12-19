"""
Module: table_map_view.py
Màn hình Sơ đồ bàn trực quan nâng cấp:
- Hiển thị phân khu rõ từng phòng (VIP, Hội nghị, Gia đình, Sảnh Thường) kèm thẻ bàn to dễ nhìn.
- Kéo thả tự do + nút Sắp xếp gọn + Lưu vị trí (JSON).
- Lọc nhanh theo từ khóa, loại phòng, trạng thái.
- Thêm bàn mới (+ lưu vào data/tables.json), Xóa bàn (Admin), Đổi trạng thái nhanh,
  và nhảy nhanh sang tab Thực đơn & Gọi món.
"""
import os
import re
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import tkinter as tk
from tkinter import messagebox, ttk

from modules.database import DatabaseManager
from modules.dat_ban import load_reservations_from_json
from modules.quan_ly_ban_phong import RoomType, Table, TableStatus
from modules.table_widget import STATUS_COLORS, TableWidget


STATUS_MAP = {
    "Trống": TableStatus.TRONG,
    "Đã đặt": TableStatus.DA_DAT,
    "Đã xác nhận": TableStatus.DA_DAT,
    "Chờ xác nhận": TableStatus.DA_DAT,
    "Đang phục vụ": TableStatus.DANG_PHUC_VU,
    "Đã đặt cọc": TableStatus.DA_DAT_COC,
    "Bảo trì": TableStatus.BAO_TRI,
}


class TableMapView(tk.Frame):
    """Màn hình Sơ đồ bàn phân khu trực quan + Thêm/Xóa bàn + Đổi trạng thái nhanh."""

    ZONE_LEFT_X = 192
    COL_STEP_X = 122
    ROW_HEIGHT = 80
    ROW_TOP_PAD = 14

    def __init__(self, parent, role="Admin", on_open_order=None):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self.role = role
        self.on_open_order = on_open_order
        self.db = DatabaseManager("data")
        self.areas = {}
        self.rooms = {}
        self.tables = []
        self.selected_table = None

        self._build_ui()
        self._load_tables()

    # ------------------------------------------------------------------
    # XÂY DỰNG GIAO DIỆN
    # ------------------------------------------------------------------
    def _build_ui(self):
        # 1. Header
        header = tk.Frame(self, bg="#ffffff", padx=18, pady=10, bd=1, relief="groove")
        header.pack(fill="x")

        tk.Label(
            header,
            text="SƠ ĐỒ BÀN ĂN TRỰC QUAN THEO PHÒNG (KÉO THẢ & QUẢN LÝ BÀN)",
            font=("Segoe UI", 12, "bold"),
            bg="#ffffff",
            fg="#0f172a",
        ).pack(side="left")

        btn_bar = tk.Frame(header, bg="#ffffff")
        btn_bar.pack(side="right")

        tk.Button(
            btn_bar, text="+ Thêm bàn mới", font=("Segoe UI", 9, "bold"),
            bg="#4f46e5", fg="#ffffff", bd=0, padx=10, pady=5, cursor="hand2",
            command=self._mo_them_ban,
        ).pack(side="left", padx=3)

        tk.Button(
            btn_bar, text="Sắp xếp gọn", font=("Segoe UI", 9, "bold"),
            bg="#0d9488", fg="#ffffff", bd=0, padx=10, pady=5, cursor="hand2",
            command=self._sap_xep_gon,
        ).pack(side="left", padx=3)

        tk.Button(
            btn_bar, text="Lưu vị trí (JSON)", font=("Segoe UI", 9, "bold"),
            bg="#16a34a", fg="#ffffff", bd=0, padx=10, pady=5, cursor="hand2",
            command=self._save_positions,
        ).pack(side="left", padx=3)

        tk.Button(
            btn_bar, text="Tải lại", font=("Segoe UI", 9, "bold"),
            bg="#2563eb", fg="#ffffff", bd=0, padx=10, pady=5, cursor="hand2",
            command=self.lam_moi,
        ).pack(side="left", padx=3)

        # 2. Thanh lọc nhanh
        filter_bar = tk.Frame(self, bg="#f1f5f9", padx=18, pady=7)
        filter_bar.pack(fill="x")

        tk.Label(filter_bar, text="Tìm:", bg="#f1f5f9", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.ent_kw = tk.Entry(filter_bar, width=15, font=("Segoe UI", 9))
        self.ent_kw.pack(side="left", padx=(4, 10))
        self.ent_kw.bind("<KeyRelease>", lambda e: self._render_map())

        tk.Label(filter_bar, text="Loại phòng:", bg="#f1f5f9", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.cbo_room = ttk.Combobox(
            filter_bar, width=11, state="readonly",
            values=["Tất cả"] + [r.value for r in RoomType],
        )
        self.cbo_room.current(0)
        self.cbo_room.pack(side="left", padx=(4, 10))
        self.cbo_room.bind("<<ComboboxSelected>>", lambda e: self._render_map())

        tk.Label(filter_bar, text="Trạng thái:", bg="#f1f5f9", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.cbo_status = ttk.Combobox(
            filter_bar, width=13, state="readonly",
            values=["Tất cả"] + [s.value for s in TableStatus],
        )
        self.cbo_status.current(0)
        self.cbo_status.pack(side="left", padx=(4, 8))
        self.cbo_status.bind("<<ComboboxSelected>>", lambda e: self._render_map())

        tk.Button(
            filter_bar, text="Hiện tất cả", font=("Segoe UI", 8, "bold"),
            bg="#64748b", fg="#ffffff", bd=0, padx=9, pady=4, cursor="hand2",
            command=self._reset_filter,
        ).pack(side="left")

        self.lbl_summary = tk.Label(
            filter_bar, text="", font=("Segoe UI", 9, "bold"),
            bg="#f1f5f9", fg="#1e3a8a",
        )
        self.lbl_summary.pack(side="right")

        # 3. Thanh chú thích màu
        legend = tk.Frame(self, bg="#ffffff", padx=18, pady=5)
        legend.pack(fill="x")
        tk.Label(
            legend,
            text="Kéo thả chuột trái để sắp xếp — Click vào bàn để xem chi tiết & đổi trạng thái  |",
            font=("Segoe UI", 8, "italic"), bg="#ffffff", fg="#64748b",
        ).pack(side="left", padx=(0, 6))
        self._add_legend(legend, "#facc15", "★ VIP (Trống)")
        for st, color in STATUS_COLORS.items():
            self._add_legend(legend, color, st.value)

        # 4. Phần thân: Trái = Canvas có thanh cuộn | Phải = Bảng chi tiết & thao tác
        body = tk.Frame(self, bg="#f8fafc", padx=14, pady=10)
        body.pack(fill="both", expand=True)

        canvas_wrap = tk.Frame(body, bg="#ffffff", bd=1, relief="solid")
        canvas_wrap.pack(side="left", fill="both", expand=True, padx=(0, 12))

        self.table_widget = TableWidget(
            canvas_wrap,
            on_table_select=self._on_select_table,
            bg="#ffffff",
            highlightthickness=0,
        )
        sc_y = ttk.Scrollbar(canvas_wrap, orient="vertical", command=self.table_widget.yview)
        sc_x = ttk.Scrollbar(canvas_wrap, orient="horizontal", command=self.table_widget.xview)
        self.table_widget.configure(yscrollcommand=sc_y.set, xscrollcommand=sc_x.set)

        sc_y.pack(side="right", fill="y")
        sc_x.pack(side="bottom", fill="x")
        self.table_widget.pack(side="left", fill="both", expand=True)

        # Khung chi tiết bên phải
        right_panel = tk.LabelFrame(
            body,
            text="Chi Tiết & Điều Khiển Bàn",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#0f172a",
            padx=12,
            pady=10,
            width=265,
        )
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)

        self.lbl_detail = tk.Label(
            right_panel,
            text="Click chọn một bàn trên sơ đồ\nđể xem chi tiết phòng, tiện nghi\nvà thực hiện thao tác nhanh.",
            font=("Segoe UI", 9),
            bg="#f8fafc",
            fg="#334155",
            justify="left",
            anchor="nw",
            padx=10,
            pady=10,
            relief="solid",
            bd=1,
        )
        self.lbl_detail.pack(fill="x", pady=(0, 10))

        tk.Label(
            right_panel, text="Đổi trạng thái bàn:",
            font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#0f172a",
        ).pack(anchor="w")

        self.cbo_change_st = ttk.Combobox(
            right_panel, state="readonly",
            values=[s.value for s in TableStatus],
        )
        self.cbo_change_st.current(0)
        self.cbo_change_st.pack(fill="x", pady=(4, 6))

        tk.Button(
            right_panel, text="Cập nhật trạng thái",
            font=("Segoe UI", 9, "bold"), bg="#f59e0b", fg="#ffffff",
            bd=0, pady=7, cursor="hand2",
            command=self._cap_nhat_trang_thai,
        ).pack(fill="x", pady=(0, 10))

        tk.Frame(right_panel, bg="#e2e8f0", height=1).pack(fill="x", pady=6)

        tk.Button(
            right_panel, text="🍽️  Gọi món cho bàn này →",
            font=("Segoe UI", 9, "bold"), bg="#4f46e5", fg="#ffffff",
            bd=0, pady=9, cursor="hand2",
            command=self._mo_goi_mon,
        ).pack(fill="x", pady=(4, 8))

        if self.role == "Admin":
            tk.Button(
                right_panel, text="🗑  Xóa bàn đang chọn (Admin)",
                font=("Segoe UI", 8, "bold"), bg="#ef4444", fg="#ffffff",
                bd=0, pady=6, cursor="hand2",
                command=self._xoa_ban,
            ).pack(fill="x", pady=(0, 6))

        tk.Label(
            right_panel,
            text="Lưu ý: Bàn mới thêm tại đây sẽ tự động xuất hiện ở cả tab 'Đặt Bàn' và 'Thực Đơn'.",
            font=("Segoe UI", 8, "italic"), bg="#ffffff", fg="#64748b",
            wraplength=235, justify="left",
        ).pack(side="bottom", fill="x")

    def _add_legend(self, parent, color, text):
        tk.Frame(parent, bg=color, width=13, height=13, bd=1, relief="solid").pack(side="left", padx=(8, 3))
        tk.Label(parent, text=text, font=("Segoe UI", 8), bg="#ffffff", fg="#334155").pack(side="left")

    # ------------------------------------------------------------------
    # NẠP DỮ LIỆU & VẼ SƠ ĐỒ PHÂN KHU
    # ------------------------------------------------------------------
    def lam_moi(self):
        """Gọi khi chuyển tab hoặc bấm Tải lại để luôn đồng bộ trạng thái bàn mới nhất."""
        prev_id = self.selected_table.table_id if self.selected_table else None
        self._load_tables(select_id=prev_id)

    def _load_tables(self, select_id=None):
        self.areas = self.db.load_all_areas()
        self.rooms = self.db.load_all_rooms(self.areas)
        loaded_tables = list(self.db.load_all_tables(self.rooms).values())

        if not loaded_tables:
            try:
                from seed_data import luu_vao_database, tao_du_lieu_mau
                du_lieu = tao_du_lieu_mau()
                luu_vao_database(du_lieu, "data")
                self.areas = self.db.load_all_areas()
                self.rooms = self.db.load_all_rooms(self.areas)
                loaded_tables = list(self.db.load_all_tables(self.rooms).values())
            except Exception:
                loaded_tables = []

        # Đồng bộ trạng thái bàn từ phiếu đặt còn hoạt động trong datban.json
        reservations = load_reservations_from_json()
        active_status = {}
        for r in reservations:
            st_str = r.get("status", "")
            if st_str not in ("Đã hủy", "Hoàn thành"):
                tid = r.get("table_id")
                if isinstance(tid, list):
                    tid = tid[0] if tid else ""
                if tid and st_str in STATUS_MAP:
                    active_status[str(tid)] = STATUS_MAP[st_str]

        self.tables = sorted(loaded_tables, key=lambda t: (t.room.room_id, t.table_id))
        for t in self.tables:
            if t.table_id in active_status:
                t.status = active_status[t.table_id]

        # Nếu tọa độ cũ bị chồng chéo theo kích thước nhỏ cũ (x < 180) thì căn chỉnh lại đẹp mắt trên giao diện
        if self.tables and any(t.position[0] < self.ZONE_LEFT_X - 15 for t in self.tables):
            self._tinh_toan_vi_tri_dep(luu_json=False)

        self._render_map()
        target = next((t for t in self.tables if t.table_id == select_id), None)
        if target is None and self.tables:
            target = self.tables[0]
        if target is not None:
            self._on_select_table(target)

    def _tinh_toan_vi_tri_dep(self, luu_json: bool = False):
        """Sắp xếp bàn gọn thành từng hàng theo từng phòng, không chồng đè."""
        rooms_sorted = sorted(self.rooms.values(), key=lambda r: r.room_id)
        by_room = {r.room_id: [] for r in rooms_sorted}
        for t in self.tables:
            by_room.setdefault(t.room.room_id, []).append(t)

        row_idx = 0
        for r in rooms_sorted:
            ds = sorted(by_room.get(r.room_id, []), key=lambda x: x.table_id)
            if not ds:
                continue
            y = self.ROW_TOP_PAD + row_idx * self.ROW_HEIGHT + 10
            for col_idx, t in enumerate(ds):
                t.position = (self.ZONE_LEFT_X + col_idx * self.COL_STEP_X, y)
                if luu_json:
                    self.db.save_table(t)
            row_idx += 1

    def _sap_xep_gon(self):
        self._tinh_toan_vi_tri_dep(luu_json=True)
        self._render_map()
        if self.selected_table:
            self._on_select_table(self.selected_table)
        messagebox.showinfo("Đã sắp xếp", "Đã sắp xếp gọn các bàn theo từng phòng và lưu vào data/tables.json!")

    def _render_map(self):
        kw = self.ent_kw.get().strip().lower()
        room_val = self.cbo_room.get()
        st_val = self.cbo_status.get()

        filtered = []
        for t in self.tables:
            if kw and kw not in t.name.lower() and kw not in t.table_id.lower() and kw not in t.room.name.lower():
                continue
            if room_val != "Tất cả" and t.room.room_type.value != room_val:
                continue
            if st_val != "Tất cả" and t.status.value != st_val:
                continue
            filtered.append(t)

        self.table_widget.delete("all")
        self.table_widget.tables.clear()
        self.table_widget._table_map.clear()
        self.table_widget._item_ids.clear()

        # Vẽ dải phân khu phòng theo đúng thứ tự các phòng đang có bàn
        rooms_sorted = sorted(self.rooms.values(), key=lambda r: r.room_id)
        max_x = 840
        for t in filtered:
            max_x = max(max_x, t.position[0] + TableWidget.TABLE_WIDTH + 30)

        zone_rows = []
        row_idx = 0
        for r in rooms_sorted:
            ds_phong = [t for t in self.tables if t.room.room_id == r.room_id]
            if not ds_phong:
                continue
            y1 = self.ROW_TOP_PAD + row_idx * self.ROW_HEIGHT
            y2 = y1 + self.ROW_HEIGHT - 6
            pct = int(r.surcharge_rate * 100)
            title = f"{r.name}\n({r.room_type.value} · Phụ thu {pct}%)"
            zone_rows.append((r.room_id, title, y1, y2, max_x))
            row_idx += 1

        self.table_widget.draw_room_zones(zone_rows)
        for t in filtered:
            self.table_widget.add_table(t)

        max_y = max(self.ROW_TOP_PAD + row_idx * self.ROW_HEIGHT + 24, 520)
        for t in filtered:
            max_y = max(max_y, t.position[1] + TableWidget.TABLE_HEIGHT + 30)
        self.table_widget.configure(scrollregion=(0, 0, max_x + 20, max_y))

        trong = sum(1 for t in self.tables if t.status == TableStatus.TRONG)
        co_khach = sum(1 for t in self.tables if t.status in (TableStatus.DA_DAT, TableStatus.DA_DAT_COC, TableStatus.DANG_PHUC_VU))
        bao_tri = sum(1 for t in self.tables if t.status == TableStatus.BAO_TRI)
        self.lbl_summary.config(
            text=f"Tổng: {len(self.tables)} bàn  |  Trống: {trong}  |  Đã đặt/Phục vụ: {co_khach}  |  Bảo trì: {bao_tri}"
        )

    def _reset_filter(self):
        self.ent_kw.delete(0, tk.END)
        self.cbo_room.current(0)
        self.cbo_status.current(0)
        self._render_map()

    # ------------------------------------------------------------------
    # THAO TÁC CHI TIẾT, THÊM BÀN, XÓA BÀN, ĐỔI TRẠNG THÁI
    # ------------------------------------------------------------------
    def _on_select_table(self, table: Table):
        self.selected_table = table
        room = table.room
        area_name = room.area.name if room.area else "Chưa gán"
        amenities = ", ".join(room.amenities) if room.amenities else "Tiêu chuẩn"
        pct = int(room.surcharge_rate * 100)
        info = (
            f"Mã bàn:     {table.table_id}\n"
            f"Tên bàn:    {table.name}\n"
            f"Khu vực:    {area_name}\n"
            f"Phòng:      {room.name}\n"
            f"Loại phòng: {room.room_type.value} (+{pct}%)\n"
            f"Tiện nghi:  {amenities}\n"
            f"Số chỗ:     {table.seats} chỗ ngồi\n"
            f"Trạng thái: {table.status.value}\n"
            f"Tọa độ:     {table.position}"
        )
        self.lbl_detail.config(text=info)
        self.cbo_change_st.set(table.status.value)

    def _cap_nhat_trang_thai(self):
        if self.selected_table is None:
            messagebox.showwarning("Chưa chọn bàn", "Hãy click chọn 1 bàn trên sơ đồ trước!")
            return
        new_st = TableStatus(self.cbo_change_st.get())
        self.selected_table.status = new_st
        self.db.save_table(self.selected_table)
        self._render_map()
        self._on_select_table(self.selected_table)

    def _ma_ban_moi(self) -> str:
        so = [int(m.group(1)) for t in self.tables if (m := re.fullmatch(r"B(\d+)", t.table_id))]
        return f"B{(max(so) if so else len(self.tables)) + 1:02d}"

    def _mo_them_ban(self):
        if not self.rooms:
            messagebox.showwarning("Chưa có phòng", "Chưa có dữ liệu phòng trong data/rooms.json!")
            return

        win = tk.Toplevel(self)
        win.title("Thêm Bàn Mới Vào Sơ Đồ")
        win.geometry("390x270")
        win.configure(bg="#ffffff")
        win.resizable(False, False)
        win.transient(self.winfo_toplevel())

        frm = tk.Frame(win, bg="#ffffff", padx=18, pady=14)
        frm.pack(fill="both", expand=True)

        rooms_sorted = sorted(self.rooms.values(), key=lambda r: r.room_id)
        room_labels = [f"{r.room_id} - {r.name} ({r.room_type.value})" for r in rooms_sorted]

        tk.Label(frm, text="Chọn phòng:", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=6)
        cb_phong = ttk.Combobox(frm, state="readonly", width=26, values=room_labels)
        cb_phong.current(0)
        cb_phong.grid(row=0, column=1, pady=6, padx=(8, 0))

        ma_moi = self._ma_ban_moi()
        tk.Label(frm, text="Mã bàn:", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", pady=6)
        e_ma = tk.Entry(frm, width=29)
        e_ma.insert(0, ma_moi)
        e_ma.grid(row=1, column=1, pady=6, padx=(8, 0))

        tk.Label(frm, text="Tên bàn (vd: VIP1-3):", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=2, column=0, sticky="w", pady=6)
        e_ten = tk.Entry(frm, width=29)
        e_ten.grid(row=2, column=1, pady=6, padx=(8, 0))

        tk.Label(frm, text="Số chỗ ngồi:", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=3, column=0, sticky="w", pady=6)
        sp_cho = tk.Spinbox(frm, from_=2, to=30, width=27)
        sp_cho.delete(0, tk.END)
        sp_cho.insert(0, "6")
        sp_cho.grid(row=3, column=1, pady=6, padx=(8, 0))

        def luu_ban():
            ma = e_ma.get().strip().upper()
            ten = e_ten.get().strip()
            if not ma or not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ Mã bàn và Tên bàn!", parent=win)
                return
            if any(t.table_id == ma for t in self.tables):
                messagebox.showerror("Trùng mã", f"Mã bàn '{ma}' đã tồn tại!", parent=win)
                return
            try:
                so_cho = int(sp_cho.get())
                if so_cho <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Lỗi số chỗ", "Số chỗ ngồi phải là số nguyên lớn hơn 0!", parent=win)
                return

            phong = rooms_sorted[cb_phong.current()]
            # Tìm vị trí kế tiếp cùng hàng với các bàn trong phòng đó
            cung_phong = [t for t in self.tables if t.room.room_id == phong.room_id]
            if cung_phong:
                max_x = max(t.position[0] for t in cung_phong)
                y_pos = cung_phong[0].position[1]
                x_pos = max_x + self.COL_STEP_X
            else:
                x_pos = self.ZONE_LEFT_X
                y_pos = self.ROW_TOP_PAD + len(rooms_sorted) * self.ROW_HEIGHT

            ban_moi = Table(ma, phong, ten, so_cho, x_pos, y_pos)
            self.tables.append(ban_moi)
            self.db.save_table(ban_moi)
            self._render_map()
            self._on_select_table(ban_moi)
            win.destroy()
            messagebox.showinfo(
                "Thêm bàn thành công",
                f"Đã thêm bàn '{ban_moi.name}' ({ban_moi.table_id}) vào {phong.name} và lưu vào data/tables.json!",
            )

        tk.Button(
            frm, text="💾 Lưu bàn mới", font=("Segoe UI", 9, "bold"),
            bg="#16a34a", fg="#ffffff", bd=0, padx=16, pady=7, cursor="hand2",
            command=luu_ban,
        ).grid(row=4, column=0, columnspan=2, pady=16)

    def _xoa_ban(self):
        if self.selected_table is None:
            messagebox.showwarning("Chưa chọn bàn", "Hãy click chọn 1 bàn cần xóa!")
            return
        t = self.selected_table
        if t.status != TableStatus.TRONG:
            messagebox.showwarning(
                "Không thể xóa",
                f"Bàn '{t.name}' đang ở trạng thái '{t.status.value}'. Hãy chuyển về Trống trước khi xóa!",
            )
            return
        if not messagebox.askyesno("Xác nhận xóa bàn", f"Xóa bàn '{t.name}' ({t.table_id}) khỏi sơ đồ?"):
            return
        self.tables = [x for x in self.tables if x.table_id != t.table_id]
        # Ghi lại danh sách bàn mới ra data/tables.json
        records = [
            {
                "table_id": x.table_id,
                "room_id": x.room.room_id if x.room else None,
                "name": x.name,
                "seats": x.seats,
                "pos_x": x.position[0],
                "pos_y": x.position[1],
                "status": x.status.value,
            }
            for x in self.tables
        ]
        self.db._write_json("tables", records)
        self.selected_table = self.tables[0] if self.tables else None
        self._render_map()
        if self.selected_table:
            self._on_select_table(self.selected_table)

    def _mo_goi_mon(self):
        if self.selected_table is None:
            messagebox.showwarning("Chưa chọn bàn", "Hãy click chọn 1 bàn trước!")
            return
        if callable(self.on_open_order):
            self.on_open_order(self.selected_table.table_id)

    def _save_positions(self):
        """Lưu lại tọa độ (x, y) mới sau khi kéo thả vào data/tables.json"""
        for t in self.tables:
            self.db.save_table(t)
        messagebox.showinfo("Đã lưu", "Đã lưu toàn bộ vị trí sơ đồ bàn mới vào data/tables.json!")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Sơ đồ bàn ăn kéo thả - Nhóm 12")
    root.geometry("1120x660")
    app = TableMapView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()
