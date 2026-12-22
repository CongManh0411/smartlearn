# KẾ HOẠCH TRIỂN KHAI CHI TIẾT ĐỒ ÁN CÁ NHÂN: SMARTLEARN (08 TUẦN – 120 GIỜ)
*(Mô hình học tương tác kiểu CodeLearn: Đọc Lý thuyết + Trắc nghiệm Lý thuyết + Gõ Code chấm Test Case + Cá nhân hóa Lộ trình)*

Tài liệu này đồng bộ trực tiếp với bản đề xuất `DE_XUAT_DE_TAI_SMARTLEARN.docx`.

---

## 1. Ba trụ cột học tập kiểu CodeLearn kết hợp Bộ não Cá nhân hóa
1. **Đọc bài giảng Lý thuyết (`lessons`):** Văn bản Markdown + khối code mẫu tô màu cú pháp (`Highlight.js`) -> Ghi nhận tiến độ đọc hiểu $P(t)$.
2. **Làm Trắc nghiệm kiểm tra Lý thuyết (`questions`):** *Concept MCQ, Đọc code đoán Output, Tìm dòng lỗi* -> Đo năng lực Lý thuyết $M_{\text{th}}(t)$ (có chiết khấu chống học vẹt câu cũ $e_q$).
3. **Thực hành Gõ Code chia 2 cột (`coding_exercises` & `coding_test_cases`):** Cột trái là đề bài & ví dụ; cột phải là **CodeMirror + Pyodide Web Worker** chạy Python 3 cô lập (timeout 3 giây) và chấm bộ Test Cases mẫu/ẩn -> Đo năng lực Thực hành Code $M_{\text{code}}(t)$ và tự động bắt lỗi thực thi (`SyntaxError`, `Logic Error`, `Application Error`).
4. **Chẩn đoán & Gợi ý có giải thích:** Truy vết lỗ hổng gốc trên cây tiên quyết (DAG), phân biệt rõ sinh viên *yếu lý thuyết* hay *yếu viết code* để đề xuất đúng bài học, bài trắc nghiệm hoặc bài gõ code tiếp theo kèm lý do rõ ràng.

---

## 2. Lộ trình 08 tuần (15 giờ/tuần – Tổng 120 giờ)
- **Tuần 1 (15h):** Thiết kế CSDL MySQL 14 bảng (`schema.sql` + SQLAlchemy ORM), dựng khung FastAPI + Bootstrap 5, Xác thực & Phân quyền 3 vai trò (Admin, Instructor, Student).
- **Tuần 2 (15h):** CRUD Khóa học, Chủ đề, kiểm tra DAG tiên quyết không chu trình (`dag_validator.py`); trang Đọc bài giảng Lý thuyết + `Highlight.js` + tiến độ $P(t)$; công cụ Import nhanh học liệu từ JSON.
- **Tuần 3 (15h):** Phân hệ Trắc nghiệm kiểm tra Lý thuyết (`quiz_grader.py`) VÀ Màn hình Thực hành Gõ Code chia 2 cột kiểu CodeLearn (`CodeMirror` + `Pyodide Worker` chấm Test Cases & bắt lỗi thực thi).
- **Tuần 4 (15h):** Cài đặt mô-đun tính năng lực kép $M_{\text{th}}(t)$, $M_{\text{code}}(t)$, độ tin cậy $C(t)$, chống học vẹt $e_q$, sàn kép ($M_{\text{th}} \ge 60 \land M_{\text{code}} \ge 65$); thuật toán *Knowledge Gap Detection* trên DAG; luồng *Diagnostic Test* & bộ `pytest`.
- **Tuần 5 (15h):** Cài đặt *Recommendation Engine* có giải thích, chế độ *Re-assessment* bằng câu hỏi/bài code mới, *Smart Practice* và *Sổ tay lỗi sai* (lưu cả câu quiz sai và lịch sử code lỗi).
- **Tuần 6 (15h):** Dashboard Sinh viên (bản đồ cây chủ đề 3 màu hiển thị song song thanh Lý thuyết & Thực hành Code, biểu đồ tiến bộ) và Dashboard Giảng viên (`Chart.js`); tích hợp *Leitner 4 hộp cơ bản*.
- **Tuần 7 (15h):** Hoàn thiện bộ dữ liệu mẫu 08 chủ đề (*Python cơ bản → OOP*: bài giảng lý thuyết + ~70 câu trắc nghiệm + 18 bài tập gõ code có Test Cases); chạy script mô phỏng đối chiếu SmartLearn với Baseline Điểm tổng.
- **Tuần 8 (15h):** Kiểm thử tích hợp, khảo sát Pilot nhỏ (5–8 sinh viên), hoàn thiện quyển báo cáo và kịch bản Live Demo 10 phút.
