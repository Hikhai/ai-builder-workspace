"""Sinh nội dung chi tiết 1 lesson (lý thuyết + bài tập) khi người học mở tới lượt.
CHỈ sinh đúng lesson được truyền vào — không sinh trước lesson chưa tới lượt.
Rule "chỉ sinh đúng lượt" chặn bằng code Python ở endpoint TRƯỚC khi gọi module này
(không giao AI tự tuân thủ — xem nguyên tắc Buổi B trong knowledge.md mục 4).

AI được yêu cầu trả về JSON phẳng: {ly_thuyet, bai_tap: [{id, de_bai, goi_y}, ...]}.
Bài tập có `id` cố định để Ticket 6 (review bài làm) tham chiếu đúng từng bài khi chấm.
"""
import json
from llm_client import goi_ai
from tien_ich_ai import phan_tich_json

SO_LAN_THU_LAI = 2  # AI trả JSON hỏng thì thử sinh lại tối đa 2 lần trước khi báo lỗi thật


def sinh_noi_dung_lesson(
    chu_de: str,
    khung_6_phan: dict,
    chuong: dict,
    lesson: dict,
    cac_lesson_truoc: list[dict],
) -> dict:
    """Gọi AI sinh nội dung cho ĐÚNG 1 lesson (lý thuyết + bài tập). Tự thử lại tối đa
    SO_LAN_THU_LAI lần nếu AI trả JSON hỏng. Trả về {"ly_thuyet": str, "bai_tap": [...]}.

    Lỗi giữa chừng thì raise, không lưu phần dở — endpoint đảm bảo KHÔNG ghi nội dung dở vào DB.

    - chu_de, khung_6_phan: cá nhân hóa nội dung theo bối cảnh/ràng buộc người học.
    - chuong: chương chứa (ten_chuong, muc_tieu_chuong, ...) để AI biết ngữ cảnh chương.
    - lesson: lesson đang sinh (ten_lesson, muc_tieu_ngan, ...).
    - cac_lesson_truoc: các lesson đứng trước (ten_lesson, muc_tieu_ngan) để AI xây nội dung
      nối tiếp — không dạy lặp điều lesson trước đã đề cập.
    """
    danh_sach_truoc = "\n".join(
        f"- {lt['ten_lesson']}: {lt.get('muc_tieu_ngan', '')}"
        for lt in cac_lesson_truoc
    ) or "(đây là lesson đầu tiên, chưa có lesson nào trước)"

    system_prompt = (
        "Bạn là người soạn giáo án. Sinh nội dung cho ĐÚNG 1 lesson được chỉ định — "
        "không sinh lesson khác, không vượt phạm vi sang chương khác, không sinh trước bài chưa tới lượt. "
        "Nội dung phải bám sát mục tiêu ngắn của lesson, cá nhân hóa theo bối cảnh/ràng buộc người học cung cấp, "
        "và NỐI TIẾP các lesson trước (không dạy lặp kiến thức đã đề cập). "
        'Trả JSON thuần túy, không giải thích thêm, KHÔNG bọc trong dấu ```, đúng dạng: '
        '{"ly_thuyet": "...markdown...", '
        '"bai_tap": [{"id": 1, "de_bai": "...", "goi_y": "..."}, {"id": 2, "de_bai": "...", "goi_y": "..."}]} '
        '— ly_thuyet là markdown có cấu trúc (tiêu đề/bullet), bài tập có id tăng dần từ 1, '
        'mỗi bài có de_bai (yêu cầu cụ thể) và goi_y (gợi ý cách làm, không phải lời giải sẵn). '
        "Ít nhất 2 bài tập, vừa sức với người học theo bối cảnh đã cho."
    )
    user_prompt = (
        f"Chủ đề khóa học: {chu_de}\n"
        f"Thông tin người học (khung 6 phần):\n{json.dumps(khung_6_phan, ensure_ascii=False, indent=2)}\n"
        f"Chương chứa: {chuong.get('ten_chuong', '')} — mục tiêu chương: {chuong.get('muc_tieu_chuong', '')}\n"
        f"Lesson cần sinh: {lesson.get('ten_lesson', '')} — mục tiêu lesson: {lesson.get('muc_tieu_ngan', '')}\n"
        f"Các lesson đã học trước đó:\n{danh_sach_truoc}"
    )

    loi_cuoi_cung = None
    for lan_thu in range(SO_LAN_THU_LAI):
        phan_hoi = goi_ai(user_prompt, system_prompt=system_prompt)
        try:
            return phan_tich_json(phan_hoi)
        except (json.JSONDecodeError, KeyError) as loi:
            loi_cuoi_cung = loi
            print(f"[LOI NOI_DUNG] AI trả JSON không hợp lệ (lần {lan_thu + 1}/{SO_LAN_THU_LAI}): {loi}. "
                  f"Thử sinh lại...")
            continue

    raise loi_cuoi_cung


if __name__ == "__main__":
    ket_qua = sinh_noi_dung_lesson(
        chu_de="Học Python từ con số 0",
        khung_6_phan={
            "role": "Người hướng dẫn kiêm bạn đồng hành",
            "task": "Xây nền tảng Python cơ bản để tự viết tool nhỏ",
            "context": "Sinh viên CNTT sắp tốt nghiệp, học 2-3 giờ/ngày",
            "constraints": "Không nhồi nhét, mỗi bài vừa sức",
            "success_criteria": "Tự viết được 1 script hoàn chỉnh",
            "exit_criteria": "Làm được 1 dự án nhỏ",
        },
        chuong={"ten_chuong": "Biến và kiểu dữ liệu", "muc_tieu_chuong": "Hiểu dữ liệu cơ bản"},
        lesson={"ten_lesson": "Biến là gì", "muc_tieu_ngan": "Biết biến lưu giá trị"},
        cac_lesson_truoc=[],
    )
    print(json.dumps(ket_qua, ensure_ascii=False, indent=2))
