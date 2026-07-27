# Nhật ký tiến độ

> Cập nhật cuối mỗi buổi học. AI đọc file này để biết đang ở đâu — không cần đọc lại lịch sử chat.

## Trạng thái hiện tại

- **Giai đoạn:** Giai đoạn 5 — Buổi C (Xây dựng) đang tiến hành
- **Đã xong:** Buổi A (Ý tưởng + Spec), Buổi B (Thiết kế), Ticket 3 (khung 6 phần), Ticket 4 (sinh roadmap), Ticket 5 (sinh nội dung 1 lesson tới lượt), Ticket 6 (review bài tập làm — AI chấm bài)
- **Đang làm:** Nothing — Ticket 6 vừa chốt, chờ khởi động **Ticket 7** (frontend UI HTML/CSS/JS gọi backend) buổi tới
- **Lưu ý:** đã đổi nhà cung cấp LLM từ NVIDIA → **Gemini** (đính chính note Buổi B nói NVIDIA)

## Lịch sử

### Buổi 1 — Biến & kiểu dữ liệu
- Đã hoàn thành: học biến/kiểu dữ liệu cơ bản (int, float, str, bool), làm bài "Hóa đơn cà phê" theo đủ quy trình 6 bước
- Tự phát hiện và sửa 1 bug thật (biến format tính sai thời điểm — không tự cập nhật khi giá trị gốc đổi sau đó), giải quyết bằng cách tự vận dụng hàm dù chưa học chính thức
- Việc tiếp theo: buổi 2 — xử lý lỗi cơ bản (try/except)

### Buổi 2 — Xử lý lỗi cơ bản (try/except)
- Đã hoàn thành: học try/except, áp dụng vào hoa_don.py để không crash khi nhập sai dữ liệu
- Làm đúng ngay từ lần đầu: chỉ bọc try quanh đúng phần rủi ro (input), không bọc luôn phần tính toán/in kết quả
- Việc tiếp theo: buổi 3 — hàm (function)

### Buổi 3 — Hàm (function)
- Đã hoàn thành: học hàm (def, tham số, return, biến cục bộ), tách hoa_don.py thành 4 hàm rõ trách nhiệm (nhap_du_lieu, tinh_tong_tien, in_ket_qua, dinh_dang_tien)
- Tự phát hiện được vì sao thứ tự định nghĩa hàm trong file không quan trọng
- Tự sửa được dead code (dòng return thừa không bao giờ chạy tới) sau khi được chỉ ra
- Việc tiếp theo: buổi 4 — Git/GitHub cơ bản

### Buổi 4 — Branch, Pull Request, đọc diff (hoàn thành Giai đoạn 1)
- Đã hoàn thành: học branch/PR/diff, thêm tính năng loại đồ uống qua nhánh riêng + merge PR
- Phát hiện lỗi quy trình thật: quên commit+push buổi 3 trước khi tạo nhánh mới, khiến buổi 3 và 4 bị dồn chung 1 commit
- Thói quen mới thêm: chạy git status + git log --oneline -3 trước khi tạo branch mới
- Việc tiếp theo: Giai đoạn 2 — spec-driven

### Giai đoạn 2 (lần 1) — Spec-driven: Trình theo dõi ứng tuyển việc làm
- Đã hoàn thành: viết spec đầy đủ 5 phần qua 3 vòng chỉnh sửa, AI đề xuất kế hoạch code từng bước, review diff từng hàm trước khi ghép
- Xây xong: doc_du_lieu/ghi_du_lieu (CSV, đường dẫn tuyệt đối), hien_thi_danh_sach, them_moi (validate từng ô độc lập), xoa_dong (validate STT), menu
- Phát hiện & tự sửa bug thật: đường dẫn tương đối khiến CSV bị tạo sai thư mục khi chạy script từ nơi khác
- Nhận xét quan trọng: cả giai đoạn làm liền 1 buổi chat dài, không kịp ngấm — quyết định làm lại chậm hơn với CLI tool khác

### Giai đoạn 2 (làm lại) — Buổi A: Spec cho "Quản lý task/to-do có deadline"
- Đã hoàn thành: viết spec đầy đủ 5 phần qua 2 vòng chỉnh sửa (phát hiện thiếu chức năng cập nhật trạng thái, mâu thuẫn giữa "hỏi lúc thêm" và "giá trị mặc định")
- Việc tiếp theo: Buổi B — Thiết kế

