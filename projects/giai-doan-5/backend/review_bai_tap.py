"""Review (chấm) 1 bài tập người học vừa nộp — AI đồng hành chấm bài.
AI được cho ngữ cảnh đầy (lý thuyết lesson + đề bài + gợi ý + câu trả lời) để chấm có đối chiếu
với kỳ vọng, không chấm chung chung. Trả JSON {dung_sai, nhan_xet, goi_y_chinh_sua}.

Quy tắc: chỉ chấm dựa trên đúng dữ liệu truyền vào — không bịa thông tin ngoài; goi_y_chinh_sua
là hướng cải thiện cụ thể, KHÔNG phải lời giải sẵn. Inline lịch sử hỏi-đáp (chưa cần cho MVP
1 người học — nếu sau này cần nhớ tiến độ học qua nhiều lần mở app, mở rộng ở Ticket sau).
"""
import json
from llm_client import goi_ai
from tien_ich_ai import phan_tich_json

SO_LAN_THU_LAI = 2  # AI trả JSON hỏng thì thử chấm lại tối đa 2 lần trước khi báo lỗi thật


def review_bai_tap(ly_thuyet: str, bai: dict, cau_tra_loi: str) -> dict:
    """Gọi AI chấm 1 bài tập. Tự thử lại tối đa SO_LAN_THU_LAI lần nếu AI trả JSON hỏng.
    Trả về {"dung_sai": bool, "nhan_xet": str, "goi_y_chinh_sua": str}.

    - ly_thuyet: lý thuyết lesson (markdown) — ngữ cảnh chấm theo đúng trọng tâm bài học.
    - bai: 1 phần tử trong lesson.noi_dung.bai_tap — {"id", "de_bai", "goi_y"} — kỳ vọng đáp án.
    - cau_tra_loi: câu trả lời người học vừa nộp.
    """
    system_prompt = (
        "Bạn là người thầy đồng hành chấm bài tập cho người học. Chấm bài DỰA VÀO đúng dữ liệu "
        "được truyền vào: lý thuyết lesson (ngữ cảnh), đề bài + gợi ý (kỳ vọng), và câu trả lời người học. "
        "KHÔNG bịa thông tin ngoài những gì đã cho. "
        "Quy ước chấm: "
        "dung_sai = True nếu câu trả lời đúng cơ bản / hiểu đúng ý dù thiếu chi tiết, False nếu sai hoặc thiếu nghiêm trọng. "
        "nhan_xet = lời chấm ngắn gọn, cụ thể theo đúng câu trả lời — đừng khen/chê chung chung. "
        "goi_y_chinh_sua = hướng cải thiện cụ thể cho chỗ sai/thiếu, KHÔNG phải lời giải sẵn đầy đủ. "
        'Chỉ trả JSON thuần túy, không giải thích thêm, KHÔNG bọc trong dấu ```, đúng dạng: '
        '{"dung_sai": true/false, "nhan_xet": "...", "goi_y_chinh_sua": "..."}'
    )
    user_prompt = (
        f"Lý thuyết lesson (ngữ cảnh chấm):\n{ly_thuyet}\n\n"
        f"Đề bài cần chấm:\n{bai.get('de_bai', '')}\n"
        f"Gợi ý (kỳ vọng đáp án):\n{bai.get('goi_y', '')}\n\n"
        f"Câu trả lời người học:\n{cau_tra_loi}"
    )

    loi_cuoi_cung = None
    for lan_thu in range(SO_LAN_THU_LAI):
        phan_hoi = goi_ai(user_prompt, system_prompt=system_prompt)
        try:
            return phan_tich_json(phan_hoi)
        except (json.JSONDecodeError, KeyError) as loi:
            loi_cuoi_cung = loi
            print(f"[LOI REVIEW] AI trả JSON không hợp lệ (lần {lan_thu + 1}/{SO_LAN_THU_LAI}): {loi}. "
                  f"Thử chấm lại...")
            continue

    raise loi_cuoi_cung


if __name__ == "__main__":
    ket_qua = review_bai_tap(
        ly_thuyet="## Biến trong Python\nBiến lưu giá trị, `ten_bien = gia_tri` để gán.",
        bai={
            "id": 1,
            "de_bai": "Viết 1 dòng gán số 10 vào biến tên 'diem'.",
            "goi_y": "Cú pháp: ten_bien = gia_tri — nhớ 'diem' bên trái dấu =.",
        },
        cau_tra_loi="diem = 10",
    )
    print(json.dumps(ket_qua, ensure_ascii=False, indent=2))
