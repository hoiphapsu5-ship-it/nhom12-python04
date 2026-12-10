import tkinter as tk

class StatChart(tk.Canvas):
    """Custom Chart phẳng hiện đại vẽ bằng Canvas"""
    def __init__(self, parent, width=460, height=270, **kwargs):
        super().__init__(parent, width=width, height=height, bg="#ffffff", highlightthickness=1, highlightbackground="#e2e8f0", **kwargs)
        self.width = width
        self.height = height

    def draw_bar_chart(self, data, title="Lượt Đặt Bàn Theo Tháng"):
        self.delete("all")
        # Tiêu đề biểu đồ
        self.create_text(25, 25, text=title, font=("Segoe UI", 11, "bold"), fill="#0f172a", anchor="w")

        if not data:
            return

        max_val = max(data.values()) if max(data.values()) > 0 else 1
        pad_x, pad_y = 40, 50
        chart_w = self.width - 2 * pad_x
        chart_h = self.height - pad_y - 40
        bar_w = chart_w / len(data)

        # Đường lưới ngang mỏng
        for step in range(4):
            y_line = self.height - pad_y - (step * chart_h / 3)
            self.create_line(pad_x, y_line, self.width - pad_x, y_line, fill="#f1f5f9", dash=(4, 4))

        colors = ["#6366f1", "#10b981", "#3b82f6", "#f59e0b", "#8b5cf6"]
        for i, (label, val) in enumerate(data.items()):
            x0 = pad_x + i * bar_w + 15
            x1 = pad_x + (i + 1) * bar_w - 15
            h = (val / max_val) * (chart_h - 20)
            y0 = self.height - pad_y - h
            y1 = self.height - pad_y

            color = colors[i % len(colors)]
            # Cột biểu đồ
            self.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            # Giá trị trên đỉnh cột
            self.create_text((x0 + x1) / 2, y0 - 12, text=str(val), font=("Segoe UI", 9, "bold"), fill="#0f172a")
            # Tên nhãn trục hoành
            self.create_text((x0 + x1) / 2, self.height - pad_y + 18, text=label, font=("Segoe UI", 9), fill="#64748b")