import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import (
    init_db, tao_khoa_hoc, lay_khoa_hoc, cap_nhat_khung_6_phan,
    luu_hoi_dap_dang_do, luu_roadmap, lay_roadmap,
)
from khung_6_phan import phan_con_thieu, tao_cau_hoi, danh_gia_cau_tra_loi
from roadmap import sinh_roadmap

app = FastAPI(title="AI Learning Studio")


@app.on_event("startup")
def khoi_dong():
    init_db()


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