### Giai đoạn 2 (làm lại) — Buổi B: Thiết kế cho task/to-do
- Đã hoàn thành: thiết kế 7 hàm dạng bảng (nhận vào/trả về), xác định luồng chạy
- Tự phát hiện lỗ hổng thiết kế thật: nếu sắp xếp riêng ở 2 chỗ (lưu file và hiển thị) mà không đồng bộ, STT hiển thị có thể lệch với STT dùng để xóa/cập nhật
- Giải quyết bằng nguyên tắc: các hàm cần STT luôn gọi hien_thi trước để dùng chung đúng 1 bản đã sắp xếp
- Việc tiếp theo: Buổi C — Xây dựng

### Giai đoạn 2 (làm lại) — Buổi C: Xây dựng "Quản lý task/to-do có deadline" (hoàn thành Giai đoạn 2)
- Đã hoàn thành: code đủ 7 hàm theo đúng thiết kế đã chốt
- Học sâu về sorted(key=...): hàm truyền như giá trị, tuple so sánh kiểu từ điển, vì sao phải ép kiểu datetime trước khi so ngày
- Tự phát hiện 2 vấn đề thật: (1) lỗi trong đoạn code test khiến mất dữ liệu cũ, (2) lỗ hổng nghiệp vụ trong spec — hạn deadline có thể là ngày trong quá khứ so với ngày thêm việc (rút kinh nghiệm cho spec lần sau)
- Nguyên tắc "gọi hien_thi trước khi xóa/cập nhật để đồng bộ STT" đã được kiểm chứng đúng qua test thực tế
- Việc tiếp theo: Giai đoạn 3 — LLM API & tích hợp tool

### Giai đoạn 3 — Buổi 1: Gọi LLM API + Token/Context window
- Đã hoàn thành: setup OpenRouter (API key, .env, .gitignore), gọi API thành công qua thư viện openai với base_url tùy chỉnh
- Gặp lỗi thật: model cụ thể (llama-3.3-70b-instruct:free) bị gỡ khỏi danh sách miễn phí ngay khi test — chuyển sang dùng "openrouter/free" (auto-router) để tránh phụ thuộc vào 1 tên model cụ thể dễ đổi
- Tự đo và tính toán tỷ lệ token/từ cho tiếng Việt (~2.2 token/từ) qua thực nghiệm, ước lượng ban đầu bị lệch xa (đoán "vài chục ngàn" trong khi thực tế ~1500) nhưng tự sửa đúng khi tính có căn cứ
- Phát hiện: model tự suy luận ý định từ nội dung (dán bài thơ → tự phân tích chi tiết dù không yêu cầu), tốn nhiều token hơn hẳn — liên hệ tới Prompt Engineering buổi sau
- Việc tiếp theo: Giai đoạn 3, Buổi 2 — Prompt engineering có hệ thống

### Giai đoạn 3 — Buổi 2: Prompt engineering có hệ thống
- Đã hoàn thành: học system prompt, few-shot, structured output (JSON), xây hàm trích xuất công việc từ câu tiếng Việt tự nhiên qua LLM
- Tự phát hiện bug thật: model tính sai phép cộng ngày tháng ("tuần sau" ra ngày vẫn thuộc tuần này) dù system prompt đã cho đúng ngày hôm nay — 1/2 câu test đúng, 1/2 sai
- Bài học quan trọng: LLM suy luận bằng ngôn ngữ, không đảm bảo tính toán chính xác (ngày tháng, số học) dù có đủ dữ kiện đúng — cần tự kiểm chứng bằng code, không tin tuyệt đối
- Việc tiếp theo: Giai đoạn 3, Buổi 3 — Function calling / tool use cơ bản

