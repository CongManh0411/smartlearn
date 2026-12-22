# Hồ sơ Tổng kết Kỹ thuật & Kịch bản Bảo vệ / Live Demo 10 Phút – SmartLearn

## 1. Tổng kết Mức độ Hoàn thành & Quy mô Hệ thống Hiện hành

| Hạng mục Mục tiêu (theo Đề xuất) | Mô-đun Thực thi Chính | Trạng thái & Kiểm chứng |
| :--- | :--- | :--- |
| **1. Quản lý 3 vai trò, khóa học, bài giảng code & cây tiên quyết DAG không chu trình** | `app/models.py` (14 bảng MySQL), `app/security.py`, `app/services/dag_validator.py`, `app/services/json_importer.py` | **Hoàn thành 100%** – DFS 3 màu chặn chu trình (kể cả liên lớp `PY-G1:G1-T5 -> PY-G2:G2-T1` … `PY-G5:G5-T4 -> PY-G6:G6-T1`), tiến độ đọc $P(t)$ độc lập hoàn toàn với $M(t)$. |
| **2. Đánh giá 4 dạng câu hỏi (render Markdown) + Coding Lab 2 cột Pyodide nội bộ** | `app/services/quiz_grader.py`, `app/services/coding_grader.py`, `app/static/js/pyodide_worker.js`, `app/static/pyodide/` | **Hoàn thành 100%** – Chấm AST an toàn, chạy Python 3 + `numpy`/`pandas`/`scikit-learn`/`sqlite3` trên Web Worker **nội bộ offline** (fallback CDN), kiểm bắt buộc dùng thư viện thật ở Lớp 5–6, không gửi `expected_output` của Test Cases ẩn xuống giao diện (phù hợp tự luyện tập). |
| **3. Mô hình năng lực kép $(M_{\text{th}}, M_{\text{code}})$, độ tin cậy $C(t)$, sàn kép & chống học vẹt $e_q$** | `app/services/mastery_engine.py` | **Hoàn thành 100%** – Khóa đồng thời 4 điều kiện `Mastered` ($C \ge 0.75, M \ge 75, M_{\text{th}} \ge 60, M_{\text{code}} \ge 65$) và trần câu lặp $e_q \le 0.7407$. |
| **4. Truy vết lỗ hổng gốc trên DAG (`Root Gap` vs. `Local Gap` vs. `Mini-Check 4 câu`)** | `app/services/gap_detector.py`, `app/services/diagnostic_service.py` | **Hoàn thành 100%** – Duyệt ngược tổ tiên theo thứ tự Topo, bảo vệ khỏi nhiễu mẫu nhỏ bằng điều kiện $C(u) \ge 0.50$, tự động chụp `mastery_snapshots`. |
| **5. Recommendation Engine có giải thích xếp hạng theo công thức 4 tầng $PS(t)$** | `app/services/recommendation_engine.py`, `frontend/src/lib/learner-copy.ts` | **Hoàn thành 100%** – 4 tầng không chồng lấn (`[70..100]`, `[55..69]`, `[40..54]`, `[20..39]`), ánh xạ chính xác nhóm lỗi & chiều lệch kỹ năng sang hành động (thẻ *Cần luyện viết code* luôn khớp nút *Luyện viết code*). |
| **6. Re-assessment câu mới, Smart Practice, Sổ tay lỗi sai & Leitner 4 hộp** | `app/services/practice_service.py`, `app/services/leitner_service.py` | **Hoàn thành 100%** – Ngân hàng **12 câu hỏi & 4 bài code/chương** đủ câu mới cho Re-assessment; lịch Leitner `1–3–7–14 ngày` hiển thị rõ ngày ôn kế tiếp. |
| **7. Bộ giáo án chính 6 lớp Lộ trình Python → Data Science & Machine Learning (`PY-G1` → `PY-G6`)** | `database/python_ai_roadmap_curriculum.json`, `scripts/curriculum_roadmap/stage1..6` | **Hoàn thành 100%** – **6 lớp, 28 chương (27 cạnh DAG), 56 bài giảng chuyên sâu, 336 câu hỏi 4 dạng, 112 bài tập code (112/112 PASS 100%)**, bao gồm Traceback/Debug (Lớp 1), Big-O/Tìm kiếm/Sắp xếp (Lớp 2), Git/GitHub (Lớp 3), HTTP/API/JSON & SQL `sqlite3` (Lớp 4), NumPy/Pandas thật (Lớp 5) và Machine Learning với `scikit-learn` (Lớp 6). |
| **8. Kiểm chứng định lượng đối chiếu Baselines + Pilot Walkthrough & Kiểm thử E2E** | `scripts/simulate_baseline.py`, `scripts/run_pilot_and_demo_seed.py`, `tests/` | **Hoàn thành 100%** – Số liệu định lượng Baseline (75 hồ sơ × 30 seeds) **đo chuẩn hóa trên bộ 8 chương cũ `PY-BASIC` → `PY-OOP`** ([BASELINE_EVALUATION_RESULTS.md](BASELINE_EVALUATION_RESULTS.md)); Pilot Walkthrough 6 hồ sơ chạy trực tiếp trên **bộ giáo án chính `PY-G1` → `PY-G6`** ([PILOT_WALKTHROUGH_AND_SURVEY.md](PILOT_WALKTHROUGH_AND_SURVEY.md)). |

