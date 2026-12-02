"""
Module Báo cáo - Nhiệm vụ 3 (Người C)

Xuất báo cáo ra thư mục output/:
- CSV đặt bàn, CSV khách hàng (encoding utf-8-sig để Excel đọc đúng tiếng Việt)
- TXT tổng hợp (KPI, doanh thu theo loại phòng, top khách hàng, chi tiết đặt bàn)
"""
import csv
import os
from datetime import datetime
from typing import Optional

from modules.thong_ke import ThongKe

THU_MUC_BAO_CAO = "output"


def _gia_tri(x):
    return getattr(x, "value", x)


def _duong_dan(ten_file: str, thu_muc: Optional[str]) -> str:
    thu_muc = thu_muc or THU_MUC_BAO_CAO
    os.makedirs(thu_muc, exist_ok=True)
    return os.path.join(thu_muc, ten_file)


class BaoCao:
    """Xuất báo cáo CSV và TXT"""

    @staticmethod
    def export_csv(reservations: list, filename: str = "bao_cao_dat_ban.csv",
                   thu_muc: Optional[str] = None) -> str:
        """Xuất báo cáo đặt bàn ra CSV"""
        filepath = _duong_dan(filename, thu_muc)
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Mã đặt", "Khách hàng", "SĐT", "Bàn", "Phòng", "Ngày giờ",
                             "Số giờ", "Số khách", "Trạng thái", "Tiền cọc"])
            for r in sorted(reservations, key=lambda x: x.booking_datetime):
                room = getattr(r.table, "room", None)
                writer.writerow([
                    r.reservation_id,
                    r.customer.name if r.customer else "N/A",
                    r.customer.phone if r.customer else "",
                    r.table.name,
                    room.name if room is not None else "",
                    r.booking_datetime.strftime("%d/%m/%Y %H:%M"),
                    r.duration_hours,
                    r.num_guests,
                    _gia_tri(r.status),
                    f"{r.deposit:,.0f}đ",
                ])
        print(f"✅ Đã xuất CSV đặt bàn: {filepath}")
        return filepath

    @staticmethod
    def export_customers_csv(customers: list, filename: str = "bao_cao_khach_hang.csv",
                             thu_muc: Optional[str] = None) -> str:
        """Xuất danh sách khách hàng ra CSV"""
        filepath = _duong_dan(filename, thu_muc)
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Mã KH", "Họ tên", "SĐT", "Email", "Loại khách",
                             "Hạng VIP", "Tổng chi tiêu", "Giảm giá"])
            for c in sorted(customers, key=lambda x: x.customer_id):
                writer.writerow([
                    c.customer_id, c.name, c.phone, c.email,
                    _gia_tri(c.customer_type), _gia_tri(c.vip_tier),
                    f"{c.total_spent:,.0f}đ", f"{c.get_discount() * 100:.0f}%",
                ])
        print(f"✅ Đã xuất CSV khách hàng: {filepath}")
        return filepath

    @staticmethod
    def export_txt(reservations: list, customers: list, orders: Optional[list] = None,
                   tables: Optional[list] = None, filename: str = "bao_cao_tong_hop.txt",
                   thu_muc: Optional[str] = None) -> str:
        """Xuất báo cáo tổng hợp ra TXT"""
        orders = orders or []
        tables = tables or []
        filepath = _duong_dan(filename, thu_muc)
        kpi = ThongKe.tinh_kpi(reservations, customers, orders, tables)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("BÁO CÁO TỔNG HỢP HỆ THỐNG QUẢN LÝ NHÀ HÀNG\n")
            f.write(f"Ngày xuất: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
            f.write("=" * 60 + "\n\n")

            f.write("1. KPI TỔNG QUAN\n" + "-" * 60 + "\n")
            f.write(f"Tỷ lệ sử dụng bàn/phòng : {kpi['ty_le_su_dung_ban']:.1f}%\n")
            f.write(f"Tổng số phiếu đặt       : {kpi['tong_so_dat_ban']}\n")
            f.write(f"Tổng số khách hàng      : {kpi['so_luong_khach_hang']}\n")
            f.write(f"Doanh thu               : {kpi['doanh_thu']:,.0f}đ\n\n")

            f.write("2. DOANH THU THEO LOẠI PHÒNG\n" + "-" * 60 + "\n")
            doanh_thu = ThongKe.doanh_thu_theo_loai_phong(orders)
            if not doanh_thu:
                f.write("(Chưa có hóa đơn đã thanh toán)\n")
            for loai, tien in sorted(doanh_thu.items(), key=lambda x: -x[1]):
                f.write(f"- {loai:<20}: {tien:,.0f}đ\n")
            f.write("\n")

            f.write("3. PHÂN LOẠI KHÁCH HÀNG\n" + "-" * 60 + "\n")
            for loai, so in ThongKe.phan_loai_khach_hang(customers).items():
                f.write(f"- {loai:<20}: {so} khách\n")
            f.write("\n")

            f.write("4. TOP 5 KHÁCH HÀNG THÂN THIẾT\n" + "-" * 60 + "\n")
            for i, c in enumerate(ThongKe.top_5_khach_thiet_than(customers, in_ra=False), 1):
                f.write(f"{i}. {c.name} - {c.total_spent:,.0f}đ ({_gia_tri(c.vip_tier)})\n")
            f.write("\n")

            f.write("5. CHI TIẾT ĐẶT BÀN\n" + "-" * 60 + "\n")
            for r in sorted(reservations, key=lambda x: x.booking_datetime):
                f.write(f"- {r.reservation_id}: {r.customer.name if r.customer else 'N/A'} "
                        f"tại {r.table.name} lúc {r.booking_datetime.strftime('%d/%m/%Y %H:%M')} "
                        f"({_gia_tri(r.status)})\n")

        print(f"✅ Đã xuất TXT: {filepath}")
        return filepath

    @staticmethod
    def export_tat_ca(reservations: list, customers: list, orders: Optional[list] = None,
                      tables: Optional[list] = None, thu_muc: Optional[str] = None) -> list:
        """Xuất cả 3 báo cáo: CSV đặt bàn, CSV khách hàng, TXT tổng hợp"""
        return [
            BaoCao.export_csv(reservations, thu_muc=thu_muc),
            BaoCao.export_customers_csv(customers, thu_muc=thu_muc),
            BaoCao.export_txt(reservations, customers, orders, tables, thu_muc=thu_muc),
        ]
