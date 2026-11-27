-- ============================================================
-- DATABASE SCHEMA - NHIỆM VỤ A (BACKEND CORE & QUẢN LÝ BÀN/PHÒNG)
-- Hệ thống Quản lý Nhà hàng - Nhóm 11 - Lớp Python 04
-- ============================================================

PRAGMA foreign_keys = ON;

-- 1. Bảng Khu vực (areas)
CREATE TABLE IF NOT EXISTS areas (
    area_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

-- 2. Bảng Phòng ăn (rooms) - 5 loại: VIP, Thường, Hội nghị, Gia đình, Sân vườn
CREATE TABLE IF NOT EXISTS rooms (
    room_id TEXT PRIMARY KEY,
    area_id TEXT,
    name TEXT NOT NULL,
    room_type TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    surcharge_rate REAL NOT NULL DEFAULT 0.0,
    amenities TEXT DEFAULT '',
    FOREIGN KEY (area_id) REFERENCES areas(area_id) ON DELETE SET NULL
);

-- 3. Bảng Bàn ăn (tables) - Lưu tọa độ (pos_x, pos_y) và 5 trạng thái
CREATE TABLE IF NOT EXISTS tables (
    table_id TEXT PRIMARY KEY,
    room_id TEXT NOT NULL,
    name TEXT NOT NULL,
    seats INTEGER NOT NULL,
    pos_x INTEGER NOT NULL DEFAULT 0,
    pos_y INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL,
    FOREIGN KEY (room_id) REFERENCES rooms(room_id) ON DELETE CASCADE
);

-- 4. Bảng Người dùng & Phân quyền (users) - Lưu SHA-256 + salt
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    full_name TEXT DEFAULT '',
    role TEXT NOT NULL CHECK (role IN ('admin', 'staff')),
    salt TEXT NOT NULL,
    password_hash TEXT NOT NULL
);
