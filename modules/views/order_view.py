"""
Module: order_view.py
Phụ trách: Người C (Nhiệm vụ 3)

Tab giao diện "Thực đơn & Gọi món / Hóa đơn":
- Bên trái: thực đơn 30 món, lọc theo danh mục, tìm kiếm, gợi ý set món theo loại phòng,
  Admin được thêm / sửa / xóa món
- Bên phải: chọn bàn + khách, gọi món, bớt / xóa món, xem tiền thuế, phụ thu phòng (A),
  giảm giá VIP (B), thanh toán và in hóa đơn
Dữ liệu đọc / ghi trong thư mục data/ (menu_items.json, orders.json, tables.json, customers.json).
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import tkinter as tk
from tkinter import ttk, messagebox

from modules.thuc_don import DanhMuc, tao_mon
from modules.views.du_lieu_c import DuLieuC

NEN = "#f8fafc"
TRANG = "#ffffff"
CHU = "#0f172a"
CHU_PHU = "#64748b"
FONT = "Segoe UI"
TAT_CA = "Tất cả"
KHACH_LE = "Khách lẻ"


def tien(x: float) -> str:
    return f"{x:,.0f}đ"


def nut(parent, text, cmd, mau="#2563eb", **kw):
    return tk.Button(parent, text=text, command=cmd, font=(FONT, 9, "bold"), bg=mau, fg=TRANG,
                     activebackground=mau, activeforeground=TRANG, bd=0, padx=10, pady=5,
                     cursor="hand2", **kw)


class OrderView(tk.Frame):
    """Tab Thực đơn & Gọi món / Hóa đơn (Người C)"""

    def __init__(self, parent, role="Admin"):
        super().__init__(parent, bg=NEN)
        self.la_admin = role == "Admin"
        self.du_lieu = DuLieuC()
        self.ds_ban = []
        self.ban = None       # Bàn đang chọn (Table của Người A)
        self.order = None     # Hóa đơn đang mở của bàn (Order của Người C)
        self._build_ui()
        self.lam_moi()

    # ==================================================================
    # Giao diện
    # ==================================================================
    def _build_ui(self):
        style = ttk.Style(self)
        style.configure("C.Treeview", rowheight=24, font=(FONT, 9))
        style.configure("C.Treeview.Heading", font=(FONT, 9, "bold"))

        header = tk.Frame(self, bg=TRANG, padx=20, pady=12, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(header, text="THỰC ĐƠN & GỌI MÓN / HÓA ĐƠN", font=(FONT, 13, "bold"),
                 bg=TRANG, fg=CHU).pack(side="left")
        nut(header, "Tải lại", self.lam_moi).pack(side="right")

        body = tk.Frame(self, bg=NEN, padx=16, pady=12)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._build_thuc_don(body)
        self._build_hoa_don(body)

    # ---------------- Cột trái: thực đơn ----------------
    def _build_thuc_don(self, body):
        card = tk.LabelFrame(body, text="Thực đơn", font=(FONT, 10, "bold"), bg=TRANG, padx=10, pady=8)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.card_mon = card

        loc = tk.Frame(card, bg=TRANG)
        loc.pack(fill="x", pady=(0, 6))
        tk.Label(loc, text="Tìm:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.var_tim = tk.StringVar()
        self.var_tim.trace_add("write", lambda *_: self._hien_thuc_don())
        tk.Entry(loc, textvariable=self.var_tim, font=(FONT, 9), width=20).pack(side="left", padx=(4, 12))
        tk.Label(loc, text="Loại:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.cb_loai = ttk.Combobox(loc, state="readonly", width=13,
                                    values=[TAT_CA] + [d.value for d in DanhMuc])
        self.cb_loai.set(TAT_CA)
        self.cb_loai.bind("<<ComboboxSelected>>", lambda e: self._hien_thuc_don())
        self.cb_loai.pack(side="left", padx=4)

        khung = tk.Frame(card, bg=TRANG)
        khung.pack(fill="both", expand=True)
        cot = [("ma", "Mã", 50, "center"), ("ten", "Tên món", 170, "w"), ("loai", "Loại", 95, "w"),
               ("gia", "Giá", 85, "e"), ("thue", "Thuế", 50, "center"), ("sau_thue", "Sau thuế", 90, "e")]
        self.tree_mon = ttk.Treeview(khung, columns=[c[0] for c in cot], show="headings",
                                     style="C.Treeview", selectmode="browse")
        for ma, ten, rong, canh in cot:
            self.tree_mon.heading(ma, text=ten)
            self.tree_mon.column(ma, width=rong, anchor=canh, stretch=(ma == "ten"))
        cuon = ttk.Scrollbar(khung, orient="vertical", command=self.tree_mon.yview)
        self.tree_mon.configure(yscrollcommand=cuon.set)
        self.tree_mon.pack(side="left", fill="both", expand=True)
        cuon.pack(side="right", fill="y")
        self.tree_mon.bind("<Double-1>", lambda e: self._them_mon())

        goi = tk.Frame(card, bg=TRANG)
        goi.pack(fill="x", pady=(8, 0))
        tk.Label(goi, text="Số lượng:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.var_sl = tk.StringVar(value="1")
        tk.Spinbox(goi, from_=1, to=50, width=4, textvariable=self.var_sl, font=(FONT, 9)).pack(side="left", padx=(4, 10))
        tk.Label(goi, text="Ghi chú:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.var_ghi_chu = tk.StringVar()
        tk.Entry(goi, textvariable=self.var_ghi_chu, font=(FONT, 9), width=16).pack(side="left", padx=4)
        nut(goi, "➕ Thêm vào hóa đơn", self._them_mon, "#16a34a").pack(side="right")

        them = tk.Frame(card, bg=TRANG)
        them.pack(fill="x", pady=(6, 0))
        nut(them, "⭐ Gợi ý set món theo phòng", self._goi_y_set, "#d97706").pack(side="left")
        if self.la_admin:
            nut(them, "🗑 Xóa món", self._xoa_mon_thuc_don, "#dc2626").pack(side="right", padx=(4, 0))
            nut(them, "✏️ Sửa món", lambda: self._form_mon(sua=True), "#475569").pack(side="right", padx=(4, 0))
            nut(them, "＋ Món mới", lambda: self._form_mon(sua=False), "#475569").pack(side="right")
        tk.Label(card, text="Mẹo: nhấp đúp vào món để thêm nhanh 1 phần.", font=(FONT, 8, "italic"),
                 bg=TRANG, fg=CHU_PHU).pack(anchor="w", pady=(6, 0))

    # ---------------- Cột phải: hóa đơn ----------------
    def _build_hoa_don(self, body):
        card = tk.LabelFrame(body, text="Hóa đơn", font=(FONT, 10, "bold"), bg=TRANG, padx=10, pady=8)
        card.grid(row=0, column=1, sticky="nsew")

        chon = tk.Frame(card, bg=TRANG)
        chon.pack(fill="x")
        chon.columnconfigure(1, weight=1)
        tk.Label(chon, text="Bàn:", font=(FONT, 9, "bold"), bg=TRANG).grid(row=0, column=0, sticky="w")
        self.cb_ban = ttk.Combobox(chon, state="readonly")
        self.cb_ban.grid(row=0, column=1, sticky="ew", padx=(6, 0), pady=2)
        self.cb_ban.bind("<<ComboboxSelected>>", lambda e: self._chon_ban())
        tk.Label(chon, text="Khách:", font=(FONT, 9, "bold"), bg=TRANG).grid(row=1, column=0, sticky="w")
        self.cb_khach = ttk.Combobox(chon, state="readonly")
        self.cb_khach.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=2)
        self.cb_khach.bind("<<ComboboxSelected>>", lambda e: self._chon_khach())

        self.lbl_trang_thai = tk.Label(card, text="", font=(FONT, 9), bg=TRANG, fg=CHU_PHU,
                                       anchor="w", justify="left")
        self.lbl_trang_thai.pack(fill="x", pady=(6, 4))

        cot = [("ten", "Món", 150, "w"), ("sl", "SL", 35, "center"),
               ("don_gia", "Đơn giá", 80, "e"), ("thanh_tien", "Thành tiền", 90, "e")]
        self.tree_hd = ttk.Treeview(card, columns=[c[0] for c in cot], show="headings",
                                    style="C.Treeview", height=8, selectmode="browse")
        for ma, ten, rong, canh in cot:
            self.tree_hd.heading(ma, text=ten)
            self.tree_hd.column(ma, width=rong, anchor=canh, stretch=(ma == "ten"))
        self.tree_hd.pack(fill="both", expand=True)

        sua = tk.Frame(card, bg=TRANG)
        sua.pack(fill="x", pady=(4, 6))
        nut(sua, "➖ Bớt 1", self._bot_mon, "#475569").pack(side="left")
        nut(sua, "🗑 Bỏ món", self._bo_mon, "#475569").pack(side="left", padx=4)

        tong = tk.Frame(card, bg="#f1f5f9", padx=10, pady=8)
        tong.pack(fill="x")
        tong.columnconfigure(1, weight=1)
        self.lbl_tien = {}
        dong = [("truoc_thue", "Tiền món (trước thuế)"), ("thue", "Thuế"),
                ("phu_thu", "Phụ thu phòng"), ("giam_gia", "Giảm giá VIP / đối tác"), ("tong", "TỔNG CỘNG")]
        for i, (ma, ten) in enumerate(dong):
            dam = ma == "tong"
            f = (FONT, 12 if dam else 9, "bold" if dam else "normal")
            tk.Label(tong, text=ten, font=f, bg="#f1f5f9", fg=CHU).grid(row=i, column=0, sticky="w")
            self.lbl_tien[ma] = tk.Label(tong, text="0đ", font=f, bg="#f1f5f9",
                                         fg="#16a34a" if dam else CHU)
            self.lbl_tien[ma].grid(row=i, column=1, sticky="e")

        tac_vu = tk.Frame(card, bg=TRANG)
        tac_vu.pack(fill="x", pady=(8, 0))
        nut(tac_vu, "💰 Thanh toán", self._thanh_toan, "#16a34a").pack(side="right")
        nut(tac_vu, "🧾 Xem hóa đơn", self._xem_hoa_don, "#2563eb").pack(side="right", padx=4)
        nut(tac_vu, "✖ Hủy hóa đơn", self._huy_hoa_don, "#dc2626").pack(side="left")

    # ==================================================================
    # Nạp dữ liệu lên giao diện
    # ==================================================================
    def lam_moi(self):
        """Đọc lại data/*.json (gọi khi mở tab hoặc bấm Tải lại)"""
        ma_ban = getattr(self.ban, "table_id", None)
        self.du_lieu.tai_lai()
        self.ds_ban = self.du_lieu.ds_ban()
        self.cb_ban["values"] = [self._ten_ban(t) for t in self.ds_ban]
        self.cb_khach["values"] = [KHACH_LE] + [self._ten_khach(c) for c in self.du_lieu.customers]
        self._hien_thuc_don()

        self.ban = next((t for t in self.ds_ban if t.table_id == ma_ban), None)
        if self.ban is not None:
            self.cb_ban.current(self.ds_ban.index(self.ban))
            self.order = self.du_lieu.hoa_don_dang_mo(self.ban.table_id)
        else:
            self.cb_ban.set("— Chọn bàn để gọi món —")
            self.order = None
        self._hien_khach()
        self._hien_hoa_don()

    @staticmethod
    def _ten_ban(t) -> str:
        room = getattr(t, "room", None)
        phong = f"{room.name} ({room.room_type.value})" if room is not None else "?"
        return f"{t.name} · {phong} · {t.status.value}"

    @staticmethod
    def _ten_khach(c) -> str:
        return f"{c.customer_id} - {c.full_name} ({c.customer_type.value}, {c.vip_tier.value})"

    def _hien_thuc_don(self):
        self.tree_mon.delete(*self.tree_mon.get_children())
        loai = self.cb_loai.get()
        danh_muc = DanhMuc(loai) if loai and loai != TAT_CA else None
        ds = self.du_lieu.thuc_don.search(self.var_tim.get(), danh_muc)
        for m in ds:
            self.tree_mon.insert("", "end", iid=m.item_id, values=(
                m.item_id, m.name, m.category.value, tien(m.price),
                f"{m.tax_rate() * 100:.0f}%", tien(m.get_final_price())))
        self.card_mon.configure(text=f"Thực đơn ({len(ds)}/{len(self.du_lieu.thuc_don.items)} món)")

    def _hien_khach(self):
        khach = getattr(self.order, "customer", None) if self.order else None
        if khach is None:
            self.cb_khach.set(KHACH_LE)
        else:
            self.cb_khach.set(self._ten_khach(khach))

    def _hien_hoa_don(self):
        self.tree_hd.delete(*self.tree_hd.get_children())
        o = self.order
        if self.ban is None:
            self.lbl_trang_thai.config(text="Chọn bàn ở ô phía trên để bắt đầu gọi món.")
        elif o is None:
            self.lbl_trang_thai.config(text=f"Bàn {self.ban.name} chưa có hóa đơn. "
                                            "Thêm món đầu tiên để tạo hóa đơn mới.")
        else:
            self.lbl_trang_thai.config(
                text=f"Hóa đơn {o.order_id} · {o.status} · mở lúc {o.created_at.strftime('%H:%M %d/%m/%Y')}")
            for i, ln in enumerate(o.items):
                ten = ln.item.name + (f" ({ln.note})" if ln.note else "")
                self.tree_hd.insert("", "end", iid=str(i), values=(
                    ten, ln.quantity, tien(ln.item.get_final_price()), tien(ln.get_subtotal())))

        so = {
            "truoc_thue": o.get_subtotal_before_tax() if o else 0,
            "thue": o.get_tax() if o else 0,
            "phu_thu": o.get_room_surcharge() if o else 0,
            "giam_gia": -o.get_discount() if o else 0,
            "tong": o.get_total() if o else 0,
        }
        for ma, gia_tri in so.items():
            self.lbl_tien[ma].config(text=tien(gia_tri))

    def _cap_nhat_ten_ban(self):
        """Cập nhật lại trạng thái bàn hiển thị trong ô chọn bàn"""
        vi_tri = self.cb_ban.current()
        self.cb_ban["values"] = [self._ten_ban(t) for t in self.ds_ban]
        if vi_tri >= 0:
            self.cb_ban.current(vi_tri)

    # ==================================================================
    # Gọi món
    # ==================================================================
    def _chon_ban(self):
        i = self.cb_ban.current()
        if i < 0:
            return
        self.ban = self.ds_ban[i]
        self.order = self.du_lieu.hoa_don_dang_mo(self.ban.table_id)
        self._hien_khach()
        self._hien_hoa_don()

    def _khach_dang_chon(self):
        i = self.cb_khach.current()
        return self.du_lieu.customers[i - 1] if i > 0 else None

    def _chon_khach(self):
        if self.order is not None:
            self.order.customer = self._khach_dang_chon()
            self.du_lieu.luu_hoa_don(self.order)
            self._hien_hoa_don()

    def _mon_dang_chon(self):
        chon = self.tree_mon.selection()
        return self.du_lieu.thuc_don.get_item(chon[0]) if chon else None

    def _dam_bao_hoa_don(self) -> bool:
        """Có bàn thì tạo hóa đơn mới nếu bàn chưa có hóa đơn đang mở"""
        if self.ban is None:
            messagebox.showwarning("Chưa chọn bàn", "Vui lòng chọn bàn trước khi gọi món.", parent=self)
            return False
        if self.ban.status.value == "Bảo trì":
            messagebox.showwarning("Bàn bảo trì", f"Bàn {self.ban.name} đang bảo trì, không gọi món được.", parent=self)
            return False
        if self.order is None:
            self.order = self.du_lieu.tao_hoa_don(self.ban, self._khach_dang_chon())
            self._cap_nhat_ten_ban()
        return True

    def _them_mon(self):
        mon = self._mon_dang_chon()
        if mon is None:
            messagebox.showinfo("Chọn món", "Hãy chọn một món trong thực đơn.", parent=self)
            return
        try:
            so_luong = int(self.var_sl.get())
            if so_luong <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Số lượng", "Số lượng phải là số nguyên lớn hơn 0.", parent=self)
            return
        if not self._dam_bao_hoa_don():
            return
        self.order.add_item(mon, so_luong, self.var_ghi_chu.get().strip(), in_ra=False)
        self.du_lieu.luu_hoa_don(self.order)
        self.var_sl.set("1")
        self.var_ghi_chu.set("")
        self._hien_hoa_don()

    def _dong_dang_chon(self):
        chon = self.tree_hd.selection()
        if not chon or self.order is None:
            messagebox.showinfo("Chọn món", "Hãy chọn một dòng món trong hóa đơn.", parent=self)
            return None
        return self.order.items[int(chon[0])]

    def _bot_mon(self):
        ln = self._dong_dang_chon()
        if ln is None:
            return
        if ln.quantity > 1:
            ln.quantity -= 1
        else:
            self.order.items.remove(ln)
        self.du_lieu.luu_hoa_don(self.order)
        self._hien_hoa_don()

    def _bo_mon(self):
        ln = self._dong_dang_chon()
        if ln is None:
            return
        self.order.items.remove(ln)
        self.du_lieu.luu_hoa_don(self.order)
        self._hien_hoa_don()

    def _goi_y_set(self):
        """Gợi ý set món theo loại phòng của bàn đang chọn (VIP: set cao cấp)"""
        room = getattr(self.ban, "room", None)
        if room is None:
            messagebox.showinfo("Gợi ý set món", "Hãy chọn bàn trước để biết loại phòng.", parent=self)
            return
        ds = self.du_lieu.thuc_don.suggest_for_room(room.room_type)
        dong = "\n".join(f"• {m.name} ({m.category.value}) - {tien(m.get_final_price())}" for m in ds)
        tong = self.du_lieu.thuc_don.tinh_tong_set(ds)
        hoi = (f"Set món gợi ý cho phòng {room.room_type.value}:\n\n{dong}\n\n"
               f"Tổng set (sau thuế): {tien(tong)}\n\nThêm cả set vào hóa đơn bàn {self.ban.name}?")
        if messagebox.askyesno("Gợi ý set món", hoi, parent=self) and self._dam_bao_hoa_don():
            for m in ds:
                self.order.add_item(m, 1, in_ra=False)
            self.du_lieu.luu_hoa_don(self.order)
            self._hien_hoa_don()

    # ==================================================================
    # Thanh toán / hủy / xem hóa đơn
    # ==================================================================
    def _co_hoa_don(self) -> bool:
        if self.order is None or not self.order.items:
            messagebox.showinfo("Hóa đơn trống", "Bàn này chưa có món nào trong hóa đơn.", parent=self)
            return False
        return True

    def _thanh_toan(self):
        if not self._co_hoa_don():
            return
        o = self.order
        if not messagebox.askyesno("Thanh toán",
                                   f"Thanh toán hóa đơn {o.order_id} - bàn {self.ban.name}?\n\n"
                                   f"TỔNG CỘNG: {tien(o.get_total())}", parent=self):
            return
        hang_cu = o.customer.vip_tier.value if o.customer is not None else None
        self.du_lieu.thanh_toan(o)
        self._cua_so_hoa_don(o)
        if o.customer is not None and o.customer.vip_tier.value != hang_cu:
            messagebox.showinfo("Nâng hạng", f"🎉 Khách {o.customer.full_name} được nâng hạng "
                                             f"{hang_cu} → {o.customer.vip_tier.value}!", parent=self)
        self.order = None
        self._cap_nhat_ten_ban()
        self._hien_khach()
        self._hien_hoa_don()

    def _huy_hoa_don(self):
        if self.order is None:
            return
        if messagebox.askyesno("Hủy hóa đơn", f"Hủy hóa đơn {self.order.order_id}?", parent=self):
            self.du_lieu.huy_hoa_don(self.order)
            self.order = None
            self._cap_nhat_ten_ban()
            self._hien_khach()
            self._hien_hoa_don()

    def _xem_hoa_don(self):
        if self._co_hoa_don():
            self._cua_so_hoa_don(self.order)

    def _cua_so_hoa_don(self, order):
        win = tk.Toplevel(self)
        win.title(f"Hóa đơn {order.order_id}")
        win.configure(bg=TRANG)
        txt = tk.Text(win, font=("Consolas", 10), width=60, height=26, bd=0, padx=12, pady=12)
        txt.insert("1.0", order.get_invoice_text())
        txt.configure(state="disabled")
        txt.pack(fill="both", expand=True)
        nut(win, "Đóng", win.destroy, "#475569").pack(pady=8)
        win.transient(self.winfo_toplevel())

    # ==================================================================
    # Quản lý thực đơn (chỉ Admin)
    # ==================================================================
    def _form_mon(self, sua: bool):
        mon = self._mon_dang_chon() if sua else None
        if sua and mon is None:
            messagebox.showinfo("Sửa món", "Hãy chọn món cần sửa trong thực đơn.", parent=self)
            return

        win = tk.Toplevel(self)
        win.title("Sửa món" if sua else "Thêm món mới")
        win.configure(bg=TRANG, padx=16, pady=12)
        win.resizable(False, False)
        win.transient(self.winfo_toplevel())

        var_ma = tk.StringVar(value=mon.item_id if mon else self.du_lieu.ma_mon_moi())
        var_ten = tk.StringVar(value=mon.name if mon else "")
        var_gia = tk.StringVar(value=f"{mon.price:.0f}" if mon else "")
        cb = ttk.Combobox(win, state="readonly", width=24, values=[d.value for d in DanhMuc])
        cb.set(mon.category.value if mon else DanhMuc.MON_CHINH.value)

        o_nhap = [("Mã món", tk.Entry(win, textvariable=var_ma, width=26, state="readonly" if sua else "normal")),
                  ("Tên món", tk.Entry(win, textvariable=var_ten, width=26)),
                  ("Giá gốc (đ)", tk.Entry(win, textvariable=var_gia, width=26)),
                  ("Loại món", cb)]
        for i, (nhan, o) in enumerate(o_nhap):
            tk.Label(win, text=nhan, font=(FONT, 9), bg=TRANG).grid(row=i, column=0, sticky="w", pady=4)
            o.grid(row=i, column=1, pady=4, padx=(8, 0))

        def luu():
            try:
                gia = float(var_gia.get().replace(",", "").replace(".", ""))
                if sua:
                    self.du_lieu.thuc_don.update_item(mon.item_id, var_ten.get().strip(), gia, DanhMuc(cb.get()))
                else:
                    self.du_lieu.thuc_don.add_item(
                        tao_mon(var_ma.get().strip(), var_ten.get().strip(), gia, cb.get()))
            except (ValueError, KeyError) as e:
                messagebox.showerror("Lỗi", f"Không lưu được món: {e}", parent=win)
                return
            self.du_lieu.luu_thuc_don()
            win.destroy()
            self._hien_thuc_don()

        nut(win, "💾 Lưu", luu, "#16a34a").grid(row=len(o_nhap), column=1, sticky="e", pady=(10, 0))

    def _xoa_mon_thuc_don(self):
        mon = self._mon_dang_chon()
        if mon is None:
            messagebox.showinfo("Xóa món", "Hãy chọn món cần xóa trong thực đơn.", parent=self)
            return
        if messagebox.askyesno("Xóa món", f"Xóa món {mon.item_id} - {mon.name} khỏi thực đơn?", parent=self):
            self.du_lieu.thuc_don.delete_item(mon.item_id)
            self.du_lieu.luu_thuc_don()
            self._hien_thuc_don()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Thực đơn & Gọi món - Nhóm 12")
    root.geometry("1000x650")
    OrderView(root, role="Admin").pack(fill="both", expand=True)
    root.mainloop()
