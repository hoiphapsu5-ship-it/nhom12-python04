import tkinter as tk

try:
    from widgets.table_widget import TableWidget
except ModuleNotFoundError:
    from modules.views.widgets.table_widget import TableWidget

class TableMapView(tk.Frame):
    """Sơ đồ bàn Canvas căn giữa đẹp mắt & tự động thích ứng kích thước cửa sổ"""
    def __init__(self, parent):
        super().__init__(parent, bg="#f8fafc")
        self.parent = parent
        self._build_ui()

    def _build_ui(self):
        # Header Top Bar
        header = tk.Frame(self, bg="#ffffff", padx=25, pady=15, bd=1, relief="groove")
        header.pack(fill="x")
        tk.Label(header, text="SƠ ĐỒ BÀN & TRẠNG THÁI", font=("Segoe UI", 14, "bold"), bg="#ffffff", fg="#0f172a").pack(side="left")

        # KPI Summary Cards
        kpi_frame = tk.Frame(self, bg="#f8fafc", padx=25, pady=15)
        kpi_frame.pack(fill="x")

        self.lbl_empty = self._create_kpi_card(kpi_frame, "BÀN TRỐNG", "0", "#10b981", 0)
        self.lbl_reserved = self._create_kpi_card(kpi_frame, "ĐÃ ĐẶT CỌC", "0", "#f59e0b", 1)
        self.lbl_serving = self._create_kpi_card(kpi_frame, "ĐANG PHỤC VỤ", "0", "#ef4444", 2)
        self.lbl_total = self._create_kpi_card(kpi_frame, "TỔNG SỐ BÀN", "0", "#6366f1", 3)

        # Frame chứa Canvas & Scrollbar
        map_frame = tk.Frame(self, bg="#ffffff", padx=15, pady=15, highlightthickness=1, highlightbackground="#e2e8f0")
        map_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        # Canvas & Scrollbar cuộn dọc
        self.canvas_map = tk.Canvas(map_frame, bg="#f1f5f9", highlightthickness=0)
        scrollbar_y = tk.Scrollbar(map_frame, orient="vertical", command=self.canvas_map.yview)
        self.canvas_map.configure(yscrollcommand=scrollbar_y.set)

        scrollbar_y.pack(side="right", fill="y")
        self.canvas_map.pack(side="left", fill="both", expand=True)

        # Sự kiện co giãn cửa sổ -> Tự động căn lại vị trí bàn vào chính giữa
        self.canvas_map.bind("<Configure>", self._on_canvas_configure)

        # Danh sách dữ liệu bàn ăn
        self.tables_data = [
            # Tầng 1
            {"id": "B01", "name": "Bàn 01", "cap": 4, "status": "trống"},
            {"id": "B02", "name": "Bàn 02", "cap": 2, "status": "đã_đặt"},
            {"id": "B03", "name": "Bàn 03", "cap": 4, "status": "đang_phục_vụ"},
            {"id": "B04", "name": "Bàn 04", "cap": 6, "status": "trống"},
            {"id": "B05", "name": "Bàn 05", "cap": 4, "status": "trống"},
            {"id": "B06", "name": "Bàn 06", "cap": 2, "status": "đã_đặt"},
            {"id": "B07", "name": "Bàn 07", "cap": 8, "status": "đang_phục_vụ"},
            {"id": "B08", "name": "Bàn 08", "cap": 4, "status": "trống"},
            # Tầng 2 & Sân vườn
            {"id": "B09", "name": "Bàn 09", "cap": 4, "status": "trống"},
            {"id": "B10", "name": "Bàn 10", "cap": 6, "status": "đã_đặt"},
            {"id": "B11", "name": "Bàn 11", "cap": 2, "status": "trống"},
            {"id": "B12", "name": "Bàn 12", "cap": 4, "status": "trống"},
            # Khu VIP
            {"id": "VIP01", "name": "Phòng VIP 1", "cap": 12, "status": "đã_đặt"},
            {"id": "VIP02", "name": "Phòng VIP 2", "cap": 10, "status": "trống"},
            {"id": "VIP03", "name": "Phòng VIP 3", "cap": 15, "status": "đang_phục_vụ"},
            {"id": "VIP04", "name": "Phòng VIP 4", "cap": 20, "status": "trống"},
        ]

        self._update_kpi_numbers()

    def _create_kpi_card(self, parent, title, val, color, col):
        card = tk.Frame(parent, bg="#ffffff", padx=20, pady=12, highlightthickness=1, highlightbackground="#e2e8f0")
        card.grid(row=0, column=col, padx=8, sticky="ew")
        parent.columnconfigure(col, weight=1)

        tk.Label(card, text=title, font=("Segoe UI", 8, "bold"), bg="#ffffff", fg="#64748b").pack(anchor="w")
        lbl_val = tk.Label(card, text=val, font=("Segoe UI", 16, "bold"), bg="#ffffff", fg=color)
        lbl_val.pack(anchor="w")
        return lbl_val

    def _update_kpi_numbers(self):
        c_empty = sum(1 for t in self.tables_data if t["status"] == "trống")
        c_reserved = sum(1 for t in self.tables_data if t["status"] == "đã_đặt")
        c_serving = sum(1 for t in self.tables_data if t["status"] == "đang_phục_vụ")

        self.lbl_empty.config(text=str(c_empty))
        self.lbl_reserved.config(text=str(c_reserved))
        self.lbl_serving.config(text=str(c_serving))
        self.lbl_total.config(text=str(len(self.tables_data)))

    def _on_canvas_configure(self, event):
        """Tự động tính toán vị trí để căn giữa các bàn khi mở ứng dụng hoặc đổi cỡ cửa sổ"""
        self._render_tables(canvas_width=event.width)

    def _render_tables(self, canvas_width):
        self.canvas_map.delete("all")

        cols = 4
        card_w, card_h = 130, 95
        gap_x, gap_y = 30, 25
        start_y = 35

        # Tính tổng chiều rộng của khối bàn (4 cột)
        total_grid_w = cols * card_w + (cols - 1) * gap_x

        # THUẬT TOÁN CĂN GIỮA: Tính khoảng cách lề trái start_x
        start_x = max(25, (canvas_width - total_grid_w) // 2)

        max_y = start_y

        for idx, t in enumerate(self.tables_data):
            row = idx // cols
            col = idx % cols

            x = start_x + col * (card_w + gap_x)
            y = start_y + row * (card_h + gap_y)
            max_y = max(max_y, y + card_h + gap_y)

            w = TableWidget(
                self.canvas_map,
                ban_id=t["id"],
                ten_ban=t["name"],
                suc_chua=t["cap"],
                status=t["status"],
                on_select=self._on_select,
                on_double_click=self._on_double_click
            )
            self.canvas_map.create_window(x, y, window=w, anchor="nw")

        # Cập nhật vùng cuộn Canvas
        self.canvas_map.config(scrollregion=(0, 0, canvas_width, max_y))

    def _on_select(self, ban_id):
        print(f"Đã chọn bàn: {ban_id}")

    def _on_double_click(self, ban_id):
        print(f"Xem chi tiết đặt bàn: {ban_id}")

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1000x680")
    app = TableMapView(root)
    app.pack(fill="both", expand=True)
    root.mainloop()