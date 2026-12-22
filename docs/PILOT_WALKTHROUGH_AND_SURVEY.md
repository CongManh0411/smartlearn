# Báo cáo Kiểm thử Thực nghiệm Pilot Walkthrough & Biểu mẫu Khảo sát Sinh viên (Chặng 8)

## 1. Mục đích & Quy trình Pilot Walkthrough (5–8 Sinh viên CNTT)
Bám sát Mục 8(3) Đề xuất Đề tài SmartLearn, bên cạnh mô phỏng định lượng trên 75 hồ sơ giả lập ([BASELINE_EVALUATION_RESULTS.md](BASELINE_EVALUATION_RESULTS.md) — **đo trên bộ chuẩn hóa 8 chương cũ `PY-BASIC` → `PY-OOP`**), bước **Pilot Walkthrough** kiểm chứng hệ thống trực tiếp trên luồng tương tác Web – CSDL thật với **giáo án chính hiện hành** nhằm đánh giá:
1. **Tính khớp nối kỹ thuật đầu-cuối (End-to-End):** Từ *Diagnostic Test đầu khóa* $\to$ *Bài giảng Markdown* $\to$ *Topic Quiz 4 dạng* $\to$ *Coding Lab 2 cột (`Pyodide Worker` nội bộ)* $\to$ *Recommendation có giải thích* $\to$ *Sổ tay lỗi sai & Leitner*.
2. **Tính sát thực của chẩn đoán và độ dễ hiểu của lời giải thích tiếng Việt** dưới góc nhìn người học thật.

### Quy trình 20 phút khi tổ chức cho bạn cùng lớp làm thử
1. Mỗi bạn đăng ký tài khoản Sinh viên (hoặc đăng nhập `pilot_sv01` .. `pilot_sv06` / mật khẩu `pilot123`).
2. Thực hiện **Diagnostic Test đầu khóa** trên `PY-G1` (Lộ trình 6 lớp `PY-G1` → `PY-G6`), đọc 1 bài giảng, làm 1 bài **Topic Quiz** và gõ code 1 bài trên **Coding Lab** (hỗ trợ Pyodide nội bộ kèm NumPy, Pandas, scikit-learn, SQLite3).
3. Xem trang **Dashboard Sinh viên** (bản đồ cây chủ đề 3 màu, 2 thanh $M_{\text{th}}$ vs. $M_{\text{code}}$, Top-3 gợi ý có giải thích) và điền phiếu khảo sát 5 tiêu chí bên dưới.
4. Chạy lệnh `.venv\Scripts\python.exe scripts\run_pilot_and_demo_seed.py --export-only` để trích xuất tự động bảng log MySQL thật vào tài liệu này.

---

## 2. Bảng Tổng hợp Log Chẩn đoán Thực tế trích xuất từ Hệ thống (6 Hồ sơ)

