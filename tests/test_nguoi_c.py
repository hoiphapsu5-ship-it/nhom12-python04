"""
Unit test Nhiệm vụ 3 (Người C): đa hình thuế suất, tính giá, thực đơn, hóa đơn,
thống kê, báo cáo, database.
Test này KHÔNG cần code của Người A, B (dùng đối tượng giả lập).
Chạy:  python -m unittest tests/test_nguoi_c.py -v
"""
import csv
import enum
import os
import tempfile
import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace

import matplotlib
matplotlib.use("Agg")  # Vẽ biểu đồ không cần mở cửa sổ

from modules import thong_ke
from modules.thuc_don import (Appetizer, MainCourse, Dessert, Beverage, DanhMuc, MenuItem,
                              SAMPLE_MENU, ThucDonManager, tao_mon, tao_thuc_don_mau)
from modules.hoa_don import Order, OrderItem, DA_THANH_TOAN
from modules.thong_ke import ThongKe
from modules.bao_cao import BaoCao
from modules.database_c import ThucDonDatabase


# ---------- Đối tượng giả lập module của Người A và B ----------
class FakeRoomType(enum.Enum):
    VIP = "VIP"
    THUONG = "Thường"


class FakeRoom:
    def __init__(self, room_type, rate):
        self.name = f"Phòng {room_type.value}"
        self.room_type = room_type
        self.rate = rate

    def get_surcharge(self, amount):
        return amount * self.rate


class FakeCustomer:
    def __init__(self, cid, name, loai, total_spent, discount=0.0):
        self.customer_id, self.name = cid, name
        self.phone, self.email = "0901234567", f"{cid}@test.com"
        self.customer_type = SimpleNamespace(value=loai)
        self.total_spent = total_spent
        self.vip_tier = SimpleNamespace(value="Gold" if discount else "Standard")
        self._discount = discount

    def get_discount(self):
        return self._discount

    def add_spending(self, amount):
        self.total_spent += amount


def fake_table(name, room, status="Trống"):
    return SimpleNamespace(table_id=name, name=name, room=room, status=SimpleNamespace(value=status))


class TestDaHinhVaGia(unittest.TestCase):

    def test_da_hinh_thue_suat(self):
        """Test đa hình tax_rate() cho 4 loại món"""
        khai_vi = Appetizer("M01", "Gỏi cuốn", 45000, DanhMuc.KHAI_VI)
        mon_chinh = MainCourse("M06", "Bò lúc lắc", 180000, DanhMuc.MON_CHINH)
        trang_mieng = Dessert("M16", "Chè ba màu", 35000, DanhMuc.TRANG_MIENG)
        do_uong = Beverage("M21", "Coca Cola", 25000, DanhMuc.DO_UONG)

        self.assertEqual(khai_vi.tax_rate(), 0.05)      # 5%
        self.assertEqual(mon_chinh.tax_rate(), 0.08)    # 8%
        self.assertEqual(trang_mieng.tax_rate(), 0.05)  # 5%
        self.assertEqual(do_uong.tax_rate(), 0.10)      # 10%

    def test_da_hinh_qua_lop_cha(self):
        """Gọi cùng 1 phương thức trên danh sách MenuItem -> mỗi lớp con trả kết quả riêng"""
        mon = [Appetizer("A", "a", 100, DanhMuc.KHAI_VI), MainCourse("B", "b", 100, DanhMuc.MON_CHINH),
               Dessert("C", "c", 100, DanhMuc.TRANG_MIENG), Beverage("D", "d", 100, DanhMuc.DO_UONG)]
        self.assertEqual([m.get_final_price() for m in mon], [105.0, 108.0, 105.0, 110.0])
        self.assertTrue(all(isinstance(m, MenuItem) for m in mon))

    def test_tinh_gia_cuoi(self):
        """Test get_final_price() = price * (1 + tax_rate())"""
        do_uong = Beverage("M21", "Coca Cola", 25000, DanhMuc.DO_UONG)
        self.assertEqual(do_uong.get_final_price(), 27500.0)       # 25000 * 1.10
        self.assertEqual(do_uong.get_tax_amount(), 2500.0)

    def test_khong_tao_duoc_lop_truu_tuong(self):
        with self.assertRaises(TypeError):
            MenuItem("X", "X", 1000, DanhMuc.KHAI_VI)

    def test_gia_am_bao_loi(self):
        with self.assertRaises(ValueError):
            Appetizer("X", "X", -1, DanhMuc.KHAI_VI)

    def test_tao_mon_dung_lop_con(self):
        self.assertIsInstance(tao_mon("X", "Bia", 20000, "Đồ uống"), Beverage)
        self.assertIsInstance(tao_mon("Y", "Bò", 20000, DanhMuc.MON_CHINH), MainCourse)

    def test_du_lieu_mau_30_mon_4_loai(self):
        self.assertEqual(len(SAMPLE_MENU), 30)
        self.assertEqual({m.category for m in SAMPLE_MENU}, set(DanhMuc))
        self.assertEqual(len({m.item_id for m in SAMPLE_MENU}), 30)


