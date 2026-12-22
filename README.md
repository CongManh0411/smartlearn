# SmartLearn – Nền tảng Chẩn đoán Năng lực & Cá nhân hóa Lộ trình Học Lập trình

## Tiến độ hiện tại: Hoàn thành Toàn bộ Dự án (8/8 Chặng) & Nâng cấp Giáo án 6 Lớp (`PY-G1` → `PY-G6`)

### Điểm nhấn Nâng cấp mới nhất (Giáo án Chính, Pyodide Nội bộ & UI/UX)
- **Bộ giáo án chính thống nhất 6 Lớp Lộ trình Python → Data Science & Machine Learning (`PY-G1` → `PY-G6`):** [database/python_ai_roadmap_curriculum.json](database/python_ai_roadmap_curriculum.json) (sinh & kiểm chứng 100% qua [scripts/import_python_ai_roadmap.py](scripts/import_python_ai_roadmap.py) từ 6 mô-đun `scripts/curriculum_roadmap/stage1..6`):
  - **6 khóa học liên thông DAG (27 cạnh tiên quyết, không chu trình):**
    1. `PY-G1` (5 chương): Biến/Kiểu dữ liệu, Rẽ nhánh, Vòng lặp, Chuỗi, và **`G1-T5` Đọc Traceback & Debug cơ bản**.
    2. `PY-G2` (5 chương): List/Tuple, Set/Dict, Hàm & Scope, Lambda/Đệ quy, và **`G2-T5` Độ phức tạp Thuật toán (Big-O, Tìm kiếm & Sắp xếp)**.
    3. `PY-G3` (5 chương): File/JSON/with, Exception/venv, OOP, Iterator/Generator, và **`G3-T5` Git & GitHub cơ bản**.
    4. `PY-G4` (5 chương): Decorator, Advanced OOP/Dataclass, Regex/Testing, Concurrency/Async, và **`G4-T5` Gọi API (HTTP, requests, JSON) & SQL cơ bản (`sqlite3`)**.
    5. `PY-G5` (4 chương): NumPy, Pandas, Trực quan hóa dữ liệu, Mini EDA — **16/16 bài code thực hành trực tiếp `import numpy as np` & `import pandas as pd` thật**.
    6. `PY-G6` (4 chương): **Machine Learning nhập môn với `scikit-learn`** (Train/Test Split & Pipeline, Hồi quy, Phân loại & Confusion Matrix, Overfitting & Cross-Validation) — **16/16 bài code thực hành trực tiếp `scikit-learn` + `numpy` thật**.
  - **Quy mô học liệu chính:** **28 chương**, **56 bài giảng chuyên sâu**, **336 câu trắc nghiệm 4 dạng** (12 câu/chương cân bằng 6 lý thuyết + 6 code, đủ 3 mức dễ/vừa/khó — đủ ngân hàng câu mới cho Re-assessment), và **112 bài tập gõ code** (4 bài/chương, 448+ Test Cases mẫu & ẩn với **112/112 lời giải mẫu PASS 100%**).
  - **Không nạp trùng bộ mẫu cũ:** [scripts/init_mysql.py](scripts/init_mysql.py), [app/main.py](app/main.py) và [scripts/run_pilot_and_demo_seed.py](scripts/run_pilot_and_demo_seed.py) chỉ sử dụng bộ lộ trình 6 lớp `PY-G1` → `PY-G6` làm giáo án chính. Bộ mẫu cũ 8 chương ([database/sample_curriculum.json](database/sample_curriculum.json): `PY-BASIC` → `PY-OOP`) được giữ riêng cho bộ kiểm thử nền (`tests/test_stage1..8`) và kịch bản mô phỏng đối chiếu Baseline.
- **Coding Lab chạy Pyodide nội bộ (Offline / Mạng yếu) & Chấm thư viện thật trên Server:**
  - Trọn bộ Pyodide v0.26.4 + `numpy`, `pandas`, `scikit-learn`, `scipy`, `sqlite3` được lưu ngay trên server tại `app/static/pyodide/` (tải/cập nhật lại bằng [scripts/download_pyodide.py](scripts/download_pyodide.py)). [app/static/js/pyodide_worker.js](app/static/js/pyodide_worker.js) ưu tiên nạp từ `/static/pyodide/`, tự động fallback CDN nếu thiếu file và tự nạp gói theo lệnh `import`.
  - [app/services/coding_grader.py](app/services/coding_grader.py) kiểm tra AST tĩnh bắt buộc sử dụng đúng thư viện thật (`numpy`/`pandas`/`sklearn`) trên các bài Lớp 5–6, không cho lách bằng vòng lặp Python thuần.
