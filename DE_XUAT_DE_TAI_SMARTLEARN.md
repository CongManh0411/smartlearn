# ĐỀ XUẤT ĐỀ TÀI ĐỒ ÁN CƠ SỞ NGÀNH CÔNG NGHỆ THÔNG TIN
**LĨNH VỰC: CÔNG NGHỆ PHẦN MỀM VÀ CÔNG NGHỆ GIÁO DỤC**

- **Tên đề tài:** Xây dựng nền tảng chẩn đoán năng lực và cá nhân hóa lộ trình học lập trình cho sinh viên *(SmartLearn – Diagnostic and Personalized Programming Learning Platform)*
- **Hình thức thực hiện:** Dự án cá nhân (01 sinh viên)
- **Quỹ thời gian triển khai:** 08 tuần (15 giờ/tuần – Tổng cộng 120 giờ)

---

## 1. Giới thiệu đề tài
**SmartLearn** là nền tảng web dạy và học lập trình tương tác (lấy cảm hứng từ trải nghiệm học kết hợp thực hành trực tiếp kiểu **CodeLearn**, nhưng tích hợp sâu cơ chế chẩn đoán năng lực và cá nhân hóa lộ trình) dành cho sinh viên học các môn như *Lập trình Python cơ bản* và *Lập trình Hướng đối tượng (OOP)*. Trên SmartLearn, mỗi chủ đề kết hợp chặt chẽ **03 trụ cột**:
1. **Đọc bài giảng lý thuyết trực quan** có ví dụ mã nguồn tô màu cú pháp;
2. **Làm bài kiểm tra Trắc nghiệm** để đánh giá mức độ nắm vững lý thuyết và đọc hiểu code ($M_{\text{th}}$);
3. **Trực tiếp gõ code trên trình soạn thảo chia 2 cột kiểu CodeLearn**, chạy thử và chấm điểm tự động qua bộ **Test Cases** của giảng viên ($M_{\text{code}}$).

Khác với cách tiếp cận quản lý học tập (LMS) cơ bản chỉ lưu trữ tài liệu và chấm điểm tổng quát cho từng bài kiểm tra độc lập, SmartLearn tập trung chuyển hóa dữ liệu kết quả làm bài thành thông tin chẩn đoán có thể hành động được: sinh viên đang hổng ở chủ đề gốc nào, đang yếu về nắm khái niệm lý thuyết hay đọc hiểu/vận dụng mã nguồn, thường mắc nhóm lỗi lập trình nào, và vì sao hệ thống đề xuất một bài học hoặc gói luyện tập cụ thể tiếp theo.

Về mặt định hướng kỹ thuật, trong phạm vi Đồ án cơ sở ngành thực hiện cá nhân, đề tài áp dụng mô hình tính điểm dựa trên luật có trọng số (*weighted rule-based model*) kết hợp duyệt đồ thị chủ đề tiên quyết có hướng không chu trình (*DAG*). Cách tiếp cận này đảm bảo tính minh bạch toán học, không phụ thuộc vào tập dữ liệu huấn luyện lớn ban đầu và cho phép kiểm chứng định lượng rõ ràng so với phương pháp đánh giá truyền thống chỉ dựa trên điểm tổng.

---

