import hashlib
import os
import enum
from typing import Dict, List, Optional


class Role(enum.Enum):
    """Enum định nghĩa vai trò người dùng"""
    ADMIN = "admin"
    STAFF = "staff"


class User:
    """Class quản lý thông tin và phân quyền người dùng"""

    def __init__(self, username: str, password: str, role: Role, full_name: str = ""):
        self.username = username
        self.full_name = full_name
        self.role = role
        self.salt = os.urandom(16).hex()  # Tạo salt ngẫu nhiên
        self.password_hash = self.hash_password(password)

    def hash_password(self, password: str) -> str:
        """Hash mật khẩu bằng SHA-256 + salt"""
        salted_password = password + self.salt
        return hashlib.sha256(salted_password.encode("utf-8")).hexdigest()

    def verify_password(self, password: str) -> bool:
        """Kiểm tra mật khẩu nhập vào có đúng không"""
        return self.hash_password(password) == self.password_hash

    def change_password(self, old_password: str, new_password: str) -> bool:
        """Đổi mật khẩu sau khi xác thực mật khẩu cũ"""
        if not new_password or not self.verify_password(old_password):
            return False
        self.salt = os.urandom(16).hex()
        self.password_hash = self.hash_password(new_password)
        return True

    def check_permission(self, required_role: Role) -> bool:
        """Kiểm tra quyền hạn. Admin có mọi quyền, Staff chỉ có quyền staff."""
        if self.role == Role.ADMIN:
            return True
        return self.role == required_role

    def __str__(self):
        return f"User({self.username}, Role: {self.role.value})"


# --- Dữ liệu mẫu mặc định ---
DEFAULT_USERS = [
    User("admin", "admin123", Role.ADMIN, "Quản trị viên"),
    User("manager", "manager123", Role.ADMIN, "Quản lý"),
    User("staff01", "staff123", Role.STAFF, "Nhân viên 1"),
    User("staff02", "staff123", Role.STAFF, "Nhân viên 2"),
]


class UserManager:
    """Quản lý đăng nhập, đăng xuất, đổi mật khẩu và CRUD người dùng (chỉ Admin)"""

    def __init__(self, users: Optional[List[User]] = None):
        source = users if users is not None else DEFAULT_USERS
        self.users: Dict[str, User] = {u.username: u for u in source}
        self.current_user: Optional[User] = None

    def login(self, username: str, password: str) -> Optional[User]:
        """Đăng nhập hệ thống"""
        user = self.users.get(username)
        if user and user.verify_password(password):
            self.current_user = user
            return user
        return None

    def logout(self) -> None:
        """Đăng xuất khỏi phiên hiện tại"""
        self.current_user = None

    def change_password(self, username: str, old_password: str, new_password: str) -> bool:
        """Đổi mật khẩu cho tài khoản"""
        user = self.users.get(username)
        if not user:
            return False
        return user.change_password(old_password, new_password)

    def _require_admin(self, actor: Optional[User] = None) -> User:
        """Kiểm tra quyền Admin trước khi thực hiện thao tác quản lý người dùng"""
        user = actor or self.current_user
        if user is None or not user.check_permission(Role.ADMIN):
            raise PermissionError("Chỉ Admin mới có quyền quản lý người dùng")
        return user

    def create_user(
        self,
        username: str,
        password: str,
        role: Role,
        full_name: str = "",
        actor: Optional[User] = None,
    ) -> User:
        """Tạo tài khoản mới (chỉ Admin)"""
        self._require_admin(actor)
        if username in self.users:
            raise ValueError(f"Tài khoản '{username}' đã tồn tại")
        new_user = User(username, password, role, full_name)
        self.users[username] = new_user
        return new_user

    def update_user(
        self,
        username: str,
        full_name: Optional[str] = None,
        role: Optional[Role] = None,
        actor: Optional[User] = None,
    ) -> User:
        """Cập nhật thông tin tài khoản (chỉ Admin)"""
        self._require_admin(actor)
        user = self.users.get(username)
        if not user:
            raise KeyError(f"Không tìm thấy tài khoản '{username}'")
        if full_name is not None:
            user.full_name = full_name
        if role is not None:
            user.role = role
        return user

    def delete_user(self, username: str, actor: Optional[User] = None) -> bool:
        """Xóa tài khoản (chỉ Admin, không tự xóa chính mình)"""
        acting_user = self._require_admin(actor)
        if acting_user.username == username:
            raise ValueError("Không thể tự xóa tài khoản đang đăng nhập")
        return self.users.pop(username, None) is not None

    def list_users(self, actor: Optional[User] = None) -> List[User]:
        """Lấy danh sách toàn bộ tài khoản (chỉ Admin)"""
        self._require_admin(actor)
        return list(self.users.values())
