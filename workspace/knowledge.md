# Nhật ký kiến thức

> Ghi lại kiến thức đã học, tách riêng khỏi `progress.md` (progress.md ghi *tiến độ*, file này ghi *nội dung đã học được*). AI soạn sẵn nội dung cần thêm sau mỗi buổi học — trước khi bắt đầu bài mới — để copy-paste thủ công vào đây.

## Giai đoạn 1 — Nền tảng + tập quy trình

## Biến & kiểu dữ liệu

- 4 kiểu cơ bản: `int`, `float`, `str`, `bool`
- `input()` luôn trả về `str` — cần ép kiểu `int(...)` / `float(...)` khi cần dùng làm số
- f-string: `f"...{bien}..."` để chèn biến vào chuỗi
- Format số: `:.0f` làm tròn số nguyên, `:,.0f` thêm dấu phẩy ngăn nghìn (kiểu Mỹ), `.replace(",", ".")` đổi sang kiểu Việt Nam (dấu chấm ngăn nghìn)
- **Bài học quan trọng:** biến nhận giá trị tại đúng thời điểm dòng lệnh chạy — không tự cập nhật theo biến khác đổi sau đó. Nếu cần giá trị luôn mới nhất, tính lại ngay trước khi dùng (ví dụ gọi hàm ngay tại chỗ `print`) thay vì gán sẵn vào biến trung gian rồi dùng lại

## Xử lý lỗi cơ bản (try/except)

- `try:` — thử chạy đoạn code có khả năng lỗi
- `except ValueError:` — bắt lỗi khi ép kiểu thất bại (vd chữ → số), chạy đoạn xử lý thay vì để chương trình crash
- Nguyên tắc: chỉ bọc `try` quanh đúng dòng rủi ro, không bọc luôn các dòng an toàn phía sau — tránh nuốt nhầm lỗi không liên quan, khó debug về sau
- Dừng chương trình sau khi báo lỗi: dùng `sys.exit()` (cần `import sys`), không dùng `exit()` — `exit()` chỉ đảm bảo hoạt động ổn định trong chế độ tương tác, không chuẩn cho script/chương trình thật

## Hàm (function)

- `def ten_ham(tham_so):` định nghĩa hàm; `return` trả giá trị ra ngoài để dùng tiếp
- Biến tạo bên trong hàm là biến cục bộ — ra khỏi hàm là mất, không dùng lại được nếu không return
- Python đọc hết các `def` trong file trước khi chạy code chính → thứ tự định nghĩa hàm trong file không quan trọng, miễn lúc *gọi* hàm thì hàm cần dùng đã được định nghĩa xong
- **Dead code:** đoạn code không đường nào dẫn tới được (vd sau `return`/`sys.exit()` trong cùng nhánh). Không gây lỗi nhưng gây rối người đọc — nên xóa hẳn, đừng để "code không bao giờ chạy" tồn tại trong file
- Tách hàm theo nguyên tắc mỗi hàm làm đúng 1 việc (nhập / tính / hiển thị) giúp code dễ đọc, dễ sửa từng phần

## Git: Branch, Pull Request, đọc diff

- `git checkout -b ten-nhanh` tạo + chuyển nhánh; làm việc trên nhánh riêng, không commit thẳng vào main
- PR cho xem diff: dòng `+` xanh = thêm, `-` đỏ = xóa — đọc diff trước khi merge là thói quen bắt buộc
- **Trước khi tạo branch mới: luôn `git status` (đảm bảo không còn gì chưa commit) và `git log --oneline -3` (xác nhận đang đứng đúng chỗ)** — quên bước này khiến các buổi học bị dồn chung vào 1 commit, làm sai lệch lịch sử
- Code không mất khi quên commit kịp thời (miễn sau đó có push), nhưng lịch sử git sẽ không phản ánh đúng quá trình làm việc thật

## Spec là gì và vì sao quan trọng