### Giai đoạn 3 — Buổi 3: Function calling / tool use (hoàn thành Giai đoạn 3)
- Đã hoàn thành: học function calling (khai báo tools, model yêu cầu gọi hàm, Python thực thi, gửi kết quả gọi lại lần 2), áp dụng để sửa đúng lỗi tính ngày sai đã phát hiện ở Buổi 2
- Xác nhận qua test: model gọi đúng tool khi cần (câu hỏi về ngày), sẽ trả lời thẳng qua nhánh else khi không liên quan (tự trả lời đúng, không cần chạy thử thêm)
- Hiểu rõ luồng 4 bước: gửi câu hỏi + tools → model yêu cầu gọi hàm (không tự chạy) → Python thực thi hàm thật → gửi kết quả + tool_call_id khớp đúng → gọi lại API lần 2 để model diễn đạt câu trả lời cuối
- Việc tiếp theo: Giai đoạn 4 — Dự án lớn: Ý tưởng → MVP → Ra mắt (AI Hub tích hợp nhiều model)

### Giai đoạn 3 — Buổi 3 (mở rộng): Tự kiểm chứng function calling qua nhiều case khó
- Sau khi hoàn thành function calling cơ bản, tự test thêm nhiều câu hỏi mơ hồ/không dấu, phát hiện 2 lớp lỗi mới ngoài dự kiến ban đầu
- Lỗi 1 (đã sửa): model "bịa" lại kết quả cuối cùng khác với kết quả thật tool trả về (vd tool trả 20/08 nhưng model nói 1/8) — sửa bằng cách thêm dòng in "Kết quả thật từ hàm" để luôn đối chiếu được, và thêm vòng lặp xử lý nhiều lượt gọi tool (sửa luôn bug in ra None khi model cần gọi tool nhiều lần)
- Lỗi 2 (đã sửa): hàm tinh_ngay ban đầu không tính thứ trong tuần, khiến model phải tự đoán (sai) hoặc từ chối trả lời — sửa bằng cách để Python tính luôn thứ bằng datetime.weekday(), không để model tự suy luận
- Lỗi 3 (chưa sửa, ghi nhận làm bài học): tool tinh_ngay chỉ nhận tham số "số ngày" — khi câu hỏi nói bằng "tháng" (vd "20 tháng nữa"), model phải tự quy đổi tháng→ngày và làm sai (dùng số cố định 31 cho mọi trường hợp). Phát hiện sâu hơn: quy đổi tháng→ngày về bản chất không chính xác vì độ dài tháng khác nhau — đây là lỗi thiết kế tool (chọn sai loại tham số), không phải lỗi model tính dở
- Quyết định: không mở rộng thêm tool cho "theo tháng" ở bài mini này, theo đúng nguyên tắc không thêm cấu trúc khi chưa cần — để dành cho dự án AI Hub ở Giai đoạn 4
- Việc tiếp theo: Giai đoạn 4 — Dự án lớn: AI Hub tích hợp nhiều model

### Chốt kế hoạch trước Giai đoạn 4: Nâng tầm dự án AI Hub
- Người học chia sẻ: dự án AI Hub (Giai đoạn 5, trước đây gọi Giai đoạn 4) là ý tưởng ấp ủ lâu, muốn làm nghiêm túc, bài bản, có thể mở rộng và đưa ra cộng đồng người dùng, tương lai xa hơn là mobile app
- Đã chốt kiến trúc: web app giao diện tùy chỉnh đẹp (không dùng Streamlit/Gradio vì rập khuôn), mỗi người dùng tự nhập API key riêng (BYOK) thay vì dùng chung 1 key
- Phát hiện khoảng cách kỹ năng: roadmap từ đầu tới giờ chỉ có Python CLI, chưa có frontend/backend web — quyết định chèn thêm Giai đoạn 4 mới (nền tảng Web: HTML/CSS/JS, Flask/FastAPI, kết nối frontend-backend) trước khi vào dự án AI Hub (dời thành Giai đoạn 5)
- Người học từng học qua Frontend/Backend cơ bản trước đây nhưng quên gần hết, tương tự tình trạng với Python lúc đầu khóa học
- Việc tiếp theo: Giai đoạn 4, Buổi 1 — HTML/CSS cơ bản

### Giai đoạn 4 — Buổi 1: HTML/CSS cơ bản (ôn lại)
- Đã hoàn thành: ôn HTML/CSS cơ bản (thẻ, class, flexbox), làm trang profile card tĩnh qua 3 vòng chỉnh sửa
- Tự phát hiện qua nhắc nhở: text-align: center (căn chữ) khác với margin: auto (căn cả khối)
- Học lại: justify-content/align-items chỉ có tác dụng trên flex container, đặt nhầm trên phần tử con vô tác dụng (liên hệ bài học "dead code" ở Python)
- Việc tiếp theo: Giai đoạn 4, Buổi 2 — JavaScript cơ bản

