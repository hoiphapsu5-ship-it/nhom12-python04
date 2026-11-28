"""
Module Thực đơn - Nhiệm vụ 3 (Người C)

- MenuItem: lớp trừu tượng (abstract class) cho món ăn
- 4 lớp con: Appetizer, MainCourse, Dessert, Beverage
- tax_rate(): phương thức đa hình, mỗi loại món trả về thuế suất khác nhau
- ThucDonManager: CRUD món ăn, tìm kiếm, gợi ý món theo loại phòng
"""
from abc import ABC, abstractmethod
import enum
from typing import Dict, List, Optional


class DanhMuc(enum.Enum):
    """4 loại món ăn theo yêu cầu"""
    KHAI_VI = "Khai vị"
    MON_CHINH = "Món chính"
    TRANG_MIENG = "Tráng miệng"
    DO_UONG = "Đồ uống"


class MenuItem(ABC):
    """Lớp trừu tượng cha - bắt buộc các lớp con phải cài đặt tax_rate()"""

    def __init__(self, item_id: str, name: str, price: float, category: DanhMuc):
        if not str(item_id).strip():
            raise ValueError("Mã món không được để trống")
        if not str(name).strip():
            raise ValueError("Tên món không được để trống")
        if price < 0:
            raise ValueError("Giá món không được âm")
        self.item_id = item_id
        self.name = name
        self.price = price
        self.category = category

    @abstractmethod
    def tax_rate(self) -> float:
        """Phương thức trừu tượng - mỗi loại món có thuế suất khác nhau"""
        pass

    def get_final_price(self) -> float:
        """Tính giá cuối cùng = giá gốc * (1 + thuế suất), làm tròn đến đồng"""
        return round(self.price * (1 + self.tax_rate()), 2)

    def get_tax_amount(self) -> float:
        """Tiền thuế của 1 phần món"""
        return round(self.get_final_price() - self.price, 2)

    def to_dict(self) -> dict:
        """Chuyển món ăn sang dict (dùng khi lưu database / xuất báo cáo)"""
        return {
            "item_id": self.item_id,
            "name": self.name,
            "price": self.price,
            "category": self.category.value,
            "tax_rate": self.tax_rate(),
            "final_price": self.get_final_price(),
        }

    def __str__(self):
        return (f"{self.name} - {self.price:,.0f}đ "
                f"(Thuế: {self.tax_rate() * 100:.0f}%, Sau thuế: {self.get_final_price():,.0f}đ)")


class Appetizer(MenuItem):
    """Khai vị - thuế 5%"""
    def tax_rate(self) -> float:
        return 0.05


class MainCourse(MenuItem):
    """Món chính - thuế 8%"""
    def tax_rate(self) -> float:
        return 0.08


class Dessert(MenuItem):
    """Tráng miệng - thuế 5%"""
    def tax_rate(self) -> float:
        return 0.05


class Beverage(MenuItem):
    """Đồ uống - thuế 10%"""
    def tax_rate(self) -> float:
        return 0.10


# Danh mục -> lớp con tương ứng (dùng để tạo món đúng loại)
LOP_THEO_DANH_MUC = {
    DanhMuc.KHAI_VI: Appetizer,
    DanhMuc.MON_CHINH: MainCourse,
    DanhMuc.TRANG_MIENG: Dessert,
    DanhMuc.DO_UONG: Beverage,
}


def tao_mon(item_id: str, name: str, price: float, category) -> MenuItem:
    """Tạo món ăn đúng lớp con theo danh mục (nhận DanhMuc hoặc chuỗi 'Khai vị'...)"""
    if not isinstance(category, DanhMuc):
        category = DanhMuc(category)
    return LOP_THEO_DANH_MUC[category](item_id, name, price, category)