**Spec (đặc tả)** là bản mô tả bằng chữ, viết ra *trước khi code*, nói rõ: chương trình này làm gì, nhận vào gì, trả ra gì, xử lý ra sao trong mọi tình huống. Giống như bản vẽ thiết kế nhà trước khi xây, hoặc tờ order rõ ràng trước khi vào bếp nấu — không phải vừa nấu vừa đoán khách muốn gì.

**Vì sao cần, dù chỉ 1 mình làm:** Nếu không viết ra, đầu óc sẽ tự lấp đầy chỗ trống bằng giả định — và giả định của bạn lúc 9h sáng có thể khác giả định lúc 3h chiều. Còn khi nhờ AI code hộ, AI *chỉ biết đúng những gì bạn viết ra* — không viết rõ, AI sẽ tự đoán thay, và đoán của AI chưa chắc đúng ý bạn (giống việc bạn từng viết "lọc bài chất lượng" — AI/con người đều không biết "chất lượng" nghĩa là gì nếu không có tiêu chí cụ thể).

**5 phần, áp dụng vào ví dụ Trình theo dõi ứng tuyển vừa làm xong:**

1. **Mục tiêu** — vấn đề gì, cho ai. *(Lưu lại các nơi đã nộp CV — cho chính bạn dùng)*
2. **Input/Output** — dữ liệu vào ra chính xác kiểu gì, định dạng gì. *(Vào: tên công ty, link, lương, trạng thái. Ra: bảng hiển thị + file CSV lưu lâu dài)*
3. **Quy tắc nghiệp vụ** — logic xử lý chính. *(Xem danh sách / thêm mới / xóa theo STT)*
4. **Trường hợp biên & lỗi** — liệt kê từng tình huống bất thường và cách xử lý, càng cụ thể càng tốt. *(Lương âm → báo lỗi cụ thể "không được âm", không phải chung chung "xử lý lỗi nhập sai")*
5. **Tiêu chí hoàn thành** — sao biết là xong đúng, phải đo được. *(Thêm 3 dòng, tắt mở lại vẫn còn — không phải "chạy không lỗi" chung chung)*

**Sai lầm hay gặp nhất — chính bạn đã gặp:** bỏ sót hoặc viết mơ hồ phần 4. Lần đầu viết spec, bạn chỉ ghi "xử lý các lỗi về bài tuyển dụng" — nghe hợp lý nhưng không đủ để biết phải code gì. Phải cụ thể tới mức: *sai ở trường nào, giá trị gì được coi là sai, xử lý ra sao (báo lỗi rồi dừng, hay báo lỗi rồi cho nhập lại)*. Thiếu sự cụ thể này, dù bạn tự code hay để AI code, đều phải tự đoán — và đoán thì dễ sai.

**Spec không cần đúng ngay từ lần đầu.** Bạn viết spec này qua 3 vòng sửa (từ ý tưởng quá rộng "tự động cào tin tuyển dụng" → thu hẹp đúng MVP "tự ghi lại CV đã nộp") — đó là quy trình bình thường, không phải thất bại. Viết ra được rồi mới thấy chỗ chưa hợp lý để sửa; nghĩ trong đầu thì không bao giờ tự lộ ra lỗ hổng.

## Viết spec chuyên nghiệp (5 phần)
Mục tiêu / Input-Output / Quy tắc nghiệp vụ / Trường hợp biên & lỗi / Tiêu chí hoàn thành. Phần "trường hợp biên" hay bị bỏ sót nhất — cần liệt kê cụ thể theo từng trường dữ liệu, không viết chung chung ("xử lý lỗi nhập sai" mơ hồ, "lương âm/chữ → báo lỗi, cho nhập lại" mới đủ rõ để code theo).

## Đọc file bằng đường dẫn tuyệt đối
`os.path.dirname(os.path.abspath(__file__))` lấy thư mục chứa script hiện tại, ghép với `os.path.join()` — để file dữ liệu luôn nằm đúng chỗ bất kể chạy lệnh từ thư mục nào. Đường dẫn tương đối (`"ten_file.csv"`) phụ thuộc vào *nơi đứng khi chạy lệnh*, không phải nơi chứa file `.py`.

