"""
Module Thống kê & Dashboard - Nhiệm vụ 3 (Người C)

- 4 KPI: tỷ lệ sử dụng bàn, tổng số đặt bàn, số lượng khách hàng, doanh thu
- 3 biểu đồ: đường (đặt bàn 14 ngày), tròn (trạng thái bàn), tròn (loại khách hàng)
- Thêm: Top 5 khách hàng thân thiết, doanh thu theo loại phòng
- ve_dashboard(): gộp 4 KPI + các biểu đồ vào 1 màn hình

Ảnh biểu đồ được lưu vào thư mục output/.
"""
import os
from datetime import datetime, timedelta
from typing import Dict, List

import matplotlib.pyplot as plt

THU_MUC_ANH = "output"

# Trạng thái bàn được xem là "đang sử dụng" (đã có khách đặt hoặc đang phục vụ)
TRANG_THAI_DANG_SU_DUNG = ("Đang phục vụ", "Đã đặt", "Đã đặt cọc")

# Màu theo trạng thái bàn (giống TableWidget của Người A)
MAU_TRANG_THAI = {
    "Trống": "#4CAF50",
    "Đã đặt": "#FF9800",
    "Đang phục vụ": "#F44336",
    "Đã đặt cọc": "#2196F3",
    "Bảo trì": "#9E9E9E",
}
MAU_LOAI_KHACH = {"VIP": "#FFC107", "Vãng lai": "#90A4AE", "Đối tác": "#3F51B5"}


def _gia_tri(x):
    """Lấy .value của Enum, nếu không phải Enum thì trả về chính nó"""
    return getattr(x, "value", x)


def _duong_dan(ten_file: str) -> str:
    os.makedirs(THU_MUC_ANH, exist_ok=True)
    return os.path.join(THU_MUC_ANH, ten_file)


def _da_thanh_toan(order) -> bool:
    return getattr(order, "status", "") == "Đã thanh toán"


