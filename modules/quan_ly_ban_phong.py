import enum
from typing import Dict, List, Optional


class RoomType(enum.Enum):
    """5 loại phòng theo yêu cầu"""
    VIP = "VIP"
    THUONG = "Thường"
    HOI_NGHI = "Hội nghị"
    GIA_DINH = "Gia đình"
    SAN_VUON = "Sân vườn"


class TableStatus(enum.Enum):
    """Các trạng thái của bàn"""
    TRONG = "Trống"
    DA_DAT = "Đã đặt"
    DANG_PHUC_VU = "Đang phục vụ"
    DA_DAT_COC = "Đã đặt cọc"
    BAO_TRI = "Bảo trì"


# Tỷ lệ phụ thu mặc định theo 5 loại phòng (có thể tùy chỉnh qua BanPhongManager)
DEFAULT_SURCHARGE_RATES: Dict[RoomType, float] = {
    RoomType.VIP: 0.25,       # 25% (trong khoảng 20-30%)
    RoomType.HOI_NGHI: 0.15,  # 15%
    RoomType.GIA_DINH: 0.10,  # 10%
    RoomType.SAN_VUON: 0.05,  # 5%
    RoomType.THUONG: 0.0,     # 0%
}


class Area:
    """Class đại diện cho Khu vực trong nhà hàng"""

    def __init__(self, area_id: str, name: str):
        self.area_id = area_id
        self.name = name
        self.rooms: List["Room"] = []

    def add_room(self, room: "Room"):
        """Thêm phòng vào khu vực"""
        if room not in self.rooms:
            self.rooms.append(room)
            room.area = self

    def remove_room(self, room_id: str) -> bool:
        """Xóa phòng khỏi khu vực theo mã phòng"""
        for i, room in enumerate(self.rooms):
            if room.room_id == room_id:
                room.area = None
                self.rooms.pop(i)
                return True
        return False

    def __str__(self) -> str:
        return f"Area({self.area_id}, {self.name}, {len(self.rooms)} phòng)"


class Room:
    """Class đại diện cho Phòng ăn"""

    def __init__(
        self,
        room_id: str,
        name: str,
        room_type: RoomType,
        capacity: int,
        amenities: Optional[List[str]] = None,
        surcharge_rate: Optional[float] = None,
    ):
        self.room_id = room_id
        self.name = name
        self.room_type = room_type
        self.capacity = capacity
        self.amenities: List[str] = list(amenities) if amenities else []
        self.tables: List["Table"] = []
        self.area: Optional[Area] = None

        # Quy định phụ thu theo loại phòng
        self.surcharge_rate = (
            surcharge_rate
            if surcharge_rate is not None
            else self._get_surcharge_rate()
        )

    def _get_surcharge_rate(self) -> float:
        """Trả về tỷ lệ phụ thu theo loại phòng (VIP 20-30%, thường 0%)"""
        return DEFAULT_SURCHARGE_RATES.get(self.room_type, 0.0)

    def set_surcharge_rate(self, rate: float):
        """Cập nhật tỷ lệ phụ thu cho phòng (0.0 đến 1.0)"""
        if not 0.0 <= rate <= 1.0:
            raise ValueError("Tỷ lệ phụ thu phải nằm trong khoảng 0.0 đến 1.0")
        self.surcharge_rate = rate

    def get_surcharge(self, bill_amount: float) -> float:
        """Tính tiền phụ thu dựa trên tổng hóa đơn"""
        return bill_amount * self.surcharge_rate

    def get_room_type(self) -> str:
        return self.room_type.value

    def add_table(self, table: "Table"):
        """Liên kết bàn ăn vào phòng"""
        if table not in self.tables:
            self.tables.append(table)
            table.room = self

    def remove_table(self, table_id: str) -> bool:
        """Xóa bàn khỏi phòng theo mã bàn"""
        for i, table in enumerate(self.tables):
            if table.table_id == table_id:
                self.tables.pop(i)
                return True
        return False

    def __str__(self) -> str:
        return f"Room({self.room_id}, {self.name}, {self.room_type.value})"


class Table:
    """Class đại diện cho Bàn ăn"""

    def __init__(
        self,
        table_id: str,
        room: Optional[Room],
        name: str = "",
        seats: int = 4,
        x: int = 0,
        y: int = 0,
        is_vip: bool = False,
    ):
        # Hỗ trợ thêm cách gọi rút gọn từ module đặt bàn: Table("T01", "Bàn 01", seats=4)
        if isinstance(room, str):
            name = room
            room = None

        self.table_id = table_id
        self.room = room
        self.name = name
        self.seats = seats
        self.position = (x, y)  # Tọa độ x, y để vẽ GUI
        self.status = TableStatus.TRONG
        self._is_vip = is_vip

        # Tự động đăng ký bàn vào danh sách bàn của phòng
        if room is not None and self not in room.tables:
            room.tables.append(self)

    @property
    def is_vip(self) -> bool:
        """Kiểm tra bàn có thuộc phòng VIP không"""
        if self._is_vip:
            return True
        return self.room is not None and self.room.room_type == RoomType.VIP

    def change_status(self, new_status: TableStatus):
        """Đổi trạng thái bàn"""
        self.status = new_status
        print(f"Bàn {self.name} đã chuyển sang trạng thái: {self.status.value}")

    def is_available(self) -> bool:
        """Kiểm tra bàn có trống để đặt không"""
        return self.status == TableStatus.TRONG

    def move_to(self, x: int, y: int):
        """Cập nhật vị trí (x, y) của bàn trên sơ đồ"""
        self.position = (int(x), int(y))

    def __str__(self) -> str:
        return f"Table({self.table_id}, {self.name}, {self.seats} chỗ, {self.status.value})"