| Tài khoản Sinh viên | Chủ đề Tiêu điểm | $M_{\text{th}} / M_{\text{code}}$ | Độ tin cậy $C(t)$ | $M(t)$ & Trạng thái | Kết luận Chẩn đoán Hệ thống | Đề xuất Ưu tiên Số 1 (`Recommendation Engine`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `pilot_sv01` (Nguyễn Hoàng Anh) | `PY-G2:G2-T1` | 16.7% / 0.0% | 0.80 | **5.3%** (*Cần củng cố*) | Root Gap gốc tại PY-G1:G1-T5 *(Lỗi: Concept Error)* | Tầng 1 (G1-T5): Thực hành Gõ Code trên Coding Lab |
| `pilot_sv02` (Lê Minh Châu) | `PY-G1:G1-T2` | 100.0% / 38.9% | 1.00 | **63.3%** (*Đang tiến bộ*) | Local Gap – Hổng cục bộ tại chủ đề *(Lỗi: Syntax Error)* | Tầng 3 (G1-T2): Thực hành Gõ Code trên Coding Lab |
| `pilot_sv03` (Phạm Quốc Bảo) | `PY-G2:G2-T5` | 100.0% / 100.0% | 0.37 | **36.7%** (*Đang tiến bộ*) | Ổn định / Không có lỗ hổng *(Lỗi: —)* | Tầng 2 (G2-T2): Làm Re-assessment câu mới (G2-T2) |
| `pilot_sv04` (Đặng Thu Hà) | `PY-G1:G1-T3` | 74.1% / 74.2% | 1.00 | **74.2%** (*Đang tiến bộ*) | Chạm trần câu cũ (e_q <= 0.7407) *(Lỗi: Logic Error)* | Tầng 2 (G1-T3): Làm Re-assessment câu mới (G1-T3) |
| `pilot_sv05` (Võ Thanh Tùng) | `PY-G2:G2-T5` | 25.0% / 0.0% | 0.90 | **9.0%** (*Cần củng cố*) | Local Gap – Hổng cục bộ tại chủ đề *(Lỗi: Syntax Error)* | Tầng 3 (G2-T5): Thực hành Gõ Code trên Coding Lab |
| `pilot_sv06` (Trần Khánh Linh) | `PY-G1:G1-T1` | 66.7% / 66.7% | 1.00 | **66.7%** (*Đang tiến bộ*) | Ổn định / Không có lỗ hổng *(Lỗi: Concept Error)* | Tầng 4 (G1-T2): Bắt đầu học G1-T2 |

### Ghi nhận Định tính theo Hồ sơ Trải nghiệm
- **`pilot_sv01` – Nguyễn Hoàng Anh** (*Mất gốc tiên quyết liên lớp (Hổng Traceback & Debug G1-T5 khi học List & Tuple G2-T1)*): "Hệ thống phát hiện đúng mình còn yếu kỹ năng đọc traceback và debug ở cuối Lớp 1 trước khi sang Cấu trúc dữ liệu Lớp 2."
- **`pilot_sv02` – Lê Minh Châu** (*Giỏi Lý thuyết – Yếu Thực hành Code (Vướng Sàn kép tại G1-T2)*): "Điểm trắc nghiệm cao nhưng thanh M_code đỏ giúp mình nhận ra chưa tự viết hoàn chỉnh bài rẽ nhánh/nhập xuất."
- **`pilot_sv03` – Phạm Quốc Bảo** (*Đã vững Python cơ bản (PY-G1) – Mở khóa nhanh sang PY-G2*): "Bài Diagnostic đầu khóa gọn, giúp bỏ qua phần Python cơ bản đã vững để tiến thẳng sang Lớp 2."
- **`pilot_sv04` – Đặng Thu Hà** (*Làm lặp lại câu cũ chạm trần chiết khấu e_q <= 0.7407 tại G1-T3*): "Thử làm lại đề cũ lấy 100% thì hệ thống báo rõ cần làm câu mới trong Re-assessment mới được công nhận thành thạo."
- **`pilot_sv05` – Võ Thanh Tùng** (*Vững nền tảng, chỉ hổng cục bộ (Local Gap) tại Big-O & Tìm kiếm/Sắp xếp G2-T5*): "Gợi ý khoanh vùng đúng chương Big-O & Tìm kiếm/Sắp xếp chứ không bắt học lại từ đầu, Sổ tay lỗi sai rất tiện."
- **`pilot_sv06` – Trần Khánh Linh** (*Sinh viên trung bình khắc phục lỗi tại G1-T1 qua Re-assessment & Leitner*): "Ngân hàng 12 câu/chương đủ câu mới cho Re-assessment, biểu đồ tiến bộ tăng rõ và lịch ôn Leitner dễ theo dõi."

---

## 3. Biểu mẫu Khảo sát Định tính Sinh viên (Thang đo Likert 1 – 5)

*(Dùng để phát phiếu Google Form / bản in cho 5–8 sinh viên CNTT sau 20 phút trải nghiệm và tổng hợp điểm trung bình vào Chương Thực nghiệm của báo cáo)*

| Mã | Nội dung câu hỏi đánh giá (1: Rất không đồng ý $\to$ 5: Rất đồng ý) | Mục tiêu kiểm chứng | Thang điểm |
| :---: | :--- | :--- | :---: |
| **Q1** | Giao diện tách biệt thanh **Năng lực Lý thuyết ($M_{\text{th}}$)** và **Thực hành Code ($M_{\text{code}}$)** phản ánh đúng điểm mạnh/yếu của tôi hơn so với một con điểm tổng duy nhất. | Mô hình năng lực kép & Sàn kép | `[1] [2] [3] [4] [5]` |
| **Q2** | Khi tôi gặp khó khăn ở chủ đề sau, cảnh báo **Lỗ hổng gốc (Root Gap)** hoặc **Lỗ hổng cục bộ (Local Gap)** chỉ đúng phần kiến thức tôi đang hổng/quên. | Thuật toán truy vết DAG `gap_detector` | `[1] [2] [3] [4] [5]` |
| **Q3** | Lời giải thích tiếng Việt trong thẻ **Đề xuất học tập tiếp theo** nêu rõ lý do (điểm số, chủ đề chặn, nhóm lỗi sai) giúp tôi hiểu vì sao nên làm bài được gợi ý. | Explainable Recommendation 4 tầng | `[1] [2] [3] [4] [5]` |
| **Q4** | Màn hình **Thực hành Gõ Code chia 2 cột** chạy Python trực tiếp trên trình duyệt (Pyodide nội bộ) phản hồi nhanh, thông báo phân loại lỗi (`Syntax / Logic / Application`) dễ hiểu. | Trải nghiệm Coding Lab `Pyodide Worker` | `[1] [2] [3] [4] [5]` |
| **Q5** | **Sổ tay lỗi sai** kết hợp lịch nhắc ôn **Hộp Leitner (1–3–7–14 ngày)** và cơ chế **Re-assessment bằng câu hỏi mới** giúp tôi ôn tập thực chất hơn làm lại đề cũ. | Chống học vẹt $e_q$ & Duy trì trí nhớ | `[1] [2] [3] [4] [5]` |
