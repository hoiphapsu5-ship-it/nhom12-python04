"""
Module: quan_ly_khach_hang.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
"""

import json
import os
import re
from enum import Enum
from typing import List

PATH_KHACHHANG = "data/khachhang.json"


class CustomerType(Enum):
    VIP = "VIP"
    VANGLAI = "Vãng lai"
    DOITAC = "Đối tác"


class VIPTier(Enum):
    STANDARD = "Standard"
    SILVER = "Silver"
    GOLD = "Gold"
    DIAMOND = "Diamond"


def validate_phone(phone: str) -> bool:
    """Kiểm tra Số điện thoại Việt Nam (10 chữ số bắt đầu bằng 0)"""
    if not re.match(r"^0\d{9}$", phone.strip()):
        raise ValueError("Số điện thoại không hợp lệ! (Phải gồm 10 chữ số bắt đầu bằng số 0)")
    return True


def validate_email(email: str) -> bool:
    """Kiểm tra định dạng Email hợp lệ"""
    if not email or not email.strip():
        return True
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email.strip()):
        raise ValueError("Định dạng Email không hợp lệ!")
    return True


def validate_name(name: str) -> bool:
    """Kiểm tra Họ tên không rỗng, chỉ chứa chữ cái và khoảng trắng"""
    if not name or not name.strip():
        raise ValueError("Họ và tên không được để trống!")
    pattern = r"^[a-zA-ZàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđĐ\s]+$"
    if not re.match(pattern, name.strip()):
        raise ValueError("Họ tên chỉ được chứa chữ cái và khoảng trắng!")
    return True


class Customer:
    def __init__(
        self,
        customer_id: str,
        full_name: str,
        phone: str,
        email: str = "",
        customer_type: CustomerType = CustomerType.VANGLAI,
        vip_tier: VIPTier = VIPTier.STANDARD,
        total_spending: float = 0.0
    ):
        validate_name(full_name)
        validate_phone(phone)
        validate_email(email)

        self.customer_id = customer_id
        self.full_name = full_name.strip().title()
        self.phone = phone.strip()
        self.email = email.strip()
        self.customer_type = customer_type if isinstance(customer_type, CustomerType) else CustomerType(customer_type)
        self.vip_tier = vip_tier if isinstance(vip_tier, VIPTier) else VIPTier(vip_tier)
        self.total_spending = max(0.0, total_spending)
        self.update_vip_tier()

    def update_vip_tier(self) -> VIPTier:
        """Tự động nâng hạng VIP dựa trên tổng chi tiêu dồn"""
        if self.total_spending >= 50_000_000:
            self.vip_tier = VIPTier.DIAMOND
            self.customer_type = CustomerType.VIP
        elif self.total_spending >= 20_000_000:
            self.vip_tier = VIPTier.GOLD
            self.customer_type = CustomerType.VIP
        elif self.total_spending >= 5_000_000:
            self.vip_tier = VIPTier.SILVER
            self.customer_type = CustomerType.VIP
        else:
            self.vip_tier = VIPTier.STANDARD
        return self.vip_tier


def load_customers_from_json() -> List[Customer]:
    if not os.path.exists(PATH_KHACHHANG):
        return []
    try:
        with open(PATH_KHACHHANG, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [
                Customer(
                    customer_id=item["customer_id"],
                    full_name=item["full_name"],
                    phone=item["phone"],
                    email=item.get("email", ""),
                    customer_type=CustomerType(item.get("customer_type", "Vãng lai")),
                    vip_tier=VIPTier(item.get("vip_tier", "Standard")),
                    total_spending=item.get("total_spending", 0.0)
                )
                for item in data
            ]
    except Exception:
        return []


def save_customer_to_json(cust: Customer):
    customers = load_customers_from_json()
    data = [c for c in customers if c.customer_id != cust.customer_id]
    data.append(cust)

    json_data = [
        {
            "customer_id": c.customer_id,
            "full_name": c.full_name,
            "phone": c.phone,
            "email": c.email,
            "customer_type": c.customer_type.value,
            "vip_tier": c.vip_tier.value,
            "total_spending": c.total_spending
        }
        for c in data
    ]

    os.makedirs(os.path.dirname(PATH_KHACHHANG), exist_ok=True)
    with open(PATH_KHACHHANG, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)