class BanPhongManager:
    """Lớp quản lý CRUD, tìm kiếm và phụ thu cho Khu vực, Phòng và Bàn"""

    def __init__(self):
        self.areas: Dict[str, Area] = {}
        self.rooms: Dict[str, Room] = {}
        self.tables: Dict[str, Table] = {}
        self.surcharge_rates: Dict[RoomType, float] = dict(DEFAULT_SURCHARGE_RATES)

    # --- CRUD Khu vực ---
    def add_area(self, area: Area) -> Area:
        if area.area_id in self.areas:
            raise ValueError(f"Khu vực '{area.area_id}' đã tồn tại")
        self.areas[area.area_id] = area
        return area

    def update_area(self, area_id: str, name: str) -> Area:
        area = self.areas.get(area_id)
        if not area:
            raise KeyError(f"Không tìm thấy khu vực '{area_id}'")
        area.name = name
        return area

    def delete_area(self, area_id: str) -> bool:
        area = self.areas.pop(area_id, None)
        if not area:
            return False
        for room in list(area.rooms):
            self.delete_room(room.room_id)
        return True

    # --- CRUD Phòng ---
    def add_room(self, room: Room, area_id: Optional[str] = None) -> Room:
        if room.room_id in self.rooms:
            raise ValueError(f"Phòng '{room.room_id}' đã tồn tại")
        if area_id is not None:
            area = self.areas.get(area_id)
            if not area:
                raise KeyError(f"Không tìm thấy khu vực '{area_id}'")
            area.add_room(room)
        self.rooms[room.room_id] = room
        return room

    def update_room(
        self,
        room_id: str,
        name: Optional[str] = None,
        room_type: Optional[RoomType] = None,
        capacity: Optional[int] = None,
        amenities: Optional[List[str]] = None,
        surcharge_rate: Optional[float] = None,
    ) -> Room:
        room = self.rooms.get(room_id)
        if not room:
            raise KeyError(f"Không tìm thấy phòng '{room_id}'")
        if name is not None:
            room.name = name
        if room_type is not None:
            room.room_type = room_type
            if surcharge_rate is None:
                room.surcharge_rate = self.surcharge_rates.get(room_type, 0.0)
        if capacity is not None:
            room.capacity = capacity
        if amenities is not None:
            room.amenities = list(amenities)
        if surcharge_rate is not None:
            room.set_surcharge_rate(surcharge_rate)
        return room

    def delete_room(self, room_id: str) -> bool:
        room = self.rooms.pop(room_id, None)
        if not room:
            return False
        if room.area is not None:
            room.area.remove_room(room_id)
        for table in list(room.tables):
            self.tables.pop(table.table_id, None)
        return True

    # --- CRUD Bàn ---
    def add_table(self, table: Table) -> Table:
        if table.table_id in self.tables:
            raise ValueError(f"Bàn '{table.table_id}' đã tồn tại")
        if table.room is not None and table.room.room_id not in self.rooms:
            self.rooms[table.room.room_id] = table.room
        self.tables[table.table_id] = table
        return table

    def update_table(
        self,
        table_id: str,
        name: Optional[str] = None,
        seats: Optional[int] = None,
        position: Optional[tuple] = None,
        status: Optional[TableStatus] = None,
    ) -> Table:
        table = self.tables.get(table_id)
        if not table:
            raise KeyError(f"Không tìm thấy bàn '{table_id}'")
        if name is not None:
            table.name = name
        if seats is not None:
            table.seats = seats
        if position is not None:
            table.move_to(position[0], position[1])
        if status is not None:
            table.change_status(status)
        return table

    def delete_table(self, table_id: str) -> bool:
        table = self.tables.pop(table_id, None)
        if not table:
            return False
        if table.room is not None:
            table.room.remove_table(table_id)
        return True

    # --- Đổi trạng thái & Quản lý phụ thu ---
    def change_table_status(self, table_id: str, new_status: TableStatus) -> Table:
        """Đổi trạng thái bàn nhanh theo mã bàn"""
        table = self.tables.get(table_id)
        if not table:
            raise KeyError(f"Không tìm thấy bàn '{table_id}'")
        table.change_status(new_status)
        return table

    def set_room_type_surcharge(self, room_type: RoomType, rate: float):
        """Cập nhật tỷ lệ phụ thu cho một loại phòng và áp dụng cho các phòng thuộc loại đó"""
        if not 0.0 <= rate <= 1.0:
            raise ValueError("Tỷ lệ phụ thu phải nằm trong khoảng 0.0 đến 1.0")
        self.surcharge_rates[room_type] = rate
        for room in self.rooms.values():
            if room.room_type == room_type:
                room.surcharge_rate = rate

    # --- Tìm kiếm / Lọc bàn ---
    def search_tables(
        self,
        keyword: str = "",
        area_id: Optional[str] = None,
        room_type: Optional[RoomType] = None,
        min_seats: Optional[int] = None,
        status: Optional[TableStatus] = None,
    ) -> List[Table]:
        """Tìm kiếm bàn theo từ khóa, khu vực, loại phòng, số chỗ tối thiểu, trạng thái"""
        kw = keyword.strip().lower()
        results: List[Table] = []
        for table in self.tables.values():
            if kw:
                haystack = f"{table.table_id} {table.name} {table.room.name}".lower()
                if kw not in haystack:
                    continue
            if area_id is not None:
                if table.room.area is None or table.room.area.area_id != area_id:
                    continue
            if room_type is not None and table.room.room_type != room_type:
                continue
            if min_seats is not None and table.seats < min_seats:
                continue
            if status is not None and table.status != status:
                continue
            results.append(table)
        return results
