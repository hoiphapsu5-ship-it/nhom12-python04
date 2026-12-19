# RESTO MANAGER — Hệ thống Quản lý Đặt bàn & Vận hành Nhà hàng (Nhóm 12)

Bài tập lớn môn **Lập trình Python** — Lớp Python 04 (`15DHTMDT05`).  
**Giảng viên hướng dẫn:** Huỳnh Thị Lệ Quyên  
**Thành viên:** Nguyễn Nhật Long (Nhiệm vụ A) · Nguyễn Thị Rơi (Nhiệm vụ B) · Lê Ly Na (Nhiệm vụ C)  
**Công nghệ:** Python 3, giao diện đồ họa Desktop Tkinter (100% GUI 5 tab), lưu trữ tệp JSON (`data/*.json`), biểu đồ matplotlib, kiểm thử `unittest` (43/43 OK), đóng gói `.exe` bằng PyInstaller.

## 1. Cài đặt môi trường

1. Cài Python 3.10 trở lên (tick **Add python.exe to PATH**).
2. Mở thư mục dự án trong VS Code, mở Terminal (`Ctrl` + `` ` ``) và cài thư viện từ `requirements.txt`:

   ```powershell
   python -m pip install -r requirements.txt
   ```

## 2. Chạy chương trình (100% Giao diện GUI Tkinter)

Luôn chạy lệnh ở **thư mục gốc** của dự án (thư mục chứa `main.py`).

| Việc cần làm | Lệnh |
|---|---|
| **Mở ứng dụng chính RESTO MANAGER (GUI 5 tab đầy đủ A + B + C)** | `python main.py` |
| Hoặc chạy trực tiếp qua điểm khởi chạy GUI | `python app_gui.py` |
| Hoặc mở từ module đăng nhập | `python -m modules.views.login_view` |
| Mở giao diện minh họa riêng Nhiệm vụ A | `python test_gui.py` |
| Tạo lại toàn bộ dữ liệu mẫu dạng JSON trong thư mục `data/` | `python seed_data.py` |
| Chạy toàn bộ **43 bài kiểm thử** (A + B + C + Tích hợp + Giao diện C) | `python -m unittest discover -s tests -v` |

### Tài khoản mặc định

| Tài khoản | Mật khẩu | Quyền |
|---|---|---|
| `admin` | `admin123` | Admin (toàn quyền 5 tab + Quản lý tài khoản + Xóa bàn/món) |
| `manager` | `manager123` | Admin |
| `staff01` | `staff123` | Nhân viên (Staff — tự động ẩn Thống kê, Quản lý tài khoản, Xóa bàn/món) |
| `staff02` | `staff123` | Nhân viên (Staff) |

## 3. Hướng dẫn sử dụng 5 Tab Giao diện GUI

1. **Đăng nhập & Phân quyền (`LoginView` + Sidebar):** Xác thực mật khẩu băm SHA-256 + salt (`UserManager`). Hỗ trợ **Quản lý Tài khoản (Admin)**, **Đổi mật khẩu** và **Đăng xuất / Đổi tài khoản** ngay trên thanh bên Sidebar.
2. **Tab 1 — Sơ Đồ Bàn (`TableMapView` + `TableWidget`):** Hiển thị 20+ bàn phân khu rõ theo 6 phòng, thẻ bàn hiện Tên + Số chỗ + Trạng thái màu, kéo thả tự do, nút **Sắp xếp gọn**, **Lưu vị trí (JSON)**, lọc bàn nhanh, **+ Thêm bàn mới**, **Xóa bàn (Admin)**, đổi trạng thái nhanh và nút **Gọi món cho bàn này →**.
3. **Tab 2 — Đặt Bàn (`BookingView`):** Đồng bộ danh sách bàn thật từ `data/tables.json`, mặc định **chỉ hiển thị bàn còn trống** (ẩn bàn đã có khách/đã đặt/bảo trì), chặn đặt trùng và chặn nhập vượt sức chứa số chỗ ngồi của bàn, hỗ trợ Đặt bàn / Chuyển bàn / Hủy bàn đồng bộ ngay với sơ đồ.
4. **Tab 3 — Thực Đơn & Gọi Món / Hóa Đơn (`OrderView`):**
   - Kho 30 món chia 4 nhóm (Khai vị 5%, Món chính 8%, Tráng miệng 5%, Đồ uống 10%), tìm kiếm/lọc nhanh, **Gợi ý Set món theo loại phòng**, Admin được Thêm/Sửa/Xóa món.
   - Mặc định **chỉ chọn các bàn đã đặt / đang phục vụ** (có tùy chọn khách vãng lai), bỏ ô chọn Khách thừa cho bếp/phục vụ thao tác nhanh trong khi hệ thống tự nhận diện ngầm khách VIP/đối tác gắn với bàn để áp ưu đãi.
   - Hỗ trợ **Mã giảm giá Voucher** (`GIAM10`, `VIP50K`, `KHAITRUONG`), xem **Lịch sử hóa đơn**, **Lưu phiếu bill (.txt)** và thanh toán tự động trả bàn về Trống + cộng chi tiêu nâng hạng VIP.
5. **Tab 4 — Khách Hàng VIP (`CustomerView`):** 4 thẻ thống kê hạng thành viên (Standard 0%, Silver −5%, Gold −10%, Diamond −15%), tìm kiếm nhanh, đăng ký khách hàng mới kiểm tra chuẩn SĐT/Email và lưu trực tiếp `data/customers.json`.
6. **Tab 5 — Thống Kê (Chỉ Admin — `StatsView`):** Hàng 4 thẻ KPI thời gian thực, biểu đồ trạng thái đặt bàn, xếp hạng bàn đặt nhiều nhất, nút **Mở Dashboard 4 KPI** (4 biểu đồ matplotlib trực quan) và nút **Xuất báo cáo CSV/TXT** (`bao_cao_dat_ban.csv`, `bao_cao_khach_hang.csv`, `bao_cao_tong_hop.txt` vào thư mục `output/`).

### Công thức tính tiền hóa đơn

```text
Giá sau thuế      = giá gốc x (1 + thuế suất: 5% - 10%)
Tiền món          = tổng (giá sau thuế x số lượng)
Phụ thu phòng     = tiền món x phụ thu loại phòng (VIP 25%, Hội nghị 15%, Gia đình 10%, Sân vườn 5%, Thường 0%)
Giảm giá VIP      = tiền món x mức giảm hạng thẻ (Silver 5%, Gold 10%, Diamond 15%)
Giảm Voucher      = mức giảm theo mã khuyến mãi (GIAM10 / VIP50K / KHAITRUONG)
TỔNG THỰC THU     = tiền món + phụ thu phòng - giảm giá VIP - giảm Voucher
```

## 4. Đóng gói file chạy `.exe` (PyInstaller — Windows)

```powershell
pyinstaller --onefile --windowed --add-data "data;data" --name "RESTO_MANAGER" main.py
```

File `RESTO_MANAGER.exe` xuất ra trong thư mục `dist/` có thể copy sang máy Windows khác chạy độc lập không cần cài Python (dữ liệu `data/` được giải nén tự động qua `sys._MEIPASS`).

## 5. Cấu trúc thư mục

```text
main.py                     Điểm khởi chạy chính (mặc định mở GUI Tkinter 5 tab)
app_gui.py                  Khởi tạo đường dẫn tài nguyên (.exe sys._MEIPASS) & mở GUI
seed_data.py                Khởi tạo lại toàn bộ dữ liệu mẫu dạng JSON vào data/
test_gui.py                 Giao diện minh họa riêng Nhiệm vụ A
requirements.txt            Danh sách thư viện phụ thuộc (matplotlib)
data/                       Dữ liệu JSON: areas, rooms, tables, users, customers,
                            reservations, datban, menu_items, orders (.json)
modules/
  quan_ly_ban_phong.py      [A] Khu vực, 5 loại phòng, bàn, BanPhongManager
  nguoi_dung.py             [A] Role, User (SHA-256 + salt), UserManager
  table_widget.py           [A] Custom Widget sơ đồ bàn phân khu & kéo thả (tk.Canvas)
  database.py               [A] Đọc/ghi JSON: areas, rooms, tables, users
  quan_ly_khach_hang.py     [B] Khách hàng, kiểm tra Regex, hạng VIP, QuanLyKhachHang
  dat_ban.py                [B] Phiếu đặt bàn, kiểm tra trùng giờ, lưu/đọc JSON
  chinh_sach_uu_dai.py      [B] Chính sách chiết khấu theo loại khách & hạng VIP
  json_handler.py           [B] Tiện ích đọc/ghi JSON
  views/                    [A+B+C] 6 màn hình giao diện GUI Tkinter + du_lieu_c.py
  thuc_don.py               [C] MenuItem (ABC) + 4 lớp con đa hình, ThucDonManager
  hoa_don.py                [C] Order, OrderItem, thanh toán, in hóa đơn
  thong_ke.py               [C] 4 KPI, 4 biểu đồ, dashboard matplotlib
  bao_cao.py                [C] Xuất báo cáo CSV (utf-8-sig), TXT
  database_c.py             [C] Đọc/ghi JSON: menu_items, orders
tests/
  test_nguoi_a.py           7 ca kiểm thử Nhiệm vụ A
  test_nguoi_b.py           6 ca kiểm thử Nhiệm vụ B
  test_nguoi_c.py           22 ca kiểm thử Nhiệm vụ C
  test_tich_hop.py          5 ca kiểm thử tích hợp toàn hệ thống
  test_giao_dien_c.py       3 ca kiểm thử dữ liệu giao diện (PR #4) -> Tổng 43/43 OK
```