class TestThucDonManager(unittest.TestCase):

    def setUp(self):
        self.td = tao_thuc_don_mau()

    def test_crud(self):
        self.td.add_item(Dessert("M31", "Bánh bông lan", 30000, DanhMuc.TRANG_MIENG))
        self.assertEqual(len(self.td.items), 31)
        with self.assertRaises(ValueError):
            self.td.add_item(Dessert("M31", "Trùng mã", 1, DanhMuc.TRANG_MIENG))

        # Đổi danh mục -> đổi lớp con -> đổi thuế suất
        mon = self.td.update_item("M31", price=40000, category=DanhMuc.DO_UONG)
        self.assertIsInstance(mon, Beverage)
        self.assertEqual(mon.get_final_price(), 44000.0)

        self.assertTrue(self.td.delete_item("M31"))
        self.assertFalse(self.td.delete_item("M31"))
        with self.assertRaises(KeyError):
            self.td.update_item("M99", name="Không có")

    def test_tim_kiem(self):
        ket_qua = self.td.search("bò")
        self.assertTrue(ket_qua)
        self.assertTrue(all("bò" in m.name.lower() for m in ket_qua))
        self.assertEqual(len(self.td.search(category=DanhMuc.DO_UONG)), 10)
        self.assertEqual([m.item_id for m in self.td.search("m2", DanhMuc.KHAI_VI)], [])

    def test_goi_y_phong_vip_la_set_cao_cap(self):
        vip = self.td.suggest_for_room("VIP")
        thuong = self.td.suggest_for_room(FakeRoomType.THUONG)
        self.assertIn("M15", [m.item_id for m in vip])      # Steak bò Úc - món chính đắt nhất
        self.assertEqual({m.category for m in vip}, set(DanhMuc))
        self.assertGreater(ThucDonManager.tinh_tong_set(vip), ThucDonManager.tinh_tong_set(thuong))


class TestHoaDon(unittest.TestCase):

    def setUp(self):
        self.mon_chinh = MainCourse("M06", "Bò lúc lắc", 100000, DanhMuc.MON_CHINH)
        self.nuoc = Beverage("M21", "Coca", 20000, DanhMuc.DO_UONG)

    def test_tinh_tien_phong_thuong(self):
        order = Order("HD1", fake_table("B1", FakeRoom(FakeRoomType.THUONG, 0.0)))
        order.add_item(self.mon_chinh, 2, in_ra=False)
        order.add_item(self.nuoc, 1, in_ra=False)
        order.add_item(self.nuoc, 2, in_ra=False)       # Cộng dồn
        self.assertEqual(len(order.items), 2)
        self.assertEqual(order.get_subtotal_before_tax(), 260000)
        self.assertAlmostEqual(order.get_tax(), 16000 + 6000)
        self.assertAlmostEqual(order.get_subtotal(), 282000)
        self.assertEqual(order.get_total(), 282000)

    def test_phu_thu_vip_va_giam_gia(self):
        khach = FakeCustomer("KH1", "A", "VIP", 0, discount=0.10)
        order = Order("HD2", fake_table("V1", FakeRoom(FakeRoomType.VIP, 0.25)), khach)
        order.add_item(self.mon_chinh, 1, in_ra=False)   # 108.000 sau thuế
        self.assertAlmostEqual(order.get_room_surcharge(), 27000)
        self.assertAlmostEqual(order.get_discount(), 10800)
        self.assertAlmostEqual(order.get_total(), 108000 + 27000 - 10800)

    def test_thanh_toan_cong_chi_tieu(self):
        khach = FakeCustomer("KH1", "A", "VIP", 1000)
        order = Order("HD3", fake_table("B1", None), khach)
        with self.assertRaises(ValueError):
            order.pay(in_ra=False)                         # Chưa có món
        order.add_item(self.nuoc, 1, in_ra=False)
        tong = order.pay(in_ra=False)
        self.assertEqual(order.status, DA_THANH_TOAN)
        self.assertEqual(khach.total_spent, 1000 + tong)
        with self.assertRaises(ValueError):
            order.add_item(self.nuoc, 1, in_ra=False)      # Đã thanh toán thì không sửa

    def test_tao_tu_phieu_dat_ban(self):
        khach = FakeCustomer("KH1", "A", "VIP", 0)
        ban = fake_table("B1", None)
        phieu = SimpleNamespace(reservation_id="DB1", table=ban, customer=khach)
        order = Order("HD4", reservation=phieu)
        self.assertIs(order.table, ban)
        self.assertIs(order.customer, khach)

    def test_so_luong_khong_hop_le(self):
        with self.assertRaises(ValueError):
            OrderItem(self.nuoc, 0)
        order = Order("HD5", fake_table("B1", None))
        order.add_item(self.nuoc, 3, in_ra=False)
        order.update_quantity("M21", 0)                    # 0 = xóa
        self.assertEqual(order.items, [])

    def test_noi_dung_hoa_don(self):
        order = Order("HD6", fake_table("B1", FakeRoom(FakeRoomType.VIP, 0.2)))
        order.add_item(self.mon_chinh, 1, in_ra=False)
        text = order.get_invoice_text()
        self.assertIn("HÓA ĐƠN #HD6", text)
        self.assertIn("TỔNG CỘNG", text)


