# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

AI Learning Studio — a Vietnamese-language FastAPI backend that turns a topic into a personalized course through a structured, AI-driven pipeline. This directory is the backend; it lives inside a larger monorepo (`ai-builder-os`) as `projects/giai-doan-5/backend`. Sibling `projects/.../sam/backend` is a separate sub-project, not a frontend for this one.

Everything — code, comments, identifiers, LLM prompts, HTTP paths, DB columns — is in (romanized, unaccented) Vietnamese, e.g. `khoa_hoc` (course), `chu_de` (topic), `khung_6_phan` (6-part framework), `hoi_dap_dang_do` (Q&A in progress). Match this convention when editing; do not introduce English identifiers.

## Commands

```bash
pip install -r requirements.txt   # fastapi, uvicorn, python-dotenv, google-genai>=2.3.0
uvicorn main:app --reload          # dev server. DB auto-initializes on startup via @app.on_event("startup")
python database.py                 # create the 4 tables without starting the server
python llm_client.py               # smoke-test the Gemini client / fallback chain in isolation
```

There is no lint config and no test suite. `.claude/settings.local.json` pre-allows `pytest`, but no tests have been written yet — don't claim the suite is green. The DB file `ai_learning_studio.db` is a runtime artifact, created on first startup.

`.env` (not git-tracked) must define `GEMINI_API_KEY_1` and/or `GEMINI_API_KEY_2`; `llm_client.py` raises at import time if neither is set.

## Pipeline / architecture

The product is a multi-stage state machine per course (`khoa_hoc` row). Open endpoints in `main.py` follow that order:

1. **`POST /khoa-hoc`** → create a course, ask the first of 6 framework questions.
2. **6-part framework collection** via `GET /khoa-hoc/{id}/cau-hoi-hien-tai` + `POST /khoa-hoc/{id}/tra-loi` (repeat until all 6 parts are filled).
3. **`POST /khoa-hoc/{id}/sinh-roadmap`** → generate chapters + lessons (only allowed once all 6 parts exist). **Idempotent guard:** 409 if the course already has a roadmap (`da_co_roadmap`) — calling twice would otherwise INSERT a second, overlapping set of chapters.
4. **`GET /khoa-hoc/{id}/roadmap`** → read it back.
5. **Per-lesson content generation** (only when the learner reaches each lesson, not up-front) via 4 endpoints under `/khoa-hoc/{id}/lesson/{lesson_id}`: `GET` (read) / `POST /sinh-noi-dung` (generate) / `PATCH /danh-dau-hoan-thanh` (mark done, unlocks next) / `DELETE /noi-dung` (clear, to re-generate).
6. **Exercise submission + AI review** ("AI đồng hành chấm bài") via 3 endpoints under `/khoa-hoc/{id}/lesson/{lesson_id}`: `POST /nop-bai` (submit `{bai_tap_id, cau_tra_loi}` → AI reviews → stores `ket_qua_review`) / `GET /bai-da-lam` (list submitted + reviews) / `DELETE /bai-da-lam/{bai_tap_id}` (clear one, to re-do). Submitting is allowed on both `da_sinh` and `da_hoc` (reviewing/re-doing is part of learning); only `chua_sinh` is blocked (409). `bai_tap_id` is validated against `lesson.noi_dung.bai_tap` before calling AI (400 if not found). Re-submitting the same exercise **overwrites** the row (no attempt history kept — MVP).

The framework is the fixed list in `khung_6_phan.TEN_PHAN`: `role, task, context, constraints, success_criteria, exit_criteria`. **State lives in two JSON columns on `khoa_hoc`**: `khung_6_phan` (accumulated part answers) and `hoi_dap_dang_do` (the current Q&A turn, or `null` meaning the framework is complete). `main.py` treats a `null` `hoi_dap_dang_do` as the "framework done" signal — read that column first in any handler before interpreting the rest.

### Lesson state machine (`lesson.trang_thai`)
Three values, enforced by Python guards in `main.py` (the schema column is plain TEXT, no migration was needed to add `da_hoc`):
- `chua_sinh` (default from roadmap generation) → **`POST /sinh-noi-dung`** → `da_sinh` (has theory + exercises).
- `da_sinh` → **`PATCH /danh-dau-hoan-thanh`** → `da_hoc` (unlocks the immediately-following lesson).
- **`DELETE /noi-dung`** resets either `da_sinh` or `da_hoc` back to `chua_sinh` (also clears `bai_tap_da_lam`).

**Guards (`main.py` `sinh_noi_dung`, all enforced before calling AI):**
- **404** if `lesson_id` doesn't exist or doesn't belong to the `khoa_hoc_id` in the URL (`_lay_lesson_thuoc_khoa` JOINs `lesson→chuong` to check `chuong.khoa_hoc_id`).
- **409 if `trang_thai in ('da_sinh', 'da_hoc')`** — already has content; re-generating requires `DELETE` first. (Both states "have content" — only checking `da_sinh` would let `da_hoc` through and overwrite completed work.)
- **403 "chưa tới lượt" if the immediately-preceding lesson is not `da_hoc`** (`lay_lesson_truoc`). This is the core business rule *"only generate the lesson whose turn it is"* — enforced by Python, **not** delegated to the AI. The first lesson of a course has no predecessor and is always allowed.
- **502** if `sinh_noi_dung_lesson` exhausts its JSON retries. Note `luu_noi_dung_lesson` is called *after* the try/except, so a generation failure raises 502 *without* writing partial content to the DB.

