# Mô phỏng Kiểm chứng Đặc tính Thuật toán trên 5 Nhóm Hồ sơ Điển hình (Synthetic Archetype Stress-Test)

## 1. Thiết lập Thực nghiệm Công bằng & Quy mô Dữ liệu Giả lập
- **Mục đích thực nghiệm:** Do với sinh viên thật không thể quan sát trực tiếp năng lực ẩn $(\theta_{\text{th}}, \theta_{\text{code}})$ để tính chính xác tỷ lệ *Thành thạo ảo*, mô phỏng Monte Carlo đóng vai trò kiểm chứng biên toán học của mô hình Sàn kép, Độ tin cậy $C(t)$, chiết khấu $e_q$ và truy vết DAG trước khi khảo sát Pilot trên người học thật.
- **Bộ sinh ngẫu nhiên chuẩn:** `random.Random(42)` (tái lập chính xác 100%), kết hợp kiểm định độ ổn định qua **30 seeds độc lập (`1..30`)**.
- **Quy mô tập giả lập:** **75 hồ sơ sinh viên** chia đều **5 nhóm hành vi điển hình (15 hồ sơ/nhóm)** với dải năng lực có độ nhiễu tự nhiên:
  1. **P1 – Mất gốc tiên quyết (True Root Gap):** Vững các bài đầu (`0.83..0.95`), yếu từ chủ đề gốc (`T2` hoặc `T4`, `0.22..0.45`) kéo theo yếu ở hậu duệ (`O1`/`O4`).
  2. **P2 – Giỏi lý thuyết, Yếu code (Skill Imbalance):** $\theta_{\text{th}} \in [0.84, 0.96]$, $\theta_{\text{code}} \in [0.24, 0.45]$ trên bài đánh giá thiên lý thuyết (6 câu lý thuyết + 2 câu/bài code).
  3. **P3 – Đã có nền tảng tốt (Strong Prior Knowledge – `0.83..0.97`):** Đánh giá tách biệt **2 pha thực tế**:
     - *Pha 1 (Diagnostic Fast-Unlock):* Ngay sau bài **Diagnostic Test 16 câu** (`2 Lý thuyết + 2 Code MCQ` mỗi chủ đề $\Rightarrow C(t) = 0.5333$), kiểm tra mở khóa sớm qua `_are_prerequisites_stable`.
     - *Pha 2 (Full Mastered):* Hoàn thành bổ sung bài gõ code nâng $C(t) \ge 0.75$ mà vẫn miễn 100% việc đọc lại 8 bài giảng cơ bản.
  4. **P4 – Học vẹt câu cũ dưới cơ chế Hidden Test Cases (`0.22..0.45`):** Lặp lại câu trắc nghiệm cũ tới đúng 100%; riêng bài tập gõ code có **Hidden Test Cases** bị ẩn hoàn toàn trên máy chủ nên khi không tự giải được, sinh viên chỉ hardcode qua được Test Mẫu công khai (`1/2` hoặc `1/3` — truyền **cùng `pass_rate` công bằng cho cả SmartLearn và 2 Baselines**).
  5. **P5 – Lỗ hổng cục bộ thực sự sau sàng lọc đầu khóa (True Local Gap):** Sinh viên nắm vững kiến thức nền nhưng ở các bài đầu khóa `T1..T3` mới làm nhanh 2 câu sàng lọc ($C = 0.2667 < 0.50$, $\theta \in [0.78, 0.93]$ nên vẫn dễ sơ suất sai 1/2 câu), đã hoàn thành đầy đủ các bài tiên quyết gần (`T4, O1` với $C = 1.0$) và chỉ yếu cục bộ tại bài mới (`O2` hoặc `O3`).

