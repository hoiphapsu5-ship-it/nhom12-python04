# TỔNG HỢP CẬP NHẬT MỚI NHẤT ĐỒ ÁN NHÓM 12 (DÀNH CHO CLAUDE CẬP NHẬT BÁO CÁO & SLIDE)

- **Repository GitHub:** `https://github.com/hoiphapsu5-ship-it/nhom12-python04` (nhánh `main`)
- **Ngày cập nhật:** 20/12/2026
- **Thành viên:** Nguyễn Nhật Long (Người A), Nguyễn Thị Rơi (Người B), Lê Ly Na (Người C)
- **Mục tiêu bản cập nhật:** Hoàn tất gộp PR #4 của Người C vào `main`, đồng bộ 100% luồng nghiệp vụ giữa Sơ đồ bàn ↔ Đặt bàn ↔ Thực đơn/Hóa đơn ↔ Khách hàng VIP ↔ Thống kê, đồng thời bổ sung các tính năng mở rộng (điểm cộng) và đóng gói file chạy `.exe` + `.zip`.

---

## 1. Trạng thái GitHub & Kiểm thử (Cần sửa trong Báo cáo Word)

- **Pull Request #4 của Lê Ly Na (`nn213`) ĐÃ ĐƯỢC GỘP (Merged) vào nhánh `main`** (merge commit `fa77645`, không xung đột).
  - Trong báo cáo cần **xóa/sửa các câu ghi "PR #4 đang chờ gộp" hoặc "chưa gộp vào main"** thành **"đã gộp hoàn chỉnh vào nhánh `main`"**.
