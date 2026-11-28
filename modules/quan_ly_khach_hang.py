import re
from enum import Enum
from typing import List, Optional

class CustomerType(Enum):
    VIP = "VIP"
    VANGLAI = "Vãng lai"
    DOITAC = "Đối tác"

class VIPTier(Enum):
    STANDARD = "Standard"
    SILVER = "Silver"
    GOLD = "Gold"
    DIAMOND = "Diamond"

def validate_name(name: str) -> bool:
    """Kiểm tra họ tên hợp lệ: không rỗng, chứa chữ cái Việt Nam và khoảng trắng, không số/ký tự đặc biệt"""
    if not name or not isinstance(name, str):
        return False
    name = name.strip()
    if len(name) < 2 or len(name) > 50:
        return False
    pattern = r"^[a-zA-ZàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđĐ\s]+$"
    return bool(re.match(pattern, name))

def validate_phone(phone: str) -> bool:
    """Kiểm tra SĐT Việt Nam hợp lệ (10 chữ số, bắt đầu bằng số 0)"""
    if not phone or not isinstance(phone, str):
        return False
    pattern = r"^0\d{9}$"
    return bool(re.match(pattern, phone))

def validate_email(email: str) -> bool:
    """Kiểm tra định dạng email hợp lệ"""
    if not email:
        return True
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, email))

class Customer:
    def __init__(
        self,
        customer_id: str,
        full_name: str,
        phone: str,
        email: str = "",
        customer_type: CustomerType = CustomerType.VANGLAI,
        total_spending: float = 0.0,
        vip_tier: VIPTier = VIPTier.STANDARD
    ):
        if not validate_name(full_name):
            raise ValueError(f"Họ tên '{full_name}' không hợp lệ (không chứa số hoặc ký tự đặc biệt)!")
        if not validate_phone(phone):
            raise ValueError(f"Số điện thoại '{phone}' không hợp lệ!")
        if email and not validate_email(email):
            raise ValueError(f"Email '{email}' không hợp lệ!")

        self.customer_id = customer_id
        self.full_name = full_name.strip().title()
        self.phone = phone.strip()
        self.email = email.strip()
        self.customer_type = customer_type if isinstance(customer_type, CustomerType) else CustomerType(customer_type)
        self.total_spending = float(total_spending)
        self.vip_tier = vip_tier if isinstance(vip_tier, VIPTier) else VIPTier(vip_tier)
        
        self.update_vip_tier()

    def get_customer_type(self) -> CustomerType:
        """Trả về loại nhóm khách hàng"""
        return self.customer_type

    def update_vip_tier(self):
        """Tự động nâng hạng VIP dựa trên tổng chi tiêu tích lũy"""
        if self.customer_type != CustomerType.VIP:
            return

        spending = self.total_spending
        if spending >= 50_000_000:
            self.vip_tier = VIPTier.DIAMOND
        elif spending >= 20_000_000:
            self.vip_tier = VIPTier.GOLD
        elif spending >= 5_000_000:
            self.vip_tier = VIPTier.SILVER
        else:
            self.vip_tier = VIPTier.STANDARD

    def get_discount(self) -> float:
        """Trả về tỷ lệ giảm giá áp dụng"""
        if self.customer_type == CustomerType.VIP:
            discounts = {
                VIPTier.STANDARD: 0.0,
                VIPTier.SILVER: 0.05,
                VIPTier.GOLD: 0.10,
                VIPTier.DIAMOND: 0.15
            }
            return discounts.get(self.vip_tier, 0.0)
        elif self.customer_type == CustomerType.DOITAC:
            return 0.10
        return 0.0

class QuanLyKhachHang:
    def __init__(self):
        self.customers: List[Customer] = []

    def add_customer(self, customer: Customer):
        if any(c.phone == customer.phone for c in self.customers):
            raise ValueError(f"Số điện thoại {customer.phone} đã tồn tại trong hệ thống!")
        self.customers.append(customer)

    def tim_kiem_khach_hang(self, keyword: str) -> List[Customer]:
        """Tìm kiếm khách hàng theo Tên, SĐT hoặc Mã khách hàng"""
        if not keyword:
            return self.customers
        kw = keyword.strip().lower()
        return [
            c for c in self.customers
            if kw in c.full_name.lower() or kw in c.phone or kw in c.customer_id.lower()
        ]