### Giai đoạn 4 — Buổi 2: JavaScript cơ bản (ôn lại)
- Đã hoàn thành: ôn JS cơ bản (let/const, arrow function, DOM API, addEventListener), thêm nút "Thêm kỹ năng" động vào trang profile card
- Tự áp dụng đúng nguyên tắc "truyền hàm như giá trị" đã học ở Python sang JS
- Học quy ước đặt tên camelCase của JS (khác snake_case của Python)
- Việc tiếp theo: Giai đoạn 4, Buổi 3 — Backend API với Flask/FastAPI

### Giai đoạn 4 — Buổi 3: Backend API với FastAPI (hoàn thành Giai đoạn 4)
- Đã hoàn thành: xây API POST /trich-xuat, tái sử dụng thành công logic trich_xuat() từ Giai đoạn 3 vào kiến trúc backend mới
- Tự phát hiện lỗi thiết kế route: dùng GET + tham số URL thay vì POST + body — đã sửa đúng
- Học Pydantic model để validate tự động dữ liệu đầu vào
- Sửa xử lý lỗi: từ "return None" âm thầm sang "raise HTTPException" đúng chuẩn (HTTP 500 kèm thông báo rõ ràng)
- Việc tiếp theo: Giai đoạn 5 — Dự án lớn: AI Hub (web app hướng cộng đồng người dùng)

### Giai đoạn 5 — Đổi ý tưởng dự án: AI Learning Studio
* **Bối cảnh:** Người học quyết định không làm AI Hub nữa, chuyển sang ý tưởng khác: Web app tự tạo khóa học bằng AI + AI đồng hành xuyên suốt quá trình học *(kết hợp AI + Duolingo + Notion)*.
* **Việc tiếp theo:** Viết Ý tưởng + Spec cho dự án mới.

---

### Giai đoạn 5 — Buổi A: Ý tưởng + Spec cho AI Learning Studio

* **Đã hoàn thành:**
  * **Chốt Ý tưởng:** Người dùng nhập chủ đề $\rightarrow$ AI hỏi đủ khung 6 phần (`Role` / `Task` / `Context` / `Constraints` / `Success Criteria` / `Exit Criteria`) $\rightarrow$ sinh roadmap tổng quan $\rightarrow$ sinh nội dung từng lesson khi học tới đó, đúng trình tự $\rightarrow$ người học sửa/tổ chức lại được nội dung, có ghi chú riêng $\rightarrow$ AI đồng hành, nhớ giữa các lần mở app.
  * Viết xong **Spec đầy đủ 5 phần** (*Mục tiêu, Input/Output, Quy tắc nghiệp vụ, Trường hợp biên & lỗi, Tiêu chí hoàn thành*), chốt qua nhiều vòng chỉnh sửa.
* **Quyết định nghiệp vụ quan trọng:**
  1. Chỉ sinh nội dung lesson đúng trình tự (không sinh trước lesson chưa tới lượt).
  2. Sinh lỗi giữa chừng thì bỏ hết làm lại, không giữ phần dở.
  3. Xóa lesson đã có nội dung luôn hỏi xác nhận.
* **Việc tiếp theo:** Buổi B — Thiết kế.

---

### Giai đoạn 5 — Buổi B: Thiết kế cho AI Learning Studio

* **Đã hoàn thành thiết kế 4 phần:**
  1. **Kiến trúc tổng quan 3 tầng:** `Frontend` (HTML/CSS/JS) $\rightarrow$ `Backend` (FastAPI) $\rightarrow$ `SQLite` + `LLM API`.
  2. **Thiết kế dữ liệu:** 4 bảng `khoa_hoc` / `chuong` / `lesson` / `bai_tap_da_lam` (quan hệ 1-nhiều).
  3. **Danh sách API endpoint:** Khớp từng quy tắc nghiệp vụ trong spec.
  4. **Prompt design cho 3 lời gọi AI:** Sinh roadmap, sinh nội dung lesson, review bài làm.
