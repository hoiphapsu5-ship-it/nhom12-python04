"""
Điểm khởi chạy giao diện đồ họa trọn bộ A + B + C (5 tab + Quản lý tài khoản + Đăng xuất).
Hỗ trợ chạy trực tiếp (`python app_gui.py`) hoặc đóng gói thành `.exe` bằng PyInstaller.
"""
import os
import shutil
import sys


def _chuan_bi_thu_muc_lam_viec():
    """Đảm bảo khi chạy file .exe ở bất kỳ thư mục nào đều có sẵn thư mục data/ JSON."""
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        os.chdir(exe_dir)

        data_dich = os.path.join(exe_dir, "data")
        bundle_dir = getattr(sys, "_MEIPASS", exe_dir)
        data_nguon = os.path.join(bundle_dir, "data")

        if not os.path.exists(data_dich) and os.path.exists(data_nguon):
            shutil.copytree(data_nguon, data_dich)
        elif os.path.exists(data_nguon):
            os.makedirs(data_dich, exist_ok=True)
            for ten_file in os.listdir(data_nguon):
                src = os.path.join(data_nguon, ten_file)
                dst = os.path.join(data_dich, ten_file)
                if os.path.isfile(src) and not os.path.exists(dst):
                    shutil.copy2(src, dst)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(base_dir)
        if base_dir not in sys.path:
            sys.path.insert(0, base_dir)


def main():
    _chuan_bi_thu_muc_lam_viec()
    from modules.views.login_view import chay_ung_dung
    chay_ung_dung()


if __name__ == "__main__":
    main()
