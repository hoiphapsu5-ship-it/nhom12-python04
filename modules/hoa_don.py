"""
Module Hóa đơn - Nhiệm vụ 3 (Người C)

Liên kết món ăn (thuc_don) với bàn/phòng (Người A) và khách/đặt bàn (Người B).
Công thức:
    Tiền món (đã gồm thuế)  = tổng (giá sau thuế * số lượng)
    Phụ thu phòng           = Room.get_surcharge(tiền món)       (Người A)
    Giảm giá VIP            = tiền món * Customer.get_discount()  (Người B)
    TỔNG CỘNG               = tiền món + phụ thu - giảm giá
"""
from datetime import datetime
from typing import List, Optional

from modules.thuc_don import MenuItem

CHUA_THANH_TOAN = "Chưa thanh toán"
DA_THANH_TOAN = "Đã thanh toán"
DA_HUY = "Đã hủy"


class OrderItem:
    """Chi tiết một món trong hóa đơn"""

    def __init__(self, item: MenuItem, quantity: int, note: str = ""):
        if quantity <= 0:
            raise ValueError("Số lượng phải lớn hơn 0")
        self.item = item
        self.quantity = quantity
        self.note = note

    def get_subtotal_before_tax(self) -> float:
        """Thành tiền trước thuế = giá gốc * số lượng"""
        return self.item.price * self.quantity

    def get_tax(self) -> float:
        """Tiền thuế của dòng món"""
        return self.item.get_tax_amount() * self.quantity

    def get_subtotal(self) -> float:
        """Thành tiền = giá sau thuế * số lượng"""
        return self.item.get_final_price() * self.quantity


