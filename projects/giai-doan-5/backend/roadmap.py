"""Sinh roadmap tổng quan (chương + lesson) từ khung 6 phần đã thu thập.
CHỈ sinh tên chương/lesson + mục tiêu ngắn — KHÔNG sinh nội dung chi tiết ở bước này
(nội dung chi tiết từng lesson sinh sau, khi người học học tới đó — đúng thiết kế đã chốt).

AI được yêu cầu trả về 1 DANH SÁCH PHẲNG (không lồng mảng trong mảng) — vì JSON lồng nhiều tầng
dễ khiến AI sinh sai cấu trúc khi danh sách dài. Việc gom nhóm lesson theo chương do Python làm,
không giao cho AI — đảm bảo luôn đúng 100%."""
import json
from llm_client import goi_ai
from tien_ich_ai import phan_tich_json

SO_LAN_THU_LAI = 2  # AI trả JSON hỏng thì thử sinh lại tối đa 2 lần trước khi báo lỗi thật


def _gom_nhom_theo_chuong(danh_sach_phang: list[dict]) -> list[dict]:
    """Gom danh sách lesson phẳng (mỗi dòng kèm tên chương) thành cấu trúc chương > lesson lồng nhau.
    Gom theo thứ tự xuất hiện đầu tiên của mỗi ten_chuong — không cần AI tự đánh số thứ tự."""
    chuong_theo_ten = {}
    thu_tu_ten_chuong = []

    for muc in danh_sach_phang:
        ten_chuong = muc["ten_chuong"]
        if ten_chuong not in chuong_theo_ten:
            chuong_theo_ten[ten_chuong] = {
                "ten_chuong": ten_chuong,
                "muc_tieu_ngan": muc.get("muc_tieu_chuong", ""),
                "lesson": [],
            }
            thu_tu_ten_chuong.append(ten_chuong)

        chuong_theo_ten[ten_chuong]["lesson"].append({
            "ten_lesson": muc["ten_lesson"],
            "muc_tieu_ngan": muc.get("muc_tieu_lesson", ""),
        })

    return [chuong_theo_ten[ten] for ten in thu_tu_ten_chuong]


def sinh_roadmap(chu_de: str, khung_6_phan: dict) -> list[dict]:
    """Gọi AI sinh roadmap tổng quan (tự thử lại tối đa SO_LAN_THU_LAI lần nếu AI trả JSON hỏng).
    Trả về: [{"ten_chuong": "...", "muc_tieu_ngan": "...", "lesson": [{"ten_lesson": "...", "muc_tieu_ngan": "..."}]}]
    """
    system_prompt = (
        "Bạn là chuyên gia thiết kế lộ trình học. Dựa trên thông tin người học cung cấp, "
        "tạo danh sách các lesson (bài học) theo đúng thứ tự học từ dễ đến khó, mỗi lesson thuộc 1 chương. "
        "Cần ít nhất 2 chương, mỗi chương ít nhất 2 lesson. Phù hợp với bối cảnh và ràng buộc người học đã cung cấp. "
        "QUAN TRỌNG: trả về 1 DANH SÁCH PHẲNG (không lồng mảng bên trong mảng) — các lesson cùng chương "
        "phải có ten_chuong giống hệt nhau (copy nguyên văn) và xếp liền kề nhau trong danh sách. "
        'Chỉ trả JSON thuần túy, không giải thích thêm, KHÔNG bọc trong dấu ```, đúng dạng: '
        '{"danh_sach": [{"ten_chuong": "...", "muc_tieu_chuong": "...", '
        '"ten_lesson": "...", "muc_tieu_lesson": "..."}]}'
    )
    user_prompt = (
        f"Chủ đề khóa học: {chu_de}\n"
        f"Thông tin người học:\n{json.dumps(khung_6_phan, ensure_ascii=False, indent=2)}"
    )

    loi_cuoi_cung = None
    for lan_thu in range(SO_LAN_THU_LAI):
        phan_hoi = goi_ai(user_prompt, system_prompt=system_prompt)
        try:
            ket_qua = phan_tich_json(phan_hoi)
            return _gom_nhom_theo_chuong(ket_qua["danh_sach"])
        except (json.JSONDecodeError, KeyError) as loi:
            loi_cuoi_cung = loi
            print(f"[LOI ROADMAP] AI trả JSON không hợp lệ (lần {lan_thu + 1}/{SO_LAN_THU_LAI}): {loi}. "
                  f"Thử sinh lại...")
            continue

    raise loi_cuoi_cung