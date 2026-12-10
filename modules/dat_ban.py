"""
Module: dat_ban.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
"""

import json
import os
from datetime import datetime, timedelta
from enum import Enum
from typing import List, Optional

# Thử import Table từ Người A, nếu chưa có thì dùng Class dự phòng để không gây lỗi crash
try:
    from modules.quan_ly_ban_phong import Table
except (ImportError, ModuleNotFoundError, AttributeError):
    class Table:
        def __init__(self, table_id: str, name: str, seats: int = 4, is_vip: bool = False, area: str = "Tầng 1"):
            self.table_id = table_id
            self.name = name
            self.seats = seats
            self.is_vip = is_vip
            self.area = area

PATH_DATBAN = "data/datban.json"


class ReservationStatus(Enum):
    CHO_XAC_NHAN = "Chờ xác nhận"
    DA_XAC_NHAN = "Đã xác nhận"
    DA_COC = "Đã đặt cọc"
    DA_HUY = "Đã hủy"
    HOAN_THANH = "Hoàn thành"


class Reservation:
    def __init__(
        self,
        reservation_id: str,
        customer_id,
        customer_name=None,
        phone=None,
        table: Table = None,
        start_time: datetime = None,
        end_time: datetime = None,
        num_guests: int = 1,
        status: ReservationStatus = ReservationStatus.CHO_XAC_NHAN,
        notes: str = ""
    ):
        # Hỗ trợ cả cách gọi truyền đối tượng Customer (từ seed_data.py):
        # Reservation(ma, customer_obj, table_obj, booking_datetime, duration_hours, num_guests)
        self.customer = None
        if hasattr(customer_id, "customer_id"):
            customer_obj = customer_id
            table_obj = customer_name
            booking_dt = phone
            duration_h = table
            guests_val = start_time

            self.customer = customer_obj
            customer_id = customer_obj.customer_id
            customer_name = getattr(customer_obj, "full_name", getattr(customer_obj, "name", ""))
            phone = getattr(customer_obj, "phone", "")
            table = table_obj
            start_time = booking_dt
            end_time = booking_dt + timedelta(hours=float(duration_h))
            num_guests = int(guests_val)

        if num_guests > table.seats:
            raise ValueError(
                f"Số lượng khách ({num_guests}) vượt quá sức chứa của bàn {table.name} ({table.seats} chỗ)!"
            )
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

    @property
    def booking_datetime(self) -> datetime:
        return self.start_time

    @property
    def duration_hours(self) -> float:
        return (self.end_time - self.start_time).total_seconds() / 3600.0

    @property
    def deposit(self) -> float:
        return self.deposit_amount

    @deposit.setter
    def deposit(self, value: float):
        self.deposit_amount = float(value)

    def check_time_overlap(self, other: "Reservation") -> bool:
        return check_time_overlap(self, other)

    def calculate_deposit(self, estimated_total: float = 0.0) -> float:
        is_vip = getattr(self.table, "is_vip", False)
        if not is_vip and getattr(self.table, "room", None) is not None:
            is_vip = self.table.room.room_type.value == "VIP"
        if is_vip:
            rate = 0.50
        elif self.table.seats >= 8:
            rate = 0.30
        else:
            rate = 0.20

        self.deposit_amount = estimated_total * rate
        return self.deposit_amount


def check_time_overlap(res1: Reservation, res2: Reservation) -> bool:
    if res1.table.table_id != res2.table.table_id:
        return False
    ignored = [ReservationStatus.DA_HUY, ReservationStatus.HOAN_THANH]
    if res1.status in ignored or res2.status in ignored:
        return False
    return (res1.start_time < res2.end_time) and (res2.start_time < res1.end_time)


def tim_kiem_dat_ban(reservations: List[Reservation], keyword: str = "") -> List[Reservation]:
    """Tìm kiếm phiếu đặt bàn theo mã, tên khách, SĐT hoặc tên bàn"""
    kw = keyword.strip().lower()
    if not kw:
        return list(reservations)
    return [
        r for r in reservations
        if kw in r.reservation_id.lower()
        or kw in (r.customer_name or "").lower()
        or kw in (r.phone or "").lower()
        or kw in getattr(r.table, "name", "").lower()
    ]


def load_reservations_from_json() -> List[dict]:
    if not os.path.exists(PATH_DATBAN):
        return []
    try:
        with open(PATH_DATBAN, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_reservation_to_json(res_dict: dict):
    data = load_reservations_from_json()
    data = [item for item in data if item.get("reservation_id") != res_dict.get("reservation_id")]
    data.append(res_dict)

    os.makedirs(os.path.dirname(PATH_DATBAN), exist_ok=True)
    with open(PATH_DATBAN, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)