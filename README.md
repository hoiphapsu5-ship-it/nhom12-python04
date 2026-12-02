# Hệ thống Quản lý Đặt bàn Nhà hàng

Bài tập lớn môn Python - Lớp Python 04.
Ngôn ngữ Python, giao diện Tkinter, database SQLite, biểu đồ matplotlib.

## 1. Cài đặt

1. Cài Python 3.10 trở lên (khi cài nhớ tick **Add python.exe to PATH**).
2. Mở thư mục dự án trong VS Code, mở Terminal (`Ctrl` + `` ` ``) và cài thư viện vẽ biểu đồ:

   ```
   python -m pip install matplotlib
   ```

## 2. Chạy chương trình

Luôn chạy lệnh ở **thư mục gốc** của dự án (thư mục chứa `main.py`), không bấm nút Run trên file trong `modules`.

| Việc cần làm | Lệnh |
|---|---|
| Chạy chương trình chính | `python main.py` |
| Tạo dữ liệu mẫu và lưu vào `database/restaurant.db` | `python seed_data.py` |
| Chạy toàn bộ test | `python -m unittest discover tests -v` |
| Chỉ chạy test Nhiệm vụ 3 | `python -m unittest tests/test_nguoi_c.py -v` |

### Tài khoản mặc định

| Tài khoản | Mật khẩu | Quyền |
|---|---|---|
| admin | admin123 | Admin (toàn quyền) |
| manager | manager123 | Admin |
| staff01 | staff123 | Nhân viên |
| staff02 | staff123 | Nhân viên |

Nhân viên không thấy mục **Thống kê & báo cáo** và không được thêm/sửa/xóa món.

## 3. Hướng dẫn sử dụng

Sau khi đăng nhập, chọn số trên menu chính:

1. **Quản lý thực đơn**: xem món theo danh mục, tìm món theo từ khóa, gợi ý set menu theo loại phòng (phòng VIP được gợi ý set cao cấp), thêm/sửa/xóa món (Admin). Giá sau thuế được tính tự động theo loại món.
2. **Danh sách bàn / phòng**: 20 bàn trong 6 phòng cùng trạng thái hiện tại.
3. **Danh sách khách hàng**: loại khách, hạng VIP, tổng chi tiêu.
4. **Danh sách đặt bàn**: 10 phiếu đặt mẫu.
5. **Hóa đơn**: tạo hóa đơn cho một bàn (ví dụ bàn `B11`, khách `KH04`), gọi món bằng mã (ví dụ `M06`), bớt món, thanh toán. Hóa đơn tự cộng phụ thu phòng và trừ giảm giá VIP; khi thanh toán, tổng chi tiêu của khách được cộng và hạng VIP tự nâng.
6. **Sơ đồ bàn**: mở cửa sổ kéo thả bàn (TableWidget), click vào bàn để xem chi tiết.
7. **Thống kê & báo cáo** (Admin):
   - 4 KPI: tỷ lệ sử dụng bàn, tổng số đặt bàn, số khách hàng, doanh thu
   - Top 5 khách hàng thân thiết, doanh thu theo loại phòng
   - Dashboard: 4 KPI + biểu đồ đường đặt bàn 14 ngày + biểu đồ tròn trạng thái bàn + biểu đồ tròn loại khách + biểu đồ cột doanh thu theo loại phòng
   - Xuất báo cáo: `bao_cao_dat_ban.csv`, `bao_cao_khach_hang.csv`, `bao_cao_tong_hop.txt`

Ảnh biểu đồ và file báo cáo được lưu trong thư mục `output/` (file CSV mở được bằng Excel).

### Cách tính tiền hóa đơn

```
Giá sau thuế      = giá gốc x (1 + thuế suất)
                    Khai vị 5%, Món chính 8%, Tráng miệng 5%, Đồ uống 10%
Tiền món          = tổng (giá sau thuế x số lượng)
Phụ thu phòng     = tiền món x tỷ lệ phụ thu (VIP 25%, Hội nghị 15%, Gia đình 10%, Sân vườn 5%, Thường 0%)
Giảm giá VIP      = tiền món x mức giảm theo hạng (Silver 5%, Gold 10%, Diamond 15%)
TỔNG CỘNG         = tiền món + phụ thu phòng - giảm giá VIP
```

## 4. Cấu trúc thư mục

```
main.py                     Chương trình chính (tích hợp module A, B, C)
seed_data.py                Dữ liệu mẫu toàn hệ thống
modules/
  quan_ly_ban_phong.py      [A] Khu vực, phòng, bàn
  nguoi_dung.py             [A] Người dùng, đăng nhập, phân quyền
  table_widget.py           [A] Sơ đồ bàn kéo thả (tk.Canvas)
  database.py               [A] SQLite: areas, rooms, tables, users
  quan_ly_khach_hang.py     [B] Khách hàng, hạng VIP
  dat_ban.py                [B] Phiếu đặt bàn, kiểm tra trùng giờ
  chinh_sach_uu_dai.py      [B] Chính sách ưu đãi
  thuc_don.py               [C] MenuItem (abstract) + 4 lớp con, quản lý thực đơn
  hoa_don.py                [C] Order, OrderItem
  thong_ke.py               [C] KPI, dashboard, biểu đồ
  bao_cao.py                [C] Xuất CSV, TXT
  database_c.py             [C] SQLite: menu_items, orders, order_items
database/
  schema_a.sql, schema_c.sql
tests/
  test_nguoi_a.py, test_nguoi_b.py, test_nguoi_c.py
  test_tich_hop.py          Test toàn hệ thống
```

## 5. Dữ liệu mẫu

| Dữ liệu | Số lượng |
|---|---|
| Phòng | 6 (2 VIP, 1 Hội nghị, 1 Gia đình, 2 Thường) |
| Bàn | 20 |
| Khách hàng | 5 (đủ VIP / Vãng lai / Đối tác và Standard / Silver / Gold / Diamond) |
| Món ăn | 30 (5 khai vị, 10 món chính, 5 tráng miệng, 10 đồ uống) |
| Phiếu đặt bàn | 10 |
| Hóa đơn | 7 (5 đã thanh toán, 2 đang phục vụ) |
