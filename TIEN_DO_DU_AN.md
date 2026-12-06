# BÁO CÁO CẬP NHẬT TIẾN ĐỘ DỰ ÁN — NHÓM 12

- **Đề tài:** Xây dựng Hệ thống Quản lý Nhà hàng (`nhom12-python04`)
- **Môn học:** Lập trình Python — **Lớp:** Python 04
- **Giáo viên hướng dẫn:** Huỳnh Thị Lệ Quyên
- **Kho lưu trữ GitHub:** https://github.com/hoiphapsu5-ship-it/nhom12-python04
- **Ngày cập nhật:** 06/12/2026
- **Người lập báo cáo:** Nhóm trưởng (Người A — `hoiphapsu5-ship-it`)

---

## 1. Tổng quan tiến độ các nhánh & Pull Request

| Thành viên | Tài khoản GitHub | Nhánh Git / Pull Request | Commit gần nhất | Tỷ lệ hoàn thành | Đánh giá nhanh |
|---|---|---|---|---|---|
| **Người A** (Nhóm trưởng) | `hoiphapsu5-ship-it` | `feature/A` (PR #1 — Open) | `fb43525` (27/11/2026) | **100%** | Hoàn thiện đủ module, SQLite 4 bảng, GUI kéo thả, 7/7 unit test pass. |
| **Người B** | `roinguyen10022006-afk` | `feature/B` (PR #2 — Open) & `feature-tkinter-views` | `f26da36` (28/11/2026) | **~85%** | Đã fix lỗi import, 6/6 unit test pass, có 7 file UI Tkinter. Thiếu `schema_b.sql` và chưa gộp về `feature/B`. |
| **Người C** | `nn213` | `feature/C` (PR #3 — Open) | `67e5c3d` (28/11/2026) | **~95%** | Đã hoàn thiện 4 module, `schema_c.sql`, `database_c.py`, `seed_data.py`, `main.py`, `README.md`, unit test. |
| **Tích hợp chung** | Cả nhóm | `main` (Default) | `969f690` (24/10/2026) | **Chưa gộp (0/3 PR)** | Chờ đồng bộ giao diện gọi hàm giữa A–B–C rồi lần lượt Merge PR #1, #2, #3 vào `main`. |

---

## 2. Chi tiết tiến độ từng thành viên (Đối chiếu Deliverables)

### 2.1. Người A — Nhiệm vụ 1: Backend Core & Quản lý Bàn/Phòng (`feature/A`, PR #1)
- **Các commit đã thực hiện:** `e01e725` (*Hoàn thiện đầy đủ Nhiệm vụ A*), `e221505` (*Thêm `database/schema_a.sql`*), `fb43525` (*Cập nhật tên Nhóm 12*).

| Hạng mục theo phân công | File / Module | Trạng thái | Ghi chú chi tiết |
|---|---|---|---|
| Quản lý Khu vực, Phòng (5 loại, 5 mức phụ thu, tiện nghi), Bàn (5 trạng thái) | `modules/quan_ly_ban_phong.py` | ✅ Hoàn thành | Đủ `Area`, `Room`, `Table`, `BanPhongManager` (CRUD + tìm kiếm/lọc đa điều kiện + đổi phụ thu hàng loạt). |
| Tài khoản & Phân quyền (SHA-256 + salt, Admin/Staff, 4 tài khoản mẫu) | `modules/nguoi_dung.py` | ✅ Hoàn thành | Đủ `Role`, `User`, `DEFAULT_USERS`, `UserManager` (login/logout/đổi mật khẩu/CRUD user chỉ cho Admin). |
| Custom Widget `TableWidget` (kéo thả + màu trạng thái + click chi tiết) | `modules/table_widget.py`, `test_gui.py` | ✅ Hoàn thành | Kế thừa `tk.Canvas`, kéo thả mượt cập nhật `(x, y)`, click mở popup chi tiết, 5 màu trạng thái + nổi bật VIP. |
| Database SQLite 4 bảng (`areas`, `rooms`, `tables`, `users`) | `modules/database.py`, `database/schema_a.sql` | ✅ Hoàn thành | Bật khóa ngoại `PRAGMA foreign_keys = ON`, có hàm `save_*` và `load_all_*`. |
| Unit Test phân quyền, bàn/phòng, mật khẩu, SQLite | `tests/test_nguoi_a.py` | ✅ Hoàn thành | **7/7 unit test pass (`OK`)** chạy trong 0.009s. |
| Đồng bộ & Merge PR #1 vào `main` | PR #1 (`feature/A` → `main`) | ⏳ Chờ xử lý | Chậm 1 commit so với `main` (`phan_chia_nhiem_vu.txt`), cần cập nhật rồi Merge trước tiên. |

---

### 2.2. Người B — Nhiệm vụ 2: Khách hàng & Đặt bàn/phòng (`feature/B` & `feature-tkinter-views`)
- **Các commit đã thực hiện:** `0aa27dd` (24/10 trên `feature/B`), `2105f39` (*Cập nhật 7 file giao diện Tkinter trong `modules/views/`*), `f26da36` (*Fix lỗi import & hoàn thiện 6/6 unit test OK* ngày 28/11 trên `feature-tkinter-views`).

| Hạng mục theo phân công | File / Module | Trạng thái | Ghi chú chi tiết |
|---|---|---|---|
| Quản lý Khách hàng (3 loại, 4 hạng VIP, Regex) | `modules/quan_ly_khach_hang.py` | ✅ Hoàn thành | Đã có `Customer`, `CustomerType`, `VIPTier`, kiểm tra Regex SĐT/Email, nâng hạng VIP. |
| Quản lý Đặt bàn (kiểm tra trùng giờ, đặt cọc VIP) | `modules/dat_ban.py` | ⚠️ Cần chỉnh nhẹ | Logic cơ bản và overlap đã chạy qua test, nhưng đang định nghĩa 1 class `Table` tạm bên trong; cần đổi lại import `Table` của Người A khi gộp. |
| Chính sách ưu đãi | `modules/chinh_sach_uu_dai.py` | ✅ Hoàn thành | Đã sửa lỗi import ở commit `f26da36`. |
| Unit Test Nhiệm vụ B | `tests/test_nguoi_b.py` | ✅ Hoàn thành | Đạt **6/6 unit test `OK`** trên nhánh `feature-tkinter-views`. |
| Giao diện Tkinter bổ sung (`modules/views/`) | 7 file trong `modules/views/` | ⏳ Đang hoàn thiện | Đã dựng khung đẹp (login, sơ đồ bàn, đặt bàn, thống kê), đang dùng dữ liệu mẫu cứng; cần nối backend thật khi tích hợp. |
| Database schema (`customers`, `reservations`) | `database/schema_b.sql` | ❌ Chưa có | Cần bổ sung file SQL thiết kế 2 bảng `customers` và `reservations`. |
| Gộp nhánh `feature-tkinter-views` về `feature/B` (PR #2) | PR #2 (`feature/B` → `main`) | ⏳ Chờ xử lý | PR #2 hiện vẫn trỏ vào bản cũ 24/10; cần gộp code ngày 28/11 về `feature/B` trước khi Merge vào `main`. |

---

### 2.3. Người C — Nhiệm vụ 3: Thực đơn, Hóa đơn, Thống kê & Tích hợp (`feature/C`, PR #3)
- **Các commit đã thực hiện:** `fd80898` (24/10), `67e5c3d` (*Hoàn thiện Nhiệm vụ 3* — ngày 28/11, +2.005 dòng, 12 file).

| Hạng mục theo phân công | File / Module | Trạng thái | Ghi chú chi tiết |
|---|---|---|---|
| Thực đơn đa hình (`MenuItem` abstract + 4 lớp con) | `modules/thuc_don.py` | ✅ Hoàn thành | Đủ 4 lớp con (`Appetizer` 5%, `MainCourse` 8%, `Dessert` 5%, `Beverage` 10%). |
| Hóa đơn (`OrderItem`, `Order`) | `modules/hoa_don.py` | ✅ Hoàn thành | Tính tổng tiền, thuế, phụ thu phòng. |
| Thống kê (4 KPI + biểu đồ) & Xuất báo cáo CSV/TXT | `modules/thong_ke.py`, `modules/bao_cao.py` | ✅ Hoàn thành | Đủ 4 KPI, biểu đồ matplotlib, xuất CSV & TXT vào `database/`. |
| Database SQLite 3 bảng (`menu_items`, `orders`, `order_items`) | `database/schema_c.sql`, `modules/database_c.py` | ✅ Hoàn thành | Đã có đủ schema và hàm lưu/đọc SQLite cho phần C. |
| Dữ liệu mẫu, ứng dụng chính & tài liệu hướng dẫn | `seed_data.py`, `main.py`, `README.md` | ✅ Hoàn thành | Đã viết bản CLI `main.py`, `seed_data.py` và hướng dẫn chạy trong `README.md`. |
| Unit Test & Test tích hợp | `tests/test_nguoi_c.py`, `tests/test_tich_hop.py` | ⏳ Chờ tích hợp | `test_nguoi_c.py` hoàn thành; `test_tich_hop.py` đang tạm bỏ qua (`CO_DU_MODULE = False`) do chờ A & B gộp vào `main`. |

---

## 3. Các điểm kỹ thuật cần đồng bộ trước khi gộp vào `main`

1. **Xử lý lệch commit ở PR #1 (`feature/A`):** Đồng bộ lại `phan_chia_nhiem_vu.txt` giữa `feature/A` và `main` trước khi bấm Merge PR #1.
2. **Đồng bộ nhánh của Người B:** Gộp `feature-tkinter-views` vào `feature/B` để PR #2 nhận bản mới nhất (đã sửa lỗi import và pass 6/6 test), đồng thời bổ sung `database/schema_b.sql`.
3. **Thống nhất lớp dùng chung giữa A và B:**
   - Trong `modules/dat_ban.py` (Người B): bỏ class `Table` cục bộ, dùng lại `from modules.quan_ly_ban_phong import Table, TableStatus` của Người A.
   - Thống nhất 1 `TableWidget` duy nhất (giữa `modules/table_widget.py` của A và `modules/views/widgets/table_widget.py` của B).
4. **Thống nhất giao diện & Database chung trên `main`:**
   - Kết nối `modules/database.py` (A) + bảng của B + `modules/database_c.py` (C) vào cùng 1 file `database/restaurant.db`.
   - Thống nhất chạy `main.py` tích hợp cả phần CLI/Tkinter để demo trọn vẹn cho giảng viên.

---

## 4. Kế hoạch hoàn thiện (4 bước chốt hạ)

- [ ] **Bước 1 (Người A):** Đồng bộ `feature/A` với `main` và **Merge PR #1** vào `main`.
- [ ] **Bước 2 (Người B):** Gộp `feature-tkinter-views` → `feature/B`, thêm `database/schema_b.sql`, sửa lại import `Table` của A → **Merge PR #2** vào `main`.
- [ ] **Bước 3 (Người C):** Kéo `main` mới nhất về `feature/C`, kiểm tra tương thích với A & B → **Merge PR #3** vào `main`.
- [ ] **Bước 4 (Cả nhóm):** Chạy toàn bộ test bằng `python -m unittest discover -s tests -v`, chạy thử `seed_data.py` + `main.py`, chụp ảnh minh họa và hoàn thiện báo cáo Word nộp bài.
