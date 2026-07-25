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

if __name__ == "__main__":
    init_db()
    print("Đã tạo xong database + 4 bảng.")