> **Ghi chú minh bạch phạm vi dữ liệu giữa Baseline và Giáo án vận hành:**
> - Toàn bộ bảng số liệu mô phỏng định lượng đối chiếu Baseline (`Root-Gap Recall` **80.00%**, `Local-Gap Specificity` **100.00%**, `False Mastery Rate` **6.63%** vs. `45.92%`, 75 hồ sơ × 30 seeds) được **đo trên bộ học liệu chuẩn hóa 8 chương cũ** (`database/sample_curriculum.json`: `PY-BASIC` `T1..T4` → `PY-OOP` `O1..O4`, 72 câu hỏi, 18 bài code) nhằm cố định đồ thị kiểm chuẩn cho thực nghiệm Monte Carlo.
> - Sau khi hoàn tất kiểm chứng thuật toán, hệ thống đã được nâng cấp và vận hành mặc định bằng **giáo án chính 6 lớp `PY-G1` → `PY-G6`** (28 chương, 56 bài giảng, 336 câu hỏi, 112 bài code), không nạp trùng bộ 8 chương cũ vào MySQL sản phẩm.

---

## 2. Chuẩn bị Trước Giờ Bảo vệ (Chỉ 3 Lệnh)

```powershell
# 1. Khởi tạo CSDL MySQL 14 bảng + Nạp duy nhất bộ giáo án chính 6 lớp PY-G1..PY-G6 (gỡ PY-BASIC/PY-OOP nếu có)
.venv\Scripts\python.exe scripts\init_mysql.py --clean-legacy-sample

# 2. Nạp sẵn 6 hồ sơ sinh viên Pilot/Demo (pilot_sv01..06 / mật khẩu: pilot123) trực tiếp trên PY-G1..PY-G6
.venv\Scripts\python.exe scripts\run_pilot_and_demo_seed.py

# 3. Chạy Web Server (Pyodide đã có sẵn tại app/static/pyodide/, chạy 100% offline không cần mạng trường)
.venv\Scripts\uvicorn.exe app.main:app --port 8000
```

*(Khi deploy công khai lên Internet, đặt `DEBUG=false` và `SHOW_DEMO_ACCOUNTS=false` trong `.env` để ẩn khung điền nhanh tài khoản dùng thử trên trang đăng nhập.)*

---

## 3. Kịch bản Live Demo 10 Phút Trước Hội đồng (Giao diện React SPA `/app`)

### Phút 0:00 – 2:00 | Vai trò Giảng viên (`instructor` / `instructor123`) – Đồ thị DAG 6 Lớp & Chẩn đoán Lớp học
1. Đăng nhập tại `http://127.0.0.1:8000/app/login` bằng tài khoản `instructor` → Mở **Lớp 2 (`PY-G2`: Cấu trúc Dữ liệu, Hàm & Thuật toán)**:
   - Chỉ vào **Sơ đồ DAG tương tác (React Flow)** có cạnh tiên quyết liên lớp `PY-G1:G1-T5 (Traceback & Debug) → PY-G2:G2-T1 (List & Tuple)`.
   - Thử thêm nhanh 1 cạnh tạo vòng lặp ngược (ví dụ `G2-T5 → G2-T1`) để Hội đồng thấy thuật toán **DFS 3 màu chặn chu trình ngay lập tức**.