## 2. Vấn đề thực tế trong dạy và học các môn lập trình
1. **Chênh lệch nền tảng đầu vào giữa sinh viên trong cùng lớp học:** Một số sinh viên đã nắm vững cú pháp cơ bản trong khi nhiều sinh viên khác còn hổng kiến thức nền tảng (biến, vòng lặp, hàm). Lộ trình tuyến tính đồng loạt khiến người đã biết mất thời gian lặp lại phần dễ, còn người mất gốc dễ bị quá tải khi bước sang các chủ đề trừu tượng như lập trình hướng đối tượng.
2. **Tính phụ thuộc tiên quyết chặt chẽ của kiến thức lập trình:** Khi sinh viên làm sai bài tập ở một chủ đề nâng cao (ví dụ: *Kế thừa và Đa hình*), nguyên nhân thực sự thường nằm ở lỗ hổng chưa được phát hiện tại các chủ đề tiên quyết trước đó (như cơ chế truyền tham số hàm, từ khóa `self` hoặc hàm khởi tạo `__init__`). Nếu hệ thống chỉ yêu cầu làm lại bài hiện tại mà không truy vết lỗ hổng gốc, việc ôn tập sẽ kém hiệu quả.
3. **Điểm số tổng quát che khuất sự chênh lệch giữa lý thuyết và tư duy code:** Một sinh viên đạt 6/10 điểm có thể trả lời đúng toàn bộ câu hỏi định nghĩa lý thuyết nhưng sai hầu hết câu hỏi đọc hiểu luồng chạy mã nguồn (*Code Tracing*) hoặc tìm lỗi (*Debugging*). Nếu gộp chung thành một điểm tổng duy nhất, hệ thống có thể đánh giá nhầm rằng sinh viên đã đạt yêu cầu cơ bản.
4. **Hiện tượng tăng điểm ảo khi làm lặp lại câu hỏi cũ:** Trong các hệ thống trắc nghiệm thông thường, sinh viên làm lại nhiều lần cùng một bộ câu hỏi cũ có thể đạt điểm cao nhờ ghi nhớ mặt chữ đáp án thay vì thực sự hiểu bản chất. Ngoài ra, việc chỉ mới làm đúng 1–2 câu hỏi đầu tiên cũng dễ dẫn tới kết luận thành thạo sớm thiếu độ tin cậy.
5. **Thiếu phân loại bản chất lỗi sai và thiếu công cụ tổng hợp chẩn đoán cho giảng viên:** Sinh viên không được chỉ rõ mình hay mắc lỗi cú pháp, lỗi logic điều kiện hay lỗi theo dõi trạng thái biến để chọn bài luyện tập đúng trọng tâm; trong khi giảng viên khó nhận diện nhanh chủ đề và nhóm lỗi phổ biến của cả lớp trước giờ chữa bài.

---

## 3. Mục tiêu đề tài
- **Mục tiêu tổng quát:** Xây dựng ứng dụng web chẩn đoán năng lực và cá nhân hóa lộ trình học lập trình cho sinh viên, đảm bảo tính khả thi triển khai bởi 01 sinh viên trong 08 tuần và có khả năng kiểm chứng thuật toán rõ ràng.
- **Mục tiêu cụ thể:**
  1. **Quản lý học liệu lập trình và đồ thị tiên quyết:** Xây dựng phân hệ quản lý tài khoản, khóa học, bài học hiển thị mã nguồn trực quan và cây chủ đề tiên quyết (DAG) có kiểm tra tính hợp lệ không chu trình.
  2. **Đánh giá đa dạng kỹ năng lập trình và phân loại lỗi sai:** Xây dựng ngân hàng câu hỏi hỗ trợ 04 dạng câu hỏi lập trình chấm tự động và gắn nhãn phân loại theo 05 nhóm lỗi sai đặc thù (*Concept, Syntax, Logic, Code Tracing, Application Error*).
  3. **Mô hình hóa năng lực đa chiều và chống tăng điểm ảo:** Thiết kế công thức *Mastery Score* tách biệt năng lực Lý thuyết và năng lực Đọc hiểu/Vận dụng code; phân biệt rõ Năng lực quan sát được, Độ tin cậy đánh giá và Tiến độ hoàn thành bài học; đồng thời áp dụng cơ chế chiết khấu câu hỏi lặp lại.
  4. **Phát hiện lỗ hổng kiến thức nền (Knowledge Gap Detection):** Thiết kế thuật toán truy vết ngược trên cây chủ đề tiên quyết để phân biệt lỗ hổng cục bộ tại chủ đề đang học với lỗ hổng gốc ở kiến thức nền tảng.
  5. **Đề xuất học tập có giải thích (Explainable Recommendation):** Kết hợp trạng thái năng lực, mức độ chặn trên cây tiên quyết và nhóm lỗi sai chiếm ưu thế để đề xuất bài học, gói luyện tập hoặc bài đánh giá lại kèm lý do minh bạch.
  6. **Đánh giá lại bằng câu hỏi mới và duy trì trí nhớ:** Triển khai cơ chế rút câu hỏi chưa từng gặp khi đánh giá lại năng lực (*Re-assessment*), lưu vết tiến bộ theo thời gian và hỗ trợ lặp lại ngắt quãng mức cơ bản.
  7. **Kiểm chứng thực nghiệm đối chiếu:** Xây dựng bộ kịch bản kiểm thử biên và mô phỏng đối chiếu hiệu quả chẩn đoán của SmartLearn với phương pháp cơ sở chỉ dựa trên điểm tổng.