* **Quyết định thiết kế:**
  * Đánh lại số thứ tự (`thu_tu`) toàn bộ lesson phía sau khi chèn lesson mới vào giữa (thay vì số thập phân).
  * Tách bảng riêng lưu lịch sử làm bài tập.
  * **Đổi nhà cung cấp gọi LLM:** Từ OpenRouter sang **NVIDIA API** (model `z-ai/glm-5.2`), giữ không streaming cho MVP để giữ đơn giản.
* **Nguyên tắc quan trọng chốt lại:** Rule nghiệp vụ *"chỉ sinh đúng lượt"* phải chặn bằng code Python trước khi gọi AI, không giao cho AI tự tuân thủ.
* **Việc tiếp theo:** Giai đoạn 5, Buổi C — Xây dựng AI Learning Studio.
---

### Giai đoạn 5 — Buổi C: Xây dựng AI Learning Studio (đang tiến hành)

* **Thiết kế chia thành ticket** (mỗi ticket = 1 lời gọi AI / 1 cụm endpoint):
  * Ticket 3 — thu thập **khung 6 phần** (hỏi–đáp nhiều lượt, đánh giá đủ/thiếu)
  * Ticket 4 — sinh **roadmap tổng quan** (chương → lesson, chỉ tên + mục tiêu ngắn)
  * Ticket 5 — sinh **nội dung chi tiết 1 lesson** (lý thuyết + bài tập) khi người học mở tới lượt ← *đang làm*
  * Ticket 6 — review bài tập làm
  * Ticket 7 — frontend (UI HTML/CSS/JS gọi backend)
