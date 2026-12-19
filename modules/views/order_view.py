"""
Module: order_view.py
Phụ trách: Người C (Nhiệm vụ 3) — Nâng cấp tích hợp đồng bộ A + B + C:
- Bên trái: Thực đơn 30 món, lọc theo danh mục, tìm kiếm, gợi ý set món theo loại phòng,
  Admin được thêm / sửa / xóa món (căn cột hiển thị đủ cả cột 'Sau thuế').
- Bên phải:
  + Mặc định hộp Chọn bàn CHỈ HIỂN THỊ các bàn đã đặt / đã đặt cọc / đang phục vụ
    (kèm tên khách đặt và tự động chọn đúng khách hàng tương ứng);
    có ô tick 'Hiện thêm bàn trống (khách vãng lai)' khi cần.
  + Hỗ trợ nhập Mã giảm giá / Voucher khuyến mãi (GIAM10, VIP50K, KHAITRUONG).
  + Thanh toán tự động chốt phiếu đặt trong datban.json -> Hoàn thành, trả bàn về Trống,
    cộng chi tiêu & tự nâng hạng VIP.
  + Nút 'Lịch sử HĐ' xem lại toàn bộ hóa đơn đã thanh toán & lưu phiếu hóa đơn (.txt).
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import tkinter as tk
from tkinter import messagebox, ttk

from modules.dat_ban import load_reservations_from_json, save_reservation_to_json
from modules.hoa_don import DA_THANH_TOAN
from modules.quan_ly_ban_phong import TableStatus
from modules.thuc_don import DanhMuc, tao_mon
from modules.views.du_lieu_c import DuLieuC

NEN = "#f8fafc"
TRANG = "#ffffff"
CHU = "#0f172a"
CHU_PHU = "#64748b"
FONT = "Segoe UI"
TAT_CA = "Tất cả"
KHACH_LE = "Khách lẻ"

# Danh sách Voucher khuyến mãi hợp lệ
VOUCHERS = {
    "GIAM10": {"loai": "phan_tram", "gia_tri": 0.10, "toi_da": 300_000, "mo_ta": "Giảm 10% (tối đa 300.000đ)"},
    "VIP50K": {"loai": "tien_mat", "gia_tri": 50_000, "toi_da": 50_000, "mo_ta": "Giảm trực tiếp 50.000đ"},
    "KHAITRUONG": {"loai": "phan_tram", "gia_tri": 0.15, "toi_da": 500_000, "mo_ta": "Giảm 15% (tối đa 500.000đ)"},
}


def tien(x: float) -> str:
    return f"{x:,.0f}đ"


def nut(parent, text, cmd, mau="#2563eb", padx=9, **kw):
    return tk.Button(
        parent, text=text, command=cmd, font=(FONT, 9, "bold"), bg=mau, fg=TRANG,
        activebackground=mau, activeforeground=TRANG, bd=0, padx=padx, pady=5,
        cursor="hand2", **kw,
    )


class OrderView(tk.Frame):
    """Tab Thực đơn & Gọi món / Hóa đơn (PR #4 nâng cấp lọc bàn đặt + Voucher + Lịch sử HĐ)."""

    def __init__(self, parent, role="Admin"):
        super().__init__(parent, bg=NEN)
        self.la_admin = role == "Admin"
        self.du_lieu = DuLieuC()
        self.ds_ban = []
        self.khach_dat_theo_ban = {}   # table_id -> (ten_khach, sdt) từ datban.json / reservations.json
        self.ban = None
        self.order = None
        self.voucher_dang_dung = None  # Lưu mã voucher đang áp dụng cho hóa đơn hiện tại

        self._build_ui()
        self.lam_moi()

    # ==================================================================
    # Giao diện
    # ==================================================================
    def _build_ui(self):
        style = ttk.Style(self)
        style.configure("C.Treeview", rowheight=24, font=(FONT, 9))
        style.configure("C.Treeview.Heading", font=(FONT, 9, "bold"))

        header = tk.Frame(self, bg=TRANG, padx=18, pady=10, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(
            header, text="THỰC ĐƠN & GỌI MÓN / HÓA ĐƠN",
            font=(FONT, 13, "bold"), bg=TRANG, fg=CHU,
        ).pack(side="left")

        nut(header, "Tải lại", self.lam_moi, "#2563eb").pack(side="right", padx=(4, 0))
        nut(header, "📜 Lịch sử HĐ", self._mo_lich_su_hoa_don, "#334155").pack(side="right", padx=4)

        body = tk.Frame(self, bg=NEN, padx=14, pady=10)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=55)
        body.columnconfigure(1, weight=45)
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
        tk.Entry(loc, textvariable=self.var_tim, font=(FONT, 9), width=18).pack(side="left", padx=(4, 10))

        tk.Label(loc, text="Loại:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.cb_loai = ttk.Combobox(
            loc, state="readonly", width=12,
            values=[TAT_CA] + [d.value for d in DanhMuc],
        )
        self.cb_loai.set(TAT_CA)
        self.cb_loai.bind("<<ComboboxSelected>>", lambda e: self._hien_thuc_don())
        self.cb_loai.pack(side="left", padx=4)

        khung = tk.Frame(card, bg=TRANG)
        khung.pack(fill="both", expand=True)
        cot = [
            ("ma", "Mã", 44, "center"),
            ("ten", "Tên món", 145, "w"),
            ("loai", "Loại", 82, "w"),
            ("gia", "Giá", 76, "e"),
            ("thue", "Thuế", 44, "center"),
            ("sau_thue", "Sau thuế", 82, "e"),
        ]
        self.tree_mon = ttk.Treeview(
            khung, columns=[c[0] for c in cot], show="headings",
            style="C.Treeview", selectmode="browse",
        )
        for ma, ten, rong, canh in cot:
            self.tree_mon.heading(ma, text=ten)
            self.tree_mon.column(ma, width=rong, minwidth=rong - 6, anchor=canh, stretch=(ma == "ten"))

        cuon = ttk.Scrollbar(khung, orient="vertical", command=self.tree_mon.yview)
        self.tree_mon.configure(yscrollcommand=cuon.set)
        self.tree_mon.pack(side="left", fill="both", expand=True)
        cuon.pack(side="right", fill="y")
        self.tree_mon.bind("<Double-1>", lambda e: self._them_mon())

        goi = tk.Frame(card, bg=TRANG)
        goi.pack(fill="x", pady=(8, 0))
        tk.Label(goi, text="SL:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.var_sl = tk.StringVar(value="1")
        tk.Spinbox(goi, from_=1, to=50, width=4, textvariable=self.var_sl, font=(FONT, 9)).pack(side="left", padx=(4, 8))
        tk.Label(goi, text="Ghi chú:", font=(FONT, 9), bg=TRANG).pack(side="left")
        self.var_ghi_chu = tk.StringVar()
        tk.Entry(goi, textvariable=self.var_ghi_chu, font=(FONT, 9), width=14).pack(side="left", padx=4)
        nut(goi, "➕ Thêm vào hóa đơn", self._them_mon, "#16a34a").pack(side="right")

        them = tk.Frame(card, bg=TRANG)
        them.pack(fill="x", pady=(6, 0))
        nut(them, "⭐ Gợi ý set theo phòng", self._goi_y_set, "#d97706", padx=8).pack(side="left")
        if self.la_admin:
            nut(them, "🗑 Xóa", self._xoa_mon_thuc_don, "#dc2626", padx=8).pack(side="right", padx=(4, 0))
            nut(them, "✏️ Sửa", lambda: self._form_mon(sua=True), "#475569", padx=8).pack(side="right", padx=(4, 0))
            nut(them, "+ Mới", lambda: self._form_mon(sua=False), "#475569", padx=8).pack(side="right")

        tk.Label(
            card, text="Mẹo: nhấp đúp vào món để thêm nhanh 1 phần.",
            font=(FONT, 8, "italic"), bg=TRANG, fg=CHU_PHU,
        ).pack(anchor="w", pady=(5, 0))

    # ---------------- Cột phải: hóa đơn ----------------
    def _build_hoa_don(self, body):
        card = tk.LabelFrame(body, text="Hóa đơn bàn có khách", font=(FONT, 10, "bold"), bg=TRANG, padx=10, pady=8)
        card.grid(row=0, column=1, sticky="nsew")

        chon = tk.Frame(card, bg=TRANG)
        chon.pack(fill="x")
        chon.columnconfigure(1, weight=1)

        tk.Label(chon, text="Bàn:", font=(FONT, 9, "bold"), bg=TRANG).grid(row=0, column=0, sticky="w")
        self.cb_ban = ttk.Combobox(chon, state="readonly")
        self.cb_ban.grid(row=0, column=1, sticky="ew", padx=(6, 0), pady=2)
        self.cb_ban.bind("<<ComboboxSelected>>", lambda e: self._chon_ban())

        # Ô tick lọc bàn: mặc định CHỈ hiện bàn đã đặt / đang phục vụ
        self.var_hien_ban_trong = tk.BooleanVar(value=False)
        tk.Checkbutton(
            chon,
            text="Hiện thêm bàn trống (khách vãng lai chưa đặt trước)",
            variable=self.var_hien_ban_trong,
            bg=TRANG,
            fg="#475569",
            activebackground=TRANG,
            font=(FONT, 8),
            command=self._cap_nhat_bo_loc_ban,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 2))

        self.lbl_trang_thai = tk.Label(
            card, text="", font=(FONT, 8, "bold"), bg="#eff6ff", fg="#1e40af",
            anchor="w", justify="left", padx=8, pady=4,
        )
        self.lbl_trang_thai.pack(fill="x", pady=(6, 4))

        cot = [
            ("ten", "Món", 145, "w"),
            ("sl", "SL", 34, "center"),
            ("don_gia", "Đơn giá", 76, "e"),
            ("thanh_tien", "Thành tiền", 86, "e"),
        ]
        self.tree_hd = ttk.Treeview(
            card, columns=[c[0] for c in cot], show="headings",
            style="C.Treeview", height=6, selectmode="browse",
        )
        for ma, ten, rong, canh in cot:
            self.tree_hd.heading(ma, text=ten)
            self.tree_hd.column(ma, width=rong, anchor=canh, stretch=(ma == "ten"))
        self.tree_hd.pack(fill="both", expand=True)

        sua = tk.Frame(card, bg=TRANG)
        sua.pack(fill="x", pady=(4, 5))
        nut(sua, "➖ Bớt 1", self._bot_mon, "#475569", padx=8).pack(side="left")
        nut(sua, "🗑 Bỏ món", self._bo_mon, "#475569", padx=8).pack(side="left", padx=4)

        # Thanh nhập Mã giảm giá / Voucher (Tính năng điểm cộng)
        v_row = tk.Frame(card, bg="#fffbeb", padx=8, pady=5, bd=1, relief="solid")
        v_row.pack(fill="x", pady=(0, 6))
        tk.Label(v_row, text="🎟 Voucher:", font=(FONT, 8, "bold"), bg="#fffbeb", fg="#92400e").pack(side="left")
        self.var_voucher = tk.StringVar()
        tk.Entry(v_row, textvariable=self.var_voucher, width=12, font=(FONT, 9)).pack(side="left", padx=5)
        nut(v_row, "Áp dụng", self._ap_dung_voucher, "#d97706", padx=8).pack(side="left")
        tk.Button(
            v_row, text="Bỏ", font=(FONT, 8), bg="#f1f5f9", fg="#475569",
            bd=1, padx=6, pady=3, cursor="hand2", command=self._bo_voucher,
        ).pack(side="left", padx=4)
        tk.Label(
            v_row, text="GIAM10 | VIP50K | KHAITRUONG",
            font=(FONT, 7, "italic"), bg="#fffbeb", fg="#b45309",
        ).pack(side="right")

        # Khung tính tiền Live
        tong = tk.Frame(card, bg="#f1f5f9", padx=10, pady=7)
        tong.pack(fill="x")
        tong.columnconfigure(1, weight=1)
        self.lbl_tien = {}
        dong = [
            ("truoc_thue", "Tiền món (trước thuế)"),
            ("thue", "Thuế món ăn (5%–10%)"),
            ("phu_thu", "Phụ thu phòng"),
            ("giam_gia", "Giảm giá VIP / đối tác"),
            ("voucher", "Giảm thêm Voucher"),
            ("tong", "TỔNG CỘNG"),
        ]
        for i, (ma, ten) in enumerate(dong):
            dam = ma == "tong"
            f = (FONT, 11 if dam else 9, "bold" if dam else "normal")
            fg_val = "#16a34a" if dam else ("#b45309" if ma == "voucher" else CHU)
            tk.Label(tong, text=ten, font=f, bg="#f1f5f9", fg=CHU).grid(row=i, column=0, sticky="w")
            self.lbl_tien[ma] = tk.Label(tong, text="0đ", font=f, bg="#f1f5f9", fg=fg_val)
            self.lbl_tien[ma].grid(row=i, column=1, sticky="e")

        # Thanh nút dưới (căn gọn không bị cụt chữ)
        tac_vu = tk.Frame(card, bg=TRANG)
        tac_vu.pack(fill="x", pady=(8, 0))
        nut(tac_vu, "✖ Hủy đơn", self._huy_hoa_don, "#dc2626", padx=8).pack(side="left")
        nut(tac_vu, "💰 Thanh toán", self._thanh_toan, "#16a34a", padx=10).pack(side="right")
        nut(tac_vu, "🧾 Xem bill", self._xem_hoa_don, "#2563eb", padx=8).pack(side="right", padx=5)

    # ==================================================================
    # Nạp dữ liệu & lọc chỉ bàn đã đặt / đang có khách
    # ==================================================================
    def lam_moi(self, chon_ma_ban=None):
        """Đọc lại data/*.json (gọi khi mở tab hoặc bấm Tải lại)."""
        ma_ban = chon_ma_ban or getattr(self.ban, "table_id", None)
        self.du_lieu.tai_lai()

        # Ghép tên khách đang đặt của từng bàn từ datban.json & reservations.json
        self.khach_dat_theo_ban = {}
        for r in load_reservations_from_json():
            if r.get("status") not in ("Đã hủy", "Hoàn thành"):
                tid = r.get("table_id")
                if isinstance(tid, list):
                    tid = tid[0] if tid else ""
                if tid:
                    self.khach_dat_theo_ban[str(tid)] = (
                        r.get("customer_name", ""),
                        r.get("phone", ""),
                    )

        for r in self.du_lieu.doc_phieu_dat():
            st = getattr(r.status, "value", "")
            tid = getattr(r.table, "table_id", None)
            if tid and tid not in self.khach_dat_theo_ban and st not in ("Đã hủy", "Hoàn thành"):
                self.khach_dat_theo_ban[tid] = (
                    getattr(r.customer, "name", ""),
                    getattr(r.customer, "phone", ""),
                )

        self._hien_thuc_don()

        # Nếu nhảy từ Sơ đồ bàn sang 1 bàn đang Trống -> tự bật hiện bàn trống để phục vụ luôn
        if chon_ma_ban:
            target = self.du_lieu.tables.get(chon_ma_ban)
            if target is not None and target.status == TableStatus.TRONG and chon_ma_ban not in self.khach_dat_theo_ban:
                self.var_hien_ban_trong.set(True)

        self._cap_nhat_bo_loc_ban(giu_ma_ban=ma_ban)

    def _cap_nhat_bo_loc_ban(self, giu_ma_ban=None):
        ma_ban = giu_ma_ban or getattr(self.ban, "table_id", None)
        tat_ca = self.du_lieu.ds_ban()
        hien_trong = self.var_hien_ban_trong.get()

        if hien_trong:
            # Hiện bàn có khách + bàn trống (luôn ẩn bàn Bảo trì)
            self.ds_ban = [t for t in tat_ca if t.status != TableStatus.BAO_TRI]
        else:
            # MẶC ĐỊNH: Chỉ hiện bàn đã đặt / đã đặt cọc / đang phục vụ / có hóa đơn mở / có trong datban
            self.ds_ban = [
                t for t in tat_ca
                if t.status in (TableStatus.DA_DAT, TableStatus.DA_DAT_COC, TableStatus.DANG_PHUC_VU)
                or t.table_id in self.khach_dat_theo_ban
                or self.du_lieu.hoa_don_dang_mo(t.table_id) is not None
            ]

        self.cb_ban["values"] = [self._ten_ban(t) for t in self.ds_ban]
        self.ban = next((t for t in self.ds_ban if t.table_id == ma_ban), None)
        if self.ban is None and self.ds_ban:
            self.ban = self.ds_ban[0]

        if self.ban is not None:
            self.cb_ban.current(self.ds_ban.index(self.ban))
            self.order = self.du_lieu.hoa_don_dang_mo(self.ban.table_id)
        else:
            self.cb_ban.set("— Chưa có bàn đặt (tick ô dưới cho khách vãng lai) —")
            self.order = None

        self._hien_hoa_don()

    def _ten_ban(self, t) -> str:
        room = getattr(t, "room", None)
        phong = f"{room.name} ({room.room_type.value})" if room is not None else "?"
        return f"{t.name} · {phong} · {t.status.value}"

    def _khach_theo_ban(self):
        """Tự động tra cứu ngầm khách VIP/đối tác gắn với bàn đang chọn để tự áp ưu đãi khi tính tiền."""
        if self.ban is None:
            return None
        if self.order is not None and self.order.customer is not None:
            return self.order.customer
        khach_info = self.khach_dat_theo_ban.get(self.ban.table_id)
        if not khach_info:
            return None
        ten_dat, sdt_dat = khach_info
        return next(
            (
                c for c in self.du_lieu.customers
                if (sdt_dat and c.phone == sdt_dat)
                or (ten_dat and ten_dat.lower() in c.full_name.lower())
            ),
            None,
        )

    def _hien_thuc_don(self):
        self.tree_mon.delete(*self.tree_mon.get_children())
        loai = self.cb_loai.get()
        danh_muc = DanhMuc(loai) if loai and loai != TAT_CA else None
        ds = self.du_lieu.thuc_don.search(self.var_tim.get(), danh_muc)
        for m in ds:
            self.tree_mon.insert(
                "", "end", iid=m.item_id,
                values=(
                    m.item_id, m.name, m.category.value,
                    tien(m.price), f"{m.tax_rate() * 100:.0f}%", tien(m.get_final_price()),
                ),
            )
        self.card_mon.configure(text=f"Thực đơn ({len(ds)}/{len(self.du_lieu.thuc_don.items)} món)")

    def _tinh_giam_voucher(self, tong_truoc_voucher: float) -> float:
        if not self.voucher_dang_dung or tong_truoc_voucher <= 0:
            return 0.0
        v = VOUCHERS.get(self.voucher_dang_dung)
        if not v:
            return 0.0
        if v["loai"] == "phan_tram":
            return min(round(tong_truoc_voucher * v["gia_tri"], 0), v["toi_da"])
        return min(v["gia_tri"], tong_truoc_voucher)

    def _hien_hoa_don(self):
        self.tree_hd.delete(*self.tree_hd.get_children())
        o = self.order
        if self.ban is None:
            self.lbl_trang_thai.config(text="Chọn bàn đã đặt ở ô phía trên để gọi món.")
        elif o is None:
            self.lbl_trang_thai.config(
                text=f"Bàn {self.ban.name} ({self.ban.status.value}) — Chọn món bên trái để mở hóa đơn."
            )
        else:
            v_tag = f" · Voucher: {self.voucher_dang_dung}" if self.voucher_dang_dung else ""
            self.lbl_trang_thai.config(
                text=f"HĐ {o.order_id} · {o.status} · mở lúc {o.created_at.strftime('%H:%M %d/%m')}{v_tag}"
            )
            for i, ln in enumerate(o.items):
                ten = ln.item.name + (f" ({ln.note})" if ln.note else "")
                self.tree_hd.insert(
                    "", "end", iid=str(i),
                    values=(ten, ln.quantity, tien(ln.item.get_final_price()), tien(ln.get_subtotal())),
                )

        tong_goc = o.get_total() if o else 0.0
        giam_voucher = self._tinh_giam_voucher(tong_goc)
        tong_cuoi = max(0.0, tong_goc - giam_voucher)

        so = {
            "truoc_thue": o.get_subtotal_before_tax() if o else 0,
            "thue": o.get_tax() if o else 0,
            "phu_thu": o.get_room_surcharge() if o else 0,
            "giam_gia": -o.get_discount() if o else 0,
            "voucher": -giam_voucher,
            "tong": tong_cuoi,
        }
        for ma, gia_tri in so.items():
            self.lbl_tien[ma].config(text=tien(gia_tri))

    def _cap_nhat_ten_ban(self):
        vi_tri = self.cb_ban.current()
        self.cb_ban["values"] = [self._ten_ban(t) for t in self.ds_ban]
        if 0 <= vi_tri < len(self.ds_ban):
            self.cb_ban.current(vi_tri)

    # ==================================================================
    # Voucher khuyến mãi
    # ==================================================================
    def _ap_dung_voucher(self):
        ma = self.var_voucher.get().strip().upper()
        if not ma:
            messagebox.showinfo(
                "Mã Voucher",
                "Nhập một trong các mã khuyến mãi sau:\n"
                "• GIAM10 — Giảm 10% (tối đa 300.000đ)\n"
                "• VIP50K — Giảm ngay 50.000đ\n"
                "• KHAITRUONG — Giảm 15% (tối đa 500.000đ)",
                parent=self,
            )
            return
        if ma not in VOUCHERS:
            messagebox.showerror(
                "Mã không hợp lệ",
                f"Mã '{ma}' không tồn tại!\nCác mã hợp lệ: {', '.join(VOUCHERS.keys())}",
                parent=self,
            )
            return
        self.voucher_dang_dung = ma
        self._hien_hoa_don()
        messagebox.showinfo("Áp dụng thành công", f"Đã áp dụng mã {ma}: {VOUCHERS[ma]['mo_ta']}!", parent=self)

    def _bo_voucher(self):
        self.voucher_dang_dung = None
        self.var_voucher.set("")
        self._hien_hoa_don()

    # ==================================================================
    # Gọi món
    # ==================================================================
    def _chon_ban(self):
        i = self.cb_ban.current()
        if i < 0 or i >= len(self.ds_ban):
            return
        self.ban = self.ds_ban[i]
        self.order = self.du_lieu.hoa_don_dang_mo(self.ban.table_id)
        self.voucher_dang_dung = None
        self.var_voucher.set("")
        self._hien_hoa_don()

    def _mon_dang_chon(self):
        chon = self.tree_mon.selection()
        return self.du_lieu.thuc_don.get_item(chon[0]) if chon else None

    def _dam_bao_hoa_don(self) -> bool:
        if self.ban is None:
            messagebox.showwarning("Chưa chọn bàn", "Vui lòng chọn bàn trước khi gọi món.", parent=self)
            return False
        if self.ban.status.value == "Bảo trì":
            messagebox.showwarning("Bàn bảo trì", f"Bàn {self.ban.name} đang bảo trì, không gọi món được.", parent=self)
            return False
        if self.order is None:
            self.order = self.du_lieu.tao_hoa_don(self.ban, self._khach_theo_ban())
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
        room = getattr(self.ban, "room", None)
        if room is None:
            messagebox.showinfo("Gợi ý set món", "Hãy chọn bàn trước để biết loại phòng.", parent=self)
            return
        ds = self.du_lieu.thuc_don.suggest_for_room(room.room_type)
        dong = "\n".join(f"• {m.name} ({m.category.value}) - {tien(m.get_final_price())}" for m in ds)
        tong = self.du_lieu.thuc_don.tinh_tong_set(ds)
        hoi = (
            f"Set món gợi ý cho phòng {room.room_type.value}:\n\n{dong}\n\n"
            f"Tổng set (sau thuế): {tien(tong)}\n\nThêm cả set vào hóa đơn bàn {self.ban.name}?"
        )
        if messagebox.askyesno("Gợi ý set món", hoi, parent=self) and self._dam_bao_hoa_don():
            for m in ds:
                self.order.add_item(m, 1, in_ra=False)
            self.du_lieu.luu_hoa_don(self.order)
            self._hien_hoa_don()

    # ==================================================================
    # Thanh toán / hủy / xem bill / lịch sử hóa đơn
    # ==================================================================
    def _co_hoa_don(self) -> bool:
        if self.order is None or not self.order.items:
            messagebox.showinfo("Hóa đơn trống", "Bàn này chưa có món nào trong hóa đơn.", parent=self)
            return False
        return True

    def _noi_dung_bill(self, order, voucher_code=None, giam_voucher=0.0) -> str:
        text = order.get_invoice_text()
        if voucher_code and giam_voucher > 0:
            tong_sau = max(0.0, order.get_total() - giam_voucher)
            bo_sung = (
                f"\n{'Voucher (' + voucher_code + '):':<38}{-giam_voucher:>15,.0f}đ\n"
                + "=" * 56
                + f"\n{'THỰC THU SAU VOUCHER:':<38}{tong_sau:>15,.0f}đ\n"
                + "=" * 56
            )
            return text + bo_sung
        return text

    def _thanh_toan(self):
        if not self._co_hoa_don():
            return
        o = self.order
        tong_goc = o.get_total()
        giam_voucher = self._tinh_giam_voucher(tong_goc)
        tong_cuoi = max(0.0, tong_goc - giam_voucher)
        dong_v = f"\nGiảm thêm Voucher ({self.voucher_dang_dung}): -{tien(giam_voucher)}" if giam_voucher > 0 else ""

        if not messagebox.askyesno(
            "Thanh toán",
            f"Thanh toán hóa đơn {o.order_id} - bàn {self.ban.name}?{dong_v}\n\n"
            f"THỰC THU: {tien(tong_cuoi)}",
            parent=self,
        ):
            return

        hang_cu = o.customer.vip_tier.value if o.customer is not None else None
        ma_ban_cu = self.ban.table_id
        v_code = self.voucher_dang_dung

        self.du_lieu.thanh_toan(o)

        # Đồng bộ chốt các phiếu đặt đang hoạt động của bàn này trong datban.json -> Hoàn thành
        for r in load_reservations_from_json():
            if r.get("table_id") == ma_ban_cu and r.get("status") not in ("Đã hủy", "Hoàn thành"):
                r["status"] = "Hoàn thành"
                save_reservation_to_json(r)

        self._cua_so_hoa_don(o, voucher_code=v_code, giam_voucher=giam_voucher)

        if o.customer is not None and o.customer.vip_tier.value != hang_cu:
            messagebox.showinfo(
                "Nâng hạng VIP",
                f"🎉 Khách {o.customer.full_name} vừa tự động nâng hạng "
                f"{hang_cu} → {o.customer.vip_tier.value}!",
                parent=self,
            )

        self.voucher_dang_dung = None
        self.var_voucher.set("")
        self.order = None
        self.lam_moi()

    def _huy_hoa_don(self):
        if self.order is None:
            return
        if messagebox.askyesno("Hủy hóa đơn", f"Hủy hóa đơn {self.order.order_id}?", parent=self):
            self.du_lieu.huy_hoa_don(self.order)
            self.voucher_dang_dung = None
            self.var_voucher.set("")
            self.order = None
            self.lam_moi()

    def _xem_hoa_don(self):
        if self._co_hoa_don():
            giam_v = self._tinh_giam_voucher(self.order.get_total())
            self._cua_so_hoa_don(self.order, voucher_code=self.voucher_dang_dung, giam_voucher=giam_v)

    def _cua_so_hoa_don(self, order, voucher_code=None, giam_voucher=0.0):
        win = tk.Toplevel(self)
        win.title(f"Hóa đơn {order.order_id}")
        win.configure(bg=TRANG)
        noi_dung = self._noi_dung_bill(order, voucher_code, giam_voucher)

        txt = tk.Text(win, font=("Consolas", 10), width=60, height=27, bd=0, padx=12, pady=12)
        txt.insert("1.0", noi_dung)
        txt.configure(state="disabled")
        txt.pack(fill="both", expand=True)

        bar = tk.Frame(win, bg=TRANG)
        bar.pack(pady=8)

        def luu_file():
            os.makedirs("output", exist_ok=True)
            path = os.path.join("output", f"hoa_don_{order.order_id}.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write(noi_dung)
            messagebox.showinfo("Đã lưu phiếu", f"Đã xuất hóa đơn ra:\n{os.path.abspath(path)}", parent=win)

        nut(bar, "💾 Lưu bill (.txt)", luu_file, "#16a34a").pack(side="left", padx=6)
        nut(bar, "Đóng", win.destroy, "#475569").pack(side="left", padx=6)
        win.transient(self.winfo_toplevel())

    def _mo_lich_su_hoa_don(self):
        """Mở cửa sổ xem lại toàn bộ lịch sử hóa đơn trong data/orders.json."""
        self.du_lieu.tai_lai()
        win = tk.Toplevel(self)
        win.title("Lịch sử Hóa đơn — RESTO MANAGER")
        win.geometry("760x440")
        win.configure(bg=NEN)
        win.transient(self.winfo_toplevel())

        tk.Label(
            win,
            text="LỊCH SỬ HÓA ĐƠN (Nhấp đúp vào 1 dòng để xem chi tiết & lưu bill)",
            font=(FONT, 10, "bold"), bg="#0f172a", fg=TRANG, pady=10,
        ).pack(fill="x")

        cols = ("ma", "ban", "khach", "so_mon", "tong", "trang_thai")
        tree = ttk.Treeview(win, columns=cols, show="headings", style="C.Treeview")
        for c, t, w, anc in [
            ("ma", "Mã HĐ", 78, "center"),
            ("ban", "Bàn", 120, "w"),
            ("khach", "Khách hàng", 180, "w"),
            ("so_mon", "Số món", 65, "center"),
            ("tong", "Tổng tiền", 115, "e"),
            ("trang_thai", "Trạng thái", 120, "center"),
        ]:
            tree.heading(c, text=t)
            tree.column(c, width=w, anchor=anc)

        order_map = {}
        for o in reversed(self.du_lieu.orders):
            order_map[o.order_id] = o
            ban_str = getattr(o.table, "name", "N/A")
            khach_str = o.customer.full_name if o.customer else "Khách lẻ"
            tree.insert(
                "", "end", iid=o.order_id,
                values=(o.order_id, ban_str, khach_str, len(o.items), tien(o.get_total()), o.status),
            )
        tree.pack(fill="both", expand=True, padx=14, pady=12)

        def xem(event=None):
            sel = tree.selection()
            if sel and sel[0] in order_map:
                self._cua_so_hoa_don(order_map[sel[0]])

        tree.bind("<Double-1>", xem)
        nut(win, "Xem chi tiết hóa đơn đang chọn", xem, "#2563eb").pack(pady=(0, 12))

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

        o_nhap = [
            ("Mã món", tk.Entry(win, textvariable=var_ma, width=26, state="readonly" if sua else "normal")),
            ("Tên món", tk.Entry(win, textvariable=var_ten, width=26)),
            ("Giá gốc (đ)", tk.Entry(win, textvariable=var_gia, width=26)),
            ("Loại món", cb),
        ]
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
                        tao_mon(var_ma.get().strip(), var_ten.get().strip(), gia, cb.get())
                    )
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
    root.geometry("1080x660")
    OrderView(root, role="Admin").pack(fill="both", expand=True)
    root.mainloop()