class ThongKe:
    """Thống kê và Dashboard"""

    # ------------------------------------------------------------------
    # Tính số liệu
    # ------------------------------------------------------------------
    @staticmethod
    def tinh_kpi(reservations: list, customers: list, orders: list, tables: list) -> Dict[str, float]:
        """Tính 4 KPI tổng quan (doanh thu chỉ tính hóa đơn đã thanh toán)"""
        kpi = {
            "ty_le_su_dung_ban": 0.0,
            "tong_so_dat_ban": len(reservations),
            "so_luong_khach_hang": len(customers),
            "doanh_thu": sum(o.get_total() for o in orders if _da_thanh_toan(o)),
        }
        ban_dang_dung = sum(1 for t in tables if _gia_tri(t.status) in TRANG_THAI_DANG_SU_DUNG)
        if tables:
            kpi["ty_le_su_dung_ban"] = round(ban_dang_dung / len(tables) * 100, 1)
        return kpi

    @staticmethod
    def dem_trang_thai_ban(tables: list) -> Dict[str, int]:
        """Đếm số bàn theo từng trạng thái"""
        ket_qua: Dict[str, int] = {}
        for t in tables:
            trang_thai = _gia_tri(t.status)
            ket_qua[trang_thai] = ket_qua.get(trang_thai, 0) + 1
        return ket_qua

    @staticmethod
    def dem_dat_ban_theo_ngay(reservations: list, so_ngay: int = 14, hom_nay=None):
        """Số phiếu đặt bàn mỗi ngày trong `so_ngay` ngày gần nhất -> (ds ngày, ds số lượng)"""
        hom_nay = hom_nay or datetime.now()
        ngay_list, so_luong_list = [], []
        for i in range(so_ngay - 1, -1, -1):
            ngay = (hom_nay - timedelta(days=i)).date()
            ngay_list.append(ngay.strftime("%d/%m"))
            so_luong_list.append(sum(1 for r in reservations if r.booking_datetime.date() == ngay))
        return ngay_list, so_luong_list

    @staticmethod
    def phan_loai_khach_hang(customers: list) -> Dict[str, int]:
        """Đếm số khách theo loại: VIP / Vãng lai / Đối tác"""
        ket_qua: Dict[str, int] = {}
        for c in customers:
            loai = _gia_tri(c.customer_type)
            ket_qua[loai] = ket_qua.get(loai, 0) + 1
        return ket_qua

    @staticmethod
    def doanh_thu_theo_loai_phong(orders: list) -> Dict[str, float]:
        """Doanh thu (hóa đơn đã thanh toán) theo loại phòng: VIP, Thường, ..."""
        ket_qua: Dict[str, float] = {}
        for o in orders:
            if not _da_thanh_toan(o):
                continue
            room = getattr(o.table, "room", None)
            loai = _gia_tri(room.room_type) if room is not None else "Không rõ"
            ket_qua[loai] = ket_qua.get(loai, 0) + o.get_total()
        return ket_qua

    @staticmethod
    def top_5_khach_thiet_than(customers: list, in_ra: bool = True) -> List:
        """Top 5 khách hàng theo tổng chi tiêu"""
        top = sorted(customers, key=lambda c: c.total_spent, reverse=True)[:5]
        if in_ra:
            print("\n🏆 TOP 5 KHÁCH HÀNG THÂN THIẾT:")
            print("-" * 50)
            for i, c in enumerate(top, 1):
                print(f"{i}. {c.name} - {c.total_spent:,.0f}đ ({_gia_tri(c.vip_tier)})")
        return top

    @staticmethod
    def in_kpi(kpi: Dict[str, float]):
        """In 4 KPI ra màn hình"""
        print("\n📊 DASHBOARD - 4 KPI TỔNG QUAN")
        print("-" * 50)
        print(f"Tỷ lệ sử dụng bàn/phòng : {kpi['ty_le_su_dung_ban']:.1f}%")
        print(f"Tổng số đặt bàn         : {kpi['tong_so_dat_ban']}")
        print(f"Số lượng khách hàng     : {kpi['so_luong_khach_hang']}")
        print(f"Doanh thu               : {kpi['doanh_thu']:,.0f}đ")

    # ------------------------------------------------------------------
    # Vẽ trên một ô biểu đồ (ax) - dùng chung cho ảnh lẻ và dashboard
    # ------------------------------------------------------------------
    @staticmethod
    def _ve_tron(ax, dem: Dict[str, int], bang_mau: Dict[str, str]):
        """Biểu đồ tròn: % ghi trong lát (bỏ lát quá nhỏ), chú thích đặt bên dưới"""
        lat, _, _ = ax.pie(list(dem.values()), startangle=90, counterclock=False,
                           colors=[bang_mau.get(k, "#BDBDBD") for k in dem],
                           autopct=lambda pct: f"{pct:.0f}%" if pct >= 8 else "",
                           wedgeprops={"edgecolor": "white"})
        ax.legend(lat, [f"{k} ({v})" for k, v in dem.items()], loc="upper center",
                  bbox_to_anchor=(0.5, 0.02), ncol=2, fontsize=8, frameon=False)
        ax.axis("equal")

    @staticmethod
    def _ve_trang_thai_ban(ax, tables):
        dem = ThongKe.dem_trang_thai_ban(tables)
        if not dem:
            ax.text(0.5, 0.5, "Chưa có bàn", ha="center", va="center")
        else:
            ThongKe._ve_tron(ax, dem, MAU_TRANG_THAI)
        ax.set_title("Trạng thái bàn hiện tại")

    @staticmethod
    def _ve_dat_ban_14_ngay(ax, reservations):
        ngay_list, so_luong = ThongKe.dem_dat_ban_theo_ngay(reservations)
        ax.plot(ngay_list, so_luong, marker="o", color="#1976D2")
        ax.set_title("Số lượng đặt bàn 14 ngày gần nhất")
        ax.set_xlabel("Ngày")
        ax.set_ylabel("Số phiếu")
        ax.set_ylim(bottom=0)
        ax.yaxis.get_major_locator().set_params(integer=True)
        ax.tick_params(axis="x", rotation=45, labelsize=8)
        ax.grid(True, alpha=0.3)

    @staticmethod
    def _ve_loai_khach(ax, customers):
        dem = ThongKe.phan_loai_khach_hang(customers)
        if not dem:
            ax.text(0.5, 0.5, "Chưa có khách", ha="center", va="center")
        else:
            ThongKe._ve_tron(ax, dem, MAU_LOAI_KHACH)
        ax.set_title("Phân loại khách hàng")

    @staticmethod
    def _ve_doanh_thu_loai_phong(ax, orders):
        dt = ThongKe.doanh_thu_theo_loai_phong(orders)
        loai = list(dt.keys()) or ["(chưa có)"]
        gia_tri = [v / 1_000_000 for v in dt.values()] or [0]
        cot = ax.bar(loai, gia_tri, color="#26A69A")
        ax.bar_label(cot, fmt="%.2f")
        ax.margins(y=0.15)
        ax.set_title("Doanh thu theo loại phòng (triệu đồng)")
        ax.grid(True, axis="y", alpha=0.3)

    # ------------------------------------------------------------------
    # Lưu từng biểu đồ ra file PNG
    # ------------------------------------------------------------------
    @staticmethod
    def _luu(fig, ten_file: str) -> str:
        path = _duong_dan(ten_file)
        fig.tight_layout()
        fig.savefig(path, dpi=110)
        plt.close(fig)
        print(f"✅ Đã lưu biểu đồ: {path}")
        return path

    @staticmethod
    def ve_bieu_do_trang_thai_ban(tables: list) -> str:
        """Biểu đồ tròn trạng thái bàn"""
        fig, ax = plt.subplots(figsize=(6, 6))
        ThongKe._ve_trang_thai_ban(ax, tables)
        return ThongKe._luu(fig, "bieu_do_trang_thai_ban.png")

    @staticmethod
    def ve_bieu_do_dat_ban_14_ngay(reservations: list) -> str:
        """Biểu đồ đường đặt bàn 14 ngày gần nhất"""
        fig, ax = plt.subplots(figsize=(10, 5))
        ThongKe._ve_dat_ban_14_ngay(ax, reservations)
        return ThongKe._luu(fig, "bieu_do_dat_ban_14_ngay.png")

    @staticmethod
    def ve_bieu_do_loai_khach(customers: list) -> str:
        """Biểu đồ tròn tỷ lệ VIP / vãng lai / đối tác"""
        fig, ax = plt.subplots(figsize=(6, 6))
        ThongKe._ve_loai_khach(ax, customers)
        return ThongKe._luu(fig, "bieu_do_loai_khach.png")

    @staticmethod
    def ve_bieu_do_doanh_thu_loai_phong(orders: list) -> str:
        """Biểu đồ cột doanh thu theo loại phòng"""
        fig, ax = plt.subplots(figsize=(7, 5))
        ThongKe._ve_doanh_thu_loai_phong(ax, orders)
        return ThongKe._luu(fig, "bieu_do_doanh_thu_loai_phong.png")

    # ------------------------------------------------------------------
    # Dashboard tổng hợp: 4 KPI + 4 biểu đồ trên 1 cửa sổ
    # ------------------------------------------------------------------
    @staticmethod
    def tao_dashboard(reservations: list, customers: list, orders: list, tables: list, fig=None):
        """Vẽ dashboard (4 KPI + 4 biểu đồ) lên figure và trả về figure.
        Giao diện Tkinter truyền vào một matplotlib.figure.Figure để nhúng vào cửa sổ."""
        kpi = ThongKe.tinh_kpi(reservations, customers, orders, tables)
        if fig is None:
            fig = plt.figure(figsize=(14, 9))
        fig.suptitle("DASHBOARD QUẢN LÝ NHÀ HÀNG", fontsize=16, fontweight="bold")
        luoi = fig.add_gridspec(3, 4, height_ratios=[0.45, 1, 1])

        the_kpi = [
            ("Tỷ lệ sử dụng bàn", f"{kpi['ty_le_su_dung_ban']:.1f}%", "#1976D2"),
            ("Tổng số đặt bàn", f"{kpi['tong_so_dat_ban']}", "#F57C00"),
            ("Số khách hàng", f"{kpi['so_luong_khach_hang']}", "#7B1FA2"),
            ("Doanh thu", f"{kpi['doanh_thu']:,.0f}đ", "#388E3C"),
        ]
        for i, (ten, gia_tri, mau) in enumerate(the_kpi):
            ax = fig.add_subplot(luoi[0, i])
            ax.set_facecolor(mau)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.text(0.5, 0.65, gia_tri, ha="center", va="center", fontsize=17,
                    fontweight="bold", color="white", transform=ax.transAxes)
            ax.text(0.5, 0.25, ten, ha="center", va="center", fontsize=11,
                    color="white", transform=ax.transAxes)

        ThongKe._ve_dat_ban_14_ngay(fig.add_subplot(luoi[1, :]), reservations)
        ThongKe._ve_trang_thai_ban(fig.add_subplot(luoi[2, 0]), tables)
        ThongKe._ve_loai_khach(fig.add_subplot(luoi[2, 1]), customers)
        ThongKe._ve_doanh_thu_loai_phong(fig.add_subplot(luoi[2, 2:]), orders)

        fig.tight_layout()
        return fig

    @staticmethod
    def ve_dashboard(reservations: list, customers: list, orders: list, tables: list,
                     hien_thi: bool = False) -> str:
        """Vẽ dashboard, lưu output/dashboard.png. hien_thi=True để mở cửa sổ xem"""
        fig = ThongKe.tao_dashboard(reservations, customers, orders, tables)
        path = _duong_dan("dashboard.png")
        fig.savefig(path, dpi=110)
        print(f"✅ Đã lưu dashboard: {path}")
        if hien_thi:
            plt.show()
        plt.close(fig)
        return path

    @staticmethod
    def ve_tat_ca(reservations: list, customers: list, orders: list, tables: list) -> List[str]:
        """Lưu toàn bộ biểu đồ lẻ + dashboard, trả về danh sách đường dẫn ảnh"""
        return [
            ThongKe.ve_bieu_do_dat_ban_14_ngay(reservations),
            ThongKe.ve_bieu_do_trang_thai_ban(tables),
            ThongKe.ve_bieu_do_loai_khach(customers),
            ThongKe.ve_bieu_do_doanh_thu_loai_phong(orders),
            ThongKe.ve_dashboard(reservations, customers, orders, tables),
        ]
