"""
Module: chinh_sach_uu_dai.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
"""

from modules.quan_ly_khach_hang import Customer, CustomerType, VIPTier


class ChinhSachUuDai:
    @staticmethod
    def get_discount_rate(customer: Customer) -> float:
        if customer.customer_type == CustomerType.VIP:
            if customer.vip_tier == VIPTier.DIAMOND:
                return 0.15
            elif customer.vip_tier == VIPTier.GOLD:
                return 0.10
            elif customer.vip_tier == VIPTier.SILVER:
                return 0.05
            return 0.00
        elif customer.customer_type == CustomerType.DOITAC:
            return 0.10
        return 0.00

    @staticmethod
    def tinh_tien_sau_giam(total_amount: float, customer: Customer) -> float:
        rate = ChinhSachUuDai.get_discount_rate(customer)
        return total_amount * (1 - rate)