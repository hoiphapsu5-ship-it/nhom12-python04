# CẬP NHẬT TIẾN ĐỘ DỰ ÁN — NHÓM 12 (LỚP PYTHON 04)

- **Đề tài:** Hệ thống Quản lý Nhà hàng (`nhom12-python04`)
- **Kho lưu trữ:** https://github.com/hoiphapsu5-ship-it/nhom12-python04
- **Ngày cập nhật:** 06/12/2026
- **Người tổng hợp:** Nhóm trưởng (Người A — `hoiphapsu5-ship-it`)

---

## 1. Tổng quan tiến độ toàn nhóm

| Thành viên | Nhánh Git / PR | Tỷ lệ hoàn thành | Trạng thái hiện tại |
|---|---|---|---|
| **Người A** (`hoiphapsu5-ship-it`) | `feature/A` (PR #1 — Open) | **100%** | Đã hoàn thiện đủ module, SQLite 4 bảng, `TableWidget` kéo thả, 7/7 unit test pass. Chờ gộp vào `main`. |
| **Người B** (`roinguyen10022006-afk`) | `feature/B` (PR #2 — Open) & `feature-tkinter-views` | **~85%** | Đã sửa lỗi import, hoàn thiện 6/6 unit test và dựng khung giao diện Tkinter trên `feature-tkinter-views`. Còn thiếu schema SQLite (`customers`, `reservations`), chưa gộp về `feature/B` và cần đồng bộ lại `Table` với Người A. |
| **Người C** (`nn213`) | `feature/C` (PR #3 — Open) | **~95%** | Đã hoàn thiện đủ 4 module (`thuc_don`, `hoa_don`, `thong_ke`, `bao_cao`), `schema_c.sql`, `database_c.py`, `seed_data.py`, `main.py`, `README.md` và test. Chờ gộp A + B để chạy test tích hợp đầy đủ. |
| **Nhánh `main` (Tích hợp cuối)** | `main` | **Chưa gộp (0/3 PR)** | Hiện vẫn đang là khung thư mục ban đầu; cần lần lượt gộp PR #1, #2, #3 vào `main` rồi chạy kiểm thử tích hợp. |

---

## 2. Chi tiết từng thành viên

### A. Người A — Nhiệm vụ 1: Backend Core & Quản lý Bàn/Phòng (`feature/A` — PR #1)
- **Đã hoàn thành:**
  - `modules/quan_ly_ban_phong.py`: `Area`, `Room` (5 loại phòng với 5 mức phụ thu khác nhau + tiện nghi), `Table` (5 trạng thái), `BanPhongManager` (CRUD + tìm kiếm/lọc).
  - `modules/nguoi_dung.py`: `User` (SHA-256 + salt), `Role` (`ADMIN`/`STAFF`), 4 tài khoản mẫu, `UserManager` (đăng nhập/đăng xuất/đổi mật khẩu/CRUD user chỉ cho Admin).
  - `modules/table_widget.py` & `test_gui.py`: Custom Widget `tk.Canvas` tô màu 5 trạng thái + VIP, kéo thả mượt mà, click xem chi tiết.
  - `modules/database.py` & `database/schema_a.sql`: Schema SQLite 4 bảng (`areas`, `rooms`, `tables`, `users`).
  - `tests/test_nguoi_a.py`: 7/7 unit test đạt `OK`.
- **Cần làm tiếp:**
  - Cập nhật `feature/A` đồng bộ với commit mới nhất trên `main` (xử lý lệch file `phan_chia_nhiem_vu.txt`) và bấm **Merge PR #1** vào `main`.

### B. Người B — Nhiệm vụ 2: Khách hàng & Đặt bàn/phòng (`feature/B` — PR #2 & `feature-tkinter-views`)
- **Đã hoàn thành (commit `2105f39` & `f26da36` trên `feature-tkinter-views`):**
  - `modules/quan_ly_khach_hang.py`, `modules/dat_ban.py`, `modules/chinh_sach_uu_dai.py`: đã sửa lỗi import và hoàn thiện logic cơ bản.
  - `tests/test_nguoi_b.py`: đạt 6/6 unit test `OK`.
  - `modules/views/`: dựng sẵn 7 file giao diện Tkinter (`login_view`, `main_view`, `booking_view`, `table_map_view`, `stats_view`, `widgets/stat_chart`, `widgets/table_widget`).
- **Còn thiếu / cần sửa trước khi gộp vào `main`:**
  1. **Gộp nhánh `feature-tkinter-views` về `feature/B`** (vì PR #2 hiện vẫn đang trỏ vào bản cũ từ 24/10 còn lỗi import).
  2. **Bổ sung Database schema** cho 2 bảng `customers` và `reservations` (`database/schema_b.sql`).
  3. **Sửa xung đột lớp `Table` trong `modules/dat_ban.py`**: bỏ lớp `Table` tạm khai báo cục bộ và import lại `from modules.quan_ly_ban_phong import Table, TableStatus` của Người A sau khi A gộp vào `main`.
  4. **Đồng bộ giao diện `modules/views/`**: tránh trùng lặp với `modules/table_widget.py` của A và nối vào dữ liệu thật khi tích hợp.

### C. Người C — Nhiệm vụ 3: Thực đơn, Hóa đơn, Thống kê & Tích hợp (`feature/C` — PR #3)
- **Đã hoàn thành (commit `67e5c3d` ngày 28/11):**
  - `modules/thuc_don.py` (lớp trừu tượng `MenuItem` + 4 lớp con đa hình thuế suất), `modules/hoa_don.py`, `modules/thong_ke.py`, `modules/bao_cao.py` (xuất CSV/TXT).
  - `database/schema_c.sql` & `modules/database_c.py` (3 bảng `menu_items`, `orders`, `order_items`).
  - `seed_data.py`, `main.py` (menu CLI), `README.md`, `tests/test_nguoi_c.py`, `tests/test_tich_hop.py`.
- **Cần làm tiếp:**
  1. Chờ PR #1 (A) và PR #2 (B) gộp vào `main`, sau đó gộp **PR #3 (C)** vào `main`.
  2. Chạy lại `tests/test_tich_hop.py` khi đã đủ cả 3 phân hệ (hiện đang bỏ qua do thiếu module của A và B trên nhánh `feature/C`).
  3. Phối hợp cùng A và B thống nhất giao diện chạy chính trên `main.py` (kết hợp CLI/Tkinter và cơ sở dữ liệu dùng chung).

---

## 3. Kế hoạch chốt hạ & Gộp bài vào `main`

1. **Bước 1 (Người A):** Đồng bộ `feature/A` với `main` và **Merge PR #1** vào `main`.
2. **Bước 2 (Người B):** Gộp `feature-tkinter-views` vào `feature/B`, bổ sung `database/schema_b.sql`, sửa lại import `Table` dùng chung của Người A → **Merge PR #2** vào `main`.
3. **Bước 3 (Người C):** Kéo `main` mới nhất về `feature/C`, kiểm tra tương thích với A & B → **Merge PR #3** vào `main`.
4. **Bước 4 (Cả nhóm):** Chạy kiểm thử toàn hệ thống bằng lệnh `python -m unittest discover -s tests -v`, chạy thử `seed_data.py` + `main.py` và hoàn thiện báo cáo nộp bài.