## Validate từng ô độc lập trong 1 form
Mỗi ô có hàm nhập riêng, tự lặp `while True` tới khi đúng mới `return` — sai ô nào chỉ ô đó hỏi lại, giữ nguyên các ô đã nhập đúng trước đó. Tránh gộp chung validate cả form vào 1 khối, vì sẽ buộc người dùng nhập lại từ đầu khi chỉ sai 1 ô.

## Chương trình dạng menu sống liên tục
`while True` + nhánh thoát bằng `break` — khác với script Giai đoạn 1 (chạy 1 lần rồi kết thúc). Đọc dữ liệu 1 lần lúc mở chương trình, giữ trong biến, mọi thao tác sửa trực tiếp lên biến đó + ghi file ngay sau mỗi thay đổi.

## Bài học từ việc viết spec lần 2 (task/to-do)
- Khi liệt kê Quy tắc nghiệp vụ, dễ quên 1 chức năng cốt lõi nếu không đối chiếu lại với Mục tiêu ban đầu (thiếu hẳn "cập nhật trạng thái" dù mục tiêu đã nói rõ)
- Tự mâu thuẫn hay xảy ra giữa các phần spec khi thêm chi tiết dần dần (vd: vừa nói "hỏi lúc thêm mới" vừa nói "có giá trị mặc định" cho cùng 1 trường) — cần đọc lại toàn bộ spec sau khi sửa để bắt các mâu thuẫn này, không chỉ sửa từng chỗ riêng lẻ

## Bẫy thiết kế: sắp xếp ở nhiều nơi độc lập gây lệch dữ liệu
Nếu 2 hàm khác nhau (vd lưu file và hiển thị) tự sắp xếp riêng một danh sách, dễ tạo ra 2 "phiên bản thứ tự" khác nhau tồn tại song song trong chương trình. Khi 1 thao tác khác (xóa/cập nhật) dựa vào STT hiển thị nhưng lại thao tác trên bản chưa đồng bộ, sẽ gây lỗi ngầm (xóa/sửa nhầm) — không crash, không báo lỗi, chỉ sai âm thầm. Cách phòng tránh: chỉ giữ **1 nguồn sự thật** (single source of truth) — mọi thao tác cần STT phải dựa trên đúng bản vừa hiển thị gần nhất.

## sorted() với key — hàm như một giá trị
`key=ten_ham` (không ngoặc) nghĩa là đưa cho sorted() *chính hàm đó* để nó tự gọi lại cho từng phần tử — khác `ten_ham()` (có ngoặc) là gọi ngay lập tức. `key=ten_ham()` sẽ lỗi (thiếu tham số bắt buộc), hoặc nếu gọi có tham số cụ thể sẽ lỗi "not callable" vì sorted() cần một hàm để gọi lặp lại, không phải 1 giá trị cố định.

## Tuple và so sánh kiểu từ điển
`(a, b)` là tuple — gom nhiều giá trị thành 1 khối, giữ thứ tự, không sửa được. Python so 2 tuple bằng cách so từng phần tử từ trái sang phải, chỉ xét phần tử tiếp theo khi phần tử trước bằng nhau (giống so từ trong từ điển). Đây là cách "sắp theo tiêu chí A trước, tiêu chí B sau" được hiện thực mà không cần if/else phức tạp.

## Ép kiểu ngày tháng trước khi so sánh
So sánh 2 chuỗi ngày dạng text (`"20/07/2026"` vs `"05/08/2026"`) sẽ so theo ký tự, cho kết quả sai hoàn toàn. Phải dùng `datetime.strptime(chuoi, "%d/%m/%Y")` ép thành kiểu `datetime` thật trước khi so sánh. `datetime.now().strftime(...)` là chiều ngược — lấy ngày hệ thống, định dạng thành chuỗi.

## Dict trong list là tham chiếu, không phải bản sao
`cong_viec = danh_sach[i]` rồi sửa `cong_viec["truong"] = ...` sẽ tự động sửa luôn phần tử trong `danh_sach` gốc — không cần gán ngược lại. Vì dict là kiểu dữ liệu tham chiếu trong Python.

