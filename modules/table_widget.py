import tkinter as tk
from tkinter import messagebox
from typing import Callable, Dict, List, Optional, Tuple
from modules.quan_ly_ban_phong import RoomType, Table, TableStatus


# Bảng màu hiển thị theo trạng thái bàn
STATUS_COLORS: Dict[TableStatus, str] = {
    TableStatus.TRONG: "#4CAF50",         # Xanh lá: Trống
    TableStatus.DA_DAT: "#FF9800",        # Cam: Đã đặt
    TableStatus.DANG_PHUC_VU: "#F44336",  # Đỏ: Đang phục vụ
    TableStatus.DA_DAT_COC: "#2196F3",    # Xanh dương: Đã đặt cọc
    TableStatus.BAO_TRI: "#9E9E9E",       # Xám: Bảo trì
}


class TableWidget(tk.Canvas):
    """Custom Widget kế thừa tk.Canvas để vẽ sơ đồ bàn, hỗ trợ kéo thả và xem chi tiết"""

    TABLE_WIDTH = 64
    TABLE_HEIGHT = 48

    def __init__(
        self,
        master,
        on_table_select: Optional[Callable[[Table], None]] = None,
        **kwargs,
    ):
        super().__init__(master, **kwargs)
        self.tables: List[Table] = []
        self._table_map: Dict[str, Table] = {}
        self._item_ids: Dict[str, Tuple[int, int]] = {}  # table_id -> (rect_id, text_id)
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

    def _get_table_style(self, table: Table) -> Tuple[str, str, int, str]:
        """Xác định màu nền, màu viền, độ dày viền và nhãn hiển thị cho bàn"""
        is_vip = table.room.room_type == RoomType.VIP
        if is_vip and table.is_available():
            fill = "#FFD700"  # Bàn VIP trống: màu vàng nổi bật
        else:
            fill = STATUS_COLORS.get(table.status, "#4CAF50")

        outline = "#DAA520" if is_vip else "#333333"
        border_width = 3 if is_vip else 1
        label = f"★ {table.name}" if is_vip else table.name
        return fill, outline, border_width, label

    def add_table(self, table: Table):
        """Thêm bàn vào danh sách và vẽ lên Canvas"""
        if table.table_id not in self._table_map:
            self.tables.append(table)
            self._table_map[table.table_id] = table
        self.draw_table(table)

    def draw_table(self, table: Table):
        """Vẽ hoặc vẽ lại hình chữ nhật đại diện cho bàn"""
        # Xóa hình cũ nếu bàn đã từng được vẽ
        if table.table_id in self._item_ids:
            self.delete(table.table_id)

        x, y = table.position
        w, h = self.TABLE_WIDTH, self.TABLE_HEIGHT
        fill, outline, border_width, label = self._get_table_style(table)

        rect_id = self.create_rectangle(
            x,
            y,
            x + w,
            y + h,
            fill=fill,
            outline=outline,
            width=border_width,
            tags=(table.table_id, "table_item"),
        )
        text_id = self.create_text(
            x + w / 2,
            y + h / 2,
            text=label,
            font=("Arial", 9, "bold"),
            tags=(table.table_id, "table_item"),
        )
        self._item_ids[table.table_id] = (rect_id, text_id)

    def refresh_table(self, table: Table):
        """Cập nhật lại hiển thị của một bàn sau khi đổi trạng thái/vị trí"""
        self.draw_table(table)

    def refresh_all(self):
        """Vẽ lại toàn bộ sơ đồ bàn"""
        for table in self.tables:
            self.draw_table(table)

    def _find_table_at(self, x: int, y: int) -> Optional[Table]:
        """Tìm đối tượng Table tại tọa độ click trên Canvas"""
        overlapping = self.find_overlapping(x - 1, y - 1, x + 1, y + 1)
        for item_id in reversed(overlapping):
            for tag in self.gettags(item_id):
                if tag in self._table_map:
                    return self._table_map[tag]
        return None

    def on_click(self, event):
        """Bắt đầu click hoặc kéo bàn"""
        table = self._find_table_at(event.x, event.y)
        self._drag_table = table
        self._drag_start = (event.x, event.y)
        self._last_pos = (event.x, event.y)
        self._is_dragging = False

        if table is not None:
            # Đưa bàn đang chọn lên lớp trên cùng
            self.tag_raise(table.table_id)

    def on_drag(self, event):
        """Xử lý kéo thả di chuyển bàn mượt mà trên Canvas"""
        if self._drag_table is None:
            return

        dx = event.x - self._last_pos[0]
        dy = event.y - self._last_pos[1]
        if abs(event.x - self._drag_start[0]) > 3 or abs(event.y - self._drag_start[1]) > 3:
            self._is_dragging = True

        self.move(self._drag_table.table_id, dx, dy)
        self._last_pos = (event.x, event.y)

    def on_release(self, event):
        """Hoàn tất kéo thả (cập nhật tọa độ) hoặc mở thông tin chi tiết khi click"""
        if self._drag_table is None:
            return

        table = self._drag_table
        if self._is_dragging:
            rect_id = self._item_ids[table.table_id][0]
            coords = self.coords(rect_id)
            if len(coords) >= 2:
                table.move_to(int(coords[0]), int(coords[1]))
        else:
            self._show_table_details(table)

        self._drag_table = None
        self._is_dragging = False

    def _show_table_details(self, table: Table):
        """Gọi callback hoặc hiện hộp thoại chi tiết thông tin bàn"""
        if self.on_table_select is not None:
            self.on_table_select(table)
            return

        surcharge_pct = int(table.room.surcharge_rate * 100)
        info = (
            f"Mã bàn: {table.table_id}\n"
            f"Tên bàn: {table.name}\n"
            f"Phòng: {table.room.name} ({table.room.get_room_type()})\n"
            f"Số chỗ ngồi: {table.seats}\n"
            f"Trạng thái: {table.status.value}\n"
            f"Phụ thu phòng: {surcharge_pct}%\n"
            f"Vị trí (x, y): {table.position}"
        )
        messagebox.showinfo(f"Chi tiết bàn {table.name}", info)
