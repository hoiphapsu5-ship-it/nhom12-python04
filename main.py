"""
HỆ THỐNG QUẢN LÝ ĐẶT BÀN NHÀ HÀNG - Chương trình chính (tích hợp module A, B, C)

Chạy:  python main.py
Tài khoản mặc định: admin / admin123 (Admin), staff01 / staff123 (Nhân viên)
"""
import sys
from getpass import getpass

from modules.nguoi_dung import Role
from modules.quan_ly_ban_phong import RoomType, TableStatus
from modules.thuc_don import DanhMuc, tao_mon
from modules.hoa_don import Order, CHUA_THANH_TOAN
from modules.thong_ke import ThongKe
from modules.bao_cao import BaoCao
from seed_data import tao_du_lieu_mau

try:  # Hiển thị tiếng Việt và emoji đúng trên Terminal Windows
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


def nhap(thong_bao: str) -> str:
    return input(thong_bao).strip()


def nhap_so(thong_bao: str, mac_dinh=None) -> int:
    while True:
        s = nhap(thong_bao)
        if not s and mac_dinh is not None:
            return mac_dinh
        if s.isdigit():
            return int(s)
        print("⚠️  Vui lòng nhập số.")


def chon_danh_muc():
    """Cho người dùng chọn 1 trong 4 danh mục (Enter = tất cả)"""
    ds = list(DanhMuc)
    for i, dm in enumerate(ds, 1):
        print(f"  {i}. {dm.value}")
    s = nhap("Chọn danh mục (Enter = tất cả): ")
    if s.isdigit() and 1 <= int(s) <= len(ds):
        return ds[int(s) - 1]
    return None


def in_ds_mon(items):
    if not items:
        print("(Không có món nào)")
        return
    print(f"{'Mã':<5}{'Tên món':<24}{'Danh mục':<13}{'Giá':>10}{'Thuế':>6}{'Sau thuế':>12}")
    for m in items:
        print(f"{m.item_id:<5}{m.name:<24}{m.category.value:<13}{m.price:>10,.0f}"
              f"{m.tax_rate() * 100:>5.0f}%{m.get_final_price():>12,.0f}")


# ----------------------------------------------------------------------
# 1. Quản lý thực đơn
# ----------------------------------------------------------------------
def menu_thuc_don(data, admin: bool):
    td = data.thuc_don
    while True:
        print("\n--- QUẢN LÝ THỰC ĐƠN ---")
        print("1. Xem thực đơn   2. Tìm món   3. Gợi ý món theo loại phòng")
        if admin:
            print("4. Thêm món       5. Sửa món   6. Xóa món")
        print("0. Quay lại")
        c = nhap("Chọn: ")
        if c == "1":
            in_ds_mon(td.list_items(chon_danh_muc()))
        elif c == "2":
            in_ds_mon(td.search(nhap("Từ khóa: "), chon_danh_muc()))
        elif c == "3":
            ds_loai = list(RoomType)
            for i, loai in enumerate(ds_loai, 1):
                print(f"  {i}. {loai.value}")
            i = nhap_so("Chọn loại phòng: ", 1)
            loai = ds_loai[min(max(i, 1), len(ds_loai)) - 1]
            goi_y = td.suggest_for_room(loai)
            print(f"\n🍽️  Gợi ý set menu cho phòng {loai.value}:")
            in_ds_mon(goi_y)
            print(f"Tổng set (sau thuế): {td.tinh_tong_set(goi_y):,.0f}đ")
        elif c == "4" and admin:
            try:
                dm = chon_danh_muc() or DanhMuc.MON_CHINH
                mon = tao_mon(nhap("Mã món mới: "), nhap("Tên món: "), nhap_so("Giá: "), dm)
                td.add_item(mon)
                print(f"✅ Đã thêm: {mon}")
            except (ValueError, KeyError) as e:
                print(f"❌ {e}")
        elif c == "5" and admin:
            try:
                ma = nhap("Mã món cần sửa: ")
                ten = nhap("Tên mới (Enter = giữ nguyên): ") or None
                gia = nhap("Giá mới (Enter = giữ nguyên): ")
                print("Danh mục mới:")
                mon = td.update_item(ma, ten, int(gia) if gia.isdigit() else None, chon_danh_muc())
                print(f"✅ Đã sửa: {mon}")
            except (ValueError, KeyError) as e:
                print(f"❌ {e}")
        elif c == "6" and admin:
            ma = nhap("Mã món cần xóa: ")
            print("✅ Đã xóa." if td.delete_item(ma) else "❌ Không tìm thấy món.")
        elif c == "0":
            return