---

## 4. Đối tượng sử dụng và phân quyền vai trò

| Vai trò | Trách nhiệm và chức năng chính trong hệ thống |
| :--- | :--- |
| **Quản trị viên (Admin)** | Quản lý tài khoản người dùng (tạo, khóa/mở khóa, cấp quyền Giảng viên / Sinh viên); quản lý danh mục khóa học chung; cấu hình các tham số ngưỡng hệ thống (trọng số Lý thuyết/Code, ngưỡng thành thạo, ngưỡng số câu tối thiểu đạt độ tin cậy). |
| **Giảng viên (Instructor)** | Tạo khóa học lập trình, chia chủ đề và khai báo quan hệ tiên quyết (DAG); soạn bài học Markdown có khối mã nguồn (Syntax Highlighting); xây dựng ngân hàng câu hỏi 4 dạng (nhập trên UI hoặc import JSON), gắn nhãn độ khó, kỹ năng và 5 loại lỗi sai; xem Dashboard thống kê lỗ hổng và phân bố lỗi sai của lớp. |
| **Sinh viên (Student)** | Đăng ký khóa học, làm *Diagnostic Test*; học bài giảng code; làm *Topic Quiz*, *Smart Practice* và *Re-assessment* bằng câu hỏi mới; xem bản đồ năng lực (tách Lý thuyết, Code, Độ tin cậy, Tiến độ), lộ trình gợi ý có giải thích, biểu đồ tiến bộ theo thời gian và *Sổ tay lỗi sai*. |

---

## 5. Kiến trúc tổng thể và các phân hệ chức năng

Hệ thống được thiết kế theo kiến trúc 3 tầng mô-đun (*Presentation Layer* – HTML5/Bootstrap 5/JS/Highlight.js/Chart.js; *Application & Diagnostic Core Layer* – Python FastAPI; *Data Layer* – MySQL), tách riêng các mô-đun tính toán để kiểm thử đơn vị độc lập.

### 5.1. Quản lý tài khoản và phân quyền
- Đăng ký, đăng nhập/đăng xuất, băm mật khẩu (`bcrypt`), xác thực phiên làm việc và kiểm soát quyền truy cập theo 03 vai trò (Admin, Instructor, Student).

### 5.2. Quản lý khóa học lập trình, bài học và cây chủ đề tiên quyết (DAG)
- Biên soạn bài học bằng Markdown tích hợp tô màu cú pháp mã nguồn (`Highlight.js`).
- Khai báo cạnh tiên quyết một chiều giữa các chủ đề (trong cùng môn hoặc liên môn) có kiểm tra phát hiện chu trình tự động bằng DFS.
- Ghi nhận trạng thái hoàn thành bài học để tính **Tiến độ học tập $P(t)$** độc lập hoàn toàn với điểm năng lực.

### 5.3. Trắc nghiệm kiểm tra Lý thuyết & Thực hành Gõ Code kiểu CodeLearn

| Hình thức đánh giá | Trụ cột năng lực | Cơ chế tương tác & Chấm điểm tự động | Nhóm lỗi sai thường phát hiện |
| :--- | :--- | :--- | :--- |
| **1. Concept MCQ** | Lý thuyết $M_{\text{th}}(t)$ | Kiểm tra bản chất khái niệm, nguyên lý ngôn ngữ/OOP ngay sau bài đọc lý thuyết. | `Concept Error`, `Syntax Error` |
| **2. Code Tracing & Find Bug** | Lý thuyết & Đọc hiểu $M_{\text{th}}(t)$ | Cho đoạn mã 5–15 dòng, xác định Output hoặc chỉ ra dòng lỗi trong đoạn mã. | `Code Tracing Error`, `Logic Error` |
| **3. Fill-in-the-Code** | Bắc cầu Lý thuyết – Code | Điền từ khóa, điều kiện hoặc lời gọi phương thức còn thiếu. | `Syntax Error`, `Application Error` |
| **4. Interactive Coding Exercise (Kiểu CodeLearn)** | Thực hành Viết Code $M_{\text{code}}(t)$ | Giao diện chia 2 cột: Đề bài bên trái, `CodeMirror` bên phải. Chạy Python 3 qua `Pyodide Web Worker` (timeout 3s chống lặp vô hạn) và chấm qua bộ Test Cases mẫu/ẩn. | `Syntax Error` (Exception), `Logic Error` (sai Test Case), `Application Error` |

