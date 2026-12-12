"""
Module: stats_view.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
Bổ sung (Người C): hàng 4 KPI, nút mở Dashboard và nút xuất báo cáo CSV/TXT
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

# Tự động thêm thư mục gốc dự án (nhom11-python04) vào sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from modules.dat_ban import load_reservations_from_json
from tkinter import messagebox

# Phần của Người C: dữ liệu JSON, KPI, dashboard, báo cáo
from modules.views.du_lieu_c import DuLieuC
from modules.thong_ke import ThongKe
from modules.bao_cao import BaoCao

# Fallback Chart Canvas nếu chưa có widget từ Người A
try:
    from views.widgets.stat_chart import StatChart
except (ImportError, ModuleNotFoundError):
    class StatChart(tk.Canvas):
        def __init__(self, parent, width=450, height=300, bg="#ffffff"):
            super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0)

        def draw_bar_chart(self, data_dict, title="Thống Kê"):
            self.delete("all")
            self.create_text(200, 20, text=title, font=("Segoe UI", 11, "bold"), fill="#0f172a")
            if not data_dict:
                return
            x = 50
            max_val = max(data_dict.values()) if data_dict.values() and max(data_dict.values()) > 0 else 1
            for k, v in data_dict.items():
                h = int((v / max_val) * 170)
                self.create_rectangle(x, 230 - h, x + 50, 230, fill="#4f46e5", outline="")
                self.create_text(x + 25, 220 - h, text=str(v), font=("Segoe UI", 9, "bold"), fill="#0f172a")
                self.create_text(x + 25, 245, text=str(k)[:8], font=("Segoe UI", 8), fill="#475569")
                x += 80


class StatsView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self._build_ui()
        self._load_stats_data()
        self._load_kpi()

    def _build_ui(self):
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(
            header,
            text="THỐNG KÊ LƯỢT ĐẶT BÀN THEO DỮ LIỆU JSON",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#0f172a"
        ).pack(side="left")

        # --- Người C: nút Dashboard và Xuất báo cáo ---
        for text, mau, lenh in [
            ("📄 Xuất báo cáo CSV/TXT", "#0f766e", self._xuat_bao_cao),
            ("📊 Mở Dashboard 4 KPI", "#4f46e5", self._mo_dashboard),
            ("Tải lại", "#2563eb", self.lam_moi),
        ]:
            tk.Button(header, text=text, font=("Segoe UI", 9, "bold"), bg=mau, fg="#ffffff",
                      activebackground=mau, activeforeground="#ffffff", bd=0, padx=12, pady=5,
                      cursor="hand2", command=lenh).pack(side="right", padx=4)

        # --- Người C: hàng 4 thẻ KPI ---
        kpi_bar = tk.Frame(self, bg="#f8fafc", padx=25)
        kpi_bar.pack(fill="x", pady=(15, 0))
        self.lbl_kpi = {}
        for i, (ma, ten, mau) in enumerate([
            ("ty_le_su_dung_ban", "Tỷ lệ sử dụng bàn", "#1976D2"),
            ("tong_so_dat_ban", "Tổng số đặt bàn", "#F57C00"),
            ("so_luong_khach_hang", "Số khách hàng", "#7B1FA2"),
            ("doanh_thu", "Doanh thu", "#388E3C"),
        ]):
            the = tk.Frame(kpi_bar, bg=mau, padx=12, pady=10)
            the.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            kpi_bar.columnconfigure(i, weight=1)
            self.lbl_kpi[ma] = tk.Label(the, text="...", font=("Segoe UI", 16, "bold"), bg=mau, fg="#ffffff")
            self.lbl_kpi[ma].pack()
            tk.Label(the, text=ten, font=("Segoe UI", 9), bg=mau, fg="#ffffff").pack()

        body = tk.Frame(self, bg="#f8fafc", padx=25, pady=20)
        body.pack(fill="both", expand=True)

        chart_card = tk.LabelFrame(
            body, text="Lượt Đặt Bàn Theo Trạng Thái",
            font=("Segoe UI", 10, "bold"), bg="#ffffff", padx=15, pady=15
        )
        chart_card.pack(side="left", fill="both", expand=True, padx=(0, 15))

        self.chart = StatChart(chart_card, width=450, height=300, bg="#ffffff")
        self.chart.pack(fill="both", expand=True)

        table_card = tk.LabelFrame(
            body, text="Xếp Hạng Bàn Ăn Được Đặt Nhiều Nhất",
            font=("Segoe UI", 10, "bold"), bg="#ffffff", padx=15, pady=15
        )
        table_card.pack(side="right", fill="both", expand=True)

        self.tree_top = ttk.Treeview(table_card, columns=("rank", "ban", "luot"), show="headings")
        self.tree_top.heading("rank", text="HẠNG")
        self.tree_top.heading("ban", text="TÊN BÀN")
        self.tree_top.heading("luot", text="SỐ LƯỢT ĐẶT")

        self.tree_top.column("rank", width=60, anchor="center")
        self.tree_top.column("ban", width=150)
        self.tree_top.column("luot", width=100, anchor="center")
        self.tree_top.pack(fill="both", expand=True)

    def _load_stats_data(self):
        reservations = load_reservations_from_json()

        status_counts = {}
        table_counts = {}

        for r in reservations:
            st = r.get("status", "Khác")
            status_counts[st] = status_counts.get(st, 0) + 1

            tb = r.get("table_name", r.get("table_id", "Bàn không tên"))
            table_counts[tb] = table_counts.get(tb, 0) + 1

        if not status_counts:
            status_counts = {"Chờ xác nhận": 0, "Đã đặt cọc": 0, "Hoàn thành": 0}

        self.chart.draw_bar_chart(status_counts, title="Thống Kê Trạng Thái Đặt Bàn")

        sorted_tables = sorted(table_counts.items(), key=lambda x: x[1], reverse=True)
        for i, (tb_name, count) in enumerate(sorted_tables[:5], 1):
            self.tree_top.insert("", "end", values=(i, tb_name, count))


    # ==================================================================
    # Phần bổ sung của Người C: 4 KPI, Dashboard, xuất báo cáo
    # ==================================================================
    def lam_moi(self):
        """Tải lại toàn bộ số liệu (gọi khi mở tab hoặc bấm Tải lại)"""
        self.tree_top.delete(*self.tree_top.get_children())
        self._load_stats_data()
        self._load_kpi()

    def _du_lieu_thong_ke(self):
        """Đọc data/*.json -> (phiếu đặt, khách hàng, hóa đơn, bàn) cho ThongKe và BaoCao"""
        du_lieu = DuLieuC()
        return du_lieu.doc_phieu_dat(), du_lieu.customers, du_lieu.orders, du_lieu.ds_ban()

    def _load_kpi(self):
        try:
            kpi = ThongKe.tinh_kpi(*self._du_lieu_thong_ke())
        except Exception as e:  # Không để lỗi dữ liệu làm sập cả tab
            for lbl in self.lbl_kpi.values():
                lbl.config(text="?")
            print(f"⚠️ Không tính được KPI: {e}")
            return
        self.lbl_kpi["ty_le_su_dung_ban"].config(text=f"{kpi['ty_le_su_dung_ban']:.1f}%")
        self.lbl_kpi["tong_so_dat_ban"].config(text=str(kpi["tong_so_dat_ban"]))
        self.lbl_kpi["so_luong_khach_hang"].config(text=str(kpi["so_luong_khach_hang"]))
        self.lbl_kpi["doanh_thu"].config(text=f"{kpi['doanh_thu']:,.0f}đ")

    def _mo_dashboard(self):
        """Mở cửa sổ Dashboard: 4 KPI + biểu đồ đặt bàn 14 ngày, trạng thái bàn,
        loại khách hàng, doanh thu theo loại phòng (vẽ bằng matplotlib)"""
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
        except ImportError:
            messagebox.showerror("Thiếu thư viện", "Chưa cài matplotlib.\n"
                                 "Chạy lệnh: python -m pip install matplotlib", parent=self)
            return

        win = tk.Toplevel(self)
        win.title("Dashboard quản lý nhà hàng")
        win.geometry("1200x780")
        fig = Figure(figsize=(14, 9), dpi=80)
        ThongKe.tao_dashboard(*self._du_lieu_thong_ke(), fig=fig)
        canvas = FigureCanvasTkAgg(fig, master=win)
        NavigationToolbar2Tk(canvas, win).update()   # Thanh công cụ: phóng to, lưu ảnh
        canvas.get_tk_widget().pack(fill="both", expand=True)
        canvas.draw()

    def _xuat_bao_cao(self):
        """Xuất 3 báo cáo vào thư mục output/: CSV đặt bàn, CSV khách hàng, TXT tổng hợp"""
        try:
            files = BaoCao.export_tat_ca(*self._du_lieu_thong_ke(), thu_muc="output")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không xuất được báo cáo: {e}", parent=self)
            return
        ds = "\n".join(f"• {os.path.basename(f)}" for f in files)
        if messagebox.askyesno("Xuất báo cáo",
                               f"Đã xuất báo cáo vào thư mục output/:\n\n{ds}\n\nMở thư mục output?",
                               parent=self):
            thu_muc = os.path.abspath("output")
            if hasattr(os, "startfile"):      # Windows
                os.startfile(thu_muc)
            else:
                messagebox.showinfo("Thư mục báo cáo", thu_muc, parent=self)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Thống kê đặt bàn")
    root.geometry("950x550")
    app = StatsView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()