import tkinter as tk
from tkinter import messagebox
from typing import Callable, Dict, List, Optional, Tuple
from modules.quan_ly_ban_phong import RoomType, Table, TableStatus


# Bảng màu hiển thị theo trạng thái bàn (tông hiện đại, dễ nhìn)
STATUS_COLORS: Dict[TableStatus, str] = {
    TableStatus.TRONG: "#16a34a",         # Xanh lá đậm: Trống
    TableStatus.DA_DAT: "#f59e0b",        # Cam vàng: Đã đặt
    TableStatus.DANG_PHUC_VU: "#ef4444",  # Đỏ: Đang phục vụ
    TableStatus.DA_DAT_COC: "#2563eb",    # Xanh dương: Đã đặt cọc
    TableStatus.BAO_TRI: "#64748b",       # Xám xanh: Bảo trì
}


class TableWidget(tk.Canvas):
    """Custom Widget kế thừa tk.Canvas vẽ sơ đồ bàn trực quan, kéo thả và xem chi tiết"""

    TABLE_WIDTH = 108
    TABLE_HEIGHT = 60

    def __init__(
        self,
        master,
        on_table_select: Optional[Callable[[Table], None]] = None,
        **kwargs,
    ):
        super().__init__(master, **kwargs)
        self.tables: List[Table] = []
        self._table_map: Dict[str, Table] = {}
        self._item_ids: Dict[str, Tuple[int, ...]] = {}
        self.on_table_select = on_table_select

        # Trạng thái kéo thả
        self._drag_table: Optional[Table] = None
        self._drag_start: Tuple[int, int] = (0, 0)
        self._last_pos: Tuple[int, int] = (0, 0)
        self._is_dragging: bool = False

        # Bắt sự kiện chuột cho click và kéo thả
        self.bind("<Button-1>", self.on_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_release)

    def _get_table_style(self, table: Table) -> Tuple[str, str, int, str, str]:
        """Xác định màu nền, màu viền, độ dày viền, nhãn hiển thị và màu chữ"""
        is_vip = table.room.room_type == RoomType.VIP
        if is_vip and table.is_available():
            fill = "#facc15"     # Bàn VIP trống: vàng sáng nổi bật
            text_color = "#1e293b"
        else:
            fill = STATUS_COLORS.get(table.status, "#16a34a")
            text_color = "#ffffff"

        outline = "#b45309" if is_vip else "#1e293b"
        border_width = 3 if is_vip else 1
        label = f"★ {table.name}" if is_vip else table.name
        return fill, outline, border_width, label, text_color

    def draw_room_zones(self, room_rows: List[Tuple[str, str, int, int, int]]):
        """Vẽ dải nền phân khu từng phòng phía sau các bàn: (room_id, title, y1, y2, width)"""
        self.delete("room_zone")
        for idx, (room_id, title, y1, y2, width) in enumerate(room_rows):
            bg = "#fffbeb" if "VIP" in title.upper() else ("#f8fafc" if idx % 2 == 0 else "#f1f5f9")
            border = "#fde68a" if "VIP" in title.upper() else "#e2e8f0"
            self.create_rectangle(
                10, y1, max(width, 760), y2,
                fill=bg, outline=border, width=1,
                tags=("room_zone",),
            )
            self.create_rectangle(
                10, y1, 178, y2,
                fill="#fef3c7" if "VIP" in title.upper() else "#e2e8f0",
                outline=border, width=1,
                tags=("room_zone",),
            )
            self.create_text(
                20, (y1 + y2) / 2,
                text=title,
                anchor="w",
                font=("Segoe UI", 8, "bold"),
                fill="#92400e" if "VIP" in title.upper() else "#1e293b",
                width=152,
                tags=("room_zone",),
            )
        self.tag_lower("room_zone")

    def add_table(self, table: Table):
        """Thêm bàn vào danh sách và vẽ lên Canvas"""
        if table.table_id not in self._table_map:
            self.tables.append(table)
            self._table_map[table.table_id] = table
        self.draw_table(table)

    def draw_table(self, table: Table):
        """Vẽ hoặc vẽ lại thẻ bàn (tên bàn + số chỗ + trạng thái)"""
        if table.table_id in self._item_ids:
            self.delete(table.table_id)

        x, y = table.position
        w, h = self.TABLE_WIDTH, self.TABLE_HEIGHT
        fill, outline, border_width, label, text_color = self._get_table_style(table)

        # Bóng đổ nhẹ cho cảm giác thẻ nổi hiện đại
        shadow_id = self.create_rectangle(
            x + 3, y + 3, x + w + 3, y + h + 3,
            fill="#cbd5e1", outline="",
            tags=(table.table_id, "table_item"),
        )
        rect_id = self.create_rectangle(
            x, y, x + w, y + h,
            fill=fill, outline=outline, width=border_width,
            tags=(table.table_id, "table_item"),
        )
        title_id = self.create_text(
            x + w / 2, y + 21,
            text=label,
            font=("Segoe UI", 10, "bold"),
            fill=text_color,
            tags=(table.table_id, "table_item"),
        )
        sub_id = self.create_text(
            x + w / 2, y + 43,
            text=f"{table.seats} chỗ · {table.status.value}",
            font=("Segoe UI", 7),
            fill=text_color,
            tags=(table.table_id, "table_item"),
        )
        self._item_ids[table.table_id] = (shadow_id, rect_id, title_id, sub_id)

    def refresh_table(self, table: Table):
        """Cập nhật lại hiển thị của một bàn sau khi đổi trạng thái/vị trí"""
        self.draw_table(table)

    def refresh_all(self):
        """Vẽ lại toàn bộ sơ đồ bàn"""
        for table in self.tables:
            self.draw_table(table)

    def _find_table_at(self, x: int, y: int) -> Optional[Table]:
        """Tìm đối tượng Table tại tọa độ click trên Canvas (hỗ trợ cả khi cuộn)"""
        cx = self.canvasx(x)
        cy = self.canvasy(y)
        overlapping = self.find_overlapping(cx - 1, cy - 1, cx + 1, cy + 1)
        for item_id in reversed(overlapping):
            for tag in self.gettags(item_id):
                if tag in self._table_map:
                    return self._table_map[tag]
        return None

    def on_click(self, event):
        """Bắt đầu click hoặc kéo bàn"""
        table = self._find_table_at(event.x, event.y)
        self._drag_table = table
        cx, cy = self.canvasx(event.x), self.canvasy(event.y)
        self._drag_start = (cx, cy)
        self._last_pos = (cx, cy)
        self._is_dragging = False
        if table is not None:
            self.tag_raise(table.table_id)

    def on_drag(self, event):
        """Kéo thả di chuyển bàn mượt mà theo chuột"""
        if self._drag_table is None:
            return
        cx, cy = self.canvasx(event.x), self.canvasy(event.y)
        dx = cx - self._last_pos[0]
        dy = cy - self._last_pos[1]

        if abs(cx - self._drag_start[0]) > 4 or abs(cy - self._drag_start[1]) > 4:
            self._is_dragging = True

        self.move(self._drag_table.table_id, dx, dy)
        self._last_pos = (cx, cy)

    def on_release(self, event):
        """Kết thúc kéo thả (cập nhật tọa độ) hoặc click (xem thông tin chi tiết)"""
        if self._drag_table is None:
            return

        table = self._drag_table
        if self._is_dragging:
            # Lấy tọa độ mới của hình chữ nhật chính (phần tử thứ 2 sau bóng đổ)
            ids = self._item_ids.get(table.table_id)
            if ids and len(ids) >= 2:
                coords = self.coords(ids[1])
                if coords:
                    table.position = (int(max(0, coords[0])), int(max(0, coords[1])))
            if self.on_table_select:
                self.on_table_select(table)
        else:
            if self.on_table_select:
                self.on_table_select(table)
            else:
                self.show_table_info(table)

        self._drag_table = None
        self._is_dragging = False

    def show_table_info(self, table: Table):
        """Hiển thị popup thông tin chi tiết của bàn khi click"""
        room = table.room
        area_name = room.area.name if room.area else "Chưa gán khu vực"
        amenities = ", ".join(room.amenities) if room.amenities else "Không có"
        surcharge_pct = int(room.surcharge_rate * 100)
        info = (
            f"Mã bàn: {table.table_id}\n"
            f"Tên bàn: {table.name}\n"
            f"Khu vực: {area_name}\n"
            f"Phòng: {room.name} ({room.get_room_type()})\n"
            f"Phụ thu phòng: {surcharge_pct}%\n"
            f"Tiện nghi: {amenities}\n"
            f"Số chỗ ngồi: {table.seats}\n"
            f"Trạng thái: {table.status.value}\n"
            f"Vị trí (x, y): {table.position}"
        )
        messagebox.showinfo(f"Thông tin bàn {table.name}", info)
