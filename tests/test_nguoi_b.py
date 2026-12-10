import unittest
from datetime import datetime
import sys, os

# Đảm bảo đường dẫn module
sys.path.insert(0, os.path.abspath("."))

from modules.quan_ly_khach_hang import (
    Customer, CustomerType, VIPTier, QuanLyKhachHang,
    validate_name, validate_phone
)
from modules.chinh_sach_uu_dai import ChinhSachUuDai
from modules.dat_ban import (
    Table, Reservation, ReservationStatus,
    check_time_overlap, tim_kiem_dat_ban
)

class TestNguoiB(unittest.TestCase):

    def test_01_import_chinh_sach_uu_dai(self):
        """Kiểm tra dòng 1 import từ modules.quan_ly_khach_hang hợp lệ"""
        c_vip = Customer("C01", "Nguyễn Văn A", "0912345678", customer_type=CustomerType.VIP, total_spending=25_000_000)
        self.assertEqual(c_vip.get_customer_type(), CustomerType.VIP)
        self.assertEqual(c_vip.vip_tier, VIPTier.GOLD)
        
        discount = ChinhSachUuDai.get_discount_rate(c_vip)
        self.assertEqual(discount, 0.10)
        
        final_price = ChinhSachUuDai.tinh_tien_sau_giam(1_000_000, c_vip)
        self.assertEqual(final_price, 900_000)

    def test_02_validate_ho_ten(self):
        """Kiểm tra validate họ tên khách hàng không chứa số/ký tự đặc biệt"""
        self.assertTrue(validate_name("Nguyễn Thị Rơi"))
        self.assertFalse(validate_name("Nguyễn Văn 123"))
        self.assertFalse(validate_name("Trần@Nam!"))

        with self.assertRaises(ValueError):
            Customer("C02", "Lê Văn 999", "0987654321")

    def test_03_num_guests_exceeds_table_seats(self):
        """Kiểm tra báo lỗi khi số lượng khách vượt quá sức chứa của bàn"""
        table_4 = Table("T01", "Bàn 01", seats=4)
        t_start = datetime(2026, 12, 1, 18, 0)
        t_end = datetime(2026, 12, 1, 20, 0)

        # 4 khách -> Hợp lệ
        res = Reservation("R01", "C01", "Nguyễn Văn A", "0912345678", table_4, t_start, t_end, num_guests=4)
        self.assertEqual(res.num_guests, 4)

        # 6 khách -> Vượt quá 4 chỗ -> Văng ValueError
        with self.assertRaises(ValueError):
            Reservation("R02", "C01", "Nguyễn Văn A", "0912345678", table_4, t_start, t_end, num_guests=6)

    def test_04_calculate_deposit_does_not_change_status(self):
        """Kiểm tra calculate_deposit() trả về số tiền cọc mà KHÔNG tự đổi status = DA_COC"""
        table_vip = Table("VIP1", "Phòng VIP 1", seats=10, is_vip=True)
        t_start = datetime(2026, 12, 1, 18, 0)
        t_end = datetime(2026, 12, 1, 20, 0)
        
        res = Reservation("R03", "C01", "Nguyễn Văn A", "0912345678", table_vip, t_start, t_end, num_guests=8, status=ReservationStatus.CHO_XAC_NHAN)
        deposit = res.calculate_deposit(estimated_total=2_000_000)
        
        self.assertEqual(deposit, 1_000_000)
        self.assertEqual(res.status, ReservationStatus.CHO_XAC_NHAN)

    def test_05_check_time_overlap_ignore_cancelled_and_completed(self):
        """Kiểm tra check_time_overlap() bỏ qua các đơn có trạng thái DA_HUY hoặc HOAN_THANH"""
        table_1 = Table("T01", "Bàn 01", seats=4)
        t_start1 = datetime(2026, 12, 1, 18, 0)
        t_end1 = datetime(2026, 12, 1, 20, 0)
        
        # Đơn 1 bị trùng giờ nhưng đã HỦY
        res_cancelled = Reservation("R01", "C01", "Khách A", "0912345678", table_1, t_start1, t_end1, 2, status=ReservationStatus.DA_HUY)
        
        # Đơn 2 đặt mới trùng khung giờ
        t_start2 = datetime(2026, 12, 1, 19, 0)
        t_end2 = datetime(2026, 12, 1, 21, 0)
        res_new = Reservation("R02", "C02", "Khách B", "0987654321", table_1, t_start2, t_end2, 2, status=ReservationStatus.CHO_XAC_NHAN)

        # Không bị đè trùng giờ vì Đơn 1 đã HỦY
        self.assertFalse(check_time_overlap(res_cancelled, res_new))

    def test_06_tim_kiem_khach_hang_va_dat_ban(self):
        """Kiểm tra hàm tìm kiếm khách hàng và đặt bàn"""
        qlkh = QuanLyKhachHang()
        c1 = Customer("C01", "Nguyễn Văn An", "0912345678")
        qlkh.add_customer(c1)
        self.assertEqual(len(qlkh.tim_kiem_khach_hang("0912345678")), 1)

        table = Table("T01", "Bàn 01", seats=4)
        r1 = Reservation("R01", "C01", "Nguyễn Văn An", "0912345678", table, datetime(2026, 12, 1, 18, 0), datetime(2026, 12, 1, 20, 0), 2)
        self.assertEqual(len(tim_kiem_dat_ban([r1], keyword="An")), 1)

if __name__ == "__main__":
    unittest.main()