- **Cải thiện trải nghiệm UI/UX (React SPA):**
  - Tự động lưu nháp bài làm trắc nghiệm/kiểm tra đầu vào vào `localStorage` kèm thanh tiến độ dính trên đầu màn hình; render Markdown đầy đủ trong cả đề bài lẫn từng lựa chọn trắc nghiệm (`A/B/C/D`).
  - Thẻ gợi ý *"Cần luyện viết code"* khớp đúng nút **"Luyện viết code"**; rút gọn nút phụ ở trang bài đọc thành link mờ; hiển thị rõ *"Cần học trước: Chương X"*, *"Đã đúng X/Y câu"*, *"Ngày ôn kế tiếp"* trên trang Ôn tập Leitner; thêm nhãn chữ cho thanh icon trái Coding Lab; không cắt `...` tên bài ở mục lục/mobile; ẩn khối điền nhanh tài khoản dùng thử khi `DEBUG=false` hoặc `SHOW_DEMO_ACCOUNTS=false`.

### Tóm tắt Kiến trúc 8 Chặng Cốt lõi
- **Chặng 1 – Nền tảng CSDL & Xác thực:** MySQL 8.x 14 bảng ([database/schema.sql](database/schema.sql), [app/models.py](app/models.py)), `bcrypt`, session cookie ký số, phân quyền 3 vai trò `admin`, `instructor`, `student` ([app/security.py](app/security.py)).
- **Chặng 2 – Đồ thị DAG Tiên quyết, Bài giảng Markdown & Import JSON:** DFS 3 màu chặn chu trình ([app/services/dag_validator.py](app/services/dag_validator.py)), tính chỉ số chặn `B(u)`, tách biệt tiến độ đọc `P(t)` với năng lực `M(t)` ([app/services/progress_service.py](app/services/progress_service.py)), Import/Export JSON ([app/services/json_importer.py](app/services/json_importer.py)).
- **Chặng 3 – Trắc nghiệm 4 dạng gắn 5 Nhóm lỗi & Coding Lab 2 cột:** Chấm 4 dạng câu hỏi + chiết khấu chống học vẹt `e_q` ([app/services/quiz_grader.py](app/services/quiz_grader.py)); Coding Lab 2 cột `CodeMirror 6` + `Pyodide Web Worker` nội bộ + kiểm AST & đối chiếu Test Cases ẩn ([app/services/coding_grader.py](app/services/coding_grader.py)).
- **Chặng 4 – Mô hình Năng lực Kép, Sàn kép, Truy vết DAG & Diagnostic Test:** Tách riêng `M_th(t)`, `M_code(t)`, độ tin cậy `C(t)`, điểm hiệu lực `M(t) = M_raw(t) * C(t)`, khóa sàn kép (`C >= 0.75`, `M >= 75`, `M_th >= 60`, `M_code >= 65`), truy vết ngược tổ tiên phân biệt `Root Gap` / `Local Gap` / `Skill Imbalance` và `Mini-Check 4 câu` ([app/services/mastery_engine.py](app/services/mastery_engine.py), [app/services/gap_detector.py](app/services/gap_detector.py), [app/services/diagnostic_service.py](app/services/diagnostic_service.py)).
- **Chặng 5 – Recommendation Engine 4 tầng `PS(t)`, Re-assessment Câu mới, Smart Practice & Sổ tay Lỗi sai:** Xếp hạng 4 tầng không chồng lấn kèm lời giải thích tiếng Việt có tham số thật ([app/services/recommendation_engine.py](app/services/recommendation_engine.py), [app/services/practice_service.py](app/services/practice_service.py)).
- **Chặng 6 – Lặp lại Ngắt quãng Leitner 4 Hộp (`1–3–7–14 ngày`) & Dashboard Phân tích:** Đồng bộ cả Quiz lẫn Coding Lab ([app/services/leitner_service.py](app/services/leitner_service.py), [app/services/analytics_service.py](app/services/analytics_service.py)).
- **Chặng 7 – Mô phỏng Định lượng Đối chiếu Baseline (Đo trên bộ chuẩn hóa 8 chương cũ `PY-BASIC` → `PY-OOP`):**
  - *Lưu ý phạm vi đo:* Các chỉ số mô phỏng đối chiếu Baseline trong [docs/BASELINE_EVALUATION_RESULTS.md](docs/BASELINE_EVALUATION_RESULTS.md) và [docs/baseline_results.json](docs/baseline_results.json) được thực hiện bằng [scripts/simulate_baseline.py](scripts/simulate_baseline.py) **trên bộ học liệu chuẩn hóa 8 chương cũ (`PY-BASIC` `T1..T4` → `PY-OOP` `O1..O4`, 72 câu hỏi, 18 bài code)** với 75 hồ sơ giả lập (`seed=42`) + kiểm định 30 seeds độc lập (`Mean ± Std`), ngưỡng công bằng `75%`:
    - `Root-Gap Recall`: **80.00%** (`81.78% ± 8.74%` trên 30 seeds) vs. 0.00% (Linear) / 46.67% (Heuristic)
    - `Local-Gap Specificity`: **100.00%** (`86.89% ± 8.11%`) vs. 53.33% (Heuristic)
    - `False Mastery Rate`: **6.63%** (`3.52% ± 1.30%`) vs. 45.92% (**giảm 85,6% lỗi**)
    - `Repeat-Inflation Error`: **34.47** vs. 58.74 điểm %; `Diagnostic Fast-Unlock`: **76.67%**; `Redundant Step Reduction`: **85.00%**.
