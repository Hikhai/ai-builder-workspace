import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_THU_TU = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3-flash-preview"]
API_KEYS = [os.getenv("GEMINI_API_KEY_1"), os.getenv("GEMINI_API_KEY_2")]

_PHUONG_AN = []
for _key in API_KEYS:
    if not _key:
        continue
    _client = genai.Client(api_key=_key)
    for _model in MODEL_THU_TU:
        _PHUONG_AN.append((_client, _model))

if not _PHUONG_AN:
    raise RuntimeError(
        "Chưa cấu hình GEMINI_API_KEY_1 và/hoặc GEMINI_API_KEY_2 trong file .env"
    )

_TU_KHOA_LOI_CAN_CHUYEN_PHUONG_AN = [
    "429", "rate limit", "quota", "resource_exhausted", "too many requests",
]


def _nen_chuyen_phuong_an(loi: Exception) -> bool:
    """Kiểm tra lỗi có phải dạng nên chuyển sang (key, model) khác không — rate limit, hết quota, quá tải.
    KHÔNG dựa vào import đúng class lỗi nội bộ của thư viện (đường dẫn kiểu "_gaos..." là module riêng tư,
    có thể đổi bất cứ lúc nào giữa các bản cập nhật) — thay vào đó kiểm tra qua mã lỗi (nếu có) hoặc
    nội dung thông báo lỗi."""
    ma_loi = getattr(loi, "code", None) or getattr(loi, "status_code", None)
    if ma_loi == 429:
        return True
    thong_bao = str(loi).lower()
    return any(tu_khoa in thong_bao for tu_khoa in _TU_KHOA_LOI_CAN_CHUYEN_PHUONG_AN)


def goi_ai(noi_dung_nguoi_dung: str, system_prompt: str = None) -> str:
    """Gọi AI, thử lần lượt qua các (API key, model) theo đúng thứ tự đã định.
    Rate limit/quá tải -> in lỗi, chuyển phương án tiếp theo.
    Lỗi KHÁC (sai key, lỗi code...) -> báo lỗi thật NGAY, không âm thầm thử hết 6 phương án."""
    loi_cuoi_cung = None

    for client, model in _PHUONG_AN:
        try:
            interaction = client.interactions.create(
                model=model,
                input=noi_dung_nguoi_dung,
                system_instruction=system_prompt,
            )
            ket_qua = interaction.output_text

            print("\n----- [GOI_AI] -----")
            print(f"Model dùng: {model}")
            if system_prompt:
                print(f"System: {system_prompt}")
            print(f"User: {noi_dung_nguoi_dung}")
            print(f"AI trả lời (nguyên văn): {ket_qua!r}")
            print("---------------------\n")

            return ket_qua

        except Exception as loi:
            if not _nen_chuyen_phuong_an(loi):
                print(f"[LOI AI] Lỗi KHÔNG PHẢI rate limit ở model '{model}' "
                      f"({type(loi).__name__}): {loi}. Báo lỗi ngay, không thử phương án khác.")
                raise

            loi_cuoi_cung = loi
            print(f"[LOI AI] Model '{model}' bị rate limit/quá tải ({type(loi).__name__}): {loi}. "
                  f"Chuyển sang phương án tiếp theo...")
            continue

    raise RuntimeError(
        f"Đã thử hết tất cả {len(_PHUONG_AN)} phương án (API key + model), vẫn bị rate limit. "
        f"Lỗi cuối cùng: {loi_cuoi_cung}"
    )


if __name__ == "__main__":
    ket_qua = goi_ai(
        "Chào bạn, trả lời đúng 1 câu ngắn thôi.",
        system_prompt="Bạn là trợ lý trả lời cực ngắn gọn.",
    )
    print(ket_qua)