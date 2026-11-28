"""
Test tích hợp toàn hệ thống (module A + B + C + dữ liệu mẫu).
Tự bỏ qua (skip) nếu code của Người A, B chưa được gộp vào nhánh hiện tại.
Chạy:  python -m unittest tests/test_tich_hop.py -v
"""
import os
import tempfile
import unittest
from collections import Counter

import matplotlib
matplotlib.use("Agg")

try:
    from seed_data import tao_du_lieu_mau, luu_vao_database
    from modules.quan_ly_ban_phong import RoomType, TableStatus
    from modules.quan_ly_khach_hang import CustomerType, VIPTier
    from modules.dat_ban import Reservation
    CO_DU_MODULE = True
except ImportError:
    CO_DU_MODULE = False

from modules import thong_ke
from modules.thong_ke import ThongKe
from modules.bao_cao import BaoCao
from modules.hoa_don import Order
from modules.database_c import ThucDonDatabase


@unittest.skipUnless(CO_DU_MODULE, "Chưa có code Người A/B trong nhánh này")
class TestTichHop(unittest.TestCase):

    def setUp(self):
        self.data = tao_du_lieu_mau()

    def test_du_lieu_mau_dung_so_luong(self):
        d = self.data
        self.assertEqual(Counter(r.room_type for r in d.rooms),
                         {RoomType.VIP: 2, RoomType.HOI_NGHI: 1, RoomType.GIA_DINH: 1, RoomType.THUONG: 2})
        self.assertEqual(len(d.tables), 20)
        self.assertEqual(len(d.customers), 5)
        self.assertEqual({c.customer_type for c in d.customers}, set(CustomerType))
        self.assertEqual({c.vip_tier for c in d.customers}, set(VIPTier))
        self.assertEqual(len(d.thuc_don.items), 30)
        self.assertEqual(len(d.reservations), 10)
        self.assertEqual(len(d.users.users), 4)

    def test_dat_ban_mau_khong_trung_gio(self):
        ds = [r for r in self.data.reservations if r.status.value != "Đã hủy"]
        for i, a in enumerate(ds):
            for b in ds[i + 1:]:
                self.assertFalse(a.check_time_overlap(b), f"{a.reservation_id} trùng {b.reservation_id}")

    def test_hoa_don_phong_vip_co_phu_thu_va_giam_gia(self):
        hd = next(o for o in self.data.orders if o.order_id == "HD001")
        self.assertEqual(hd.table.room.room_type, RoomType.VIP)
        self.assertGreater(hd.get_room_surcharge(), 0)
        self.assertGreater(hd.get_discount(), 0)            # Khách Diamond giảm 15%

    def test_luong_goi_mon_thanh_toan(self):
        d = self.data
        ban = d.tim_ban("B11")
        khach = d.tim_khach("KH04")
        truoc = khach.total_spent
        order = Order(d.ma_hoa_don_moi(), ban, khach)
        order.add_item(d.thuc_don.get_item("M06"), 2, in_ra=False)
        tong = order.pay(in_ra=False)
        self.assertEqual(khach.total_spent, truoc + tong)
        d.orders.append(order)

    def test_thong_ke_bao_cao_database(self):
        d = self.data
        kpi = ThongKe.tinh_kpi(d.reservations, d.customers, d.orders, d.tables)
        self.assertEqual(kpi["tong_so_dat_ban"], 10)
        self.assertGreater(kpi["doanh_thu"], 0)
        self.assertEqual(set(ThongKe.doanh_thu_theo_loai_phong(d.orders)),
                         {"VIP", "Hội nghị", "Gia đình", "Thường"})

        with tempfile.TemporaryDirectory() as tmp:
            thong_ke.THU_MUC_ANH = tmp
            try:
                for p in ThongKe.ve_tat_ca(d.reservations, d.customers, d.orders, d.tables):
                    self.assertTrue(os.path.exists(p))
            finally:
                thong_ke.THU_MUC_ANH = "output"
            for p in BaoCao.export_tat_ca(d.reservations, d.customers, d.orders, d.tables, thu_muc=tmp):
                self.assertTrue(os.path.getsize(p) > 0)

            db_path = os.path.join(tmp, "restaurant.db")
            luu_vao_database(d, db_path)
            db = ThucDonDatabase(db_path)
            self.assertEqual(len(db.load_menu()), 30)
            self.assertEqual(len(db.load_orders()), len(d.orders))
            db.close()


if __name__ == "__main__":
    unittest.main()