* **Ticket 3 — xong.** Triển khai `khung_6_phan.py` + endpoint `POST /khoa-hoc`, `/khoa-hoc/{id}/tra-loi`, `GET /khoa-hoc/{id}/cau-hoi-hien-tai`. Sửa được bug thật "AI quên câu trả lời cũ" bằng cách cộng dồn `lich_su` gửi lại mỗi lượt.
* **Ticket 4 — xong.** Triển khai `roadmap.py` + endpoint `POST/GET /khoa-hoc/{id}/sinh-roadmap`. Bài học thiết kế quan trọng: yêu cầu AI trả **danh sách phẳng**, Python tự gom nhóm theo chương — không giao AI sinh cấu trúc lồng (dễ sai khi dài). DB thực tế: đã sinh được 8 chương / 17 lesson qua test.
* **Đổi nhà cung cấp LLM (đính chính note Buổi B):** Thiết kế Buổi B ghi dùng NVIDIA API (`z-ai/glm-5.2`), nhưng lúc thử gặp vấn đề nên chuyển sang **Gemini** (`gemini-3.6-flash`), 2 API key quay vòng fallback khi rate-limit. `llm_client.py` hiện gọi qua `google-genai` SDK.
* **Bug/thực tế rút ra trong lúc build** (ghi chi tiết vào `knowledge.md`):
  * Phân biệt loại lỗi khi fallback: rate-limit mới thử key/model khác, lỗi khác phải báo ngay
  * Không dựa vào import class lỗi nội bộ của thư viện (đổi giữa các bản)
  * Parse JSON thủ công khỏi output AI (rào markdown ` ```json `, chữ thừa) bằng regex trước khi coi là lỗi thật
* **Việc tiếp theo:** **Ticket 5** — sinh nội dung chi tiết cho 1 lesson (lý thuyết + bài tập) khi người học mở lesson đầu tiên. Đây là phần lõi nhất của sản phẩm. **Ràng buộc quan trọng** phải nhớ: chỉ sinh đúng lesson tới lượt, chặn bằng code Python trước khi gọi AI (không giao AI tự tuân thủ) — đúng nguyên tắc đã chốt ở Buổi B.

### Giai đoạn 5 — Buổi C: Ticket 5 (sinh nội dung 1 lesson tới lượt) — xong
* **Đã xong Ticket 5** — phần lõi nhất của sản phẩm: sinh lý thuyết + bài tập cho **ĐÚNG 1 lesson khi người học mở tới lượt** (không sinh trước).
  * Triển khai `noi_dung_lesson.py` (module mới, song song `roadmap.py`): gọi `goi_ai` → `phan_tich_json` → tự retry `SO_LAN_THU_LAI = 2` nếu JSON hỏng. Lỗi giữa chừng → `raise`, **không ghi nội dung dở** vào DB.
  * Mở rộng trạng thái `lesson.trang_thai` từ 2 → 3 trị: `chua_sinh` → `da_sinh` → `da_hoc` (TEXT, không migration).
  * Cấu trúc nội dung: JSON `{ly_thuyet (markdown), bai_tap: [{id, de_bai, goi_y}, ...]}`. Bài tập có `id` cố định để Ticket 6 (review bài làm) tham chiếu đúng từng bài khi chấm.
  * 4 endpoint mới trong `main.py`: `GET /lesson/{id}` (xem), `POST .../sinh-noi-dung` (sinh), `PATCH .../danh-dau-hoan-thanh` (mở khóa lesson kế), `DELETE .../noi-dung` (re-sinh). AI sinh ra nội dung đúng cấu trúc, cá nhân hóa theo `khung_6_phan` + nối tiếp các lesson trước (không dạy lặp).
* **2 chốt thiết kế đã quyết cùng AI:**
  * Guard "tới lượt" chặn **theo tiến độ học (chặt hơn)**: chỉ sinh được khi lesson ngay liền trước đã `da_hoc`; lesson đầu tiên của khóa → luôn cho phép. Quy nạp: L₁ `da_hoc` → mới sinh L₂ → L₂ `da_hoc` → mới sinh L₃.
  * Nội dung lưu JSON (lý thuyết + ds bài tập có id), không tách bảng riêng — đúng pattern `roadmap.py` (structured output).
* **2 bug thật phát hiện & sửa trong lúc build** (chi tiết vào `knowledge.md`):
  * **Bug Ticket 4 (idempotent):** endpoint `/sinh-roadmap` không guard "đã có roadmap" → gọi 2 lần chèn 2 bộ chương chồng nhau (phát hiện qua data khóa 20 có 8 chương thay vì 4). Sửa bằng hàm `da_co_roadmap` + guard 409.
  * **Bug guard Ticket 5:** guard "không tự đè nội dung" ban đầu chỉ cấm `trang_thai == 'da_sinh'` → **lọt `da_hoc`** (lesson đã học xong vẫn có nội dung). Tự phát hiện khi test: `POST sinh-noi-dung` lại lesson đã `da_hoc` ra 200 mặc nguy hiểm (mất cả `bai_tap_da_lam` đã review). Sửa: `trang_thai in ('da_sinh', 'da_hoc')`.
* **Bài học rút ra (ghi knowledge):** Khi guard logic phân nhánh theo enum trạng thái, phải liệt kê **toàn bộ trị mang cùng ý nghĩa** ("đã có nội dung" = `da_sinh` ∪ `da_hoc`), không chỉ 1 trị xuất hiện trong đầu trước — đúng dạng lỗi "phân biệt theo nhóm điều kiện" như bài học fallback LLM.
* **Lỗi process của tôi (AI):** câu DB kiểm tra bước 2 đầu tiên tôi cho dùng cột `khoa_hoc_id` ở bảng `lesson` — nhưng cột đó nằm `chuong` (schema 1-nhiều). Người học báo lỗi 404, tôi tưởng code đi tắt, kiểm DB mới ra là câu lệnh tôi sai, code endpoint đúng. Bài nhắc: xác minh schema thật bằng `PRAGMA table_info` trước khi đoán "bug" từ lỗi runtime.
* **Việc tiếp theo:** **Ticket 6** — review bài tập làm (bảng `bai_tap_da_lam` đã sẵn, chưa có endpoint). Tiếp đó Ticket 7 — frontend (UI HTML/CSS/JS gọi backend). Lưu ý: chưa có endpoint **xóa roadmap để re-sinh** — guard 409 mới thêm cản đường re-sinh roadmap, nếu cần phải bổ sung endpoint delete sau.

### Giai đoạn 5 — Buổi C: Ticket 6 (review bài tập làm — AI chấm bài) — xong
* **Đã xong Ticket 6** — phần "AI đồng hành chấm bài": người học nộp câu trả lời cho 1 bài → AI review → lưu kết quả để xem lại/làm lại. Đúng tinh thần cốt lõi *"AI đồng hành, nhớ giữa các lần mở app"*.
  * Triển khai `review_bai_tap.py` (module mới, song song `noi_dung_lesson.py`): gọi `goi_ai` → `phan_tich_json` → retry `SO_LAN_THU_LAI = 2`. Lỗi giữa chừng → `raise`, **không ghi dở**.
  * `ket_qua_review` = JSON `{dung_sai, nhan_xet, goi_y_chinh_sua}` — đúng pattern structured output (Ticket 5), frontend Ticket 7 hiển thị ✓/✗ + tách nhận xét khỏi gợi ý sửa.
  * 3 endpoint mới: `POST /lesson/{id}/nop-bai` (nộp), `GET /lesson/{id}/bai-da-lam` (xem), `DELETE /lesson/{id}/bai-da-lam/{bai_tap_id}` (xóa để re-làm).
* **4 chốt thiết kế đã quyết cùng AI:**
  * Review dùng ngữ cảnh đầy: `de_bai` + `goi_y` + `cau_tra_loi` + **`ly_thuyet` lesson** — AI chấm có đối chiếu kỳ vọng + hiểu trọng tâm bài học, không chấm chung chung. (Đánh đổi: tốn thêm token — chấp nhận MVP 1 người học.)
  * Re-nộp = ghi đè (UPDATE), không thêm row mới — MVP không cần lịch sử "đã thử 3 lần", đúng nguyên tắc "không thêm cấu trúc khi chưa cần".
  * **Không guard "tới lượt" làm bài** — làm bài được ở `da_sinh` **và** `da_hoc` (ôn/làm lại), chỉ cấm `chua_sinh`. Lý do: "tới lượt" (Ticket 5) là về SINH lesson; làm bài là về HỌC — chặn sẽ cản "AI đồng hành nhớ giữa các lần mở app".
  * Validate `bai_tap_id` **trước khi gọi AI** (400 nếu không có) — không để AI tự xử lý id bịa.
* **Migration schema thật (bài học kiến thức):** Bảng `bai_tap_da_lam` đã sẵn nhưng **thiếu cột `bai_tap_id`** — schema chỉ lưu "1 lần làm bài" chung chung, không liên kết câu trả lời đúng bài nào trong `lesson.noi_dung.bai_tap`. Migration idempotent: `PRAGMA table_info` check → `ALTER TABLE ADD COLUMN` (vì `CREATE TABLE IF NOT EXISTS` không thêm cột cho DB cũ). Không UNIQUE ở DB level (khó ALTER vào table có sẵn) — enforce "1 row/bài" bằng SELECT trước ở tầng Python.
* **Test thủ công (Swagger):** nộp bài → AI trả `{dung_sai, nhan_xet, goi_y_chinh_sua}` đúng cấu trúc, `nhan_xet` cụ thể theo câu trả lời. Re-nộp ghi đè (1 row, `thoi_gian_lam` đổi). Validate id sai → 400, lesson `chua_sinh` → 409, trái khóa → 404, xóa không có → 409. Toàn pass theo kỳ vọng.
* **Bug/thực tế rút ra trong lúc build** (ghi chi tiết `knowledge.md`):
  * Migration idempotent cho SQLite — `CREATE TABLE IF NOT EXISTS` không thêm cột cho DB cũ, phải `ALTER TABLE` sau khi check `PRAGMA table_info`.
  * Validate id tham chiếu (bai_tap_id phải có trong lesson.noi_dung.bai_tap) trước khi gọi AI — cùng tinh thần "chặn bằng Python trước, không giao AI" của Ticket 5.
* **Việc tiếp theo:** **Ticket 7** — frontend (UI HTML/CSS/JS gọi backend). Đây là ticket cuối cùng của Buổi C, ghép toàn bộ pipeline (khung 6 phần → roadmap → sinh lesson → chấm bài) thành web app dùng được. Lưu ý từ Ticket 5: chưa có endpoint **xóa roadmap để re-sinh** — guard 409 cản đường re-sinh roadmap, nếu frontend cần re-sinh roadmap phải bổ sung endpoint delete backend trước.
---
*Mỗi mục mới thêm vào cuối file, không xóa lịch sử cũ — để thấy được cả quá trình.*