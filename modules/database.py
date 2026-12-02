import os
import sqlite3
from typing import Dict, List, Optional
from modules.nguoi_dung import Role, User
from modules.quan_ly_ban_phong import Area, Room, RoomType, Table, TableStatus


class DatabaseManager:
    """Quản lý kết nối và schema SQLite cho các bảng: areas, rooms, tables, users"""

    def __init__(self, db_path: str = "database/restaurant.db"):
        self.db_path = db_path
        if db_path != ":memory:":
            parent = os.path.dirname(db_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.init_schema()

    def init_schema(self):
        """Khởi tạo 4 bảng dữ liệu theo yêu cầu Nhiệm vụ A"""
        cursor = self.conn.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS areas (
                area_id TEXT PRIMARY KEY,
                name TEXT NOT NULL
            );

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

            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                full_name TEXT DEFAULT '',
                role TEXT NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    # --- Lưu dữ liệu ---
    def save_area(self, area: Area):
        self.conn.execute(
            "INSERT OR REPLACE INTO areas (area_id, name) VALUES (?, ?)",
            (area.area_id, area.name),
        )
        self.conn.commit()

    def save_room(self, room: Room):
        area_id = room.area.area_id if room.area else None
        amenities_str = ",".join(room.amenities)
        self.conn.execute(
            """
            INSERT OR REPLACE INTO rooms
                (room_id, area_id, name, room_type, capacity, surcharge_rate, amenities)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                room.room_id,
                area_id,
                room.name,
                room.room_type.value,
                room.capacity,
                room.surcharge_rate,
                amenities_str,
            ),
        )
        self.conn.commit()

    def save_table(self, table: Table):
        self.conn.execute(
            """
            INSERT OR REPLACE INTO tables
                (table_id, room_id, name, seats, pos_x, pos_y, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                table.table_id,
                table.room.room_id,
                table.name,
                table.seats,
                table.position[0],
                table.position[1],
                table.status.value,
            ),
        )
        self.conn.commit()

    def save_user(self, user: User):
        self.conn.execute(
            """
            INSERT OR REPLACE INTO users (username, full_name, role, salt, password_hash)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user.username, user.full_name, user.role.value, user.salt, user.password_hash),
        )
        self.conn.commit()

    # --- Đọc dữ liệu ---
    def load_all_areas(self) -> Dict[str, Area]:
        rows = self.conn.execute("SELECT * FROM areas").fetchall()
        return {row["area_id"]: Area(row["area_id"], row["name"]) for row in rows}

    def load_all_rooms(self, areas: Optional[Dict[str, Area]] = None) -> Dict[str, Room]:
        rows = self.conn.execute("SELECT * FROM rooms").fetchall()
        rooms: Dict[str, Room] = {}
        for row in rows:
            amenities = [a for a in row["amenities"].split(",") if a] if row["amenities"] else []
            room = Room(
                room_id=row["room_id"],
                name=row["name"],
                room_type=RoomType(row["room_type"]),
                capacity=row["capacity"],
                amenities=amenities,
                surcharge_rate=row["surcharge_rate"],
            )
            if areas and row["area_id"] in areas:
                areas[row["area_id"]].add_room(room)
            rooms[room.room_id] = room
        return rooms

    def load_all_tables(self, rooms: Dict[str, Room]) -> Dict[str, Table]:
        rows = self.conn.execute("SELECT * FROM tables").fetchall()
        tables: Dict[str, Table] = {}
        for row in rows:
            room = rooms.get(row["room_id"])
            if room is None:
                continue
            table = Table(
                table_id=row["table_id"],
                room=room,
                name=row["name"],
                seats=row["seats"],
                x=row["pos_x"],
                y=row["pos_y"],
            )
            table.status = TableStatus(row["status"])
            tables[table.table_id] = table
        return tables

    def load_all_users(self) -> List[User]:
        rows = self.conn.execute("SELECT * FROM users").fetchall()
        users: List[User] = []
        for row in rows:
            user = User.__new__(User)
            user.username = row["username"]
            user.full_name = row["full_name"]
            user.role = Role(row["role"])
            user.salt = row["salt"]
            user.password_hash = row["password_hash"]
            users.append(user)
        return users

    def close(self):
        self.conn.close()
