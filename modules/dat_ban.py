from datetime import datetime
from enum import Enum
from typing import List, Optional

# Import class Table chính thức từ phân hệ Quản lý Bàn/Phòng của Người A
from modules.quan_ly_ban_phong import Table

class ReservationStatus(Enum):
    CHO_XAC_NHAN = "Chờ xác nhận"
    DA_XAC_NHAN = "Đã xác nhận"
    DA_COC = "Đã cọc"
    DA_HUY = "Đã hủy"
    HOAN_THANH = "Hoàn thành"

# class Table:
#     def __init__(self, table_id: str, name: str, seats: int, is_vip: bool = False, area: str = "Tầng 1"):
#         self.table_id = table_id
#         self.name = name
#         self.seats = seats  # Sức chứa tối đa của bàn
#         self.is_vip = is_vip
#         self.area = area

class Reservation:
    def __init__(
        self,
        reservation_id: str,
        customer_id: str,
        customer_name: str,
        phone: str,
        table: Table,
        start_time: datetime,
        end_time: datetime,
        num_guests: int,
        status: ReservationStatus = ReservationStatus.CHO_XAC_NHAN,
        notes: str = ""
    ):
        # 1. Kiểm tra số khách không vượt quá sức chứa của bàn
        if num_guests > table.seats:
            raise ValueError(f"Số lượng khách ({num_guests}) vượt quá sức chứa của bàn {table.name} ({table.seats} chỗ)!")

        if start_time >= end_time:
            raise ValueError("Thời gian bắt đầu phải nhỏ hơn thời gian kết thúc!")

        self.reservation_id = reservation_id
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.phone = phone
        self.table = table
        self.start_time = start_time
        self.end_time = end_time
        self.num_guests = num_guests
        self.status = status if isinstance(status, ReservationStatus) else ReservationStatus(status)
        self.deposit_amount = 0.0
        self.notes = notes

    def calculate_deposit(self, estimated_total: float = 0.0) -> float:
        """
        Tính số tiền đặt cọc cần nộp mà KHÔNG tự đổi self.status = DA_COC.
        Quy định: Phòng/Bàn VIP cọc 50%, Bàn lớn (>=8 chỗ) cọc 30%, Bàn thường cọc 20%.
        """
        if self.table.is_vip:
            deposit_rate = 0.50
        elif self.table.seats >= 8:
            deposit_rate = 0.30
        else:
            deposit_rate = 0.20

        amount = estimated_total * deposit_rate
        self.deposit_amount = amount
        # Giữ nguyên self.status, không gán DA_COC tại đây
        return amount

    def confirm_deposit(self):
        """Cập nhật trạng thái sang Đã cọc khi xác nhận nộp tiền thành công"""
        self.status = ReservationStatus.DA_COC

def check_time_overlap(res1: Reservation, res2: Reservation) -> bool:
    """
    Kiểm tra hai đơn đặt bàn có đè trùng khung giờ trên CÙNG MỘT BÀN hay không.
    ĐẶC BIỆT: Bỏ qua các đơn có trạng thái DA_HUY hoặc HOAN_THANH.
    """
    # Khác bàn -> Không đè giờ
    if res1.table.table_id != res2.table.table_id:
        return False

    # Bỏ qua đơn ĐÃ HỦY hoặc HOÀN THÀNH
    ignored = [ReservationStatus.DA_HUY, ReservationStatus.HOAN_THANH]
    if res1.status in ignored or res2.status in ignored:
        return False

    # Thuật toán đè giờ: start1 < end2 AND start2 < end1
    return (res1.start_time < res2.end_time) and (res2.start_time < res1.end_time)

def tim_kiem_dat_ban(
    reservations: List[Reservation],
    keyword: Optional[str] = None,
    status: Optional[ReservationStatus] = None,
    date_str: Optional[str] = None
) -> List[Reservation]:
    """Tìm kiếm đơn đặt bàn theo từ khóa, trạng thái hoặc ngày (YYYY-MM-DD)"""
    results = reservations.copy()

    if keyword:
        kw = keyword.strip().lower()
        results = [
            r for r in results
            if kw in r.reservation_id.lower()
            or kw in r.phone
            or kw in r.customer_name.lower()
            or kw in r.table.name.lower()
        ]

    if status:
        results = [r for r in results if r.status == status]

    if date_str:
        results = [r for r in results if r.start_time.strftime("%Y-%m-%d") == date_str]

    return results