# ----------------------------------------------------------------------
# 2. Bàn, khách hàng, đặt bàn (xem dữ liệu của Người A, B)
# ----------------------------------------------------------------------
def xem_ban(data):
    print(f"\n{'Mã':<5}{'Tên bàn':<9}{'Phòng':<22}{'Loại':<10}{'Chỗ':>4}  Trạng thái")
    for t in data.tables:
        print(f"{t.table_id:<5}{t.name:<9}{t.room.name:<22}{t.room.room_type.value:<10}"
              f"{t.seats:>4}  {t.status.value}")


def xem_khach(data):
    print(f"\n{'Mã':<6}{'Họ tên':<26}{'SĐT':<12}{'Loại':<10}{'Hạng':<10}{'Chi tiêu':>14}")
    for c in data.customers:
        print(f"{c.customer_id:<6}{c.name:<26}{c.phone:<12}{c.customer_type.value:<10}"
              f"{c.vip_tier.value:<10}{c.total_spent:>13,.0f}đ")


def xem_dat_ban(data):
    print(f"\n{'Mã':<6}{'Khách':<26}{'Bàn':<8}{'Ngày giờ':<18}{'Khách':>6}  Trạng thái")
    for r in sorted(data.reservations, key=lambda x: x.booking_datetime):
        print(f"{r.reservation_id:<6}{r.customer.name:<26}{r.table.name:<8}"
              f"{r.booking_datetime.strftime('%d/%m/%Y %H:%M'):<18}{r.num_guests:>6}  {r.status.value}")


# ----------------------------------------------------------------------
# 3. Hóa đơn
# ----------------------------------------------------------------------
def menu_hoa_don(data):
    while True:
        print("\n--- HÓA ĐƠN ---")
        print("1. Danh sách hóa đơn   2. Tạo hóa đơn mới   3. Gọi thêm món / thanh toán")
        print("0. Quay lại")
        c = nhap("Chọn: ")
        if c == "1":
            for o in data.orders:
                print(f"{o.order_id}  {o.table.name:<7} {getattr(o.customer, 'name', 'Khách lẻ'):<26}"
                      f"{o.get_total():>13,.0f}đ  {o.status}")
        elif c == "2":
            ma_ban = nhap("Mã bàn (vd B11): ").upper()
            ban = data.tim_ban(ma_ban)
            if ban is None:
                print("❌ Không có bàn này.")
                continue
            khach = data.tim_khach(nhap("Mã khách (Enter = khách lẻ): ").upper())
            order = Order(data.ma_hoa_don_moi(), ban, khach)
            data.orders.append(order)
            if ban.status in (TableStatus.TRONG, TableStatus.DA_DAT, TableStatus.DA_DAT_COC):
                ban.change_status(TableStatus.DANG_PHUC_VU)
            print(f"✅ Đã tạo hóa đơn {order.order_id}")
            goi_mon(data, order)
        elif c == "3":
            ma = nhap("Mã hóa đơn: ").upper()
            order = next((o for o in data.orders if o.order_id == ma), None)
            if order is None:
                print("❌ Không tìm thấy hóa đơn.")
            elif order.status != CHUA_THANH_TOAN:
                order.print_invoice()
            else:
                goi_mon(data, order)
        elif c == "0":
            return


def goi_mon(data, order):
    while True:
        order.print_invoice()
        print("1. Thêm món   2. Bớt/xóa món   3. Thanh toán   0. Lưu & quay lại")
        c = nhap("Chọn: ")
        try:
            if c == "1":
                mon = data.thuc_don.get_item(nhap("Mã món (vd M06): ").upper())
                if mon is None:
                    print("❌ Không có món này.")
                    continue
                order.add_item(mon, nhap_so("Số lượng (Enter = 1): ", 1), nhap("Ghi chú: "))
            elif c == "2":
                order.update_quantity(nhap("Mã món: ").upper(), nhap_so("Số lượng mới (0 = xóa): ", 0))
            elif c == "3":
                order.pay()
                order.print_invoice()
                order.table.change_status(TableStatus.TRONG)
                return
            elif c == "0":
                return
        except ValueError as e:
            print(f"❌ {e}")


