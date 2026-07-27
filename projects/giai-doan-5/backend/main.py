import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import (
    init_db, tao_khoa_hoc, lay_khoa_hoc, cap_nhat_khung_6_phan,
    luu_hoi_dap_dang_do, luu_roadmap, lay_roadmap,
    lay_lesson, lay_lesson_truoc, lay_tat_ca_lesson_cua_khoa,
    luu_noi_dung_lesson, danh_dau_hoan_thanh, xoa_noi_dung_lesson,
    lay_bai_da_lam, luu_bai_da_lam, lay_tat_ca_bai_da_lam, xoa_bai_da_lam,
    da_co_roadmap,
)
from khung_6_phan import phan_con_thieu, tao_cau_hoi, danh_gia_cau_tra_loi
from roadmap import sinh_roadmap
from noi_dung_lesson import sinh_noi_dung_lesson
from review_bai_tap import review_bai_tap


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Learning Studio", lifespan=lifespan)


@app.get("/")
def kiem_tra_song():
    return {"status": "ok", "message": "AI Learning Studio backend đang chạy"}


class TaoKhoaHocRequest(BaseModel):
    chu_de: str


class TraLoiRequest(BaseModel):
    tra_loi: str


@app.post("/khoa-hoc")
def bat_dau_khoa_hoc(du_lieu: TaoKhoaHocRequest):
    khoa_hoc_id = tao_khoa_hoc(du_lieu.chu_de)
    ten_phan = phan_con_thieu({})
    cau_hoi = tao_cau_hoi(du_lieu.chu_de, {}, ten_phan)
    luu_hoi_dap_dang_do(khoa_hoc_id, {"phan": ten_phan, "cau_hoi_hien_tai": cau_hoi, "lich_su": []})
    return {"khoa_hoc_id": khoa_hoc_id, "hoan_thanh": False, "ten_phan": ten_phan, "cau_hoi": cau_hoi}


@app.get("/khoa-hoc/{khoa_hoc_id}/cau-hoi-hien-tai")
def lay_cau_hoi_hien_tai(khoa_hoc_id: int):
    khoa_hoc = lay_khoa_hoc(khoa_hoc_id)
    if khoa_hoc is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")

    dang_hoi = json.loads(khoa_hoc["hoi_dap_dang_do"] or "null")
    if dang_hoi is None:
        khung = json.loads(khoa_hoc["khung_6_phan"] or "{}")
        return {"hoan_thanh": True, "khung_6_phan": khung}

    return {"hoan_thanh": False, "ten_phan": dang_hoi["phan"], "cau_hoi": dang_hoi["cau_hoi_hien_tai"]}


@app.post("/khoa-hoc/{khoa_hoc_id}/tra-loi")
def tra_loi_khung_6_phan(khoa_hoc_id: int, du_lieu: TraLoiRequest):
    khoa_hoc = lay_khoa_hoc(khoa_hoc_id)
    if khoa_hoc is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")

    dang_hoi = json.loads(khoa_hoc["hoi_dap_dang_do"] or "null")
    if dang_hoi is None:
        khung = json.loads(khoa_hoc["khung_6_phan"] or "{}")
        return {"hoan_thanh": True, "khung_6_phan": khung}

    ten_phan = dang_hoi["phan"]
    # Cộng dồn: lịch sử cũ + lượt vừa hỏi-đáp — đây là chỗ sửa lỗi "AI quên câu trả lời cũ"
    lich_su_moi = dang_hoi["lich_su"] + [{"hoi": dang_hoi["cau_hoi_hien_tai"], "dap": du_lieu.tra_loi}]

    danh_gia = danh_gia_cau_tra_loi(khoa_hoc["chu_de"], ten_phan, lich_su_moi)

    if not danh_gia.get("du"):
        cau_hoi_tiep = danh_gia.get("cau_hoi_lam_ro", "Bạn có thể nói rõ hơn được không?")
        luu_hoi_dap_dang_do(khoa_hoc_id, {"phan": ten_phan, "cau_hoi_hien_tai": cau_hoi_tiep, "lich_su": lich_su_moi})
        return {"hoan_thanh": False, "ten_phan": ten_phan, "cau_hoi": cau_hoi_tiep}

    khung = json.loads(khoa_hoc["khung_6_phan"] or "{}")
    khung[ten_phan] = danh_gia["noi_dung"]
    cap_nhat_khung_6_phan(khoa_hoc_id, khung)

    phan_tiep_theo = phan_con_thieu(khung)
    if phan_tiep_theo is None:
        luu_hoi_dap_dang_do(khoa_hoc_id, None)
        return {"hoan_thanh": True, "khung_6_phan": khung}

    cau_hoi_tiep = tao_cau_hoi(khoa_hoc["chu_de"], khung, phan_tiep_theo)
    luu_hoi_dap_dang_do(khoa_hoc_id, {"phan": phan_tiep_theo, "cau_hoi_hien_tai": cau_hoi_tiep, "lich_su": []})
    return {"hoan_thanh": False, "ten_phan": phan_tiep_theo, "cau_hoi": cau_hoi_tiep}

