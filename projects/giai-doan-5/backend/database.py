import sqlite3
import os
from datetime import datetime
import json

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_learning_studio.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS khoa_hoc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chu_de TEXT NOT NULL,
            khung_6_phan TEXT,
            hoi_dap_dang_do TEXT,
            ngay_tao TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS chuong (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            khoa_hoc_id INTEGER NOT NULL,
            thu_tu INTEGER NOT NULL,
            ten_chuong TEXT NOT NULL,
            muc_tieu_ngan TEXT,
            FOREIGN KEY (khoa_hoc_id) REFERENCES khoa_hoc(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS lesson (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chuong_id INTEGER NOT NULL,
            thu_tu INTEGER NOT NULL,
            ten_lesson TEXT NOT NULL,
            muc_tieu_ngan TEXT,
            noi_dung TEXT,
            trang_thai TEXT NOT NULL DEFAULT 'chua_sinh',
            ghi_chu TEXT,
            FOREIGN KEY (chuong_id) REFERENCES chuong(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bai_tap_da_lam (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER NOT NULL,
            cau_tra_loi TEXT NOT NULL,
            ket_qua_review TEXT,
            thoi_gian_lam TEXT NOT NULL,
            FOREIGN KEY (lesson_id) REFERENCES lesson(id)
        )
    """)

    conn.commit()

    # --- Migration idempotent: thêm cột bai_tap_id cho DB cũ (Ticket 6).
    # CREATE TABLE IF NOT EXISTS không tạo lại schema mới, nên phải ALTER khi đủ cột thiếu.
    # Add COLUMN INTEGER (nullable) — không NOT NULL để an toàn cho DB cũ có data; enforce
    # bắt buộc ở tầng Python (endpoint validate bai_tap_id trước khi gọi DB). KHÔNG thêm
    # UNIQUE ở DB level (khó ALTER vào table có sẵn) — re-nộp ghi đè kiểm bằng SELECT trước.
    cols = [r[1] for r in cur.execute("PRAGMA table_info(bai_tap_da_lam)").fetchall()]
    if "bai_tap_id" not in cols:
        cur.execute("ALTER TABLE bai_tap_da_lam ADD COLUMN bai_tap_id INTEGER")
        conn.commit()

    conn.close()

def tao_khoa_hoc(chu_de: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO khoa_hoc (chu_de, khung_6_phan, hoi_dap_dang_do, ngay_tao) VALUES (?, ?, ?, ?)",
        (chu_de, json.dumps({}), json.dumps(None), datetime.now().isoformat()),
    )
    conn.commit()
    khoa_hoc_id = cur.lastrowid
    conn.close()
    return khoa_hoc_id


def luu_hoi_dap_dang_do(khoa_hoc_id: int, du_lieu) -> None:
    """du_lieu: {"phan": str, "cau_hoi_hien_tai": str, "lich_su": [...]}, hoặc None khi đã xong khung 6 phần."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE khoa_hoc SET hoi_dap_dang_do = ? WHERE id = ?",
        (json.dumps(du_lieu, ensure_ascii=False), khoa_hoc_id),
    )
    conn.commit()
    conn.close()


def lay_khoa_hoc(khoa_hoc_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM khoa_hoc WHERE id = ?", (khoa_hoc_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def luu_roadmap(khoa_hoc_id: int, chuong_list: list[dict]) -> None:
    """chuong_list: [{"ten_chuong": str, "muc_tieu_ngan": str, "lesson": [{"ten_lesson": str, "muc_tieu_ngan": str}, ...]}, ...]
    Đánh thu_tu tăng dần theo đúng thứ tự trong danh sách nhận được."""
    conn = get_connection()
    cur = conn.cursor()
    for i, chuong in enumerate(chuong_list, start=1):
        cur.execute(
            "INSERT INTO chuong (khoa_hoc_id, thu_tu, ten_chuong, muc_tieu_ngan) VALUES (?, ?, ?, ?)",
            (khoa_hoc_id, i, chuong["ten_chuong"], chuong.get("muc_tieu_ngan")),
        )
        chuong_id = cur.lastrowid
        for j, lesson in enumerate(chuong.get("lesson", []), start=1):
            cur.execute(
                "INSERT INTO lesson (chuong_id, thu_tu, ten_lesson, muc_tieu_ngan, trang_thai) "
                "VALUES (?, ?, ?, ?, 'chua_sinh')",
                (chuong_id, j, lesson["ten_lesson"], lesson.get("muc_tieu_ngan")),
            )
    conn.commit()
    conn.close()


def lay_roadmap(khoa_hoc_id: int) -> list[dict]:
    """Đọc lại roadmap đã lưu, kèm danh sách lesson lồng trong từng chương, đúng thứ tự thu_tu."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM chuong WHERE khoa_hoc_id = ? ORDER BY thu_tu", (khoa_hoc_id,))
    danh_sach_chuong = [dict(row) for row in cur.fetchall()]

    for chuong in danh_sach_chuong:
        cur.execute("SELECT * FROM lesson WHERE chuong_id = ? ORDER BY thu_tu", (chuong["id"],))
        chuong["lesson"] = [dict(row) for row in cur.fetchall()]

    conn.close()
    return danh_sach_chuong

def cap_nhat_khung_6_phan(khoa_hoc_id: int, khung: dict) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE khoa_hoc SET khung_6_phan = ? WHERE id = ?",
        (json.dumps(khung, ensure_ascii=False), khoa_hoc_id),
    )
    conn.commit()
    conn.close()


# --- Lesson: cần kèm thông tin chương chứa (JOIN) khi lấy ra, để endpoint
#  kiểm tra đúng lesson thuộc khóa nào + để AI có ngữ cảnh chương khi sinh nội dung.
#  Alias rõ từng cột vì lesson và chương có cột trùng tên (thu_tu, muc_tieu_ngan) —
#  không alias thì dict(row) chỉ giữ giá trị cột sau, dễ ghi nhầm.
def _lay_lesson_row(cur, lesson_id):
    cur.execute(
        "SELECT lesson.id, lesson.chuong_id, lesson.thu_tu, lesson.ten_lesson, "
        "lesson.muc_tieu_ngan, lesson.noi_dung, lesson.trang_thai, lesson.ghi_chu, "
        "chuong.khoa_hoc_id, chuong.thu_tu AS thu_tu_chuong, "
        "chuong.ten_chuong, chuong.muc_tieu_ngan AS muc_tieu_chuong "
        "FROM lesson JOIN chuong ON lesson.chuong_id = chuong.id "
        "WHERE lesson.id = ?",
        (lesson_id,),
    )
    return cur.fetchone()


def lay_lesson(lesson_id: int) -> dict | None:
    """Trả về lesson kèm thông tin chương chứa (khoa_hoc_id, ten_chuong, muc_tieu_chuong,
    thu_tu_chuong) — hoặc None nếu không tìm thấy. Endpoint dùng khoa_hoc_id để kiểm tra
    lesson thuộc đúng khóa trong URL tránh truy cập chéo giữa các khóa."""
    conn = get_connection()
    row = _lay_lesson_row(conn.cursor(), lesson_id)
    conn.close()
    return dict(row) if row else None


def lay_tat_ca_lesson_cua_khoa(khoa_hoc_id: int) -> list[dict]:
    """Danh sách toàn bộ lesson của 1 khóa, sắp đúng thứ tự học: chương tăng dần →
    lesson tăng dần trong chương. Nền để tính 'lesson ngay trước' và ngữ cảnh lesson
    trước cho AI khi sinh nội dung."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT lesson.id, lesson.thu_tu, lesson.ten_lesson, lesson.muc_tieu_ngan, "
        "lesson.noi_dung, lesson.trang_thai, "
        "chuong.thu_tu AS thu_tu_chuong, chuong.ten_chuong, chuong.muc_tieu_ngan AS muc_tieu_chuong "
        "FROM lesson JOIN chuong ON lesson.chuong_id = chuong.id "
        "WHERE chuong.khoa_hoc_id = ? "
        "ORDER BY chuong.thu_tu, lesson.thu_tu",
        (khoa_hoc_id,),
    )
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def lay_lesson_truoc(khoa_hoc_id: int, lesson_id: int) -> dict | None:
    """Lesson ngay liền trước lesson_id theo thứ tự học toàn khóa (chuong.thu_tu, lesson.thu_tu).
    Trả về lesson ngay trước — hoặc None nếu lesson_id là đầu tiên của khóa (luôn cho phép sinh).
    Dùng để guard 'chỉ sinh đúng lesson tới lượt': lesson trước phải đã da_hoc."""
    danh_sach = lay_tat_ca_lesson_cua_khoa(khoa_hoc_id)
    for i, lesson in enumerate(danh_sach):
        if lesson["id"] == lesson_id:
            return danh_sach[i - 1] if i > 0 else None
    return None  # lesson_id không thuộc khóa — người gọi đã check 404 trước


def luu_noi_dung_lesson(lesson_id: int, noi_dung: dict) -> None:
    """Lưu nội dung đã sinh (lý thuyết + bài tập) và đánh dấu da_sinh cùng lúc."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE lesson SET noi_dung = ?, trang_thai = 'da_sinh' WHERE id = ?",
        (json.dumps(noi_dung, ensure_ascii=False), lesson_id),
    )
    conn.commit()
    conn.close()


def danh_dau_hoan_thanh(lesson_id: int) -> None:
    """Đánh dấu 1 lesson đã học xong → mở khóa sinh lesson kế tiếp.
    Quy tắc 'chỉ đánh dấu lesson đã sinh' chặn ở tầng endpoint, không ở đây."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE lesson SET trang_thai = 'da_hoc' WHERE id = ?", (lesson_id,))
    conn.commit()
    conn.close()


def xoa_noi_dung_lesson(lesson_id: int) -> None:
    """Xóa nội dung lesson về chua_sinh để re-sinh, xóa sạch bài tập đã làm trong lesson đó.
    Chỉ nên gọi sau khi hỏi xác nhận (ticket frontend)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE lesson SET noi_dung = NULL, trang_thai = 'chua_sinh' WHERE id = ?",
        (lesson_id,),
    )
    cur.execute("DELETE FROM bai_tap_da_lam WHERE lesson_id = ?", (lesson_id,))
    conn.commit()
    conn.close()


def lay_bai_da_lam(lesson_id: int, bai_tap_id: int) -> dict | None:
    """Trả về 1 bài đã làm (theo couple lesson_id + bai_tap_id) — hoặc None nếu chưa nộp.
    Dùng để quyết định lưu mới (INSERT) hay ghi đè (UPDATE) khi re-nộp."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, lesson_id, bai_tap_id, cau_tra_loi, ket_qua_review, thoi_gian_lam "
        "FROM bai_tap_da_lam WHERE lesson_id = ? AND bai_tap_id = ?",
        (lesson_id, bai_tap_id),
    )
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def luu_bai_da_lam(lesson_id: int, bai_tap_id: int, cau_tra_loi: str, ket_qua_review: dict) -> None:
    """INSERT nếu chưa nộp bài này, UPDATE (ghi đè) nếu đã nộp — re-nộp lưu phiên bản mới nhất.
    ket_qua_review lưu dạng JSON string. Không giữ lịch sử 'đã thử N lần' (MVP 1 người học)."""
    noi_dung_json = json.dumps(ket_qua_review, ensure_ascii=False)
    thoi_gian = datetime.now().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    da_co = lay_bai_da_lam(lesson_id, bai_tap_id)
    if da_co is None:
        cur.execute(
            "INSERT INTO bai_tap_da_lam (lesson_id, bai_tap_id, cau_tra_loi, ket_qua_review, thoi_gian_lam) "
            "VALUES (?, ?, ?, ?, ?)",
            (lesson_id, bai_tap_id, cau_tra_loi, noi_dung_json, thoi_gian),
        )
    else:
        cur.execute(
            "UPDATE bai_tap_da_lam SET cau_tra_loi = ?, ket_qua_review = ?, thoi_gian_lam = ? "
            "WHERE lesson_id = ? AND bai_tap_id = ?",
            (cau_tra_loi, noi_dung_json, thoi_gian, lesson_id, bai_tap_id),
        )
    conn.commit()
    conn.close()


def lay_tat_ca_bai_da_lam(lesson_id: int) -> list[dict]:
    """Danh sách bài đã nộp trong 1 lesson, sắp theo bai_tap_id, kèm ket_qua_review parse ra dict."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, lesson_id, bai_tap_id, cau_tra_loi, ket_qua_review, thoi_gian_lam "
        "FROM bai_tap_da_lam WHERE lesson_id = ? ORDER BY bai_tap_id",
        (lesson_id,),
    )
    rows = []
    for row in cur.fetchall():
        bai = dict(row)
        bai["ket_qua_review"] = json.loads(bai["ket_qua_review"]) if bai["ket_qua_review"] else None
        rows.append(bai)
    conn.close()
    return rows


def xoa_bai_da_lam(lesson_id: int, bai_tap_id: int) -> None:
    """Xóa 1 bài đã nộp để người học re-làm từ đầu. Endpoint nên hỏi xác nhận (frontend Ticket 7)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM bai_tap_da_lam WHERE lesson_id = ? AND bai_tap_id = ?",
        (lesson_id, bai_tap_id),
    )
    conn.commit()
    conn.close()


def da_co_roadmap(khoa_hoc_id: int) -> bool:
    """Kiểm tra khóa đã sinh roadmap chưa (đã có ít nhất 1 chương).
    Dùng để guard idempotent cho /sinh-roadmap — tránh chèn chồng khi gọi lại."""
    conn = get_connection()
    cur = conn.cursor()
    so_chuong = cur.execute(
        "SELECT COUNT(*) FROM chuong WHERE khoa_hoc_id = ?", (khoa_hoc_id,)
    ).fetchone()[0]
    conn.close()
    return so_chuong > 0


if __name__ == "__main__":
    init_db()
    print("Đã tạo xong database + 4 bảng.")