## Bài học spec: liệt kê rõ ràng buộc giữa các trường
Nếu 2 trường có quan hệ logic với nhau trong thực tế (vd hạn deadline nên sau ngày thêm việc), phải ghi rõ ràng buộc đó ngay trong spec — code sẽ không tự suy ra được, dù không có ràng buộc thì code vẫn "chạy đúng" theo nghĩa không lỗi, chỉ là kết quả không hợp lý ngoài đời thực.

## Giai đoạn 3 — LLM API & tích hợp tool

## Gọi LLM API qua OpenRouter (chuẩn OpenAI-compatible)
​```python
from openai import OpenAI
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=KEY)
response = client.chat.completions.create(model="...", messages=[{"role": "user", "content": "..."}])
​```
`messages` là danh sách lượt hội thoại (`role` + `content`) — LLM không tự nhớ giữa các lần gọi, phải gửi lại toàn bộ lịch sử mỗi lần.

## Bảo mật API key
Không viết key thẳng vào code. Lưu trong file `.env` (KEY=giá_trị), đọc bằng `python-dotenv` (`load_dotenv()` + `os.getenv(...)`). Thêm `.env` vào `.gitignore` để không bao giờ commit lên GitHub.

## Token & Context window
Token là đơn vị văn bản LLM xử lý. Tiếng Anh ≈ 1.3 token/từ, tiếng Việt cao hơn (đo thực tế ≈ 2.2 token/từ). Context window là giới hạn tổng token (prompt + completion) mỗi lần gọi. `response.usage` cho biết `prompt_tokens`, `completion_tokens`, `total_tokens` — nên tự đo thay vì đoán, vì trực giác dễ sai lệch nhiều lần.

## Model miễn phí trên OpenRouter hay đổi — dùng auto-router
Danh sách model `:free` cụ thể thay đổi thường xuyên, gắn cứng 1 tên model dễ gặp lỗi 404 khi model bị gỡ. Dùng `model="openrouter/free"` — OpenRouter tự chọn 1 model miễn phí còn hoạt động, code ổn định hơn theo thời gian.

## Model reasoning tốn token ẩn
Một số model tự sinh "suy nghĩ nội bộ" (reasoning_tokens) trước khi trả lời — không hiển thị ra ngoài nhưng vẫn tính vào token/chi phí. Câu trả lời ngắn trên màn hình không phản ánh đúng tổng token đã dùng.

## Model tự suy luận ý định từ nội dung
Dán 1 đoạn văn vào `content` mà không kèm yêu cầu cụ thể, model có thể tự hiểu là "hãy phân tích" và trả lời dài, tốn nhiều token hơn dự kiến. Muốn kiểm soát chặt, cần ra lệnh rõ ràng — liên quan tới prompt engineering.

## Prompt engineering có hệ thống
- **System prompt** (`role: "system"`): đặt trước tin nhắn người dùng, "cài đặt" hành vi chung cho cả cuộc hội thoại — cách ra lệnh rõ ràng để model không tự suy diễn sai ý định.
- **Few-shot**: đưa vài ví dụ mẫu (input → output mong muốn) ngay trong prompt, giúp model bắt chước đúng định dạng, đáng tin hơn chỉ mô tả bằng lời.
- **Structured output**: yêu cầu model trả JSON thay vì văn xuôi tự do, để code parse trực tiếp bằng `json.loads()`. Luôn bọc trong `try/except json.JSONDecodeError` vì model đôi khi vẫn trả thêm chữ thừa dù đã dặn không giải thích.
- **Cho model biết dữ kiện thời gian:** model không tự có đồng hồ — phải truyền "hôm nay là ngày..." vào system prompt nếu cần model suy luận theo thời gian thực.
- Trong f-string, muốn in dấu ngoặc `{` `}` thật (không phải chỗ chèn biến) phải viết gấp đôi `{{` `}}`.