class Order:
    """Hóa đơn của một bàn/phòng"""

    def __init__(self, order_id: str, table=None, customer=None, reservation=None):
        # Nếu tạo hóa đơn từ phiếu đặt bàn (Người B) thì lấy bàn và khách từ phiếu
        if reservation is not None:
            table = table or reservation.table
            customer = customer or reservation.customer
        self.order_id = order_id
        self.table = table
        self.customer = customer
        self.reservation = reservation
        self.items: List[OrderItem] = []
        self.created_at = datetime.now()
        self.status = CHUA_THANH_TOAN
        self.paid_at: Optional[datetime] = None

    # --- Thêm / sửa / xóa món ---
    def _kiem_tra_sua_duoc(self):
        if self.status != CHUA_THANH_TOAN:
            raise ValueError(f"Hóa đơn {self.order_id} đã {self.status.lower()}, không sửa được")

    def add_item(self, item: MenuItem, quantity: int = 1, note: str = "",
                 in_ra: bool = True) -> OrderItem:
        """Thêm món vào hóa đơn (món đã có và cùng ghi chú thì cộng dồn số lượng)"""
        self._kiem_tra_sua_duoc()
        for order_item in self.items:
            if order_item.item.item_id == item.item_id and order_item.note == note:
                if quantity <= 0:
                    raise ValueError("Số lượng phải lớn hơn 0")
                order_item.quantity += quantity
                break
        else:
            order_item = OrderItem(item, quantity, note)
            self.items.append(order_item)
        if in_ra:
            print(f"✅ Đã thêm {quantity}x {item.name} vào hóa đơn")
        return order_item

    def update_quantity(self, item_id: str, quantity: int) -> bool:
        """Đổi số lượng một món (số lượng 0 = xóa món)"""
        self._kiem_tra_sua_duoc()
        if quantity <= 0:
            return self.remove_item(item_id)
        for order_item in self.items:
            if order_item.item.item_id == item_id:
                order_item.quantity = quantity
                return True
        return False

    def remove_item(self, item_id: str) -> bool:
        """Xóa món khỏi hóa đơn"""
        self._kiem_tra_sua_duoc()
        so_dong = len(self.items)
        self.items = [i for i in self.items if i.item.item_id != item_id]
        return len(self.items) < so_dong

    # --- Tính tiền ---
    def get_subtotal_before_tax(self) -> float:
        """Tổng tiền món trước thuế"""
        return sum(i.get_subtotal_before_tax() for i in self.items)

    def get_tax(self) -> float:
        """Tổng thuế của tất cả món"""
        return sum(i.get_tax() for i in self.items)

    def get_subtotal(self) -> float:
        """Tổng tiền món đã gồm thuế (chưa phụ thu, chưa giảm giá)"""
        return sum(i.get_subtotal() for i in self.items)

    def get_room(self):
        """Phòng của bàn (Người A), không có trả về None"""
        return getattr(self.table, "room", None)

    def get_room_surcharge(self) -> float:
        """Phụ thu phòng (gọi Room.get_surcharge của Người A)"""
        room = self.get_room()
        if room is not None and hasattr(room, "get_surcharge"):
            return room.get_surcharge(self.get_subtotal())
        return 0.0

    def get_discount(self) -> float:
        """Giảm giá theo hạng VIP của khách (gọi Customer.get_discount của Người B)"""
        if self.customer is not None and hasattr(self.customer, "get_discount"):
            return self.get_subtotal() * self.customer.get_discount()
        return 0.0

    def get_total(self) -> float:
        """Tổng cộng = tiền món (đã thuế) + phụ thu phòng - giảm giá"""
        return round(self.get_subtotal() + self.get_room_surcharge() - self.get_discount(), 2)

    # --- Thanh toán ---
    def pay(self, cap_nhat_khach: bool = True, in_ra: bool = True) -> float:
        """Thanh toán: chốt hóa đơn, cộng chi tiêu cho khách (tự nâng hạng VIP)"""
        self._kiem_tra_sua_duoc()
        if not self.items:
            raise ValueError("Hóa đơn chưa có món nào")
        tong = self.get_total()
        self.status = DA_THANH_TOAN
        self.paid_at = datetime.now()
        if cap_nhat_khach and self.customer is not None and hasattr(self.customer, "add_spending"):
            self.customer.add_spending(tong)
        if in_ra:
            print(f"💰 Hóa đơn {self.order_id} đã thanh toán: {tong:,.0f}đ")
        return tong

    def cancel(self):
        """Hủy hóa đơn chưa thanh toán"""
        self._kiem_tra_sua_duoc()
        self.status = DA_HUY

    def is_paid(self) -> bool:
        return self.status == DA_THANH_TOAN

    # --- Hiển thị ---
    def get_invoice_text(self) -> str:
        """Nội dung hóa đơn dạng text"""
        room = self.get_room()
        ten_ban = getattr(self.table, "name", "N/A")
        ten_phong = f" - {room.name} ({room.room_type.value})" if room is not None else ""
        lines = [
            "=" * 56,
            f"HÓA ĐƠN #{self.order_id}".center(56),
            "=" * 56,
            f"Bàn: {ten_ban}{ten_phong}",
            f"Khách: {getattr(self.customer, 'name', 'Khách lẻ')}",
            f"Ngày: {self.created_at.strftime('%d/%m/%Y %H:%M')}",
            "-" * 56,
        ]
        for i in self.items:
            ghi_chu = f" ({i.note})" if i.note else ""
            lines.append(f"{i.item.name}{ghi_chu} x{i.quantity}".ljust(38)
                         + f"{i.get_subtotal():>15,.0f}đ")
        lines += [
            "-" * 56,
            f"{'Tiền món (trước thuế):':<38}{self.get_subtotal_before_tax():>15,.0f}đ",
            f"{'Thuế:':<38}{self.get_tax():>15,.0f}đ",
            f"{'Phụ thu phòng:':<38}{self.get_room_surcharge():>15,.0f}đ",
            f"{'Giảm giá VIP:':<38}{-self.get_discount():>15,.0f}đ",
            "=" * 56,
            f"{'TỔNG CỘNG:':<38}{self.get_total():>15,.0f}đ",
            f"Trạng thái: {self.status}",
            "=" * 56,
        ]
        return "\n".join(lines)

    def print_invoice(self):
        """In hóa đơn dạng text"""
        print(self.get_invoice_text())
