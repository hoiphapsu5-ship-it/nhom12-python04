-- ============================================================
-- DATABASE SCHEMA - NHIỆM VỤ 3 (THỰC ĐƠN & HÓA ĐƠN)
-- Hệ thống Quản lý Nhà hàng - Lớp Python 04
-- ============================================================

PRAGMA foreign_keys = ON;

-- 1. Bảng Món ăn (menu_items) - 4 danh mục, thuế theo loại món
CREATE TABLE IF NOT EXISTS menu_items (
    item_id   TEXT PRIMARY KEY,
    name      TEXT NOT NULL,
    price     REAL NOT NULL CHECK (price >= 0),
    category  TEXT NOT NULL CHECK (category IN ('Khai vị', 'Món chính', 'Tráng miệng', 'Đồ uống')),
    tax_rate  REAL NOT NULL
);

-- 2. Bảng Hóa đơn (orders) - liên kết bàn (Người A), khách và phiếu đặt (Người B)
CREATE TABLE IF NOT EXISTS orders (
    order_id        TEXT PRIMARY KEY,
    table_id        TEXT,
    customer_id     TEXT,
    reservation_id  TEXT,
    created_at      TEXT NOT NULL,
    paid_at         TEXT,
    status          TEXT NOT NULL,
    subtotal        REAL NOT NULL DEFAULT 0,
    tax             REAL NOT NULL DEFAULT 0,
    room_surcharge  REAL NOT NULL DEFAULT 0,
    discount        REAL NOT NULL DEFAULT 0,
    total           REAL NOT NULL DEFAULT 0
);

-- 3. Bảng Chi tiết hóa đơn (order_items)
CREATE TABLE IF NOT EXISTS order_items (
    order_id    TEXT NOT NULL,
    item_id     TEXT NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_price  REAL NOT NULL,
    final_price REAL NOT NULL,
    note        TEXT DEFAULT '',
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES menu_items(item_id)
);