### Key cross-file design decisions (read together, not in isolation)

- **LLM fallback chain** (`llm_client.py`): `_PHUONG_AN` is the cross-product of API keys × model names (`gemini-3.6-flash`, `gemini-3.5-flash`, `gemini-3-flash-preview`), tried in order. `goi_ai()` advances to the next candidate **only** on rate-limit/quota errors; any other error (bad key, code bug) **raises immediately** rather than silently burning through all candidates. Rate-limit detection is deliberately done by `.code` / message-string match, **not** by importing the library's internal exception classes (those private module paths change between releases). The decision is documented in `_nen_chuyen_phuong_an`'s docstring — preserve it.

- **Accumulated history prevents "AI forgets"** (`main.py` `tra_loi_khung_6_phan`, ~line 69): each evaluation rebuilds `lich_su` as `(previous history) + (the turn just answered)`, then passes the whole history to `danh_gia_cau_tra_loi`. This is the explicit fix for the AI dropping earlier answers — keep passing cumulative history, not just the latest turn.

- **Flat-JSON-then-group-by-Python for the roadmap** (`roadmap.py`): the AI returns a **flat** list of rows (`{ten_chuong, muc_tieu_chuong, ten_lesson, muc_tieu_lesson}`), and `_gom_nhom_theo_chuong()` groups them into nested chapter→lesson, ordered by first appearance of each chapter name. The rationale (in the module docstring) is that nested JSON makes the AI emit malformed structure on long lists — keep AI output flat and let Python own the tree shape. `sinh_roadmap` also retries up to `SO_LAN_THU_LAI = 2` times on broken JSON before surfacing the error (which `main.py` maps to HTTP 502).

- **Roadmap content is deferred (now implemented for one lesson at a time)**: `luu_roadmap` inserts `lesson` rows with `trang_thai='chua_sinh'` and **only** names + short goals. Lesson *bodies* (theory + exercises) are generated **on demand** by `noi_dung_lesson.sinh_noi_dung_lesson` when the learner reaches each lesson — driven by the 4 `/lesson/{id}` endpoints above. The content is stored as a JSON string in `lesson.noi_dung`: `{"ly_thuyet": "<markdown>", "bai_tap": [{"id": 1, "de_bai": "...", "goi_y": "..."}, ...]}`. Exercise `id`s are stable so the (still-unwritten) Ticket 6 review endpoint can reference each exercise. `bai_tap_da_lam` (done-exercises) remains a forward-looking table with no endpoints — that is Ticket 6, intentional in-progress work, not missing code to retrofit blindly.

- **Tolerant JSON parsing** (`tien_ich_ai.phan_tich_json`): the only way AI output is parsed — strips markdown fences and regex-extracts `{...}` before giving up. Any new AI-output handling should route through it rather than `json.loads` directly.

## Module dependency flow
`main` → {`database`, `khung_6_phan`, `roadmap`, `noi_dung_lesson`, `review_bai_tap`}; `khung_6_phan`, `roadmap`, `noi_dung_lesson`, `review_bai_tap` → {`llm_client`, `tien_ich_ai`}; `llm_client` → `google.genai` + `.env`. All LLM access funnels through the single `goi_ai()` function; all AI-output parsing funnels through the single `phan_tich_json()` function. Add new AI features by extending `khung_6_phan`/`roadmap`/`noi_dung_lesson`/`review_bai_tap`-style modules that reuse these two, not by wiring `genai` directly.

## DB schema (`database.py`)
Four tables with `PRAGMA foreign_keys = ON` and `sqlite3.Row` factory on every connection: `khoa_hoc` (1 row per course), `chuong` → `khoa_hoc`, `lesson` → `chuong`, `bai_tap_da_lam` → `lesson`. `bai_tap_da_lam` stores each submitted answer with its `bai_tap_id` (matching an `id` in `lesson.noi_dung.bai_tap`), `cau_tra_loi`, and `ket_qua_review` (JSON `{dung_sai, nhan_xet, goi_y_chinh_sua}`). `bai_tap_id` was added by an **idempotent migration** in `init_db` (`PRAGMA table_info` check → `ALTER TABLE ADD COLUMN`) — `CREATE TABLE IF NOT EXISTS` alone won't add columns to an existing DB. There is no DB-level UNIQUE on `(lesson_id, bai_tap_id)`; "one row per exercise" is enforced in Python (`luu_bai_da_lam` does INSERT-or-UPDATE via a SELECT first). Roadmap rows preserve their authored order via `thu_tu` columns, read back with `ORDER BY thu_tu`. Every function opens and closes its own connection (no pooling).

### Error contract in `main.py`
404 = course/lesson not found (or lesson doesn't belong to the course in the URL); 400 = framework incomplete when roadmap requested (`phan_con_thieu(khung) is not None`), **or** `bai_tap_id` not found in `lesson.noi_dung.bai_tap`; 403 = "chưa tới lượt" (preceding lesson not `da_hoc`); 409 = idempotent conflict (roadmap already exists / lesson already has content / marking-done on an ungenerated lesson / deleting nothing / submitting on a `chua_sinh` lesson); 502 = AI returned a format that survived retries.