## Giới hạn thật: LLM suy luận ngôn ngữ, không đảm bảo tính toán chính xác
Ngay cả khi được cho đúng dữ kiện (hôm nay là ngày X), model vẫn có thể tính sai phép cộng/trừ ngày tháng — vì bản chất là "đoán từ tiếp theo hợp lý" chứ không thực sự làm phép tính như máy tính. Với các phép tính chính xác (ngày tháng, số học, đơn vị đo), luôn cần tự kiểm chứng kết quả bằng code hoặc tính tay, không tin tuyệt đối vào output của model dù prompt viết đúng.

## Function calling vẫn có 2 lớp lỗi ẩn, ngoài việc "tool tính đúng"
1. **Model có thể "bịa" lại kết quả tool trong câu trả lời cuối** — dù tool trả đúng, model diễn đạt lại bằng lời có thể sai lệch. Cách phòng: luôn in/log kết quả thô từ tool ra riêng để đối chiếu bằng mắt.
2. **Model phải tự quy đổi đơn vị trong câu hỏi (tháng, tuần...) sang đúng tham số tool yêu cầu** — bước quy đổi này là 1 phép tính, model dễ làm sai. Quy đổi tháng→ngày về bản chất không chính xác tuyệt đối (tháng có độ dài khác nhau). Bài học thiết kế: tool nên nhận tham số gần với ngôn ngữ tự nhiên của câu hỏi nhất có thể.

## Xử lý nhiều lượt gọi tool liên tiếp
Model có thể cần gọi tool nhiều lần trong 1 câu hỏi. Dùng vòng lặp (có giới hạn số vòng) thay vì giả định chỉ có đúng 1 lượt gọi — nếu không, các lượt sau bị bỏ qua, `content` trả về `None`.

## HTML/CSS cơ bản (ôn lại)
- `class` gắn nhãn để CSS/JS nhắm tới, dùng lại được nhiều lần
- Flexbox: `display: flex` biến khối cha thành container tự sắp xếp phần tử con theo hàng/cột
- `text-align: center` (căn chữ) ≠ `margin: auto` (căn cả khối) — cần `max-width` + `margin: 0 auto` để khối thực sự nằm giữa
- `justify-content`/`align-items` chỉ có tác dụng trên flex container — đặt trên phần tử con không chứa gì sẽ vô tác dụng

## JavaScript cơ bản (ôn lại)
- `let`/`const` thay cho `var`; arrow function `(x) => x*2`
- DOM API: `querySelector`, `createElement`, `appendChild`, `textContent`
- `addEventListener("click", tenHam)` — truyền tên hàm, không gọi `()` — cùng nguyên tắc "hàm như giá trị" đã học ở Python
- Quy ước đặt tên: JS dùng camelCase, Python dùng snake_case
- Nên dùng `===` thay vì `==` khi so sánh

## Backend API với FastAPI
- Backend chạy nền liên tục, lắng nghe request tại 1 địa chỉ, có nhiều route xử lý từng việc
- `@app.get/@app.post("/duong-dan")` — decorator đánh dấu hàm xử lý route
- Hàm trả `dict` → FastAPI tự chuyển JSON
- `uvicorn ten_file:app --reload`, test qua `http://localhost:8000/docs`

## GET vs POST
- GET: lấy dữ liệu, tham số trong URL — không hợp với dữ liệu dài/ký tự đặc biệt
- POST: gửi dữ liệu xử lý, tham số trong body

## Pydantic model
Định nghĩa hình dạng dữ liệu mong đợi trong body — FastAPI tự validate, từ chối request sai trước khi code chạy.

## Báo lỗi đúng chuẩn HTTP
`raise HTTPException(status_code=500, detail="...")` thay vì `return None` — tránh lỗi âm thầm (HTTP 200 kèm null đánh lừa người gọi).

# Giai đoạn 5 — Dự án lớn: AI Learning Studio

### 1. Thiết kế kiến trúc 3 tầng cho app cá nhân
`Frontend (trình duyệt)` → `Backend (xử lý logic, gọi AI)` → `Data + LLM API`