2. Mở **Phân tích Lớp học** của `PY-G1` / `PY-G2`:
   - Nhờ đã chạy `run_pilot_and_demo_seed.py`, biểu đồ hiển thị sẵn 6 sinh viên Pilot: chỉ rõ sự lệch giữa **$M_{\text{th}}$ và $M_{\text{code}}$**, cảnh báo **Điểm nghẽn Root Gap** và biểu đồ **5 nhóm lỗi sai**.

### Phút 2:00 – 5:00 | "Giỏi Lý thuyết – Yếu Code" & Coding Lab Pyodide Nội bộ (`pilot_sv02` / `pilot123`)
1. Đăng nhập `pilot_sv02` → Mở **Trang học (`/app/student`)**:
   - Chỉ vào thẻ ưu tiên tại **`G1-T2` (Nhập xuất & Điều kiện)**: Đọc bài $P = 100\%$, Lý thuyết $M_{\text{th}} = 100\%$, nhưng Viết code $M_{\text{code}} < 65\%$ → Hệ thống **không công nhận Thành thạo (Sàn kép)**, gắn nhãn **`Cần luyện viết code`** kèm đúng nút **`Luyện viết code`**.
2. Bấm vào nút mở **Coding Lab 2 cột** (chỉ rõ thanh icon bên trái có chữ đầy đủ và trạng thái **`Python sẵn sàng (nội bộ)`** — không phụ thuộc jsDelivr CDN):
   - *Thử 1:* Gõ `while True: pass` rồi bấm **Chạy thử** → `Pyodide Web Worker` ngắt cứng sau **3 giây**, báo `TimeoutError` mà không treo trình duyệt hay Server.
   - *Thử 2:* Mở nhanh 1 bài Lớp 5 (`PY-G5`, `import numpy as np` / `import pandas as pd`) hoặc Lớp 6 (`PY-G6`, `scikit-learn`) để minh họa chạy thư viện AI thật ngay trên trình duyệt **hoàn toàn offline**, đồng thời server AST kiểm tra bắt buộc dùng đúng thư viện thật.

### Phút 5:00 – 8:00 | Truy vết Root Gap Liên lớp & Chống Học vẹt Câu cũ (`pilot_sv01` & `pilot_sv04`)
1. Đăng nhập `pilot_sv01` (đang gặp khó ở `PY-G2:G2-T1` – List & Tuple):
   - Chỉ vào **Thẻ Đề xuất Ưu tiên Tầng 1**: Hệ thống truy vết ngược qua cạnh liên lớp chỉ đích danh **Root Gap gốc nằm ở `PY-G1:G1-T5` (Đọc Traceback & Debug)** kèm lời giải thích tiếng Việt có tham số thực tế.
2. Chuyển sang `pilot_sv04` (sinh viên từng làm sai `G1-T3` rồi làm lặp lại đúng 100% câu cũ):
   - Chỉ cho Hội đồng thấy điểm bằng chứng bị giữ ở trần **$e_q \le 0.7407 < 0.75$** (`Chạm trần câu cũ`), và hệ thống đề xuất **Tầng 2: `Kiểm tra lại đề mới` (Re-assessment)** rút câu hỏi mới chưa gặp từ ngân hàng 12 câu/chương (có lưu nháp `localStorage`, thanh tiến độ dính đầu trang và render Markdown trong từng lựa chọn `A/B/C/D`).

### Phút 8:00 – 10:00 | Ôn tập Leitner (`pilot_sv05`) & Chốt Bảng Kiểm chứng Thực nghiệm
1. Đăng nhập `pilot_sv05` → Mở **Ôn tập định kỳ (`/app/student/leitner-review`)** & **Sổ tay lỗi sai**:
   - Cho thấy danh sách mục lỗi tại `PY-G2:G2-T5` (Big-O, Tìm kiếm & Sắp xếp) đang đến hạn ôn Hộp 1; các hộp chưa đến hạn hiển thị rõ **ngày ôn kế tiếp** thay vì báo nhầm "Đã xong".
2. Chiếu slide tổng kết 2 bảng thực nghiệm ([BASELINE_EVALUATION_RESULTS.md](BASELINE_EVALUATION_RESULTS.md) — *đo trên bộ 8 chương cũ* & [PILOT_WALKTHROUGH_AND_SURVEY.md](PILOT_WALKTHROUGH_AND_SURVEY.md) — *trên bộ 6 lớp mới*) và kết thúc đúng 10 phút.

