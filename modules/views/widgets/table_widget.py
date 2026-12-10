import tkinter as tk

class TableWidget(tk.Canvas):
    """Widget bàn ăn vẽ trên Canvas với phong cách Card bo góc hiện đại"""
    STATUS_CONFIG = {
        "trống": {"bg": "#10b981", "border": "#059669", "text": "Trống"},          # Emerald Green
        "đã_đặt": {"bg": "#f59e0b", "border": "#d97706", "text": "Đã Đặt"},       # Amber Yellow
        "đang_phục_vụ": {"bg": "#ef4444", "border": "#dc2626", "text": "Đang Dùng"} # Rose Red
    }

    def __init__(self, parent, ban_id, ten_ban, suc_chua, status="trống", on_select=None, on_double_click=None, **kwargs):
        super().__init__(parent, width=130, height=95, bg="#f8fafc", highlightthickness=0, **kwargs)
        self.ban_id = ban_id
        self.ten_ban = ten_ban
        self.suc_chua = suc_chua
        self.status = status
        self.on_select = on_select
        self.on_double_click = on_double_click

        self._draw_widget()

        self.bind("<Button-1>", self._handle_click)
        self.bind("<Double-Button-1>", self._handle_double_click)
        self.bind("<Enter>", self._on_hover)
        self.bind("<Leave>", self._on_leave)

    def _draw_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _draw_widget(self):
        self.delete("all")
        cfg = self.STATUS_CONFIG.get(self.status, self.STATUS_CONFIG["trống"])

        # Nền card trắng bóng đổ nhẹ
        self.card_bg = self._draw_rounded_rect(3, 3, 127, 91, r=10, fill="#ffffff", outline="#e2e8f0", width=1)
        
        # Thanh màu chỉ thị trạng thái ở phía trên card
        self._draw_rounded_rect(3, 3, 127, 28, r=8, fill=cfg["bg"], outline="")
        self.create_text(65, 16, text=cfg["text"].upper(), font=("Segoe UI", 8, "bold"), fill="#ffffff")

        # Tên bàn & Sức chứa
        self.create_text(65, 48, text=self.ten_ban, font=("Segoe UI", 11, "bold"), fill="#0f172a")
        self.create_text(65, 72, text=f"👥 {self.suc_chua} chỗ ngồi", font=("Segoe UI", 9), fill="#64748b")

    def set_status(self, new_status):
        self.status = new_status
        self._draw_widget()

    def _on_hover(self, event):
        self.itemconfig(self.card_bg, outline="#6366f1", width=2)

    def _on_leave(self, event):
        self.itemconfig(self.card_bg, outline="#e2e8f0", width=1)

    def _handle_click(self, event):
        if self.on_select:
            self.on_select(self.ban_id)

    def _handle_double_click(self, event):
        if self.on_double_click:
            self.on_double_click(self.ban_id)