- **04 chế độ kiểm tra và luyện tập:**
  1. **Diagnostic Test:** 12–16 câu phân tầng đầu khóa theo thứ tự topo của cây chủ đề để lập hồ sơ năng lực ban đầu.
  2. **Topic Quiz:** Kiểm tra sau khi học xong một chủ đề, cân đối Lý thuyết và Code.
  3. **Re-assessment Quiz:** Đánh giá lại ưu tiên rút câu hỏi mới chưa từng làm để xác nhận năng lực thực chất.
  4. **Smart Practice & Sổ tay lỗi sai:** Rút bài luyện tập theo đúng nhóm lỗi sai chiếm ưu thế và lưu câu từng sai để tự ôn tập.

### 5.4. Phân tích năng lực học tập và theo dõi tiến bộ theo thời gian
- Hiển thị tách biệt **Năng lực Lý thuyết $M_{\text{th}}(t)$**, **Năng lực Code $M_{\text{code}}(t)$**, **Độ tin cậy đánh giá $C(t)$** và **Tiến độ đọc bài $P(t)$**.
- Lưu bản chụp năng lực (*Mastery Snapshot*) sau mỗi lần làm bài để vẽ biểu đồ xu hướng tiến bộ và sự giảm dần tỷ lệ lỗi sai qua thời gian.

### 5.5. Phát hiện lỗ hổng kiến thức và đề xuất lộ trình có giải thích
- Truy vết ngược cây tiên quyết khi điểm chủ đề thấp để chỉ ra *Root Gap* (lỗ hổng nền tảng) hoặc *Local Gap* (lỗ hổng cục bộ).
- Xếp hạng Top-3 đề xuất ưu tiên kèm câu giải thích nguyên nhân cụ thể dựa trên quan hệ tiên quyết và loại lỗi sai.

### 5.6. Lặp lại ngắt quãng cơ bản (Basic Spaced Repetition)
- Tích hợp mô hình hộp Leitner 4 mức cố định (**1 – 3 – 7 – 14 ngày**) ngay trên *Sổ tay lỗi sai* để nhắc ôn tập định kỳ các câu từng sai.

### 5.7. Thống kê và chẩn đoán lớp học cho giảng viên
- Thống kê tỷ lệ hoàn thành, điểm thành thạo trung bình Lý thuyết vs. Code theo chủ đề, cảnh báo chủ đề có tỷ lệ *Root Gap* cao và phân bố 05 loại lỗi sai của cả lớp.

---

## 6. Quy trình hoạt động khép kín và cây chủ đề mẫu

Chu trình thích ứng khép kín của SmartLearn: **Đánh giá** $\to$ **Chấm điểm, gắn nhãn 5 loại lỗi & tính $e_q$ chống học vẹt** $\to$ **Cập nhật $M_{\text{th}}, M_{\text{code}}, C(t)$** $\to$ **Truy vết lỗ hổng gốc trên DAG tiên quyết** $\to$ **Đề xuất bài học / Smart Practice kèm giải thích** $\to$ **Đánh giá lại bằng câu hỏi mới (Re-assessment)**.

```mermaid
flowchart LR
    subgraph K1["Chặng 1: Python Cơ bản"]
        T1["T1. Biến & Rẽ nhánh"] --> T2["T2. Vòng lặp for/while"]
        T2 --> T3["T3. List, Tuple, Dict"]
        T2 --> T4["T4. Hàm & Scope"]
        T3 --> T4
    end
    subgraph K2["Chặng 2: Lập trình OOP"]
        O1["O1. Class & Object"] --> O2["O2. __init__ & self"]
        O2 --> O3["O3. Tính đóng gói"]
        O2 --> O4["O4. Kế thừa & Đa hình"]
        O3 --> O4
    end
    T4 ==> O1
```

---

## 7. Thiết kế mô hình chẩn đoán năng lực và thuật toán cá nhân hóa