@app.post("/khoa-hoc/{khoa_hoc_id}/sinh-roadmap")
def tao_roadmap(khoa_hoc_id: int):
    khoa_hoc = lay_khoa_hoc(khoa_hoc_id)
    if khoa_hoc is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")

    khung = json.loads(khoa_hoc["khung_6_phan"] or "{}")
    if phan_con_thieu(khung) is not None:
        raise HTTPException(status_code=400, detail="Chưa đủ khung 6 phần, chưa thể sinh roadmap")

    # Guard idempotent: đã sinh roadmap rồi thì không sinh lại (tránh chèn chồng bộ chương).
    # Muốn sinh lại phải xóa chuong/lesson cũ trước (chưa có endpoint — hẹn Ticket sau).
    if da_co_roadmap(khoa_hoc_id):
        raise HTTPException(status_code=409, detail="Khóa đã có roadmap, không sinh lại được")

    try:
        chuong_list = sinh_roadmap(khoa_hoc["chu_de"], khung)
    except (json.JSONDecodeError, KeyError) as loi:
        raise HTTPException(status_code=502, detail=f"AI trả về định dạng không đúng, thử lại: {loi}")

    luu_roadmap(khoa_hoc_id, chuong_list)
    return {"khoa_hoc_id": khoa_hoc_id, "roadmap": lay_roadmap(khoa_hoc_id)}


@app.get("/khoa-hoc/{khoa_hoc_id}/roadmap")
def xem_roadmap(khoa_hoc_id: int):
    khoa_hoc = lay_khoa_hoc(khoa_hoc_id)
    if khoa_hoc is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")
    return {"khoa_hoc_id": khoa_hoc_id, "roadmap": lay_roadmap(khoa_hoc_id)}


def _lay_lesson_thuoc_khoa(khoa_hoc_id: int, lesson_id: int):
    """Lấy lesson kèm check đúng thuộc khóa trong URL — tránh truy cập chéo giữa các khóa
    (vd /khoa-hoc/5/lesson/12 mà 12 thuộc khóa 3). Raise 404 nếu không tồn tại/trái khóa."""
    lesson = lay_lesson(lesson_id)
    if lesson is None or lesson["khoa_hoc_id"] != khoa_hoc_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy lesson trong khóa học này")
    return lesson


@app.get("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}")
def xem_noi_dung_lesson(khoa_hoc_id: int, lesson_id: int):
    lesson = _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)
    noi_dung = json.loads(lesson["noi_dung"]) if lesson["noi_dung"] else None
    return {
        "khoa_hoc_id": khoa_hoc_id,
        "lesson_id": lesson_id,
        "trang_thai": lesson["trang_thai"],
        "noi_dung": noi_dung,
    }


@app.post("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}/sinh-noi-dung")
def sinh_noi_dung(khoa_hoc_id: int, lesson_id: int):
    khoa_hoc = lay_khoa_hoc(khoa_hoc_id)
    if khoa_hoc is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")
    lesson = _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)

    if lesson["trang_thai"] in ("da_sinh", "da_hoc"):
        raise HTTPException(
            status_code=409,
            detail="Lesson đã có nội dung — muốn sinh lại phải xóa trước (DELETE .../noi-dung)",
        )

    # GUARD TỚI LƯỢT (lõi sản phẩm): chặn bằng Python TRƯỚC khi gọi AI, không giao AI tự tuân thủ.
    # Lesson ngay liền trước phải da_hoc; lesson đầu (không có trước) → luôn cho phép.
    truoc = lay_lesson_truoc(khoa_hoc_id, lesson_id)
    if truoc is not None and truoc["trang_thai"] != "da_hoc":
        raise HTTPException(
            status_code=403,
            detail=f"Chưa tới lượt — hãy hoàn thành lesson trước: {truoc['ten_lesson']}",
        )

    # Cac lesson trước (tên + mục tiêu) để AI xây nội dung nối tiếp, không dạy lặp.
    danh_sach = lay_tat_ca_lesson_cua_khoa(khoa_hoc_id)
    cac_lesson_truoc = []
    for lt in danh_sach:
        if lt["id"] == lesson_id:
            break
        cac_lesson_truoc.append(lt)

    chuong = {
        "ten_chuong": lesson["ten_chuong"],
        "muc_tieu_chuong": lesson["muc_tieu_chuong"],
    }
    khung = json.loads(khoa_hoc["khung_6_phan"] or "{}")

    try:
        noi_dung = sinh_noi_dung_lesson(khoa_hoc["chu_de"], khung, chuong, lesson, cac_lesson_truoc)
    except (json.JSONDecodeError, KeyError) as loi:
        # Sinh lỗi giữa chừng → KHÔNG ghi nội dung dở vào DB (raise trước khi luu_noi_dung_lesson).
        raise HTTPException(status_code=502, detail=f"AI trả về định dạng không đúng, thử lại: {loi}")

    luu_noi_dung_lesson(lesson_id, noi_dung)
    return {
        "khoa_hoc_id": khoa_hoc_id,
        "lesson_id": lesson_id,
        "trang_thai": "da_sinh",
        "noi_dung": noi_dung,
    }


