# BÁO CÁO TIẾN ĐỘ DỰ ÁN — NHÓM 12

- **Đề tài:** Hệ thống Quản lý Đặt bàn Nhà hàng (`nhom12-python04`)
- **Môn học:** Lập trình Python (Lớp Python 04 — `15DHTMDT05`)
- **Giảng viên hướng dẫn:** Huỳnh Thị Lệ Quyên
- **Link GitHub:** https://github.com/hoiphapsu5-ship-it/nhom12-python04
- **Ngày cập nhật:** 10/12/2026

---

## 1. Tiến độ chung của nhóm

| Thành viên | GitHub | Nhánh / PR | Tiến độ | Tình trạng |
|---|---|---|---|---|
| **Nguyễn Nhật Long** (Người A — Nhóm trưởng) | `hoiphapsu5-ship-it` | `feature/A` (PR #1 — Đã gộp) | **100%** | Hoàn thiện đủ module bàn/phòng, phân quyền SHA-256 + salt, `TableWidget` kéo thả, lưu JSON, 7/7 test pass. |
| **Nguyễn Thị Rơi** (Người B) | `roinguyen10022006-afk` | `feature/B` (PR #2 — Đã gộp) | **100%** | Hoàn thiện khách hàng, đặt bàn 5 loại phòng, chuyển/hủy bàn, ưu đãi, giao diện Tkinter, lưu JSON, 6/6 test pass. |
| **Lê Ly Na** (Người C) | `nn213` | `feature/C` (PR #3 — Đã gộp) | **100%** | Hoàn thiện thực đơn đa hình, hóa đơn, thống kê KPI/Dashboard, xuất CSV/TXT, lưu JSON, `seed_data.py`, `main.py`, 22/22 test pass. |
| **Tích hợp chung (`main`)** | Cả nhóm | `main` (3/3 PR đã gộp) | **100%** | Đã gộp đủ 3 PR, đồng bộ lưu trữ JSON trong `data/`, nối xác thực thật `LoginView` -> `MainView` (nhúng `TableWidget` kéo thả), **40/40 test pass (`OK`)**. |

---

## 2. Kết quả kiểm thử & hoàn thiện cuối cùng

- **Đồng bộ lưu trữ JSON (`data/*.json`):** Toàn bộ 3 phân hệ lưu tập trung tại thư mục `data/` (`areas.json`, `rooms.json`, `tables.json`, `users.json`, `customers.json`, `reservations.json`, `datban.json`, `menu_items.json`, `orders.json`).
- **Tích hợp giao diện:**
  - `python -m modules.views.login_view`: đăng nhập xác thực thật qua `UserManager` (SHA-256 + salt) -> mở `MainView` (nhúng trực tiếp `TableWidget` kéo thả 20 bàn + nút Lưu vị trí JSON, Đặt/Chuyển/Hủy bàn, Thống kê).
  - `python test_gui.py`: giao diện minh họa đầy đủ toàn bộ chức năng Nhiệm vụ A.
  - `python main.py`: chương trình tổng hợp đầy đủ 7 chức năng A + B + C + mở Dashboard 4 KPI & xuất báo cáo CSV/TXT.
- **Kiểm thử tự động:** Chạy `python -m unittest discover -s tests -v` đạt **40/40 ca kiểm thử (`OK`)** (7 ca A + 6 ca B + 22 ca C + 5 ca tích hợp).