### 7.1. Công thức Mastery Score, Độ tin cậy, Tiến độ và Chống tăng điểm ảo

**Định nghĩa biến số (cho sinh viên $s$ tại chủ đề $t$):**
- $L_{\text{done}}(t), L_{\text{total}}(t)$: Số bài học đã hoàn thành và tổng số bài học của chủ đề $t$.
- $Q_{\text{th}}(t), Q_{\text{code}}(t)$: Tập các **câu hỏi độc nhất (unique questions)** sinh viên đã làm thuộc nhóm Lý thuyết và nhóm Code tại chủ đề $t$; đặt $U_{\text{th}}(t) = |Q_{\text{th}}(t)|$, $U_{\text{code}}(t) = |Q_{\text{code}}(t)|$.
- $N_{\min,\text{th}}, N_{\min,\text{code}}$: Ngưỡng số câu hỏi độc nhất tối thiểu để đạt độ tin cậy tối đa (mặc định: $N_{\min,\text{th}} = 3$, $N_{\min,\text{code}} = 5$).
- $w_q \in \{1, 2, 3\}$: Trọng số độ khó của câu hỏi $q$ (*Nhận biết = 1, Thông hiểu = 2, Vận dụng = 3*).
- $c_{q,\text{last}} \in \{0, 1\}$: Kết quả lần làm gần nhất của câu $q$ ($0$: sai, $1$: đúng).
- $f_q \in \{0, 1, 2, \dots\}$: Tổng số lần sinh viên từng trả lời **sai** câu $q$ trong lịch sử.

**1) Tiến độ học tập $P(t)$ (tách rời điểm năng lực):**
$$P(t) = \frac{L_{\text{done}}(t)}{L_{\text{total}}(t)} \times 100$$

**2) Độ tin cậy đánh giá $C(t) \in [0, 1]$:**
$$C(t) = 0.5 \times \min\left(1, \frac{U_{\text{th}}(t)}{N_{\min,\text{th}}}\right) + 0.5 \times \min\left(1, \frac{U_{\text{code}}(t)}{N_{\min,\text{code}}}\right)$$

**3) Điểm bằng chứng hiệu dụng $e_q$ (chống tăng điểm ảo khi làm lặp câu cũ):**
Mỗi câu hỏi độc nhất $q$ chỉ đóng góp một đầu mục bằng chứng duy nhất vào chủ đề $t$:
$$e_q = \begin{cases} 0 & \text{nếu } c_{q,\text{last}} = 0 \\ 1.0 & \text{nếu } c_{q,\text{last}} = 1 \text{ và } f_q = 0 \\ \max\left(0.50, \; \dfrac{1}{1 + 0.35 \times f_q}\right) & \text{nếu } c_{q,\text{last}} = 1 \text{ và } f_q \ge 1 \end{cases}$$
*(Hệ quả: Nếu từng làm sai câu $q$ ($f_q \ge 1$) rồi làm lại đúng chính câu đó, $e_q \le \frac{1}{1.35} \approx 0.741$, tức tối đa $74.1\% < 75\%$. Sinh viên không thể đạt trạng thái Thành thạo $\ge 75\%$ chỉ nhờ học vẹt câu cũ mà bắt buộc phải chứng minh trên câu hỏi mới trong bài Re-assessment).*

**4) Điểm Trắc nghiệm Lý thuyết $M_{\text{th}}(t)$, Thực hành Gõ Code $M_{\text{code}}(t)$ và Điểm thành thạo hiệu lực $M(t)$:**
Với bài tập gõ code $p \in P_{\text{code}}(t)$ có tỷ lệ vượt qua Test Cases tốt nhất $r_p = K_{\text{pass}}/K_{\text{total}}$ và hệ số điều chỉnh nộp sai quá 3 lần $\eta_p = \max(0.75, \frac{1}{1+0.10(f_p-3)})$ (với $f_p \le 3$ thì $\eta_p = 1.0$), đặt $e_p = r_p \cdot \eta_p$:
$$M_{\text{th}}(t) = \frac{\sum_{q \in Q_{\text{th}}(t)} w_q \cdot e_q}{\sum_{q \in Q_{\text{th}}(t)} w_q} \times 100, \qquad M_{\text{code}}(t) = \frac{\sum_{p \in P_{\text{code}}(t)} w_p \cdot e_p}{\sum_{p \in P_{\text{code}}(t)} w_p} \times 100$$
$$M_{\text{raw}}(t) = 0.40 \times M_{\text{th}}(t) + 0.60 \times M_{\text{code}}(t), \qquad M(t) = M_{\text{raw}}(t) \times C(t)$$

