"""Logic thu thập khung 6 phần (Role/Task/Context/Constraints/Success Criteria/Exit Criteria)."""
import json
from tien_ich_ai import phan_tich_json
from llm_client import goi_ai

TEN_PHAN = [
    ("role", "Vai trò", "AI nên đóng vai trò gì khi dạy người học"),
    ("task", "Nhiệm vụ", "người học muốn đạt được kỹ năng/kết quả cụ thể gì"),
    ("context", "Bối cảnh", "trình độ hiện tại, thời gian có thể học, bối cảnh liên quan"),
    ("constraints", "Ràng buộc", "giới hạn cần tuân theo khi thiết kế khóa học"),
    ("success_criteria", "Tiêu chí thành công", "sao biết đang học đúng hướng, đo được"),
    ("exit_criteria", "Mục tiêu cuối cùng", "khi nào coi là hoàn thành khóa học"),
]


def phan_con_thieu(khung: dict) -> str | None:
    """Trả về key của phần đầu tiên chưa có câu trả lời, hoặc None nếu đã đủ 6 phần."""
    for key, _, _ in TEN_PHAN:
        if not khung.get(key):
            return key
    return None


def _tim_nhan_mo_ta(key: str) -> tuple[str, str]:
    for k, nhan, mo_ta in TEN_PHAN:
        if k == key:
            return nhan, mo_ta
    raise ValueError(f"Không tìm thấy phần: {key}")


def tao_cau_hoi(chu_de: str, khung: dict, ten_phan_key: str) -> str:
    """Gọi AI sinh CÂU HỎI ĐẦU TIÊN cho 1 phần (chưa có lịch sử hỏi-đáp nào)."""
    nhan, mo_ta = _tim_nhan_mo_ta(ten_phan_key)
    da_co = {k: v for k, v in khung.items() if v}

    system_prompt = (
        "Bạn giúp thu thập thông tin để thiết kế khóa học cá nhân hóa. "
        "Hỏi ĐÚNG 1 câu ngắn gọn, cụ thể, dễ trả lời — không hỏi nhiều thứ cùng lúc. "
        "Chỉ trả về câu hỏi, không giải thích, không chào hỏi thêm."
    )
    user_prompt = (
        f"Chủ đề khóa học: {chu_de}\n"
        f"Thông tin đã có: {json.dumps(da_co, ensure_ascii=False)}\n"
        f"Cần hỏi tiếp phần: {nhan} ({mo_ta})"
    )
    return goi_ai(user_prompt, system_prompt=system_prompt).strip()


def danh_gia_cau_tra_loi(chu_de: str, ten_phan_key: str, lich_su: list[dict]) -> dict:
    """Đánh giá đủ thông tin cho 1 phần chưa — dựa trên TOÀN BỘ lịch sử hỏi-đáp của phần đó.
    lich_su: [{"hoi": "...", "dap": "..."}, ...]
    Trả về: {"du": True, "noi_dung": "..."} hoặc {"du": False, "cau_hoi_lam_ro": "..."}
    """
    nhan, mo_ta = _tim_nhan_mo_ta(ten_phan_key)

    hoi_dap_text = "\n".join(
        f"AI hỏi: {luot['hoi']}\nNgười học trả lời: {luot['dap']}" for luot in lich_su
    )

    system_prompt = (
        "Bạn đang giúp thu thập thông tin cho 1 phần cụ thể của khóa học, qua nhiều lượt hỏi-đáp nếu cần. "
        "Xem toàn bộ lịch sử hỏi-đáp cho đúng phần này để hiểu người học đã nói gì — đừng hỏi lại điều đã biết. "
        "QUAN TRỌNG: chỉ dùng đúng những gì người học đã thực sự nói trong lịch sử hỏi-đáp. "
        "TUYỆT ĐỐI không tự thêm chi tiết, ví dụ, hay ràng buộc nào người học chưa từng đề cập — dù nghe có vẻ hợp lý. "
        "Nếu đã đủ thông tin, hoặc người học vừa xác nhận đồng ý với 1 dự đoán trước đó, trả về đã đủ và tóm tắt lại ĐÚNG những gì người học đã nói, không thêm thắt. "
        "Nếu chưa đủ nhưng đã đoán được ý khá rõ từ ngữ cảnh, đừng hỏi lại chung chung — nêu dự đoán và hỏi xác nhận ngắn gọn "
        '(vd: "Mình hiểu là bạn muốn ... đúng không?"), nhưng dự đoán đó phải bám sát những gì người học đã nói, không tự sáng tác thêm. '
        "Nếu còn quá mơ hồ để đoán, hỏi tiếp 1 câu cụ thể khác, không lặp lại câu đã hỏi trong lịch sử. "
        'Chỉ trả JSON thuần túy, không giải thích thêm, KHÔNG bọc trong dấu ```: '
        '{"du": true, "noi_dung": "..."} hoặc {"du": false, "cau_hoi_lam_ro": "..."}'
    )
    user_prompt = (
        f"Chủ đề khóa học: {chu_de}\n"
        f"Phần đang hỏi: {nhan} ({mo_ta})\n"
        f"Lịch sử hỏi-đáp cho phần này:\n{hoi_dap_text}"
    )

    phan_hoi = goi_ai(user_prompt, system_prompt=system_prompt)
    try:
        return phan_tich_json(phan_hoi)
    except json.JSONDecodeError:
        print(f"[LOI] Không parse được JSON, rơi vào nhánh an toàn. AI trả về: {phan_hoi!r}")
        return {"du": False, "cau_hoi_lam_ro": f"Bạn có thể nói rõ hơn về {nhan.lower()} được không?"}