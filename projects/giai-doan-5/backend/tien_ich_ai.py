"""Tiện ích dùng chung khi làm việc với output AI (dùng ở nhiều module: khung_6_phan, roadmap...)."""
import json
import re


def phan_tich_json(text: str) -> dict:
    """Cố gắng parse JSON từ output AI, kể cả khi bị bọc trong rào markdown (```json ... ```)
    hoặc có chữ thừa quanh — trước khi bó tay và coi là lỗi thật."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    khop = re.search(r"\{.*\}", text, re.DOTALL)
    if khop:
        return json.loads(khop.group(0))

    raise json.JSONDecodeError("Không tìm thấy khối JSON nào trong output", text, 0)