class TestThongKeBaoCao(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        thong_ke.THU_MUC_ANH = os.path.join(self.tmp.name, "anh")

        vip, thuong = FakeRoom(FakeRoomType.VIP, 0.25), FakeRoom(FakeRoomType.THUONG, 0.0)
        self.tables = [fake_table("V1", vip, "Đang phục vụ"), fake_table("B1", thuong, "Trống"),
                       fake_table("B2", thuong, "Đã đặt"), fake_table("B3", thuong, "Bảo trì")]
        self.customers = [FakeCustomer(f"KH{i}", f"Khách {i}", loai, i * 1_000_000)
                          for i, loai in enumerate(["VIP", "VIP", "Đối tác", "Vãng lai", "Vãng lai", "VIP"], 1)]
        now = datetime.now()
        self.reservations = [
            SimpleNamespace(reservation_id=f"DB{i}", customer=self.customers[i % 6],
                            table=self.tables[i % 4], booking_datetime=now - timedelta(days=i),
                            duration_hours=2, num_guests=4, status=SimpleNamespace(value="Hoàn thành"),
                            deposit=0.0)
            for i in range(5)]
        mon = MainCourse("M06", "Bò", 100000, DanhMuc.MON_CHINH)
        self.orders = []
        for ban, tra in [(self.tables[0], True), (self.tables[1], True), (self.tables[2], False)]:
            o = Order(f"HD{len(self.orders)}", ban)
            o.add_item(mon, 1, in_ra=False)
            if tra:
                o.pay(in_ra=False)
            self.orders.append(o)

    def tearDown(self):
        thong_ke.THU_MUC_ANH = "output"
        self.tmp.cleanup()

    def test_kpi(self):
        kpi = ThongKe.tinh_kpi(self.reservations, self.customers, self.orders, self.tables)
        self.assertEqual(kpi["tong_so_dat_ban"], 5)
        self.assertEqual(kpi["so_luong_khach_hang"], 6)
        self.assertEqual(kpi["ty_le_su_dung_ban"], 50.0)            # 2/4 bàn đang dùng
        self.assertAlmostEqual(kpi["doanh_thu"], 135000 + 108000)   # Chỉ hóa đơn đã trả

    def test_so_lieu_bieu_do(self):
        self.assertEqual(ThongKe.phan_loai_khach_hang(self.customers),
                         {"VIP": 3, "Đối tác": 1, "Vãng lai": 2})
        self.assertEqual(ThongKe.dem_trang_thai_ban(self.tables)["Trống"], 1)
        ngay, so = ThongKe.dem_dat_ban_theo_ngay(self.reservations)
        self.assertEqual(len(ngay), 14)
        self.assertEqual(sum(so), 5)
        dt = ThongKe.doanh_thu_theo_loai_phong(self.orders)
        self.assertAlmostEqual(dt["VIP"], 135000)
        self.assertAlmostEqual(dt["Thường"], 108000)

    def test_top_5(self):
        top = ThongKe.top_5_khach_thiet_than(self.customers, in_ra=False)
        self.assertEqual([c.customer_id for c in top], ["KH6", "KH5", "KH4", "KH3", "KH2"])

    def test_ve_bieu_do_va_dashboard(self):
        paths = ThongKe.ve_tat_ca(self.reservations, self.customers, self.orders, self.tables)
        self.assertEqual(len(paths), 5)
        for p in paths:
            self.assertTrue(os.path.getsize(p) > 0, p)

    def test_xuat_bao_cao(self):
        csv_dat, csv_kh, txt = BaoCao.export_tat_ca(self.reservations, self.customers,
                                                    self.orders, self.tables, thu_muc=self.tmp.name)
        with open(csv_dat, encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        self.assertEqual(rows[0][0], "Mã đặt")
        self.assertEqual(len(rows), 1 + 5)
        with open(csv_kh, encoding="utf-8-sig") as f:
            self.assertEqual(len(list(csv.reader(f))), 1 + 6)
        with open(txt, encoding="utf-8") as f:
            noi_dung = f.read()
        self.assertIn("BÁO CÁO TỔNG HỢP", noi_dung)
        self.assertIn("TOP 5 KHÁCH HÀNG", noi_dung)


class TestDatabase(unittest.TestCase):

    def test_luu_va_doc_thuc_don_hoa_don(self):
        db = ThucDonDatabase(":memory:")
        db.save_menu(SAMPLE_MENU)
        menu = db.load_menu()
        self.assertEqual(len(menu), 30)
        m21 = next(m for m in menu if m.item_id == "M21")
        self.assertIsInstance(m21, Beverage)                         # Đọc lại đúng lớp con

        order = Order("HD1", fake_table("B1", FakeRoom(FakeRoomType.VIP, 0.25)))
        order.add_item(m21, 2, in_ra=False)
        order.pay(in_ra=False)
        db.save_order(order)
        rows = db.load_orders()
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]["total"], order.get_total())
        self.assertEqual(rows[0]["items"][0]["quantity"], 2)
        db.close()


if __name__ == '__main__':
    unittest.main()