**Điều kiện công nhận Thành thạo (Mastered):** Phải thỏa mãn đồng thời $C(t) \ge 0.75$, $M(t) \ge 75$, $M_{\text{th}}(t) \ge 60$ và $M_{\text{code}}(t) \ge 65$.

> **Ví dụ tính toán minh họa (Chủ đề `O3: Tính đóng gói`, $N_{\min,\text{th}}=3, N_{\min,\text{code}}=5$):**
> - Sinh viên đọc xong $2/2$ bài học $\Rightarrow P(O3) = 100\%$.
> - **Lý thuyết (3 câu độc nhất):** Q1 ($w=1$, đúng lần đầu $\Rightarrow e=1.0$), Q2 ($w=2$, đúng lần đầu $\Rightarrow e=1.0$), Q3 ($w=2$, sai 1 lần rồi làm lại đúng $\Rightarrow f=1, e=0.741$).  
>   $\Rightarrow M_{\text{th}}(O3) = \frac{1(1.0) + 2(1.0) + 2(0.741)}{1+2+2} \times 100 = 89.64\%$; $C_{\text{th}} = \min(1, 3/3) = 1.00$.
> - **Code (4 câu độc nhất):** Q4 ($w=2$, đúng lần đầu $\Rightarrow e=1.0$), Q5 ($w=2$, sai $\Rightarrow e=0$), Q6 ($w=3$, sai 1 lần rồi làm lại đúng $\Rightarrow e=0.741$), Q7 ($w=3$, sai $\Rightarrow e=0$).  
>   $\Rightarrow M_{\text{code}}(O3) = \frac{2(1.0) + 0 + 3(0.741) + 0}{2+2+3+3} \times 100 = 42.23\%$; $C_{\text{code}} = \min(1, 4/5) = 0.80$.
> - **Kết quả tổng hợp:** $C(O3) = 0.5(1.00) + 0.5(0.80) = 0.90$; $M_{\text{raw}}(O3) = 0.35(89.64) + 0.65(42.23) = 58.82\%$; $M(O3) = 58.82 \times 0.90 = 52.94\%$ (**Đang tiến bộ – Vàng**, phát hiện rõ lệch kỹ năng: *vững lý thuyết 89.64% nhưng yếu code 42.23%*).

### 7.2. Thuật toán phát hiện lỗ hổng kiến thức gốc (Knowledge Gap Detection)
Trên đồ thị tiên quyết $G = (V, E)$, chỉ số tác động chặn của chủ đề $u$ là $B(u) = \frac{|\text{Desc}(u)|}{|V| - 1}$. Khi sinh viên gặp kết quả thấp tại chủ đề $v$ ($M(v) < 60$ hoặc $M_{\text{code}}(v) < 50$):
1. Duyệt ngược tập tổ tiên $\text{Anc}(v)$ theo BFS/DFS ngược.
2. Nếu tồn tại cha trực tiếp $u \in \text{Pred}(v)$ chưa đủ dữ liệu ($C(u) < 0.50$), đề xuất bài *Mini-Check* 4 câu tại $u$.
3. Xác định tập tổ tiên yếu $W(v) = \{u \in \text{Anc}(v) \mid C(u) \ge 0.50 \land (M(u) < 60 \lor M_{\text{code}}(u) < 55)\}$. Nếu $W(v) \neq \emptyset$, chọn $u^* \in W(v)$ có thứ tự topo nhỏ nhất (gần gốc nhất) làm **Root Gap**; nếu $W(v) = \emptyset$, kết luận $v$ là **Local Gap**.