# ----------------------------------------------------------------------
# 4. Thống kê & báo cáo (chỉ Admin)
# ----------------------------------------------------------------------
def menu_thong_ke(data):
    while True:
        print("\n--- THỐNG KÊ & BÁO CÁO ---")
        print("1. Xem 4 KPI + Top 5 khách   2. Mở Dashboard biểu đồ   3. Lưu tất cả biểu đồ (PNG)")
        print("4. Doanh thu theo loại phòng  5. Xuất báo cáo CSV/TXT")
        print("0. Quay lại")
        c = nhap("Chọn: ")
        if c == "1":
            ThongKe.in_kpi(ThongKe.tinh_kpi(data.reservations, data.customers, data.orders, data.tables))
            ThongKe.top_5_khach_thiet_than(data.customers)
        elif c == "2":
            print("Đang mở dashboard... (đóng cửa sổ biểu đồ để quay lại menu)")
            ThongKe.ve_dashboard(data.reservations, data.customers, data.orders, data.tables,
                                 hien_thi=True)
        elif c == "3":
            ThongKe.ve_tat_ca(data.reservations, data.customers, data.orders, data.tables)
        elif c == "4":
            for loai, tien in ThongKe.doanh_thu_theo_loai_phong(data.orders).items():
                print(f"- {loai:<12}: {tien:,.0f}đ")
        elif c == "5":
            BaoCao.export_tat_ca(data.reservations, data.customers, data.orders, data.tables)
        elif c == "0":
            return


def mo_so_do_ban(data):
    """Mở sơ đồ bàn kéo thả (TableWidget của Người A)"""
    try:
        import tkinter as tk
        from modules.table_widget import TableWidget
    except ImportError as e:
        print(f"❌ Không mở được sơ đồ bàn: {e}")
        return
    root = tk.Tk()
    root.title("Sơ đồ bàn - kéo thả để sắp xếp, click để xem chi tiết")
    canvas = TableWidget(root, width=520, height=400, bg="white")
    canvas.pack(fill=tk.BOTH, expand=True)
    for t in data.tables:
        canvas.add_table(t)
    print("Đang mở sơ đồ bàn... (đóng cửa sổ để quay lại menu)")
    root.mainloop()


# ----------------------------------------------------------------------
def dang_nhap(data):
    print("\n🔐 ĐĂNG NHẬP (mặc định: admin / admin123)")
    for _ in range(3):
        user = data.users.login(nhap("Tên đăng nhập: "), getpass("Mật khẩu: "))
        if user:
            print(f"✅ Xin chào {user.full_name or user.username} ({user.role.value})")
            return user
        print("❌ Sai tên đăng nhập hoặc mật khẩu.")
    return None


def main_cli():
    """Chế độ dòng lệnh dự phòng (chỉ chạy khi truyền thêm cờ --cli)."""
    print("=" * 56)
    print("   HỆ THỐNG QUẢN LÝ ĐẶT BÀN NHÀ HÀNG".center(56))
    print("=" * 56)
    data = tao_du_lieu_mau()
    user = dang_nhap(data)
    if user is None:
        return
    admin = user.check_permission(Role.ADMIN)

    while True:
        print("\n========== MENU CHÍNH ==========")
        print("1. Quản lý thực đơn")
        print("2. Danh sách bàn / phòng")
        print("3. Danh sách khách hàng")
        print("4. Danh sách đặt bàn")
        print("5. Hóa đơn (gọi món, thanh toán)")
        print("6. Sơ đồ bàn (kéo thả)")
        if admin:
            print("7. Thống kê & báo cáo")
        print("0. Đăng xuất & thoát")
        c = nhap("Chọn: ")
        if c == "1":
            menu_thuc_don(data, admin)
        elif c == "2":
            xem_ban(data)
        elif c == "3":
            xem_khach(data)
        elif c == "4":
            xem_dat_ban(data)
        elif c == "5":
            menu_hoa_don(data)
        elif c == "6":
            mo_so_do_ban(data)
        elif c == "7" and admin:
            menu_thong_ke(data)
        elif c == "0":
            data.users.logout()
            print("👋 Tạm biệt!")
            return


def main():
    """Khởi chạy mặc định toàn bộ hệ thống trên Giao diện đồ họa Tkinter (GUI 5 tab)."""
    if "--cli" in sys.argv:
        main_cli()
        return
    from app_gui import main as chay_gui
    chay_gui()


if __name__ == "__main__":
    main()
