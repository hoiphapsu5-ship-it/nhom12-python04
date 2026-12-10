import unittest
from modules.nguoi_dung import DEFAULT_USERS, Role, User, UserManager
from modules.quan_ly_ban_phong import (
    Area,
    BanPhongManager,
    Room,
    RoomType,
    Table,
    TableStatus,
)
from modules.database import DatabaseManager


class TestNguoiA(unittest.TestCase):

    def test_phan_quyen(self):
        """Test kiểm tra quyền Admin và Staff"""
        admin = User("admin", "123", Role.ADMIN)
        staff = User("staff", "123", Role.STAFF)

        self.assertTrue(admin.check_permission(Role.STAFF))   # Admin làm được việc của Staff
        self.assertFalse(staff.check_permission(Role.ADMIN))  # Staff không làm được việc của Admin

    def test_doi_trang_thai_ban(self):
        """Test đổi trạng thái bàn"""
        room = Room("R1", "Phòng thường", RoomType.THUONG, 10)
        table = Table("T1", room, "Bàn 1", 4, 10, 10)
        self.assertTrue(table.is_available())
        table.change_status(TableStatus.DA_DAT)
        self.assertFalse(table.is_available())
        self.assertIn(table, room.tables)

    def test_mat_khau_va_doi_mat_khau(self):
        """Test xác thực mật khẩu SHA-256 + salt và đổi mật khẩu"""
        user = User("staff_test", "matkhau1", Role.STAFF, "Nhân viên Test")
        self.assertTrue(user.verify_password("matkhau1"))
        self.assertFalse(user.verify_password("sai_mat_khau"))

        self.assertFalse(user.change_password("sai_mat_khau", "matkhau2"))
        self.assertTrue(user.change_password("matkhau1", "matkhau2"))
        self.assertTrue(user.verify_password("matkhau2"))
        self.assertFalse(user.verify_password("matkhau1"))

    def test_dang_nhap_va_crud_user(self):
        """Test đăng nhập, đăng xuất và quản lý người dùng chỉ dành cho Admin"""
        users = [
            User("admin", "admin123", Role.ADMIN, "Quản trị viên"),
            User("staff01", "staff123", Role.STAFF, "Nhân viên 1"),
        ]
        mgr = UserManager(users)

        # Đăng nhập thất bại và thành công
        self.assertIsNone(mgr.login("admin", "sai"))
        logged = mgr.login("staff01", "staff123")
        self.assertIsNotNone(logged)

        # Staff không có quyền tạo tài khoản
        with self.assertRaises(PermissionError):
            mgr.create_user("staff03", "123456", Role.STAFF)

        mgr.logout()
        self.assertIsNone(mgr.current_user)

        # Admin có quyền CRUD tài khoản
        mgr.login("admin", "admin123")
        created = mgr.create_user("staff03", "123456", Role.STAFF, "Nhân viên 3")
        self.assertEqual(created.username, "staff03")
        mgr.update_user("staff03", full_name="Nhân viên 3 mới")
        self.assertEqual(mgr.users["staff03"].full_name, "Nhân viên 3 mới")
        self.assertTrue(mgr.delete_user("staff03"))
        self.assertEqual(len(DEFAULT_USERS), 4)

    def test_phu_thu_5_loai_phong_va_tien_nghi(self):
        """Test 5 loại phòng với tỷ lệ phụ thu khác nhau và tiện nghi"""
        r_vip = Room("R_VIP", "Phòng VIP 1", RoomType.VIP, 10, amenities=["Máy lạnh", "Karaoke"])
        r_hn = Room("R_HN", "Phòng Hội nghị", RoomType.HOI_NGHI, 30, amenities=["Máy chiếu"])
        r_gd = Room("R_GD", "Phòng Gia đình", RoomType.GIA_DINH, 12)
        r_sv = Room("R_SV", "Sân vườn", RoomType.SAN_VUON, 20)
        r_th = Room("R_TH", "Phòng thường", RoomType.THUONG, 16)

        self.assertEqual(r_vip.get_surcharge(1_000_000), 250_000)
        self.assertEqual(r_hn.get_surcharge(1_000_000), 150_000)
        self.assertEqual(r_gd.get_surcharge(1_000_000), 100_000)
        self.assertEqual(r_sv.get_surcharge(1_000_000), 50_000)
        self.assertEqual(r_th.get_surcharge(1_000_000), 0)
        self.assertIn("Karaoke", r_vip.amenities)

    def test_crud_va_tim_kiem_ban_phong(self):
        """Test CRUD và tìm kiếm/lọc khu vực, phòng, bàn"""
        mgr = BanPhongManager()
        a1 = mgr.add_area(Area("A1", "Tầng 1"))
        r1 = mgr.add_room(Room("R1", "VIP Hoa Sen", RoomType.VIP, 12), area_id=a1.area_id)
        r2 = mgr.add_room(Room("R2", "Thường 1", RoomType.THUONG, 20), area_id=a1.area_id)

        t1 = mgr.add_table(Table("T1", r1, "VIP-01", 6, 50, 50))
        t2 = mgr.add_table(Table("T2", r2, "T-01", 4, 150, 50))
        mgr.change_table_status("T2", TableStatus.DANG_PHUC_VU)

        self.assertEqual(mgr.search_tables(room_type=RoomType.VIP), [t1])
        self.assertEqual(mgr.search_tables(status=TableStatus.DANG_PHUC_VU), [t2])
        self.assertEqual(mgr.search_tables(min_seats=5), [t1])
        self.assertEqual(mgr.search_tables(keyword="hoa sen"), [t1])

        mgr.set_room_type_surcharge(RoomType.VIP, 0.30)
        self.assertEqual(r1.surcharge_rate, 0.30)

        self.assertTrue(mgr.delete_table("T2"))
        self.assertNotIn("T2", mgr.tables)

    def test_database_json(self):
        """Test lưu và đọc 4 file JSON: areas.json, rooms.json, tables.json, users.json"""
        import tempfile
        with tempfile.TemporaryDirectory() as tmp_dir:
            db = DatabaseManager(tmp_dir)
            try:
                area = Area("A1", "Tầng 1")
                room = Room("R1", "Phòng VIP 1", RoomType.VIP, 10, amenities=["Máy lạnh"])
                area.add_room(room)
                table = Table("T1", room, "VIP-01", 4, 100, 120)
                table.change_status(TableStatus.DA_DAT_COC)
                user = User("admin", "admin123", Role.ADMIN, "Quản trị viên")

                db.save_area(area)
                db.save_room(room)
                db.save_table(table)
                db.save_user(user)

                areas = db.load_all_areas()
                rooms = db.load_all_rooms(areas)
                tables = db.load_all_tables(rooms)
                users = db.load_all_users()

                self.assertIn("A1", areas)
                self.assertEqual(rooms["R1"].room_type, RoomType.VIP)
                self.assertEqual(tables["T1"].status, TableStatus.DA_DAT_COC)
                self.assertEqual(tables["T1"].position, (100, 120))
                self.assertTrue(users[0].verify_password("admin123"))
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
