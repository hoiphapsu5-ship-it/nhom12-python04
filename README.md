# Hệ thống Quản lý Đặt bàn Nhà hàng — Nhóm 12

Bài tập lớn môn **Lập trình Python** — Lớp Python 04 (`15DHTMDT05`).  
**Giảng viên hướng dẫn:** Huỳnh Thị Lệ Quyên  
**Thành viên:** Nguyễn Nhật Long (Nhiệm vụ A) · Nguyễn Thị Rơi (Nhiệm vụ B) · Lê Ly Na (Nhiệm vụ C)  
**Công nghệ:** Python 3, giao diện Tkinter, lưu trữ tệp JSON (`data/*.json`), biểu đồ matplotlib, kiểm thử `unittest`.

## 1. Cài đặt

1. Cài Python 3.10 trở lên (khi cài nhớ tick **Add python.exe to PATH**).
2. Mở thư mục dự án trong VS Code, mở Terminal (`Ctrl` + `` ` ``) và cài thư viện vẽ biểu đồ:

   ```powershell
   python -m pip install matplotlib
   ```

## 2. Chạy chương trình

Luôn chạy lệnh ở **thư mục gốc** của dự án (thư mục chứa `main.py`).

| Việc cần làm | Lệnh |
|---|---|
| Mở giao diện App Tkinter (Đăng nhập -> Sơ đồ 20 bàn kéo thả, Đặt bàn, Thống kê) | `python -m modules.views.login_view` |
| Mở giao diện hoàn chỉnh riêng Nhiệm vụ A (Kéo thả bàn, lọc, phụ thu, phân quyền) | `python test_gui.py` |
| Chạy chương trình đầy đủ A + B + C (dạng menu dòng lệnh + mở Dashboard & Sơ đồ bàn) | `python main.py` |
| Tạo toàn bộ dữ liệu mẫu dạng JSON trong thư mục `data/` | `python seed_data.py` |
| Chạy toàn bộ 40 bài kiểm thử (A + B + C + Tích hợp) | `python -m unittest discover -s tests -v` |

### Tài khoản mặc định

| Tài khoản | Mật khẩu | Quyền |
|---|---|---|
| `admin` | `admin123` | Admin (toàn quyền) |
| `manager` | `manager123` | Admin |
| `staff01` | `staff123` | Nhân viên (Staff) |
| `staff02` | `staff123` | Nhân viên (Staff) |

Nhân viên (Staff) không thấy mục **Thống kê & báo cáo**, không được quản lý tài khoản và không được thêm/sửa/xóa món.

## 3. Hướng dẫn sử dụng

- **Giao diện đồ họa Tkinter (`python -m modules.views.login_view`):**
  - Đăng nhập xác thực bằng SHA-256 + salt (`UserManager`).
  - **Sơ Đồ Bàn:** hiển thị 20 bàn / 6 phòng bằng `TableWidget`, kéo thả sắp xếp vị trí, bấm click xem chi tiết bàn và bấm **Lưu vị trí (JSON)** để lưu tọa độ mới vào `data/tables.json`.
  - **Đặt Bàn:** lọc theo 5 loại phòng (kèm % phụ thu), đặt bàn mới, chuyển bàn, hủy bàn lưu trực tiếp xuống JSON.
  - **Thống Kê (Admin):** biểu đồ cột trạng thái đặt bàn và top 5 bàn được đặt nhiều nhất.
- **Chương trình tổng hợp `main.py` (7 chức năng A + B + C):**
  1. **Quản lý thực đơn:** xem theo danh mục, tìm món, gợi ý set menu theo loại phòng, thêm/sửa/xóa món (Admin).
  2. **Danh sách bàn / phòng:** 20 bàn trong 6 phòng cùng trạng thái hiện tại.
  3. **Danh sách khách hàng:** loại khách, hạng VIP, tổng chi tiêu.
  4. **Danh sách đặt bàn:** 10 phiếu đặt mẫu.
  5. **Hóa đơn:** tạo hóa đơn, gọi món, bớt món, thanh toán (tự cộng phụ thu phòng, trừ giảm giá VIP và nâng hạng VIP).
  6. **Sơ đồ bàn:** mở cửa sổ kéo thả 20 bàn (`TableWidget`).
  7. **Thống kê & báo cáo (Admin):** 4 KPI, Top 5 khách hàng, Dashboard 4 biểu đồ và xuất báo cáo `bao_cao_dat_ban.csv`, `bao_cao_khach_hang.csv`, `bao_cao_tong_hop.txt` vào thư mục `output/`.

### Cách tính tiền hóa đơn

```text
Giá sau thuế      = giá gốc x (1 + thuế suất)
                    Khai vị 5%, Món chính 8%, Tráng miệng 5%, Đồ uống 10%
Tiền món          = tổng (giá sau thuế x số lượng)
Phụ thu phòng     = tiền món x tỷ lệ phụ thu (VIP 25%, Hội nghị 15%, Gia đình 10%, Sân vườn 5%, Thường 0%)
Giảm giá VIP      = tiền món x mức giảm theo hạng (Silver 5%, Gold 10%, Diamond 15%)
TỔNG CỘNG         = tiền món + phụ thu phòng - giảm giá VIP
```

## 4. Cấu trúc thư mục

```text
main.py                     Chương trình tổng hợp (tích hợp A, B, C)
seed_data.py                Khởi tạo dữ liệu mẫu toàn hệ thống dạng JSON
test_gui.py                 Giao diện minh họa đầy đủ Nhiệm vụ A
data/                       Lưu trữ dữ liệu JSON: areas, rooms, tables, users,
                            customers, reservations, datban, menu_items, orders (.json)
modules/
  quan_ly_ban_phong.py      [A] Khu vực, 5 loại phòng, bàn, BanPhongManager
  nguoi_dung.py             [A] Role, User (SHA-256 + salt), UserManager
  table_widget.py           [A] Custom Widget sơ đồ bàn kéo thả (tk.Canvas)
  database.py               [A] Đọc/ghi JSON: areas, rooms, tables, users
  quan_ly_khach_hang.py     [B] Khách hàng, kiểm tra Regex, hạng VIP, QuanLyKhachHang
  dat_ban.py                [B] Phiếu đặt bàn, kiểm tra trùng giờ, lưu/đọc JSON
  chinh_sach_uu_dai.py      [B] Chính sách chiết khấu theo loại khách & hạng VIP
  json_handler.py           [B] Tiện ích đọc/ghi JSON
  views/                    [B] 5 màn hình & 2 widget giao diện Tkinter
  thuc_don.py               [C] MenuItem (ABC) + 4 lớp con đa hình, ThucDonManager
  hoa_don.py                [C] Order, OrderItem, thanh toán, in hóa đơn
  thong_ke.py               [C] 4 KPI, 4 biểu đồ, dashboard
  bao_cao.py                [C] Xuất báo cáo CSV (utf-8-sig), TXT
  database_c.py             [C] Đọc/ghi JSON: menu_items, orders
tests/
  test_nguoi_a.py           7 ca kiểm thử Nhiệm vụ A
  test_nguoi_b.py           6 ca kiểm thử Nhiệm vụ B
  test_nguoi_c.py           22 ca kiểm thử Nhiệm vụ C
  test_tich_hop.py          5 ca kiểm thử tích hợp toàn hệ thống (tổng 40/40 OK)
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