class ThucDonManager:
    """Quản lý thực đơn: CRUD, tìm kiếm, gợi ý món theo loại phòng"""

    def __init__(self, items: Optional[List[MenuItem]] = None):
        self.items: Dict[str, MenuItem] = {}
        for item in items or []:
            self.add_item(item)

    # --- CRUD ---
    def add_item(self, item: MenuItem) -> MenuItem:
        """Thêm món mới"""
        if item.item_id in self.items:
            raise ValueError(f"Mã món '{item.item_id}' đã tồn tại")
        self.items[item.item_id] = item
        return item

    def get_item(self, item_id: str) -> Optional[MenuItem]:
        """Lấy món theo mã (không có trả về None)"""
        return self.items.get(item_id)

    def update_item(self, item_id: str, name: Optional[str] = None,
                    price: Optional[float] = None,
                    category: Optional[DanhMuc] = None) -> MenuItem:
        """Sửa món. Nếu đổi danh mục thì tạo lại món đúng lớp con (để đổi thuế suất)"""
        item = self.items.get(item_id)
        if item is None:
            raise KeyError(f"Không tìm thấy món '{item_id}'")
        new_name = item.name if name is None else name
        new_price = item.price if price is None else price
        new_category = item.category if category is None else category
        new_item = tao_mon(item_id, new_name, new_price, new_category)
        self.items[item_id] = new_item
        return new_item

    def delete_item(self, item_id: str) -> bool:
        """Xóa món, trả về True nếu xóa được"""
        return self.items.pop(item_id, None) is not None

    def list_items(self, category: Optional[DanhMuc] = None) -> List[MenuItem]:
        """Danh sách món (có thể lọc theo danh mục), sắp theo mã món"""
        result = [i for i in self.items.values() if category is None or i.category == category]
        return sorted(result, key=lambda i: i.item_id)

    # --- Tìm kiếm ---
    def search(self, keyword: str = "", category: Optional[DanhMuc] = None,
               max_price: Optional[float] = None) -> List[MenuItem]:
        """Tìm món theo từ khóa (mã hoặc tên, không phân biệt hoa thường), danh mục, giá tối đa"""
        kw = keyword.strip().lower()
        result = []
        for item in self.list_items(category):
            if kw and kw not in item.name.lower() and kw not in item.item_id.lower():
                continue
            if max_price is not None and item.get_final_price() > max_price:
                continue
            result.append(item)
        return result

    # --- Gợi ý món theo loại phòng ---
    def suggest_for_room(self, room_type) -> List[MenuItem]:
        """
        Gợi ý món theo loại phòng (nhận RoomType của Người A hoặc chuỗi 'VIP', 'Thường'...).
        - Phòng VIP: set menu cao cấp = món đắt nhất mỗi danh mục (2 món chính)
        - Hội nghị: set tiệc = món giá vừa phải mỗi danh mục
        - Gia đình / Thường / Sân vườn: set tiết kiệm = món rẻ nhất mỗi danh mục
        """
        ten_loai = getattr(room_type, "value", room_type)
        so_mon_chinh = 2 if ten_loai in ("VIP", "Hội nghị", "Gia đình") else 1
        goi_y = []
        for danh_muc in DanhMuc:
            mon = sorted(self.list_items(danh_muc), key=lambda i: i.price)
            if not mon:
                continue
            so_luong = so_mon_chinh if danh_muc == DanhMuc.MON_CHINH else 1
            if ten_loai == "VIP":
                chon = mon[-so_luong:][::-1]          # Đắt nhất
            elif ten_loai == "Hội nghị":
                giua = len(mon) // 2
                chon = mon[giua:giua + so_luong]      # Giá trung bình
            else:
                chon = mon[:so_luong]                 # Tiết kiệm
            goi_y.extend(chon)
        return goi_y

    @staticmethod
    def tinh_tong_set(items: List[MenuItem]) -> float:
        """Tổng giá (sau thuế) của một set món"""
        return sum(i.get_final_price() for i in items)


# --- Dữ liệu mẫu 30 món ăn ---
SAMPLE_MENU = [
    # Khai vị (5 món)
    Appetizer("M01", "Gỏi cuốn tôm thịt", 45000, DanhMuc.KHAI_VI),
    Appetizer("M02", "Chả giò hải sản", 55000, DanhMuc.KHAI_VI),
    Appetizer("M03", "Súp cua", 60000, DanhMuc.KHAI_VI),
    Appetizer("M04", "Salad rau củ", 40000, DanhMuc.KHAI_VI),
    Appetizer("M05", "Bánh xèo", 50000, DanhMuc.KHAI_VI),

    # Món chính (10 món)
    MainCourse("M06", "Bò lúc lắc", 180000, DanhMuc.MON_CHINH),
    MainCourse("M07", "Cá hồi áp chảo", 220000, DanhMuc.MON_CHINH),
    MainCourse("M08", "Gà nướng mật ong", 150000, DanhMuc.MON_CHINH),
    MainCourse("M09", "Heo quay", 200000, DanhMuc.MON_CHINH),
    MainCourse("M10", "Cơm chiên hải sản", 120000, DanhMuc.MON_CHINH),
    MainCourse("M11", "Phở bò đặc biệt", 90000, DanhMuc.MON_CHINH),
    MainCourse("M12", "Bún chả Hà Nội", 85000, DanhMuc.MON_CHINH),
    MainCourse("M13", "Lẩu thái hải sản", 350000, DanhMuc.MON_CHINH),
    MainCourse("M14", "Vịt quay Bắc Kinh", 280000, DanhMuc.MON_CHINH),
    MainCourse("M15", "Steak bò Úc", 450000, DanhMuc.MON_CHINH),

    # Tráng miệng (5 món)
    Dessert("M16", "Chè ba màu", 35000, DanhMuc.TRANG_MIENG),
    Dessert("M17", "Kem dừa", 40000, DanhMuc.TRANG_MIENG),
    Dessert("M18", "Bánh flan", 30000, DanhMuc.TRANG_MIENG),
    Dessert("M19", "Trái cây theo mùa", 45000, DanhMuc.TRANG_MIENG),
    Dessert("M20", "Tiramisu", 55000, DanhMuc.TRANG_MIENG),

    # Đồ uống (10 món)
    Beverage("M21", "Coca Cola", 25000, DanhMuc.DO_UONG),
    Beverage("M22", "7 Up", 25000, DanhMuc.DO_UONG),
    Beverage("M23", "Nước suối", 15000, DanhMuc.DO_UONG),
    Beverage("M24", "Bia Heineken", 45000, DanhMuc.DO_UONG),
    Beverage("M25", "Rượu vang đỏ", 150000, DanhMuc.DO_UONG),
    Beverage("M26", "Nước cam tươi", 35000, DanhMuc.DO_UONG),
    Beverage("M27", "Cà phê đen", 30000, DanhMuc.DO_UONG),
    Beverage("M28", "Trà đá", 10000, DanhMuc.DO_UONG),
    Beverage("M29", "Sinh tố bơ", 45000, DanhMuc.DO_UONG),
    Beverage("M30", "Nước ép dưa hấu", 40000, DanhMuc.DO_UONG),
]


def tao_thuc_don_mau() -> ThucDonManager:
    """Tạo ThucDonManager mới chứa bản sao 30 món mẫu (không dùng chung object)"""
    return ThucDonManager([tao_mon(i.item_id, i.name, i.price, i.category) for i in SAMPLE_MENU])