---

## 4. Bộ 8 Câu hỏi Phản biện Hội đồng Thường Hỏi & Cách Trả lời Gọn – Trúng Đích

1. **"Đề tài này có dùng AI / Machine Learning không, hay chỉ là if-else tính điểm?"**
   - *Trả lời:* Dạ, ở **tầng mô hình chẩn đoán năng lực**, em xác định minh bạch ngay từ Đề xuất là sử dụng **White-box Weighted Evidence Model kết hợp đồ thị DAG** để không bị Cold-start ngày đầu và giải thích 100% minh bạch tới từng tham số (đồng thời lưu đầy đủ `mastery_snapshots` làm dữ liệu nâng cấp lên BKT/DKT sau này). Riêng về **nội dung đào tạo**, bộ giáo án chính đã hoàn thiện đủ 6 lớp Python → Data Science & **Machine Learning nhập môn (`PY-G6` với `scikit-learn`)** để người học thực hành huấn luyện mô hình thực tế ngay trong Coding Lab.

2. **"Chạy code Python (và cả NumPy, Pandas, scikit-learn) của sinh viên làm sao đảm bảo an toàn và không hỏng khi mạng phòng bảo vệ yếu?"**
   - *Trả lời:* Mã Python của sinh viên chạy trong sandbox WebAssembly của trình duyệt qua **`Pyodide Web Worker`** có `worker.terminate()` cắt cứng sau timeout (không bao giờ `exec()` mã không tin cậy trên OS máy chủ). Toàn bộ gói Pyodide v0.26.4 cùng bánh xe `numpy`, `pandas`, `scikit-learn`, `scipy`, `sqlite3` đã được **lưu nội bộ ngay trên máy chủ tại `/static/pyodide/`** (có fallback CDN), nên hoạt động 100% offline. Máy chủ FastAPI phân tích cây AST tĩnh (`ast.parse`) để kiểm lỗi cú pháp và kiểm bắt buộc `import` đúng thư viện thật ở Lớp 5–6, sau đó đối chiếu `stdout` gửi lên với `expected_output` của Test Cases ẩn trong MySQL. Em cũng ghi nhận minh bạch hạn chế của kiến trúc chạy trên trình duyệt này: người dùng am hiểu kỹ thuật có thể giả mạo payload kết quả hoặc đọc `input_data` test ẩn gửi xuống client, nên phiên bản hiện tại **phù hợp cho tự luyện tập**, chưa dùng cho thi/tính điểm chính thức — hướng phát triển là chuyển sang chấm trên máy chủ trong container cách ly.

3. **"Nếu sinh viên nhìn Output mẫu rồi hardcode hoặc học thuộc đáp án trắc nghiệm cũ thì sao?"**
   - *Trả lời:* Trong bối cảnh học viên tự luyện tập thông thường, hệ thống chặn ở cả 2 lớp: Với trắc nghiệm, mỗi câu từng sai ($f_q \ge 1$) rồi làm lại đúng bị giữ trần bằng chứng $e_q \le \frac{1}{1.35} \approx 0.7407 < 0.75$ nên không thể chạm ngưỡng `Mastered` nếu không làm **Re-assessment câu mới** (ngân hàng hiện có 12 câu & 4 bài code mỗi chương). Với bài code, `expected_output` của **Hidden Test Cases** chỉ lưu trên máy chủ nên hardcode theo ví dụ mẫu công khai không thể qua được **Sàn thực hành $M_{\text{code}} \ge 65\%$**. (Còn với kịch bản thi cử chống gian lận ở mức độ chỉnh sửa request mạng, hệ thống cần nâng cấp lên chấm trong sandbox máy chủ như đã nêu ở mục Hạn chế.)

4. **"Bài Diagnostic đầu khóa chỉ có số câu giới hạn (độ tin cậy $C(t) < 0.75$) thì sinh viên giỏi có bị bắt học lại từ đầu không?"**
   - *Trả lời:* Dạ không ạ. Hệ thống tách rõ **Mở khóa sớm lộ trình (Fast-Unlock)** và **Đóng dấu Thành thạo (Full Mastered)**. Sau Diagnostic, nếu chất lượng quan sát tốt trên cả hai trục, hệ thống mở khóa ngay chủ đề tiếp theo và miễn đọc lại lý thuyết ($P(t)$ độc lập với $M(t)$); sinh viên chỉ cần làm thêm bài code xác nhận khi muốn đóng dấu xanh `Mastered` ($C(t) \ge 0.75$).