@app.patch("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}/danh-dau-hoan-thanh")
def danh_dau_hoan_thanh_lesson(khoa_hoc_id: int, lesson_id: int):
    lesson = _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)
    if lesson["trang_thai"] != "da_sinh":
        raise HTTPException(status_code=409, detail="Chỉ đánh dấu hoàn thành lesson đã sinh nội dung")
    danh_dau_hoan_thanh(lesson_id)
    return {"khoa_hoc_id": khoa_hoc_id, "lesson_id": lesson_id, "trang_thai": "da_hoc"}


@app.delete("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}/noi-dung")
def xoa_noi_dung(khoa_hoc_id: int, lesson_id: int):
    lesson = _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)
    if lesson["trang_thai"] == "chua_sinh":
        raise HTTPException(status_code=409, detail="Lesson chưa có nội dung để xóa")
    xoa_noi_dung_lesson(lesson_id)
    return {"khoa_hoc_id": khoa_hoc_id, "lesson_id": lesson_id, "trang_thai": "chua_sinh"}


class NopBaiRequest(BaseModel):
    bai_tap_id: int
    cau_tra_loi: str


@app.post("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}/nop-bai")
def nop_bai(khoa_hoc_id: int, lesson_id: int, du_lieu: NopBaiRequest):
    # Luồng AI đồng hành chấm bài: người học nộp câu trả lời cho 1 bài → AI review → lưu.
    lesson = _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)  # 404 nếu lesson trái khóa
    if lesson["trang_thai"] == "chua_sinh":
        # Chỉ cấm chua_sinh — làm bài được ở cả da_sinh lẫn da_hoc (ôn lại/làm lại).
        raise HTTPException(status_code=409, detail="Lesson chưa sinh nội dung — chưa có bài tập để làm")

    # Validate bai_tap_id TRƯỚC khi gọi AI — không để AI tự xử lý id bịa.
    noi_dung = json.loads(lesson["noi_dung"]) if lesson["noi_dung"] else {}
    ds_bai = noi_dung.get("bai_tap", [])
    bai = next((b for b in ds_bai if b.get("id") == du_lieu.bai_tap_id), None)
    if bai is None:
        raise HTTPException(status_code=400, detail=f"Không tìm thấy bài tập id={du_lieu.bai_tap_id} trong lesson")

    try:
        ket_qua = review_bai_tap(noi_dung.get("ly_thuyet", ""), bai, du_lieu.cau_tra_loi)
    except (json.JSONDecodeError, KeyError) as loi:
        # Sinh lỗi giữa chừng → không ghi dở (luu_bai_da_lam nằm sau try).
        raise HTTPException(status_code=502, detail=f"AI trả về định dạng không đúng, thử lại: {loi}")

    # INSERT nếu lần đầu nộp, UPDATE (ghi đè) nếu re-nộp — không giữ lịch sử nhiều lần thử.
    luu_bai_da_lam(lesson_id, du_lieu.bai_tap_id, du_lieu.cau_tra_loi, ket_qua)
    return {
        "khoa_hoc_id": khoa_hoc_id,
        "lesson_id": lesson_id,
        "bai_tap_id": du_lieu.bai_tap_id,
        "ket_qua_review": ket_qua,
    }


@app.get("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}/bai-da-lam")
def xem_bai_da_lam(khoa_hoc_id: int, lesson_id: int):
    _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)  # 404 nếu lesson trái khóa
    return {
        "khoa_hoc_id": khoa_hoc_id,
        "lesson_id": lesson_id,
        "danh_sach": lay_tat_ca_bai_da_lam(lesson_id),
    }


@app.delete("/khoa-hoc/{khoa_hoc_id}/lesson/{lesson_id}/bai-da-lam/{bai_tap_id}")
def xoa_bai_da_lam_1(khoa_hoc_id: int, lesson_id: int, bai_tap_id: int):
    _lay_lesson_thuoc_khoa(khoa_hoc_id, lesson_id)  # 404 nếu lesson trái khóa
    if lay_bai_da_lam(lesson_id, bai_tap_id) is None:
        raise HTTPException(status_code=409, detail="Chưa nộp bài này — không có gì để xóa")
    xoa_bai_da_lam(lesson_id, bai_tap_id)
    return {"khoa_hoc_id": khoa_hoc_id, "lesson_id": lesson_id, "bai_tap_id": bai_tap_id, "da_xoa": True}