### 7.3. Phân loại 05 nhóm lỗi sai lập trình
Gắn nhãn ở 2 cấp (`primary_error_type` của câu hỏi và `distractor_error_type` trên từng phương án nhiễu của câu trắc nghiệm):
1. **Concept Error:** Hiểu sai bản chất khái niệm, nguyên lý OOP/ngôn ngữ.
2. **Syntax Error:** Sai quy tắc cú pháp, từ khóa (ví dụ thiếu `self`, sai `__init__`, sai thụt lề).
3. **Logic Error:** Sai điều kiện rẽ nhánh, biên vòng lặp (`range`), hoặc đặt `return` sai vị trí.
4. **Code Tracing Error:** Theo dõi sai trạng thái biến, lời gọi `super()` hoặc tham chiếu bộ nhớ qua từng bước chạy.
5. **Application Error:** Hiểu cú pháp đơn lẻ nhưng không lắp ghép đúng đoạn mã để giải quyết yêu cầu bài toán.

### 7.4. Recommendation Engine có giải thích
Tính điểm ưu tiên chủ đề $PS(t) = \text{Base}_{\text{group}} + w_{\text{gap}}\left(1 - \frac{M(t)}{100}\right) + w_{\text{block}} B(t)$ theo 4 tầng ưu tiên: **(1) Khắc phục Root Gap $[70..100]$** $\to$ **(2) Re-assessment câu mới khi chạm trần câu cũ hoặc thiếu độ tin cậy $[55..69]$** $\to$ **(3) Củng cố Local Gap / Lệch kỹ năng $[40..54]$** $\to$ **(4) Mở khóa chủ đề mới & Ôn Leitner $[20..39]$**, sau đó ánh xạ nhóm lỗi chiếm ưu thế $\tau^*(s,t)$ sang gói bài học/luyện tập cụ thể và điền tham số vào mẫu lời giải thích tiếng Việt.

### 7.5. Re-assessment bằng câu hỏi mới & Spaced Repetition cơ bản
- **Re-assessment:** Truy vấn lọc các câu hỏi chưa có trong `student_question_states` của sinh viên theo ma trận cân đối (2 Lý thuyết + 4 Code).
- **Basic Spaced Repetition:** Hộp Leitner 4 mức (**1 – 3 – 7 – 14 ngày**) trên các câu từng làm sai; trả lời đúng tăng 1 hộp, trả lời sai quay về Hộp 1 và cập nhật $e_q = 0$.

---

## 8. Phương pháp kiểm chứng thuật toán và đối chiếu với phương pháp điểm tổng

Đối chiếu trực tiếp **SmartLearn** với **Baseline (Phương pháp truyền thống chỉ dựa trên Điểm tổng lần gần nhất và lộ trình tuyến tính)** qua 03 cấp độ:
1. **Kiểm thử biên toán học tự động (`pytest` – tối thiểu 20 test cases):** Kiểm chứng trường hợp ít dữ liệu (1/1 câu đúng), trường hợp học vẹt làm lại 100% câu cũ, và trường hợp lý thuyết 100% nhưng code 35%.
2. **Mô phỏng 04 nhóm hồ sơ người học giả lập (60 hồ sơ với năng lực ẩn $\theta_{\text{true}}$ biết trước):**
   - *P1 (Mất gốc tiên quyết)*, *P2 (Giỏi lý thuyết – Yếu code)*, *P3 (Đã có nền tảng)*, *P4 (Học vẹt câu cũ)*.
   - **Chỉ số đo lường đối chiếu:** *Root-Gap Recall* (% phát hiện đúng lỗ hổng gốc), *False Mastery Rate* (% báo đạt giả khi $\theta_{\text{true,code}} < 0.65$), *Repeat-Inflation Error* và *Redundant Step Reduction*.
3. **Khảo sát định tính quy mô nhỏ (Pilot Walkthrough với 5–8 sinh viên CNTT):** Đánh giá tính sát thực của chẩn đoán và độ dễ hiểu của lời giải thích gợi ý.

---

## 9. Phạm vi triển khai và kế hoạch 08 tuần (15 giờ/tuần – Tổng 120 giờ)