* **Lựa chọn:** Chọn **SQLite** thay vì PostgreSQL/DB server riêng vì đây là app chạy local cho 1 người dùng.
* **Nguyên tắc:** Dùng công cụ nặng hơn nhu cầu thực tế là vi phạm nguyên tắc *"không thêm cấu trúc khi chưa cần"*, dù SQLite hay PostgreSQL đều là kỹ thuật đã có sẵn, chọn sai loại vẫn là một dạng *over-engineering*.

---

### 2. Thiết kế dữ liệu quan hệ nhiều cấp
* Một khóa học chứa nhiều chương, mỗi chương chứa nhiều lesson, mỗi lesson có thể có nhiều lần làm bài tập.
* **Mô hình:** Quan hệ 1-nhiều lồng nhau qua các bảng: `khoa_hoc` → `chuong` → `lesson` → `bai_tap_da_lam`.
* Mỗi bảng con giữ khóa ngoại trỏ về bảng cha.

---

### 3. Duy trì thứ tự có thể chèn giữa (`thu_tu`)
* Khi 1 danh sách có thứ tự (chương/lesson) cần cho phép chèn phần tử mới vào giữa, cách đơn giản nhất cho MVP là **đánh số nguyên tăng dần và đánh lại toàn bộ số thứ tự phía sau mỗi khi chèn** (thay vì dùng số thập phân/khoảng cách để tránh đụng vào phần tử khác).
* Đơn giản hơn, dễ hiểu hơn, phù hợp quy mô dữ liệu nhỏ của app cá nhân.

---

### 4. Business rule quan trọng phải enforce bằng code, không giao cho AI
* Với các ràng buộc nghiệp vụ có tính bắt buộc (ví dụ: *"chỉ được sinh nội dung lesson đúng trình tự"*), phải kiểm tra bằng code Python trước khi gọi AI:
  ```python
  if lesson.trang_thai != dung_luot:
      raise HTTPException(...)

```

* **Lý do:** Không viết vào prompt rồi kỳ vọng AI tự từ chối đúng. Đây là hệ quả trực tiếp của bài học Giai đoạn 3: LLM suy luận ngôn ngữ, không đảm bảo tuân thủ quy tắc cứng một cách chắc chắn.

---

### 5. Thiết kế prompt theo từng mục đích riêng biệt

* Mỗi lời gọi AI trong hệ thống nên có **System Prompt** giới hạn rõ phạm vi (ví dụ: *"chỉ sinh đúng 1 lesson được chỉ định, không vượt phạm vi"*).
* Yêu cầu **Structured Output (JSON)** có cấu trúc cố định để code parse được trực tiếp, không phải tách chữ từ văn xuôi tự do.
* Vẫn cần bọc `try / except json.JSONDecodeError` như đã học ở Giai đoạn 3, vì model đôi khi trả thêm chữ thừa dù đã dặn.

---

### 6. Rò rỉ API key trong hội thoại/tin nhắn

* Một API key dán trực tiếp ra ngoài (kể cả trong đoạn chat riêng) nên được coi là **đã bị lộ**.
* **Hành động đúng:** Thu hồi (Revoke) / tạo key mới ngay tại nơi cấp key, không phải chỉ xóa nội dung đã dán đi.

