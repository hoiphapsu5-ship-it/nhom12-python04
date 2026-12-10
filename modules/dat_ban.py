"""
Module: dat_ban.py
Phụ trách: Thành viên 2 (Nguyễn Thị Rơi / Người B)
"""

import json
import os
from datetime import datetime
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

    def calculate_deposit(self, estimated_total: float = 0.0) -> float:
        is_vip = getattr(self.table, "is_vip", False)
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