- **Ba mô hình đối chiếu công bằng trên cùng dữ liệu (không gài ngưỡng bất lợi cho Baseline):**
  - **SmartLearn:** Chạy qua các hàm lõi thật `compute_question_evidence`, `compute_coding_evidence`, `compute_topic_mastery_from_items`, `analyze_dag_gaps` và `_are_prerequisites_stable`.
  - **Linear Baseline (LMS tuyến tính truyền thống):** Điểm tổng lần làm gần nhất, lộ trình tuần tự cố định `T1 -> ... -> O4`, không học vượt, không truy vết gốc.
  - **Heuristic Baseline (LMS thích ứng theo Điểm tổng – ngưỡng chuẩn `75%`):** Cho phép học vượt ngay khi điểm tổng Pre-test $\ge 75\%$; khi điểm chủ đề hiện tại $< 60\%$, truy vết về chủ đề đứng trước có điểm thấp nhất ($\arg\min_{u < v} \text{Score}(u)$) nếu chủ đề đó chưa đạt ngưỡng Thành thạo chuẩn ($< 75\%$).

---

## 2. Bảng Kết quả Chính (`seed=42`, `N=75` sinh viên)

| Chỉ số đánh giá | Hướng tốt hơn | SmartLearn | Linear Baseline | Heuristic Baseline (Điểm tổng) | Chênh lệch (SmartLearn vs. Linear / Heuristic) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Root-Gap Recall** (%) – *P1* | Cao hơn ↑ | **80.00%** | 0.00% | 46.67% | **+80.00 điểm %** (+33.33 điểm % vs. Heuristic) |
| **Local-Gap Specificity** (%) – *P5* | Cao hơn ↑ | **100.00%** | 100.00%* | 53.33% | **+46.67 điểm % vs. Heuristic** (nhờ khóa $C \ge 0.50$) |
| **False Mastery Rate** (%) – *P1,P2,P4* | Thấp hơn ↓ | **6.63%** | 45.92% | 45.92% | **-39.29 điểm % (-85.6% lỗi)** |
| **Repeat-Inflation Error** (điểm %) – *P4* | Thấp hơn ↓ | **34.47** | 58.74 | 58.74 | **-24.27 điểm % (-41.3% lỗi)** |
| **Diagnostic Fast-Unlock** (%) – *P3 Pha 1* | Cao hơn ↑ | **76.67%** | 0.00% | 98.33%** | **+76.67 điểm %** (ngay sau 16 câu, $C=0.5333$) |
| **Redundant Step Reduction** (%) – *P3 Pha 2* | Cao hơn ↑ | **85.00%** | 0.00% | 95.00%** | **+85.00 điểm %** (đóng dấu Mastered $C \ge 0.75$) |

> **Ghi chú giải thích minh bạch bảng số liệu:**
> - `*` *Linear Baseline* đạt `100.00%` ở *Local-Gap Specificity* đơn thuần vì không bao giờ truy vết ngược (luôn coi mọi lỗi là tại chỗ $\Rightarrow$ bộ phân loại cực đoan có `Root-Gap Recall = 0.00%`).
> - `**` *Heuristic Baseline* mở khóa thô cao hơn nhẹ ở `P3`, **nhưng đánh đổi bằng tỷ lệ cho học vượt nhầm lên tới `45.92%`** (`71.7%` ở nhóm yếu code `P2` và `100.0%` ở nhóm học vẹt `P4`). Ngược lại, **SmartLearn** kìm tỷ lệ thành thạo ảo ở **`6.63%`** (`3/91` ở `P1`, `0/60` ở `P2`, `10/45` ở `P4` — tổng `13/196` lượt đánh giá chưa thành thạo).

---

## 3. Kiểm định Độ ổn định Đa Seed (30 Seeds độc lập `1..30`: `Mean ± Std`)

| Chỉ số đánh giá | SmartLearn (`Mean ± Std`) | Linear Baseline (`Mean ± Std`) | Heuristic Baseline (`Mean ± Std`) |
| :--- | :---: | :---: | :---: |
| **Root-Gap Recall** (%) ↑ | **81.78% ± 8.74%** | 0.00% ± 0.00% | 40.67% ± 11.26% |
| **Local-Gap Specificity** (%) ↑ | **86.89% ± 8.11%** | 100.00% ± 0.00%* | 42.67% ± 11.43% |
| **False Mastery Rate** (%) ↓ | **3.52% ± 1.30%** | 46.94% ± 1.72% | 46.94% ± 1.72% |
| **Repeat-Inflation Error** (điểm %) ↓ | **31.31 ± 1.64** | 57.46 ± 1.15 | 57.46 ± 1.15 |
| **Diagnostic Fast-Unlock** (%) ↑ | **75.11% ± 6.64%** | 0.00% ± 0.00% | 95.50% ± 2.70%** |
| **Redundant Step Reduction** (%) ↑ | **87.56% ± 4.97%** | 0.00% ± 0.00% | 94.89% ± 2.59%** |