- **Tổng số ca kiểm thử tự động (Unit & Integration Tests):** **43/43 ca đạt OK** (gồm 7 test Người A + 6 test Người B + 22 test Người C + 5 test tích hợp + 3 test giao diện dữ liệu `tests/test_giao_dien_c.py` từ PR #4).
  - Trong báo cáo cần đổi số ca kiểm thử từ `40` thành **`43/43`**.
- **Số mục/tab trên giao diện chính (`MainView`):** Đã nâng cấp từ 3 mục (bản cũ) / 4 mục (PR #4) lên **5 tab chính + 3 nút tiện ích tài khoản trên Sidebar** (đồng bộ dữ liệu trực tiếp qua thư mục `data/*.json`).

---

## 2. Chi tiết các nâng cấp nghiệp vụ & tính năng mới (Điểm cộng)

### 2.1. Thiết kế lại Sơ Đồ Bàn trực quan & Thêm/Xóa bàn (`modules/table_widget.py`, `modules/views/table_map_view.py`)
- **Phân khu rõ ràng theo từng phòng:** Vẽ dải nền phân khu riêng cho từng phòng (`Phòng VIP Hoàng Gia +25%`, `Phòng VIP Ngọc Trai +25%`, `Phòng Hội nghị +15%`, `Phòng Gia đình +10%`, `Sảnh Thường 1`, `Sảnh Thường 2`), có thanh cuộn ngang/dọc khi nhà hàng mở rộng nhiều bàn.
- **Thẻ bàn lớn và dễ đọc hơn (108x60px):** Hiển thị trực tiếp **Tên bàn (có sao vàng ★ với VIP) + Số chỗ ngồi + Trạng thái** ngay trên từng ô bàn, màu nền tương phản rõ theo 5 trạng thái.
- **Tính năng quản lý bàn mở rộng ngay trên giao diện:**
  - Bộ lọc nhanh theo từ khóa, 5 loại phòng và 5 trạng thái kèm thanh đếm số bàn trống/đã đặt/bảo trì.
  - Khung chi tiết bên phải: xem đầy đủ khu vực, phòng, tiện nghi, phụ thu %, tọa độ và **Đổi trạng thái bàn nhanh** (lưu thẳng `data/tables.json`).
  - Nút **`+ Thêm bàn mới`**: chọn phòng, nhập mã/tên bàn/số chỗ → thêm trực tiếp vào sơ đồ, lưu `data/tables.json` và tự động đồng bộ sang tab Đặt Bàn & Thực Đơn.
  - Nút **`Xóa bàn đang chọn`** (chỉ Admin, chặn xóa bàn đang có khách).
  - Nút **`Sắp xếp gọn`** tự căn đều các bàn theo hàng của từng phòng & nút **`Lưu vị trí (JSON)`**.
  - Nút **`Gọi món cho bàn này →`** nhảy thẳng sang tab Thực Đơn & Gọi Món với đúng bàn đó.

### 2.2. Nâng cấp tab Đặt Bàn đồng bộ 100% với Sơ đồ bàn thật (`modules/views/booking_view.py`, `data/datban.json`)
- **Đọc trực tiếp danh sách bàn thật** từ `data/tables.json` và `data/rooms.json` (thay thế danh sách 6 bàn cứng cũ bị lệch mã). Bàn mới thêm từ Sơ Đồ Bàn lập tức xuất hiện tại đây.
- **Tự động lọc chỉ hiển thị bàn còn trống:** Mặc định hộp chọn **Chọn Bàn Ăn** ẩn toàn bộ bàn đã đặt, đã đặt cọc, đang phục vụ hoặc đang bảo trì — chỉ hiển thị đúng các bàn còn trống kèm số chỗ ngồi (vd: `VIP1-1 - Phòng VIP Hoàng Gia (6 chỗ · Trống)`), kèm badge đếm số bàn còn trống trên tiêu đề và ô tick bật/tắt lọc khi cần xem toàn bộ.
- **Ràng buộc nghiệp vụ chặt chẽ:**
  - Chặn đặt trùng hoặc chuyển khách sang bàn không ở trạng thái `Trống`.
  - Chặn nhập số khách vượt quá sức chứa (`seats`) của bàn được chọn.
  - Khi Đặt bàn / Chuyển bàn / Hủy bàn, hệ thống tự động cập nhật trạng thái bàn trong `data/tables.json` (khi hủy hoặc chuyển bàn cũ thì tự trả bàn cũ về `Trống`).
- **Dọn sạch dữ liệu đặt bàn mẫu** trong `data/datban.json` (khớp đúng mã bàn thật `B02`, `B04`, `B06`, `B13` và tên khách hàng chuẩn) và căn lại bảng hiển thị đầy đủ 7 cột kể cả cột `TRẠNG THÁI`.

### 2.3. Nâng cấp tab Thực Đơn & Gọi Món / Hóa Đơn (`modules/views/order_view.py`)
- **Lọc bàn thông minh theo nghiệp vụ bếp & phục vụ thật:**
  - Mặc định hộp chọn **Bàn** chỉ hiển thị **các bàn đã đặt / đã đặt cọc / đang phục vụ / có hóa đơn đang mở** (gọn nhẹ chỉ hiện tên bàn, phòng và trạng thái — loại bỏ ô chọn Khách thừa cho nhân viên bếp/phục vụ thao tác nhanh).
  - Hệ thống tự động tra cứu ngầm thông tin khách VIP/Đối tác gắn với phiếu đặt của bàn đó để tự áp giảm giá VIP (5%–15%) và tự cộng chi tiêu nâng hạng khi thanh toán.
  - Có thêm ô tick **`Hiện thêm bàn trống (khách vãng lai chưa đặt trước)`** để linh hoạt phục vụ khách vãng lai (luôn ẩn bàn đang Bảo trì).
- **Tính năng điểm cộng — Mã giảm giá / Voucher khuyến mãi:**
  - Hỗ trợ nhập mã giảm giá áp dụng trực tiếp trên hóa đơn:
    - `GIAM10`: Giảm 10% (tối đa 300.000đ)
    - `VIP50K`: Giảm trực tiếp 50.000đ
    - `KHAITRUONG`: Giảm 15% (tối đa 500.000đ)
  - Hiển thị riêng dòng **`Giảm thêm Voucher`** trên giao diện và dòng **`THỰC THU SAU VOUCHER`** trên phiếu hóa đơn.
- **Tính năng điểm cộng — Lịch sử Hóa đơn & Lưu bill (`.txt`):**
  - Nút **`📜 Lịch sử HĐ`** xem toàn bộ hóa đơn trong `data/orders.json`, nhấp đúp xem lại chi tiết từng phiếu.
  - Nút **`💾 Lưu bill (.txt)`** xuất phiếu hóa đơn vào `output/hoa_don_<MãHĐ>.txt`.
- **Đồng bộ chốt đơn:** Khi bấm Thanh toán, tự động chuyển phiếu đặt tương ứng trong `data/datban.json` sang `Hoàn thành`, trả bàn về `Trống`, cộng chi tiêu & thông báo nếu khách tự động nâng hạng VIP.
- **Khắc phục lỗi hiển thị giao diện:** Căn lại độ rộng bảng Thực đơn hiển thị trọn cột `Sau thuế` và căn nút thanh công cụ hiển thị đủ chữ `Hủy đơn`, `Xem bill`, `Thanh toán`.

### 2.4. Tính năng điểm cộng — Tab Khách Hàng VIP (`modules/views/customer_view.py`)
- Hiển thị **4 thẻ thống kê hạng thành viên** (`Standard 0%`, `Silver -5%`, `Gold -10%`, `Diamond -15%`).
- Tìm kiếm nhanh khách hàng theo mã, họ tên hoặc SĐT; hiển thị tổng chi tiêu tích lũy và % ưu đãi.
- Form **Đăng ký khách hàng mới** kiểm tra định dạng Tên / SĐT / Email (chống trùng SĐT), lưu trực tiếp vào `data/customers.json` và dùng ngay được ở tab Thực Đơn & Gọi Món.

### 2.5. Tính năng điểm cộng — Quản lý Tài khoản (Admin), Đổi mật khẩu & Đăng xuất (`modules/views/main_view.py`, `modules/views/login_view.py`, `app_gui.py`)
- Bổ sung trên Sidebar:
  - **`👥 Quản Lý Tài Khoản` (chỉ Admin):** Xem danh sách, thêm mới và xóa tài khoản (sử dụng `UserManager` băm mật khẩu SHA-256 + salt).
  - **`🔑 Đổi Mật Khẩu`:** Cho phép người dùng đang đăng nhập đổi mật khẩu trực tiếp trên giao diện.
  - **`🚪 Đăng xuất / Đổi tài khoản`:** Chuyển nhanh giữa tài khoản `admin` (đủ 5 tab + quản trị) và `staff01` (tự động ẩn `Thống Kê`, `Quản Lý Tài Khoản`, `Xóa bàn`, `Thêm/Sửa/Xóa món`) ngay trong cùng phiên chạy mà không cần tắt mở lại ứng dụng.
- Tách vòng lặp `mainloop()` sạch giữa `LoginView` và `MainView` trong `login_view.py` và `app_gui.py`, loại bỏ hoàn toàn lỗi trắng màn hình trên Python 3.14 Windows.

### 2.6. Đóng gói sản phẩm hoàn chỉnh (`app_gui.py`, `dong_goi_nop_co.py`)
- Đóng gói thành file thực thi độc lập **`RESTO_MANAGER.exe`** (PyInstaller `--onefile --windowed`, tự nhúng sẵn dữ liệu `data/` JSON để chạy trên máy Windows không cần cài Python) kèm 2 gói nén `.zip` sạch trong thư mục riêng `Nhom12_Python04_NopCo/`.

---

## 3. Gợi ý cho Claude khi sửa lại Báo cáo Word & Slide

1. **Cập nhật Chương 2 / Tiến độ / Kiểm thử:**
   - Xác nhận PR #4 đã merge vào `main`, tổng kiểm thử là **43/43 ca đạt OK**.
   - Cập nhật sơ đồ / mô tả giao diện chính từ 4 mục lên **5 tab chính** (`Sơ Đồ Bàn`, `Đặt Bàn`, `Thực Đơn & Gọi Món`, `Khách Hàng VIP`, `Thống Kê`) + **3 chức năng tài khoản trên Sidebar** (`Quản Lý Tài Khoản`, `Đổi Mật Khẩu`, `Đăng xuất`).
2. **Bổ sung mục "Các tính năng nâng cấp & mở rộng (Điểm cộng)":**
   - Nêu rõ 6 điểm cải tiến nổi bật: (1) Sơ đồ bàn phân khu trực quan + Thêm/Xóa bàn; (2) Đặt bàn đồng bộ bàn thật + chống đặt trùng & vượt sức chứa; (3) Thực đơn lọc chỉ bàn có khách đặt + tự khớp khách; (4) Hệ thống Voucher khuyến mãi (`GIAM10`, `VIP50K`, `KHAITRUONG`); (5) Tab Khách hàng VIP + Lịch sử hóa đơn + Lưu bill `.txt`; (6) Quản lý tài khoản, đổi mật khẩu, đăng xuất chuyển vai trò trực tiếp & đóng gói file `.exe` chạy độc lập.
3. **Thay ảnh chụp màn hình mới** (sau khi chạy lại giao diện mới) cho các hình Sơ đồ bàn, Đặt bàn, Thực đơn & Hóa đơn (có Voucher), Tab Khách hàng VIP và Sidebar có nút Đăng xuất.