- **Chặng 8 – Pilot Walkthrough, Live Demo Bảo vệ & Kiểm thử Tích hợp E2E:**
  - [scripts/run_pilot_and_demo_seed.py](scripts/run_pilot_and_demo_seed.py) chạy trực tiếp trên CSDL mới chỉ có `PY-G1` → `PY-G6` (không nạp thêm `PY-BASIC`/`PY-OOP`) để tạo 6 hồ sơ demo (`pilot_sv01..06` / `pilot123`) và xuất báo cáo [docs/PILOT_WALKTHROUGH_AND_SURVEY.md](docs/PILOT_WALKTHROUGH_AND_SURVEY.md).
  - Hồ sơ bảo vệ & kịch bản Live Demo 10 phút: [docs/FINAL_REPORT_AND_DEFENSE_GUIDE.md](docs/FINAL_REPORT_AND_DEFENSE_GUIDE.md).

### Hạn chế
- **Cơ chế chấm bài thực hành gõ code:** Mã của sinh viên được chạy trên trình duyệt, máy chủ chấm dựa trên kết quả trình duyệt gửi lên. Người dùng có hiểu biết kỹ thuật có thể giả mạo kết quả này, và đầu vào của test ẩn cũng được gửi xuống trình duyệt. Hệ thống phù hợp cho tự luyện tập, chưa phù hợp để thi hoặc tính điểm chính thức. Hướng phát triển là chấm trên máy chủ trong môi trường cách ly.

---

## Hướng dẫn Cài đặt & Chạy Hệ thống

### 1. Cài đặt thư viện Python & cấu hình `.env`
```powershell
.venv\Scripts\pip.exe install -r requirements.txt
```
Mở file [.env](.env) (tham khảo [.env.example](.env.example)):
```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=mat_khau_mysql_cua_ban
MYSQL_DATABASE=smartlearn
DEBUG=true
# Đặt SHOW_DEMO_ACCOUNTS=false (hoặc DEBUG=false) khi deploy lên mạng thật để ẩn nút điền nhanh tài khoản dùng thử
SHOW_DEMO_ACCOUNTS=true
```

### 2. Khởi tạo CSDL MySQL & nạp Giáo án chính 6 lớp (`PY-G1` → `PY-G6`)
```powershell
# Khởi tạo mới (hoặc thêm --clean-legacy-sample để gỡ 2 khóa mẫu cũ PY-BASIC/PY-OOP nếu DB đã tạo trước đó)
.venv\Scripts\python.exe scripts\init_mysql.py --clean-legacy-sample

# (Tùy chọn) Nạp 6 hồ sơ sinh viên Pilot/Demo trên chính bộ PY-G1..PY-G6 để xem Dashboard có dữ liệu ngay
.venv\Scripts\python.exe scripts\run_pilot_and_demo_seed.py
```

### 3. Đảm bảo Pyodide chạy nội bộ offline (nếu thư mục `app/static/pyodide/` chưa có)
```powershell
.venv\Scripts\python.exe scripts\download_pyodide.py
```

### 4. Khởi động ứng dụng Web
#### Cách A – Chạy một server duy nhất (FastAPI phục vụ `frontend/dist`)
```powershell
cd frontend
npm install
npm run build
cd ..
.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
- **Giao diện chính (React SPA):** `http://127.0.0.1:8000/app/login`
- **Giao diện Jinja2 dự phòng:** `http://127.0.0.1:8000`
- **Tài liệu OpenAPI (`/api/v1/*`):** `http://127.0.0.1:8000/docs`

#### Cách B – Chế độ phát triển Frontend (Vite HMR + Proxy sang FastAPI)
```powershell
# Terminal 1 – Backend FastAPI (cổng 8000)
.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000

# Terminal 2 – Frontend Vite React + TypeScript + Tailwind CSS v4 (cổng 5173)
cd frontend
npm run dev
```

### 5. Tài khoản Demo mặc định (chỉ hiện nút điền nhanh khi `SHOW_DEMO_ACCOUNTS=true`)
| Vai trò | Tên đăng nhập | Mật khẩu |
| :--- | :--- | :--- |
| Admin | `admin` | `admin123` |
| Instructor | `instructor` | `instructor123` |
| Student | `student` | `student123` |
| Pilot Demo (6 hồ sơ) | `pilot_sv01` .. `pilot_sv06` | `pilot123` |

### 6. Chạy kiểm thử tự động & Build kiểm chứng
```powershell
# Kiểm thử toàn bộ Backend (bao gồm cấu trúc 6 lớp & 112/112 bài code thật)
.venv\Scripts\pytest.exe -v

# Kiểm tra lint & build TypeScript/Vite cho Frontend
cd frontend
npm run lint
npm run build
```
