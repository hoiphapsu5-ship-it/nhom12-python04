"""
Module quản lý lưu trữ dữ liệu dạng JSON cho Nhiệm vụ A (Người A).
Lưu 4 tệp trong thư mục data/: areas.json, rooms.json, tables.json, users.json.
Sử dụng thư viện chuẩn json (json.load / json.dump) và xử lý ngoại lệ try...except.
"""
import json
import os
from typing import Dict, List, Optional
from modules.nguoi_dung import Role, User
from modules.quan_ly_ban_phong import Area, Room, RoomType, Table, TableStatus


class DatabaseManager:
    """Quản lý đọc/ghi dữ liệu JSON cho 4 nhóm: areas, rooms, tables, users"""

    def __init__(self, data_dir: str = "data"):
        self._in_memory = data_dir == ":memory:"
        if self._in_memory:
            self.data_dir = ":memory:"
            self._mem_store: Dict[str, List[dict]] = {
                "areas": [],
                "rooms": [],
                "tables": [],
                "users": [],
            }
        else:
            # Nếu truyền đường dẫn file (vd: .../restaurant.db) thì tự lấy thư mục chứa nó
            if data_dir.endswith((".db", ".sqlite", ".json")):
                data_dir = os.path.dirname(data_dir) or "data"
            self.data_dir = data_dir
            os.makedirs(self.data_dir, exist_ok=True)
            self._mem_store = {}
        self.init_schema()

    def _file_path(self, name: str) -> str:
        return os.path.join(self.data_dir, f"{name}.json")

    def _read_json(self, name: str) -> List[dict]:
        """Đọc danh sách bản ghi từ file JSON, có xử lý lỗi FileNotFoundError & JSONDecodeError"""
        if self._in_memory:
            return list(self._mem_store.get(name, []))
        path = self._file_path(name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write_json(self, name: str, records: List[dict]):
        """Ghi danh sách bản ghi ra file JSON chuẩn UTF-8"""
        if self._in_memory:
            self._mem_store[name] = list(records)
            return
        os.makedirs(self.data_dir, exist_ok=True)
        path = self._file_path(name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    def _upsert(self, name: str, key_field: str, record: dict):
        """Thêm mới hoặc cập nhật bản ghi theo khóa chính"""
        records = self._read_json(name)
        records = [r for r in records if r.get(key_field) != record[key_field]]
        records.append(record)
        self._write_json(name, records)

    def init_schema(self):
        """Khởi tạo sẵn 4 file JSON rỗng nếu chưa tồn tại"""
        if self._in_memory:
            return
        for name in ("areas", "rooms", "tables", "users"):
            path = self._file_path(name)
            if not os.path.exists(path):
                self._write_json(name, [])

    # --- Lưu dữ liệu vào JSON ---
    def save_area(self, area: Area):
        self._upsert("areas", "area_id", {
            "area_id": area.area_id,
            "name": area.name,
        })

    def save_room(self, room: Room):
        self._upsert("rooms", "room_id", {
            "room_id": room.room_id,
            "area_id": room.area.area_id if room.area else None,
            "name": room.name,
            "room_type": room.room_type.value,
            "capacity": room.capacity,
            "surcharge_rate": room.surcharge_rate,
            "amenities": list(room.amenities),
        })

    def save_table(self, table: Table):
        self._upsert("tables", "table_id", {
            "table_id": table.table_id,
            "room_id": table.room.room_id if table.room else None,
            "name": table.name,
            "seats": table.seats,
            "pos_x": table.position[0],
            "pos_y": table.position[1],
            "status": table.status.value,
        })

    def save_user(self, user: User):
        self._upsert("users", "username", {
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role.value,
            "salt": user.salt,
            "password_hash": user.password_hash,
        })

    # --- Đọc dữ liệu từ JSON ---
    def load_all_areas(self) -> Dict[str, Area]:
        return {
            row["area_id"]: Area(row["area_id"], row["name"])
            for row in self._read_json("areas")
        }

    def load_all_rooms(self, areas: Optional[Dict[str, Area]] = None) -> Dict[str, Room]:
        rooms: Dict[str, Room] = {}
        for row in self._read_json("rooms"):
            amenities = row.get("amenities", [])
            if isinstance(amenities, str):
                amenities = [a for a in amenities.split(",") if a]
            room = Room(
                room_id=row["room_id"],
                name=row["name"],
                room_type=RoomType(row["room_type"]),
                capacity=row["capacity"],
                amenities=amenities,
                surcharge_rate=row.get("surcharge_rate", 0.0),
            )
            area_id = row.get("area_id")
            if areas and area_id in areas:
                areas[area_id].add_room(room)
            rooms[room.room_id] = room
        return rooms

    def load_all_tables(self, rooms: Dict[str, Room]) -> Dict[str, Table]:
        tables: Dict[str, Table] = {}
        for row in self._read_json("tables"):
            room = rooms.get(row.get("room_id"))
            if room is None:
                continue
            table = Table(
                table_id=row["table_id"],
                room=room,
                name=row["name"],
                seats=row["seats"],
                x=row.get("pos_x", 0),
                y=row.get("pos_y", 0),
            )
            table.status = TableStatus(row["status"])
            tables[table.table_id] = table
        return tables

    def load_all_users(self) -> List[User]:
        users: List[User] = []
        for row in self._read_json("users"):
            user = User.__new__(User)
            user.username = row["username"]
            user.full_name = row.get("full_name", "")
            user.role = Role(row["role"])
            user.salt = row["salt"]
            user.password_hash = row["password_hash"]
            users.append(user)
        return users

    def close(self):
        """Giữ tương thích giao diện đóng kết nối"""
        pass