5. **"Khi truy vết ngược trên DAG, nhỡ chủ đề tiên quyết phía trước sinh viên mới làm 1–2 câu rồi sơ suất sai thì có bị kết luận nhầm là mất gốc không?"**
   - *Trả lời:* Dạ không, đây chính là vai trò của khóa độ tin cậy **`C(u) >= 0.50`** trong `gap_detector.py`. Khi cha trực tiếp có $C(u) < 0.50$, hệ thống không kết tội vội mà đề xuất **Mini-Check 4 câu** trước khi kết luận *Root Gap* hay *Local Gap*. Thực nghiệm nhóm `P5` cho thấy cơ chế này giữ *Local-Gap Specificity* đạt trung bình ~87% (`100%` ở `seed=42`), vượt xa mức ~43%–53% của Heuristic điểm tổng.

6. **"Vì sao lại chọn trọng số 40% Lý thuyết – 60% Thực hành Code và ngưỡng 60 / 65 / 75?"**
   - *Trả lời:* Với môn lập trình, kỹ năng viết code quyết định năng lực vận dụng nên giữ trọng số chính `0.60` và sàn cao hơn (`65%` so với `60%`). Toàn bộ 8 tham số đều lưu động trong bảng `system_settings` của MySQL để Admin tinh chỉnh trực tiếp trên giao diện mà không cần sửa code.

7. **"Số liệu mô phỏng 75 sinh viên được đo trên giáo án 8 chương cũ hay 6 lớp mới? Có đáng tin không?"**
   - *Trả lời:* Em ghi nhận rất minh bạch trong báo cáo: **số liệu mô phỏng định lượng Baseline (75 hồ sơ × 30 seeds)** được đo cố định trên **bộ chuẩn hóa 8 chương cũ (`PY-BASIC` → `PY-OOP`)** để đảm bảo tính tái lập toán học và so sánh công bằng với Linear/Heuristic Baselines trên cùng cấu trúc DAG liên môn; còn **kiểm thử tích hợp vận hành và Pilot Walkthrough 6 hồ sơ** được chạy trực tiếp trên **bộ giáo án chính 6 lớp mới (`PY-G1` → `PY-G6`, 28 chương, 336 câu hỏi, 112 bài code)** để khẳng định cùng bộ công thức hoạt động ổn định khi mở rộng quy mô gấp 3,5 lần.

8. **"Nếu phát triển tiếp thành Khóa luận Tốt nghiệp thì em sẽ nâng cấp gì?"**
   - *Trả lời:* Em định hướng 3 nâng cấp: (1) Bổ sung cụm **Docker Sandbox Online Judge** phía Server cho đa ngôn ngữ (C++, Java, Python) có đo RAM/CPU; (2) Huấn luyện mô hình **Bayesian / Deep Knowledge Tracing** từ dữ liệu `mastery_snapshots` thật thu thập qua học kỳ; và (3) Tích hợp **LLM/RAG có kiểm soát** sinh gợi ý *Socratic Hints* theo từng dòng lỗi traceback của sinh viên mà không lộ đáp án.

---

## 5. Hạn chế

- **Cơ chế chấm bài thực hành gõ code:** Mã của sinh viên được chạy trên trình duyệt, máy chủ chấm dựa trên kết quả trình duyệt gửi lên. Người dùng có hiểu biết kỹ thuật có thể giả mạo kết quả này, và đầu vào của test ẩn cũng được gửi xuống trình duyệt. Hệ thống phù hợp cho tự luyện tập, chưa phù hợp để thi hoặc tính điểm chính thức. Hướng phát triển là chấm trên máy chủ trong môi trường cách ly.
- **Phạm vi đo lường định lượng Baseline:** Bảng số liệu đối chiếu Baseline ([BASELINE_EVALUATION_RESULTS.md](BASELINE_EVALUATION_RESULTS.md)) được đo trên bộ học liệu chuẩn hóa 8 chương cũ (`PY-BASIC` → `PY-OOP`) với hồ sơ giả lập phân nhóm; cần thu thập thêm dữ liệu học tập thực tế trên bộ 6 lớp mới (`PY-G1` → `PY-G6`) để hiệu chỉnh trọng số mô hình.
