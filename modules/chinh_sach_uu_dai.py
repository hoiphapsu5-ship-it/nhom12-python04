from modules.quan_ly_khach_hang import Customer, CustomerType, VIPTier

class ChinhSachUuDai:
    """Quản lý chính sách ưu đãi và chiết khấu cho khách hàng"""

    @staticmethod
    def get_discount_rate(customer: Customer) -> float:
        """Trả về tỷ lệ chiết khấu giảm giá (0.0 đến 0.15) dựa trên nhóm khách hàng và hạng VIP"""
        if not customer:
            return 0.0

        c_type = customer.get_customer_type()

        if c_type == CustomerType.VIP:
            discounts = {
                VIPTier.STANDARD: 0.0,
                VIPTier.SILVER: 0.05,
                VIPTier.GOLD: 0.10,
                VIPTier.DIAMOND: 0.15
            }
            return discounts.get(customer.vip_tier, 0.0)

        elif c_type == CustomerType.DOITAC:
            return 0.10  # Chiết khấu 10% cho đối tác

        return 0.0  # Khách vãng lai áp dụng giá niêm yết

    @staticmethod
    def tinh_tien_sau_giam(tong_tien: float, customer: Customer) -> float:
        """Tính tổng tiền sau khi đã trừ chiết khấu giảm giá"""
        rate = ChinhSachUuDai.get_discount_rate(customer)
        return tong_tien * (1.0 - rate)