### 9.1. Phân tách phạm vi chức năng
- **Chức năng bắt buộc (Core MVP – Cam kết 100%):** Phân quyền 3 vai trò; Khóa học, cây DAG tiên quyết, bài giảng Lý thuyết Markdown + `Highlight.js`; Phân hệ Trắc nghiệm kiểm tra Lý thuyết gắn 5 loại lỗi; **Phân hệ Thực hành Gõ Code chia 2 cột kiểu CodeLearn (`CodeMirror` + `Pyodide Web Worker` chấm bộ Test Cases mẫu/ẩn tự động với timeout 3s)**; Công cụ Import JSON; Các chế độ *Diagnostic, Topic Quiz + Coding Lab, Re-assessment, Smart Practice & Sổ tay lỗi sai*; Bộ lõi *Mastery + Confidence + Gap Detection + Explainable Recommendation*; Dashboard Sinh viên & Giảng viên (`Chart.js`); Học liệu mẫu 08 chủ đề (*Python cơ bản $\to$ OOP*: ~70 câu trắc nghiệm + 18 bài tập gõ code có Test Cases) + Script kiểm chứng đối chiếu Baseline.
- **Chức năng mở rộng nhẹ (Optional Extension – Tối đa 6–8 giờ ở Tuần 6):** Lịch ôn Leitner 4 hộp (1–3–7–14 ngày) tích hợp Sổ tay lỗi sai; gợi ý từng bước 2 cấp (*Progressive Hints*) trên bài tập gõ code.
- **Hướng phát triển tương lai (Out-of-Scope trong 8 tuần):** Cụm máy chủ Online Judge biên dịch đa ngôn ngữ (C++, Java, C#) qua Docker Sandbox; Trợ lý hội thoại LLM/RAG; Mô hình Machine Learning / Deep Knowledge Tracing trên dữ liệu lớn.

### 9.2. Kế hoạch 08 tuần (15 giờ/tuần)
- **Tuần 1 (15h):** Đặc tả SRS, Use Case, thiết kế ERD MySQL (12 bảng), chốt công thức và dựng khung FastAPI + Bootstrap 5.
- **Tuần 2 (15h):** Xác thực/Phân quyền 3 vai trò; CRUD Khóa học, Chủ đề, kiểm tra DAG không chu trình; trang Bài học Markdown + `Highlight.js` + tiến độ $P(t)$.
- **Tuần 3 (15h):** Ngân hàng câu hỏi 4 dạng, gắn nhãn 5 loại lỗi + JSON Importer; giao diện làm bài và bộ chấm tự động.
- **Tuần 4 (15h):** Cài đặt mô-đun $M_{\text{th}}, M_{\text{code}}, C(t), e_q$, snapshot lịch sử; thuật toán *Knowledge Gap Detection* và *Diagnostic Test*.
- **Tuần 5 (15h):** Cài đặt *Recommendation Engine* có giải thích, chế độ *Re-assessment ưu tiên câu mới*, *Smart Practice* và *Sổ tay lỗi sai*.
- **Tuần 6 (15h):** Dashboard Sinh viên & Giảng viên (`Chart.js`); tích hợp *Leitner 4 hộp cơ bản*.
- **Tuần 7 (15h):** Hoàn thiện bộ học liệu mẫu 08 chủ đề (~90 câu hỏi); chạy `pytest` và script mô phỏng đối chiếu SmartLearn vs. Baseline.
- **Tuần 8 (15h):** Kiểm thử tích hợp, khảo sát Pilot nhỏ (5–8 sinh viên), hoàn thiện báo cáo và kịch bản bảo vệ.

---

## 10. Công nghệ dự kiến
- **Backend:** Python 3 + FastAPI
- **Cơ sở dữ liệu:** MySQL 8.x (SQLAlchemy ORM)
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Hiển thị Code & Biểu đồ:** Marked.js, Highlight.js, Chart.js
- **Kiểm thử & Mô phỏng:** Pytest

---

## 11. Kết quả dự kiến và 12. Điểm trọng tâm & Hướng phát triển
- **Kết quả:** Ứng dụng web hoàn chỉnh 3 vai trò, bộ dữ liệu liên thông *Python cơ bản $\to$ OOP*, báo cáo kiểm chứng đối chiếu Baseline và hồ sơ thiết kế kỹ thuật đầy đủ.
- **Giới hạn trung thực & Hướng phát triển:** Phiên bản 8 tuần đánh giá qua 4 dạng câu hỏi cấu trúc và bộ trọng số cấu hình theo kinh nghiệm sư phạm; giai đoạn tiếp theo mở rộng sang Docker Sandbox Code Judge, gợi ý từng bước bằng LLM/RAG và hiệu chỉnh trọng số bằng Knowledge Tracing.