```


---
### 7. Fallback (key/model) khi rate-limit — phải phân biệt loại lỗi
Khi gọi LLM có thể bị rate-limit/quá tải → cần thử lần lượt qua nhiều phương án (API key khác, model khác). Nhưng phải **phân biệt loại lỗi**: chỉ chuyển phương án khi là lỗi rate-limit/quota; với lỗi khác (sai key, lỗi code) phải **báo lỗi ngay, không âm thầm thử hết** — nếu không sẽ che giấu bug thật và chết chùm phương án không liên quan. Quan trọng: **không dựa vào import class lỗi nội bộ** của thư viện (đường dẫn module riêng tư `_gaos...` có thể đổi giữa các bản cập nhật) — kiểm tra qua mã lỗi (`getattr(loi, "code")`) hoặc nội dung thông báo lỗi (can `429`, `quota`, `rate limit`...).

---

### 8. Gom nhóm bằng code, không giao AI sinh cấu trúc lồng
Yêu cầu AI trả về **danh sách phẳng** (mỗi dòng kèm `ten_chuong`), rồi **Python tự gom nhóm theo chương** theo thứ tự xuất hiện đầu tiên của mỗi tên. Lý do: JSON lồng nhiều tầng (mảng trong mảng) dễ khiến AI sinh sai cấu trúc khi danh sách dài. Kết quả luôn đúng 100% vì việc gom do code làm — đây là một dạng "đưa về phép tính xác định thay vì ủy thác cho LLM làm việc phức tạp dễ sai".

---

### 9. Cộng dồn lịch sử hỏi–đáp để AI không "quên" câu trả lời cũ
LLM không tự nhớ giữa các lần gọi. Khi thu thập 1 phần qua nhiều lượt hỏi–đáp, phải **gửi lại toàn bộ lịch sử** của phần đó mỗi lần (`lich_su = cu + [{hoi, dap} vua roi]`) rồi mới đánh giá đủ/thiếu — nếu chỉ gửi lượt gần nhất, AI sẽ "quên" người học đã nói gì ở các lượt trước và hỏi lại điều đã biết. Lịch sử này lưu trong DB để giữ qua nhiều lần mở app.

---

### 10. Parse JSON thủ công khỏi output AI (rào markdown, chữ thừa)
AI đôi khi vẫn bọc JSON trong rào markdown (` ```json ... ``` `) hoặc kèm chữ thừa dù đã dặn "chỉ trả JSON". Bọc `try json.loads()` trước, khi lỗi rơi về **regex rút khối `{.*}`** (`re.search(r"\{.*\}", text, re.DOTALL)`), rồi parse lại — cứu được nhiều trường hợp "gần đúng" trước khi coi là lỗi thật. Tách logic này ra 1 hàm chung dùng ở mọi module cần output JSON.

---

### 11. Guard theo enum trạng thái — phải liệt kê TOÀN BỘ trị cùng nhóm ý nghĩa
Khi guard logic phân nhánh theo trường `trang_thai` dạng enum, đừng chỉ cấm đúng 1 trị xuất hiện trong đầu trước — phải xét **tất cả trị mang cùng ý nghĩa nghiệp vụ**. Ví dụ thật: guard "không tự đè nội dung lesson" ban đầu chỉ cấm `trang_thai == 'da_sinh'`, nhưng lọt `da_hoc` — vì lesson đã học xong **vẫn có nội dung** + có cả `bai_tap_da_lam` đã review, đè lên là mất dữ liệu thật. Sửa đúng phải là `trang_thai in ('da_sinh', 'da_hoc')` ("đã có nội dung"). Đây cùng dạng lỗi với "phân biệt loại lỗi khi fallback" (mục 7): phân nhánh theo điều kiện thì phải biết đủ các nhánh, nếu không trí tuệ 1 trị "rõ nhất" sẽ che giấu các trị "ít gặp hơn" nhưng cùng hậu quả.

---

### 12. Endpoint idempotent — phải guard "đã làm rồi" cho mọi thao tác sinh/ghi
Một endpoint sinh dữ liệu (vd `POST /sinh-roadmap`) nếu không guard "đã có rồi" → gọi lại 2 lần sẽ **chèn chồng** (INSERT thêm bộ chương/lesson thứ 2 vào cùng khóa), làm dữ liệu bẩn âm thầm: roadmap từ 4 chương thành 8 chương mà không có lỗi runtime nào. Python `INSERT` thuần không tự biết "đã có" — phải tự thêm câu `SELECT COUNT(*)` hoặc check trạng thái rồi `raise 409` **trước** khi INSERT. Nguyên tắc chung: với mọi endpoint "sinh/làm lại", đầu tiên hỏi "gọi lần thứ 2 có an toàn không?" — nếu chèn chồng → thêm guard idempotent. Đồng nhất mẫu: `POST /sinh-noi-dung` đã có guard 409 "đã có nội dung", `POST /sinh-roadmap` đáng lẽ phải cùng vậy.

---

### 13. Runtime insert khi DB schema là quan hệ 1-nhiều — cột cha KHÔNG nằm ở bảng con
Schema `khoa_hoc → chuong → lesson` là quan hệ 1-nhiều lồng nhau: mỗi bảng con giữ **khóa ngoại của bảng cha trực tiếp** chứ không giữ khóa của "ông" (`lesson` có `chuong_id`, không có `khoa_hoc_id`). Khi truy vấn cần kiểm "lesson thuộc khóa nào", phải **JOIN qua bảng giữa** (`lesson JOIN chuong ON lesson.chuong_id=chuong.id`) rồi mới lấy `chuong.khoa_hoc_id` — không thể select `khoa_hoc_id` trực tiếp từ `lesson`. Sai lầm thật phát sinh: viết câu `SELECT id, khoa_hoc_id FROM lesson` → ném `no such column`, rồi đoán `lesson_id` sai khiến endpoint chặn 404, tưởng code bug trong khi endpoint (đã JOIN đúng) không có vấn đề. Bài nhắc: khi nghi ngờ, chạy `PRAGMA table_info(ten_bang)` in ra danh sách cột thật trước khi đổ lỗi cho code.

---

### 14. Migration schema idempotent cho SQLite — `CREATE TABLE IF NOT EXISTS` KHÔNG thêm cột cho DB cũ
Khi nâng schema (thêm cột) cho SQLite app đã có DB file, `CREATE TABLE IF NOT EXISTS` **không tạo lại** bảng cũ → cột mới không bao giờ xuất hiện. Phải dùng `ALTER TABLE ADD COLUMN` kèm check trước để idempotent: `cols = [r[1] for r in cur.execute("PRAGMA table_info(ten_bang)").fetchall()]; if "cot_moi" not in cols: cur.execute("ALTER TABLE ... ADD COLUMN cot_moi ...")`. Lưu ý: SQLite `ADD COLUMN` với `NOT NULL` không có `DEFAULT` sẽ lỗi nếu bảng đã có data → thường thêm `NULLABLE` + enforce bắt buộc ở tầng Python (đơn giản hơn, đúng nguyên tắc "không thêm cấu trúc khi chưa cần"). Cũng không thể `ALTER` thêm `UNIQUE` constraint vào table có sẵn nên tránh — enforce "1 row/khóa" bằng `SELECT` trước rồi INSERT/UPDATE. Schema thay đổi dạng "thêm cột" nên thành phản xạ: check `PRAGMA table_info` rồi `ALTER`, đừng giả định DB mới tinh.

---

### 15. Validate id tham chiếu trước khi gọi AI — cùng tinh thần "chặn bằng Python, không giao AI"
Khi người dùng gửi 1 `id` tham chiếu tới 1 thực thể (vd `bai_tap_id` tới 1 bài trong `lesson.noi_dung.bai_tap`), phải **kiểm id đó tồn tại bằng code Python trước** khi gọi AI — không gửi id bịa cho AI rồi kỳ vọng AI tự nhận ra. Lý do: (1) AI có thể "bịa" chấm cho id không tồn tại thay vì báo lỗi, (2) tốn token không cần thiết cho id sai, (3) phản hồi lỗi (400) nhanh + rõ hơn 502/200-sai. Đây là hệ quả trực tiếp của bài học "LLM suy luận ngôn ngữ, không đảm bảo tuân thủ quy tắc cứng" (mục 4): rule nghiệp vụ (id hợp lệ?) là thứ cố định, deterministic — thuộc về code; việc AI làm (chấm bài) mới thuộc về LLM. Phân ranh: **code kiểm tra đầu vào, AI làm phần suy luận语义.**

---
*Mỗi khái niệm mới thêm vào cuối phần giai đoạn tương ứng, không xóa cái cũ — đây là kho kiến thức tích lũy dần, dùng để ôn lại khi quên.*