"""
Test phần dữ liệu của tab "Thực đơn & Gọi món / Hóa đơn" (Người C).
Không mở cửa sổ Tkinter: chỉ kiểm tra DuLieuC đọc / ghi data/*.json đúng.
Chạy:  python -m unittest tests/test_giao_dien_c.py -v
"""
import json
import os
import shutil
import tempfile
import unittest

from modules.views.du_lieu_c import DuLieuC

THU_MUC_GOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def doc(thu_muc, ten):
    with open(os.path.join(thu_muc, ten), encoding="utf-8") as f:
        return json.load(f)


class TestDuLieuGiaoDienC(unittest.TestCase):

    def setUp(self):
        # Làm trên bản sao của data/ để không đụng dữ liệu thật
        self.tmp = tempfile.mkdtemp()
        for ten in os.listdir(THU_MUC_GOC):
            shutil.copy(os.path.join(THU_MUC_GOC, ten), self.tmp)
        self.dl = DuLieuC(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_doc_du_lieu(self):
        self.assertEqual(len(self.dl.thuc_don.items), 30)
        self.assertEqual(len(self.dl.ds_ban()), 20)
        self.assertGreaterEqual(len(self.dl.customers), 1)
        self.assertTrue(all(o.order_id.startswith("HD") for o in self.dl.orders))
        self.assertGreaterEqual(len(self.dl.doc_phieu_dat()), 10)

    def test_goi_mon_va_thanh_toan_ghi_json(self):
        ban = next(t for t in self.dl.ds_ban() if t.status.value == "Trống")
        khach = self.dl.customers[0]
        truoc = khach.total_spending
        order = self.dl.tao_hoa_don(ban, khach)
        self.assertEqual(ban.status.value, "Đang phục vụ")
        order.add_item(self.dl.thuc_don.get_item("M06"), 2, in_ra=False)
        self.dl.luu_hoa_don(order)

        # Mở lại từ file: hóa đơn vẫn đang mở trên bàn
        dl2 = DuLieuC(self.tmp)
        mo_lai = dl2.hoa_don_dang_mo(ban.table_id)
        self.assertEqual(mo_lai.order_id, order.order_id)
        self.assertAlmostEqual(mo_lai.get_total(), order.get_total())

        tong = dl2.thanh_toan(mo_lai)
        self.assertIn(order.order_id, [o["order_id"] for o in doc(self.tmp, "orders.json")
                                        if o["status"] == "Đã thanh toán"])
        self.assertEqual(next(t for t in doc(self.tmp, "tables.json")
                              if t["table_id"] == ban.table_id)["status"], "Trống")
        kh = next(c for c in doc(self.tmp, "customers.json") if c["customer_id"] == khach.customer_id)
        self.assertAlmostEqual(kh["total_spending"], truoc + tong, places=0)

    def test_ma_moi_khong_trung(self):
        self.assertNotIn(self.dl.ma_hoa_don_moi(), [o.order_id for o in self.dl.orders])
        self.assertNotIn(self.dl.ma_mon_moi(), self.dl.thuc_don.items)


if __name__ == "__main__":
    unittest.main()
