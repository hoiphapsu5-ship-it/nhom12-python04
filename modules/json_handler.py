import json
import os

class JSONHandler:
    @staticmethod
    def doc_json(filepath: str) -> list:
        """Đọc dữ liệu từ file JSON, trả về danh sách dict"""
        if not os.path.exists(filepath):
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    @staticmethod
    def ghi_json(filepath: str, data: list):
        """Ghi danh sách dict vào file JSON với định dạng thụt lề đẹp"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)