---

## 4. Phân tích Cơ chế Toán học qua 5 Nhóm Hồ sơ

1. **P1 & P5 – Tác dụng kép của Thứ tự Topo DAG và Khóa Độ tin cậy $C(u) \ge 0.50$:**
   - Tại **P1**, SmartLearn truy vết đúng gốc tiên quyết ở **12/15** hồ sơ (**80.00%**), vượt xa *Heuristic Baseline* (**46.67%**) vốn không có đồ thị nhân quả nên hay chỉ nhầm vào các bài trung gian (`T3`, `O2`, `O3`).
   - Tại **P5** (dù dùng ngưỡng công bằng `75%`), khi các bài đầu khóa `T1..T3` mới làm 2 câu sàng lọc ($C = 0.2667 < 0.50$), một lần sơ suất làm rơi điểm thô xuống `50% < 75%` khiến *Heuristic Baseline* báo giả Root Gap ở hơn nửa số ca (`Specificity` chỉ đạt **53.33%**). SmartLearn nhờ điều kiện `C(u) >= 0.50` trong `is_ancestor_weak` đã miễn nhiễm với nhiễu mẫu nhỏ và khoanh vùng đúng `Local Gap` ở **15/15** hồ sơ (**100.00%**).
2. **P2 – Sàn kép chặn triệt để lệch kỹ năng "Giỏi lý thuyết – Yếu code":**
   - Baselines điểm tổng công nhận nhầm **43/60** lượt (**71.7%**), còn SmartLearn chặn tuyệt đối (**0/60 = 0.00%**) nhờ sàn thực hành $M_{\text{code}} \ge 65\%$.
3. **P3 – Khớp 100% hành trình 2 Pha từ Diagnostic Test 16 câu tới Mastered:**
   - Mở khóa sớm **46/60** chủ đề (**76.67%**) ngay ở $C = 0.5333$ và nâng lên **51/60** (**85.00%**) sau khi xác nhận bài tập code ($C \ge 0.75$).
4. **P4 – Phối hợp Chiết khấu $e_q \le 0.7407$ + Hidden Test Cases:**
   - Baselines bị lừa **45/45** lượt (**100.0%**) với độ thổi phồng **+58.74 điểm %**; SmartLearn hạ xuống còn **10/45** lượt (**22.2%**) và giảm thổi phồng về **34.47 điểm %**.

---

## 5. Giới hạn Thực nghiệm & Hướng Hiệu chỉnh Thực tế (Limitations)
1. **Bản chất dữ liệu giả lập phân nhóm (Archetype Simulation):** Các con số trên đo lường độ chính xác của bộ luật có trọng số trên 5 nhóm hành vi điển hình với tham số Bernoulli độc lập; trong lớp học thật, hành vi sinh viên có thể pha trộn nhiều nhóm (ví dụ vừa hổng nhẹ tiên quyết vừa học vẹt cục bộ) khiến biên phân lớp mờ hơn.
2. **Phụ thuộc chất lượng học liệu & gắn nhãn của giảng viên:** Hiệu năng chẩn đoán 5 nhóm lỗi và truy vết DAG ngoài thực tế phụ thuộc trực tiếp vào độ chuẩn xác khi giảng viên khai báo cạnh tiên quyết, thiết kế Test Cases biên ẩn và gắn nhãn `distractor_error_type`.
3. **Kết hợp kiểm chứng định tính trên người học thật (Chặng 8):** Để bổ khuyết cho mô phỏng toán học, hệ thống đi kèm kịch bản khảo sát thực nghiệm *Pilot Walkthrough* trên 5–8 sinh viên thật (xem [PILOT_WALKTHROUGH_AND_SURVEY.md](PILOT_WALKTHROUGH_AND_SURVEY.md)) và hướng phát triển tiếp theo là hiệu chỉnh bộ trọng số tự động bằng *Bayesian / Deep Knowledge Tracing* khi tích lũy đủ log lịch sử lớn.
