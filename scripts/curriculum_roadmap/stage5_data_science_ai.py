"""Giai đoạn 5 (PY-G5): Python cho Data Science & AI — Trọng tâm AI Engineer (Phương án B chuyên sâu)."""

from __future__ import annotations

STAGE5_COURSE: dict = {
    "code": "PY-G5",
    "title": "Lớp 5: Python cho Data Science & AI (NumPy, Pandas, EDA)",
    "description": (
        "Giai đoạn 5 trọng tâm AI Engineer trong lộ trình SmartLearn (Phương án B chuyên sâu): "
        "làm chủ NumPy (ndarray, Vectorization, Broadcasting, Axis), Pandas (DataFrame, Data Cleaning, GroupBy, Merge), "
        "Trực quan hóa dữ liệu với Matplotlib & Seaborn và thực hành hoàn chỉnh quy trình EDA thu nhỏ chuẩn ngành."
    ),
    "is_published": True,
    "topics": [
        # =====================================================================
        # TOPIC G5-T1: NumPy — Array, Broadcasting & Vectorization
        # =====================================================================
        {
            "code": "G5-T1",
            "title": "NumPy: ndarray, Vectorization, Axis & Quy tắc Broadcasting",
            "description": "Hiểu mảng đồng nhất C-contiguous, tăng tốc 50x-100x nhờ Vectorization, thao tác theo trục axis và bảng trace Broadcasting.",
            "order_index": 1,
            "prerequisites": ["PY-G4:G4-T5"],
            "lessons": [
                {
                    "title": "Bài 5.1: NumPy ndarray, Shape/Axis & Sức mạnh Vectorization",
                    "order_index": 1,
                    "estimated_minutes": 20,
                    "content_md": """# NumPy `ndarray` và Tư duy Vectorization

## 1. Giải thích bản chất
- **`list` Python** lưu mảng con trỏ tới từng object rời rạc trong RAM, nên vòng lặp tính toán trên 1 triệu số rất chậm.
- **`numpy.ndarray`** lưu dữ liệu **đồng nhất kiểu (`float32`, `int64`) liền kề nhau trong RAM** và đẩy vòng lặp xuống tầng **C/SIMD** — gọi là **Vectorization**, giúp nhanh hơn vòng lặp Python thuần từ **50× đến 100×**!
- **Quy ước trục (`axis`) trên ma trận 2D `(rows, cols)`:**
  - `axis=0`: gộp **dọc theo từng cột** (đi xuống qua các hàng).
  - `axis=1`: gộp **ngang theo từng hàng** (đi ngang qua các cột).

## 2. Cú pháp & Code mẫu (Python 3.10+ & NumPy)

```python
import numpy as np

# Ma trận điểm 3 học viên x 2 môn [Toán, Python]
scores = np.array([
    [8.0, 9.0],
    [6.5, 7.5],
    [9.5, 8.5],
], dtype=np.float64)

print("Shape:", scores.shape, "| Số chiều:", scores.ndim, "| Dtype:", scores.dtype)
print("Điểm TB từng môn (axis=0):", scores.mean(axis=0))
print("Điểm TB từng học viên (axis=1):", scores.mean(axis=1))

# Vectorization: chuẩn hóa Z-score toàn bộ ma trận KHÔNG cần 1 vòng for nào!
z_scores = (scores - scores.mean(axis=0)) / scores.std(axis=0)
print("Z-score làm tròn 2 chữ số:\n", np.round(z_scores, 2))

# Boolean Masking: lọc nhanh mọi điểm >= 8.5
print("Các điểm >= 8.5:", scores[scores >= 8.5])
```

**Output dự kiến:**
```text
Shape: (3, 2) | Số chiều: 2 | Dtype: float64
Điểm TB từng môn (axis=0): [8.         8.33333333]
Điểm TB từng học viên (axis=1): [8.5 7.  9. ]
Z-score làm tròn 2 chữ số:
 [[ 0.    1.07]
 [-1.22 -1.34]
 [ 1.22  0.27]]
Các điểm >= 8.5: [9.  9.5 8.5]
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Nhầm View vs Copy khi Slicing NumPy:** Khác với Python `list`, lát cắt `sub = arr[:3]` trong NumPy là một **VIEW** (dùng chung vùng nhớ)! Sửa `sub[0] = 99` sẽ sửa luôn `arr[0]`! Muốn tách riêng phải viết `sub = arr[:3].copy()`.
- **Dùng `and`/`or` trên mảng Boolean:** `(arr > 5) and (arr < 10)` gây `ValueError`! Phải dùng toán tử bitwise có ngoặc: `(arr > 5) & (arr < 10)`.
- **Ứng dụng AI:** Mọi lớp tính toán trong PyTorch/TensorFlow/scikit-learn đều dùng chung tư duy shape, axis và vectorization của NumPy.
""",
                },
                {
                    "title": "Bài 5.2: Quy tắc Broadcasting kèm Bảng Trace Shape & Đại số tuyến tính AI",
                    "order_index": 2,
                    "estimated_minutes": 18,
                    "content_md": """# Broadcasting và Phép toán Ma trận trong AI

## 1. Giải thích bản chất
**Broadcasting** là cơ chế cho phép NumPy thực hiện phép toán phần tử (`+`, `-`, `*`, `/`) giữa 2 mảng **khác kích thước** mà **không cần copy nhân bản dữ liệu trong RAM**.

**2 Quy tắc vàng kiểm tra Broadcasting hợp lệ:**
1. Căn thẳng hai `shape` từ **PHẢI sang TRÁI** (bổ sung `1` ở bên trái cho mảng ít chiều hơn).
2. Ở từng cặp chiều tương ứng, chúng tương thích nếu **bằng nhau** HOẶC **một trong hai bằng `1`**. Nếu không → văng `ValueError: operands could not be broadcast together`.

## 2. Bảng Trace kiểm tra Shape Broadcasting (Dry-run)

| Shape A | Shape B | Căn phải & So khớp từng chiều | Hợp lệ? | Shape kết quả |
|---|---|---|---|---|
| `(3, 4)` | `(4,)` → `(1, 4)` | `(3 vs 1 -> 3)`, `(4 vs 4 -> 4)` | **Có** | `(3, 4)` |
| `(3, 1)` | `(1, 4)` | `(3 vs 1 -> 3)`, `(1 vs 4 -> 4)` | **Có** | `(3, 4)` |
| `(3, 4)` | `(3,)` → `(1, 3)` | `(3 vs 1 -> 3)`, `(4 vs 3 -> XUNG ĐỘT!)` | **KHÔNG** | `ValueError` |
| `(3, 4)` | `(3, 1)` | `(3 vs 3 -> 3)`, `(4 vs 1 -> 4)` | **Có** | `(3, 4)` |

## 3. Cú pháp & Code mẫu: Một lớp Linear (Neural Network) bằng NumPy

```python
import numpy as np

# Batch gồm 2 mẫu, mỗi mẫu có 3 đặc trưng -> X shape (2, 3)
X = np.array([[1.0, 2.0, 3.0],
              [4.0, 5.0, 6.0]])

# Ma trận trọng số W: 3 đầu vào -> 2 neuron đầu ra -> W shape (3, 2)
W = np.array([[0.1, 0.2],
              [0.3, 0.4],
              [0.5, 0.6]])

# Vector bias cho 2 neuron -> b shape (2,)
b = np.array([0.5, -0.5])

# Nhân ma trận (@) + Broadcasting bias (2, 2) + (2,) -> (2, 2)
logits = X @ W + b
print("Logits shape:", logits.shape)
print(logits)
```

**Output dự kiến:**
```text
Logits shape: (2, 2)
[[2.7 2.3]
 [5.4 5.9]]
```

> **Lưu ý AI Engineer:** Nếu muốn trừ trung bình theo từng **hàng** (`axis=1`), nhớ truyền **`keepdims=True`** để shape là `(3, 1)` thay vì `(3,)` — nhờ đó Broadcasting `(3, 4) - (3, 1)` chạy mượt mà không lỗi shape!
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Với ma trận 2D `X` có `shape = (100, 5)` (100 mẫu, 5 đặc trưng), `X.mean(axis=0)` trả về mảng có `shape` nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`(5,)` — trung bình của từng cột đặc trưng", "distractor_error_type": None},
                        {"key": "B", "text": "`(100,)` — trung bình của từng hàng mẫu", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`(100, 5)` — giữ nguyên kích thước", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Một số vô hướng duy nhất", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`axis=0` gộp theo trục hàng (100 hàng gộp lại) nên còn lại 5 giá trị tương ứng với 5 cột.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Lý do cốt lõi giúp tính toán vector hóa trên `numpy.ndarray` nhanh hơn vòng lặp `for` trên `list` Python từ **50× đến 100×** là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "NumPy tự động chạy toàn bộ phép toán trên GPU mà không cần cấu hình", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`ndarray` lưu dữ liệu đồng nhất kiểu liền kề trong RAM và đẩy vòng lặp xuống tầng C/SIMD", "distractor_error_type": None},
                        {"key": "C", "text": "NumPy nén số thực `float64` thành chuỗi ký tự ngắn hơn", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`ndarray` bỏ qua bước kiểm tra tràn bộ nhớ nên không tốn thời gian", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Python `list` lưu con trỏ tới từng object rời rạc, còn `ndarray` lưu vùng nhớ C-contiguous đồng nhất kiểu và thực thi bằng vòng lặp C/SIMD cực nhanh.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Cặp kích thước (`shape`) nào sau đây **KHÔNG THỂ** Broadcasting với nhau trong NumPy?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`(3, 4)` và `(3,)`", "distractor_error_type": None},
                        {"key": "B", "text": "`(3, 4)` và `(4,)`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`(3, 4)` và `(3, 1)`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`(3, 1)` và `(1, 4)`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Căn phải `(3, 4)` với `(1, 3)`: chiều cuối là `4` và `3` (khác nhau và không có chiều nào bằng `1`) -> `ValueError`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã NumPy sau sử dụng Broadcasting cộng ma trận `(2, 3)` với vector `(3,)`. Giá trị in ra là bao nhiêu?",
                    "code_snippet": "a = np.array([[1, 2, 3], [4, 5, 6]])\nb = np.array([10, 20, 30])\nprint((a + b)[1, 1])",
                    "options_json": [
                        {"key": "A", "text": "`12`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`25`", "distractor_error_type": None},
                        {"key": "C", "text": "`22`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `ValueError` vì khác `ndim`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Vector `b = [10, 20, 30]` được broadcast cộng vào từng hàng: hàng 1 trở thành `[4+10, 5+20, 6+30] = [14, 25, 36]`, nên phần tử `[1, 1]` bằng `25`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Với hai ma trận NumPy 2D `A` và `B` cùng có `shape = (2, 2)`, sự khác biệt giữa `A * B` và `A @ B` là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Cả hai đều thực hiện nhân ma trận đại số tuyến tính giống hệt nhau", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`A * B` là nhân ma trận, còn `A @ B` là nhân từng phần tử", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`A * B` là nhân từng phần tử tương ứng (element-wise/Hadamard), còn `A @ B` là nhân ma trận chuẩn (`np.matmul`)", "distractor_error_type": None},
                        {"key": "D", "text": "`A @ B` chỉ dùng cho vector 1 chiều, không dùng được cho ma trận 2D", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Trong NumPy, toán tử `*` luôn là element-wise (có Broadcasting), còn `@` là phép nhân ma trận tiêu chuẩn của đại số tuyến tính.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Trong NumPy, đoạn mã sau in ra giá trị `arr[0]` bằng bao nhiêu?",
                    "code_snippet": "arr = np.array([10, 20, 30, 40])\nsub = arr[:2]\nsub[0] = 999\nprint(arr[0])",
                    "options_json": [
                        {"key": "A", "text": "`999` (vì slicing trong NumPy trả về View dùng chung bộ nhớ)", "distractor_error_type": None},
                        {"key": "B", "text": "`10` (vì slicing luôn tạo bản copy như Python list)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Báo lỗi `TypeError` vì `sub` bất biến", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`20`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khác với `list` Python, NumPy slicing trả về một **View** trỏ thẳng vào bộ đệm gốc. Muốn độc lập phải gọi `.copy()`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền toán tử chuẩn Python 3.10+/NumPy vào chỗ `___` để thực hiện **nhân ma trận (Matrix Multiplication)** giữa `X` và `W`:",
                    "code_snippet": "logits = X ___ W + b",
                    "options_json": None,
                    "correct_answer": "@",
                    "explanation_md": "Toán tử `@` thực hiện nhân ma trận (`np.matmul`), khác với `*` là nhân từng phần tử (element-wise).",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên hàm NumPy vào chỗ `___` để giới hạn (cắt biên) toàn bộ giá trị của mảng `scores` nằm trong đoạn `[0, 100]`:",
                    "code_snippet": "bounded = np.___(scores, 0, 100)",
                    "options_json": None,
                    "correct_answer": "clip",
                    "explanation_md": "`np.clip(arr, a_min, a_max)` ép mọi phần tử nhỏ hơn `a_min` lên `a_min` và lớn hơn `a_max` xuống `a_max` theo kiểu vector hóa.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn lọc Boolean Masking trong NumPy dưới đây gây `ValueError: The truth value of an array is ambiguous`. Sửa thế nào?",
                    "code_snippet": "mask = (arr >= 5) and (arr <= 10)",
                    "options_json": [
                        {"key": "A", "text": "Thay `and` bằng toán tử bitwise `&`: `(arr >= 5) & (arr <= 10)`", "distractor_error_type": None},
                        {"key": "B", "text": "Bỏ các dấu ngoặc đơn quanh phép so sánh", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Thay `and` bằng `&&`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Viết `5 <= arr <= 10`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trên mảng NumPy/Pandas, phải dùng `&` (AND), `|` (OR), `~` (NOT) kèm dấu ngoặc đơn quanh từng điều kiện.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã NumPy mô phỏng hàm kích hoạt ReLU với `np.where` sau in ra kết quả bao nhiêu?",
                    "code_snippet": "x = np.array([-2, 0, 3, -5, 4])\nrelu = np.where(x > 0, x, 0)\nprint(int(relu.sum()))",
                    "options_json": [
                        {"key": "A", "text": "`0`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`14`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`7`", "distractor_error_type": None},
                        {"key": "D", "text": "`-7`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`np.where(x > 0, x, 0)` biến các số `<= 0` thành `0`, thu được `[0, 0, 3, 0, 4]` với tổng bằng `7`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn code muốn trừ mỗi hàng của ma trận `M` (shape `(3, 4)`) cho trung bình của chính hàng đó nhưng báo lỗi Broadcasting `(3, 4)` và `(3,)`. Sửa thế nào?",
                    "code_snippet": "centered = M - M.mean(axis=1)",
                    "options_json": [
                        {"key": "A", "text": "Thêm `keepdims=True`: `centered = M - M.mean(axis=1, keepdims=True)`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `axis=1` thành `axis=0`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Đổi `-` thành `/`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Gọi `M.mean(axis=1).copy()`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`keepdims=True` giữ shape là `(3, 1)` thay vì `(3,)`, giúp Broadcasting `(3, 4) - (3, 1)` hợp lệ.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi chuẩn hóa Z-score theo cột trên ma trận đặc trưng `X`, một cột hằng số `[5.0, 5.0, 5.0]` có `std == 0` khiến kết quả toàn `nan`. Cách sửa vector hóa an toàn với NumPy là gì?",
                    "code_snippet": "std = X.std(axis=0)\nz = (X - X.mean(axis=0)) / std",
                    "options_json": [
                        {"key": "A", "text": "Thay `X.std(axis=0)` bằng `X.std(axis=1)`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "Bỏ phép chia cho `std` với toàn bộ các cột", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Gọi `X.copy()` trước khi tính `std`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Dùng `safe_std = np.where(std == 0, 1.0, std)` rồi `np.where(std == 0, 0.0, (X - mean) / safe_std)`", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Thay mẫu bằng `1.0` ở vị trí `std == 0` rồi đặt Z-score về `0.0` bằng `np.where` giúp loại bỏ hoàn toàn `RuntimeWarning` chia 0 và giá trị `nan`.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 5.1: Lọc ngưỡng bằng Boolean Masking & Cắt biên (Clipping) với NumPy",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên NumPy thật qua Pyodide / Python Server)*
Viết hàm `clean_sensor_readings(readings: list[float], low: float, high: float) -> dict` sử dụng **NumPy** (`import numpy as np`) để làm sạch dữ liệu cảm biến IoT:
1. Chuyển `readings` thành mảng `np.asarray(readings, dtype=np.float64)`. Nếu mảng rỗng → trả về `{"clipped": [], "out_of_range_count": 0, "mean_after": 0.0}`.
2. Dùng **Boolean Masking** `(arr < low) | (arr > high)` để đếm số phần tử nằm ngoài đoạn `[low, high]`.
3. Dùng **`np.clip(arr, low, high)`** (hoặc `np.where`) để cắt biên mọi phần tử về trong đoạn `[low, high]`.
4. Trả về `dict` gồm 3 khóa với kiểu dữ liệu Python chuẩn (`list[float]`, `int`, `float`, làm tròn 2 chữ số thập phân):
   - `"clipped"`: danh sách giá trị sau khi cắt biên
   - `"out_of_range_count"`: số phần tử bị cắt biên
   - `"mean_after"`: trung bình của mảng sau khi cắt biên.""",
                    "starter_code": """import numpy as np


def clean_sensor_readings(readings: list[float], low: float, high: float) -> dict:
    # Dùng NumPy Boolean Masking và np.clip để xử lý mảng readings
    pass
""",
                    "solution_code": """import numpy as np


def clean_sensor_readings(readings: list[float], low: float, high: float) -> dict:
    arr = np.asarray(readings, dtype=np.float64)
    if arr.size == 0:
        return {"clipped": [], "out_of_range_count": 0, "mean_after": 0.0}
    out_mask = (arr < low) | (arr > high)
    out_count = int(out_mask.sum())
    clipped = np.clip(arr, low, high)
    return {
        "clipped": [round(float(x), 2) for x in clipped.tolist()],
        "out_of_range_count": out_count,
        "mean_after": round(float(clipped.mean()), 2),
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Tạo mask ngoại biên bằng `out_mask = (arr < low) | (arr > high)` rồi đếm bằng `int(out_mask.sum())`.",
                    "hint_level_2": "Gọi `clipped = np.clip(arr, low, high)` và chuyển về kiểu Python chuẩn bằng `float(...)`, `int(...)`, `.tolist()`.",
                    "primary_error_type": "syntax",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "print(clean_sensor_readings([10.0, 25.5, -5.0, 120.0, 50.0], 0.0, 100.0))",
                            "expected_output": "{'clipped': [10.0, 25.5, 0.0, 100.0, 50.0], 'out_of_range_count': 2, 'mean_after': 37.1}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: cắt biên cả cận dưới (-5) và cận trên (120)",
                        },
                        {
                            "input_data": "print(clean_sensor_readings([10, 20, 30], 0, 50))",
                            "expected_output": "{'clipped': [10.0, 20.0, 30.0], 'out_of_range_count': 0, 'mean_after': 20.0}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: mọi giá trị đều hợp lệ",
                        },
                        {
                            "input_data": "print(clean_sensor_readings([], 0, 100))",
                            "expected_output": "{'clipped': [], 'out_of_range_count': 0, 'mean_after': 0.0}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: mảng rỗng",
                        },
                        {
                            "input_data": "print(clean_sensor_readings([-10, -2, 105, 200], 0, 100))",
                            "expected_output": "{'clipped': [0.0, 0.0, 100.0, 100.0], 'out_of_range_count': 4, 'mean_after': 50.0}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 100% giá trị nằm ngoài biên",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.2: Chuẩn hóa Z-Score theo Cột (Axis=0) với NumPy Vectorization",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên NumPy thật qua Pyodide / Python Server)*
Viết hàm `standardize_columns(matrix: list[list[float]]) -> list[list[float]]` sử dụng **NumPy** (`import numpy as np`) để chuẩn hóa Z-score cho **từng cột đặc trưng (`axis=0`)** của ma trận 2D `(N, D)`:
- Công thức: `Z = (X - mean(axis=0)) / std(axis=0)` (độ lệch chuẩn tổng thể `ddof=0` mặc định của NumPy).
- Nếu `matrix` rỗng → trả về `[]`.
- Nếu một cột có `std == 0` (cột hằng số), toàn bộ cột đó sau chuẩn hóa phải bằng `0.0` (dùng `np.where` để tránh `NaN` do chia cho 0).
- Chuyển kết quả về `list[list[float]]` chuẩn Python, làm tròn **4 chữ số thập phân** (đổi `-0.0` thành `0.0`).""",
                    "starter_code": """import numpy as np


def standardize_columns(matrix: list[list[float]]) -> list[list[float]]:
    # Tính mean, std theo axis=0 và chuẩn hóa Z-score bằng Broadcasting + np.where
    pass
""",
                    "solution_code": """import numpy as np


def standardize_columns(matrix: list[list[float]]) -> list[list[float]]:
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.size == 0:
        return []
    mean = arr.mean(axis=0)
    std = arr.std(axis=0)
    safe_std = np.where(std == 0.0, 1.0, std)
    z = np.where(std == 0.0, 0.0, (arr - mean) / safe_std)
    out: list[list[float]] = []
    for row in z.tolist():
        out.append([0.0 if round(float(v), 4) == 0.0 else round(float(v), 4) for v in row])
    return out
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Tính `mean = arr.mean(axis=0)` và `std = arr.std(axis=0)` rồi dùng Broadcasting `(arr - mean) / safe_std`.",
                    "hint_level_2": "Bảo vệ cột hằng số bằng `safe_std = np.where(std == 0.0, 1.0, std)` và `np.where(std == 0.0, 0.0, ...)`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "print(standardize_columns([[8.0, 9.0], [6.5, 7.5], [9.5, 8.5]]))",
                            "expected_output": "[[0.0, 1.069], [-1.2247, -1.3363], [1.2247, 0.2673]]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đúng ma trận điểm 3x2 trong bài giảng 5.1",
                        },
                        {
                            "input_data": "print(standardize_columns([[5.0, 10.0], [5.0, 20.0]]))",
                            "expected_output": "[[0.0, -1.0], [0.0, 1.0]]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: cột đầu có std = 0",
                        },
                        {
                            "input_data": "print(standardize_columns([]))",
                            "expected_output": "[]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: ma trận rỗng",
                        },
                        {
                            "input_data": "print(standardize_columns([[1, 2, 3], [1, 2, 3]]))",
                            "expected_output": "[[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: toàn bộ các cột đều là hằng số",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.3: Lớp Linear + Kích hoạt ReLU bằng Nhân Ma trận (@) & Broadcasting",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên NumPy thật qua Pyodide / Python Server)*
Viết hàm `linear_relu_forward(X: list[list[float]], W: list[list[float]], bias: list[float]) -> list[list[float]]` sử dụng **NumPy** (`import numpy as np`) để tính một lớp mạng nơ-ron hoàn chỉnh:
$$Y = \\text{ReLU}(X @ W + b) = \\max(0, X @ W + b)$$
- `X` có kích thước `(N, D)` (N mẫu, D đặc trưng).
- `W` có kích thước `(D, M)` (ma trận trọng số).
- `bias` có kích thước `(M,)` được **Broadcasting** cộng vào từng hàng của `X @ W`.
- Áp dụng hàm kích hoạt **ReLU** bằng `np.maximum(0.0, logits)`.
- Trả về `list[list[float]]` chuẩn Python làm tròn **4 chữ số thập phân**.""",
                    "starter_code": """import numpy as np


def linear_relu_forward(
    X: list[list[float]],
    W: list[list[float]],
    bias: list[float],
) -> list[list[float]]:
    # Tính logits = X @ W + bias bằng NumPy và áp dụng ReLU np.maximum(0.0, logits)
    pass
""",
                    "solution_code": """import numpy as np


def linear_relu_forward(
    X: list[list[float]],
    W: list[list[float]],
    bias: list[float],
) -> list[list[float]]:
    x_arr = np.asarray(X, dtype=np.float64)
    w_arr = np.asarray(W, dtype=np.float64)
    b_arr = np.asarray(bias, dtype=np.float64)
    logits = x_arr @ w_arr + b_arr
    activated = np.maximum(0.0, logits)
    return [
        [0.0 if round(float(v), 4) == 0.0 else round(float(v), 4) for v in row]
        for row in activated.tolist()
    ]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Chuyển `X`, `W`, `bias` sang `np.asarray(..., dtype=np.float64)` rồi tính `logits = x_arr @ w_arr + b_arr`.",
                    "hint_level_2": "Dùng `np.maximum(0.0, logits)` để đặt mọi giá trị âm về `0.0` (ReLU).",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "X=[[1.0,2.0,3.0],[4.0,5.0,6.0]]\nW=[[0.1,0.2],[0.3,0.4],[0.5,0.6]]\nb=[0.5,-0.5]\nprint(linear_relu_forward(X, W, b))",
                            "expected_output": "[[2.7, 2.3], [5.4, 5.9]]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đúng ví dụ bài giảng 5.2 (logits dương)",
                        },
                        {
                            "input_data": "print(linear_relu_forward([[1.0, -2.0]], [[1.0, -1.0], [2.0, 1.0]], [0.0, -5.0]))",
                            "expected_output": "[[0.0, 0.0]]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: toàn bộ logits âm bị ReLU cắt về 0.0",
                        },
                        {
                            "input_data": "print(linear_relu_forward([[1, 0], [0, 1]], [[5, -6], [-7, 8]], [0, 1]))",
                            "expected_output": "[[5.0, 0.0], [0.0, 9.0]]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: ma trận đơn vị pha trộn âm/dương",
                        },
                        {
                            "input_data": "print(linear_relu_forward([[2.0, 3.0]], [[1.0], [-1.0]], [10.0]))",
                            "expected_output": "[[9.0]]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 1 mẫu -> 1 đầu ra",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.4: Ma trận Tương đồng Cosine (Cosine Similarity) cho Embedding AI",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên NumPy thật qua Pyodide / Python Server)*
Trong các hệ thống tìm kiếm ngữ nghĩa (RAG / Embedding Search), AI Engineer cần tính nhanh **Ma trận tương đồng Cosine** kích thước `(N, N)` giữa `N` vector biểu diễn (embeddings) mà **không dùng vòng lặp lồng nhau**:
Viết hàm `cosine_similarity_matrix(embeddings: list[list[float]]) -> list[list[float]]` dùng **NumPy** (`import numpy as np`):
1. Nếu `embeddings` rỗng → trả về `[]`.
2. Tính chuẩn Euclidean (L2 norm) của từng hàng: `norms = np.linalg.norm(E, axis=1, keepdims=True)`.
3. Chuẩn hóa từng vector về đơn vị (`unit = E / safe_norms`, trong đó vector 0 giữ nguyên là vector 0 nhờ `np.where(norms == 0.0, 1.0, norms)`).
4. Tính ma trận tương đồng bằng một phép nhân ma trận duy nhất: `sim = unit @ unit.T`.
5. Trả về `list[list[float]]` chuẩn Python làm tròn **4 chữ số thập phân** (đổi `-0.0` thành `0.0`).""",
                    "starter_code": """import numpy as np


def cosine_similarity_matrix(embeddings: list[list[float]]) -> list[list[float]]:
    # Chuẩn hóa từng hàng bằng np.linalg.norm(..., axis=1, keepdims=True) rồi tính unit @ unit.T
    pass
""",
                    "solution_code": """import numpy as np


def cosine_similarity_matrix(embeddings: list[list[float]]) -> list[list[float]]:
    E = np.asarray(embeddings, dtype=np.float64)
    if E.size == 0:
        return []
    norms = np.linalg.norm(E, axis=1, keepdims=True)
    safe_norms = np.where(norms == 0.0, 1.0, norms)
    unit = E / safe_norms
    sim = unit @ unit.T
    return [
        [0.0 if round(float(v), 4) == 0.0 else round(float(v), 4) for v in row]
        for row in sim.tolist()
    ]
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Nhớ truyền `axis=1, keepdims=True` vào `np.linalg.norm` để shape là `(N, 1)`, chia Broadcasting `(N, D) / (N, 1)` hợp lệ.",
                    "hint_level_2": "Sau khi có `unit` (mỗi hàng có độ dài 1 hoặc 0), tích vô hướng từng cặp chính là `unit @ unit.T`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "print(cosine_similarity_matrix([[1, 0], [0, 1], [1, 1]]))",
                            "expected_output": "[[1.0, 0.0, 0.7071], [0.0, 1.0, 0.7071], [0.7071, 0.7071, 1.0]]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: các vector trực giao (0.0) và góc 45 độ (0.7071)",
                        },
                        {
                            "input_data": "print(cosine_similarity_matrix([[3, 4], [-3, -4]]))",
                            "expected_output": "[[1.0, -1.0], [-1.0, 1.0]]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: hai vector ngược hướng hoàn toàn (-1.0)",
                        },
                        {
                            "input_data": "print(cosine_similarity_matrix([[0, 0], [1, 0]]))",
                            "expected_output": "[[0.0, 0.0], [0.0, 1.0]]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: xử lý an toàn vector 0 (norm = 0)",
                        },
                        {
                            "input_data": "print(cosine_similarity_matrix([]))",
                            "expected_output": "[]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: danh sách embedding rỗng",
                        },
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G5-T2: Pandas — DataFrame, Cleaning, GroupBy & Merge
        # =====================================================================
        {
            "code": "G5-T2",
            "title": "Pandas: DataFrame, Làm sạch dữ liệu (Cleaning), GroupBy & Merge",
            "description": "Thao tác bảng dữ liệu bằng .loc/.iloc, xử lý thiếu/trùng/ngoại lai, tổng hợp GroupBy và ghép bảng Merge giống SQL.",
            "order_index": 2,
            "prerequisites": ["G5-T1"],
            "lessons": [
                {
                    "title": "Bài 5.3: Pandas DataFrame, .loc/.iloc & Quy trình Làm sạch Dữ liệu (Cleaning)",
                    "order_index": 1,
                    "estimated_minutes": 20,
                    "content_md": """# Pandas `DataFrame` và Làm sạch Dữ liệu (Data Cleaning)

## 1. Giải thích bản chất
- **80% thời gian của Data Scientist / AI Engineer** nằm ở bước làm sạch và chuẩn bị dữ liệu (Garbage In → Garbage Out!).
- **Pandas `DataFrame`** là bảng dữ liệu 2 chiều có nhãn hàng (`index`) và nhãn cột (`columns`), xây dựng trực tiếp trên nền NumPy.
- **Phân biệt `.loc` và `.iloc`:**
  - `.loc[row_label, col_name]`: truy cập theo **tên nhãn** (và bao gồm cả cận phải khi slice!).
  - `.iloc[row_pos, col_pos]`: truy cập theo **vị trí số nguyên** giống Python list (nửa mở `[start, stop)`).

## 2. Cú pháp & Code mẫu (Python 3.10+ & Pandas)

```python
import numpy as np
import pandas as pd

# Tạo bảng dữ liệu khách hàng thô có đủ lỗi thường gặp: trùng lặp, thiếu giá trị (NaN), giá âm
raw_df = pd.DataFrame({
    "order_id": [101, 102, 102, 103, 104],
    "city": ["  hà nội", "TP.HCM", "TP.HCM", "Đà Nẵng", "Hà Nội"],
    "amount": [500_000, np.nan, np.nan, -100_000, 750_000],
})

# Quy trình làm sạch chuẩn bằng Method Chaining (không sửa đè khó kiểm soát)
clean_df = (
    raw_df
    .drop_duplicates(subset=["order_id"])
    .assign(
        city=lambda d: d["city"].str.strip().str.title(),
        amount=lambda d: d["amount"].where(d["amount"] > 0, np.nan),
    )
)
# Điền giá trị thiếu bằng trung vị (median ít bị kéo lệch bởi outlier hơn mean!)
clean_df["amount"] = clean_df["amount"].fillna(clean_df["amount"].median())
print(clean_df)
```

**Output dự kiến:**
```text
   order_id     city    amount
0       101   Hà Nội  500000.0
1       102   Tp.Hcm  625000.0
3       103  Đà Nẵng  625000.0
4       104   Hà Nội  750000.0
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Cảnh báo kinh điển `SettingWithCopyWarning`:** Xảy ra khi viết gán chuỗi hai lần ngoặc vuông `df[df["age"] > 18]["status"] = "Adult"`.
  - *Cách sửa chuẩn:* Dùng 1 lần `.loc`: `df.loc[df["age"] > 18, "status"] = "Adult"`, hoặc gọi `.copy()` khi tách DataFrame con!
- **Dùng `df.iterrows()` để tính cột mới:** Cực chậm! Hãy dùng phép toán vector hóa (`df["total"] = df["price"] * df["qty"]`) hoặc `np.where()`.
""",
                },
                {
                    "title": "Bài 5.4: Phân tích Tổng hợp với GroupBy & Ghép bảng Merge (SQL-style)",
                    "order_index": 2,
                    "estimated_minutes": 18,
                    "content_md": """# `GroupBy` (Split–Apply–Combine) và `Merge` trong Pandas

## 1. Giải thích bản chất
- **`groupby`:** Thực hiện mô hình **Split → Apply → Combine**: tách bảng thành từng nhóm theo khóa (ví dụ `city` hoặc `category`) → tính hàm tổng hợp (`sum`, `mean`, `count`, `nunique`) → ghép lại thành bảng tóm tắt.
- **`pd.merge(left, right, on="key", how=...)`:** Ghép hai bảng dữ liệu giống hệt câu lệnh `JOIN` trong SQL (`inner`, `left`, `right`, `outer`).

## 2. Cú pháp & Code mẫu (Python 3.10+ & Pandas)

```python
import pandas as pd

orders = pd.DataFrame({
    "order_id": [1, 2, 3, 4],
    "user_id": [10, 20, 10, 30],
    "amount": [300, 500, 700, 200],
})
users = pd.DataFrame({
    "user_id": [10, 20],
    "segment": ["VIP", "Regular"],
})

# 1. Left Merge: giữ mọi đơn hàng kể cả user chưa có hồ sơ phân khúc
merged = pd.merge(orders, users, on="user_id", how="left")
merged["segment"] = merged["segment"].fillna("Guest")

# 2. GroupBy với named aggregations (cực sạch, dễ đọc)
summary = (
    merged.groupby("segment", as_index=False)
    .agg(
        order_count=("order_id", "count"),
        total_revenue=("amount", "sum"),
        avg_order=("amount", "mean"),
    )
    .sort_values("total_revenue", ascending=False)
)
print(summary)
```

**Output dự kiến:**
```text
   segment  order_count  total_revenue  avg_order
2      VIP            2           1000      500.0
1  Regular            1            500      500.0
0    Guest            1            200      200.0
```

## 3. Lỗi thường gặp (Pitfalls)
- **Mất bản ghi âm thầm khi dùng `how="inner"` (mặc định của `pd.merge`):** Nếu bảng bên phải thiếu vài `user_id`, các đơn hàng tương ứng bị loại bỏ mà không hề cảnh báo! Hãy luôn chỉ định rõ `how="left"` và dùng `validate="many_to_one"` khi ghép khóa chính để tránh nhân bản dòng ngoài ý muốn!
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Sự khác biệt cốt lõi giữa `df.loc` và `df.iloc` trong Pandas là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`.loc` truy cập theo tên nhãn (label), còn `.iloc` truy cập theo vị trí số nguyên (integer position)", "distractor_error_type": None},
                        {"key": "B", "text": "`.loc` chỉ đọc hàng, `.iloc` chỉ đọc cột", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`.loc` nhanh hơn `.iloc` 100 lần", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`.iloc` chỉ dùng được khi cột có kiểu số nguyên", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`loc` = label-based indexing; `iloc` = integer-location based indexing.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Tại sao không nên dùng vòng lặp `df.iterrows()` để tính cột `total = price * qty` trên DataFrame có 1 triệu dòng?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`df.iterrows()` không hỗ trợ đọc cột kiểu số thực", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`iterrows()` lặp từng hàng ở tầng Python rất chậm; nên dùng phép toán vector hóa `df['price'] * df['qty']`", "distractor_error_type": None},
                        {"key": "C", "text": "`iterrows()` tự động xóa các dòng có giá trị `0`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`iterrows()` chỉ chạy được trên DataFrame dưới 100 dòng", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Mỗi bước lặp `iterrows()` tạo ra một đối tượng `Series` mới ở tầng Python, chậm gấp hàng chục đến hàng trăm lần phép toán vector hóa trên cột.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi dữ liệu thu nhập/giá nhà có nhiều **giá trị ngoại lai (outliers)** cực lớn, nên điền giá trị thiếu (`NaN`) bằng đại lượng nào ổn định hơn?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Trung vị (`median`), vì không bị kéo lệch mạnh bởi giá trị ngoại lai", "distractor_error_type": None},
                        {"key": "B", "text": "Giá trị lớn nhất (`max`)", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Luôn điền bằng `0` cho mọi cột số", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Trung bình cộng (`mean`), vì miễn nhiễm với outlier", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`mean` rất nhạy cảm với outlier, còn `median` (giá trị ở giữa sau khi sắp xếp) bền vững hơn nhiều trên dữ liệu phân phối lệch.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Trong `pd.merge(orders, users, on='user_id', how=...)`, muốn giữ **tất cả các dòng của bảng `orders`** kể cả khi `user_id` không có trong bảng `users`, ta truyền `how` bằng gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`'left'`", "distractor_error_type": None},
                        {"key": "B", "text": "`'inner'`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`'right'`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "`'cross'`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`how='left'` tương ứng `LEFT JOIN` trong SQL: giữ nguyên mọi bản ghi bên trái (`orders`) và điền `NaN` cho các cột bên phải không khớp.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã Pandas sau in ra hai số nào? (Lưu ý quy tắc cận phải của `.loc` và `.iloc`!)",
                    "code_snippet": "s = pd.Series([10, 20, 30, 40], index=['a', 'b', 'c', 'd'])\nprint(len(s.loc['a':'c']), len(s.iloc[0:2]))",
                    "options_json": [
                        {"key": "A", "text": "`2 2`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`3 3`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`3 2`", "distractor_error_type": None},
                        {"key": "D", "text": "`2 3`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Slicing theo nhãn `.loc['a':'c']` **bao gồm cả cận phải** (`a, b, c` -> 3 phần tử), còn `.iloc[0:2]` nửa mở `[0, 2)` giống Python list -> 2 phần tử.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Truyền `validate='many_to_one'` vào `pd.merge(orders, users, on='user_id', how='left', validate='many_to_one')` giúp phòng ngừa rủi ro dữ liệu nghiêm trọng nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Tự động điền giá trị thiếu trong cột `amount` bằng trung vị", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Sắp xếp kết quả theo thứ tự giảm dần của `user_id`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Chuyển đổi tự động kiểu `str` sang `int` cho cột khóa", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Phát hiện sớm nếu bảng `users` bị trùng khóa `user_id`, tránh nhân bản dòng đơn hàng ngoài ý muốn", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "`validate='many_to_one'` đảm bảo khóa ghép ở bảng bên phải (`users`) là duy nhất; nếu bị trùng sẽ ném `MergeError` thay vì âm thầm nhân đôi doanh thu!",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền phương thức Pandas vào chỗ `___` để thay thế toàn bộ giá trị thiếu (`NaN`) trong cột `age` bằng giá trị trung vị `med`:",
                    "code_snippet": "df['age'] = df['age'].___(med)",
                    "options_json": None,
                    "correct_answer": "fillna",
                    "explanation_md": "`.fillna(value)` thay thế mọi giá trị `NaN`/`None` bằng giá trị chỉ định.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền phương thức Pandas vào chỗ `___` để gom nhóm các đơn hàng theo cột `'city'` trước khi tính tổng doanh thu:",
                    "code_snippet": "rev_by_city = df.___('city')['amount'].sum()",
                    "options_json": None,
                    "correct_answer": "groupby",
                    "explanation_md": "`df.groupby('city')` thực hiện bước Split theo từng thành phố để áp dụng các phép tổng hợp như `.sum()`, `.mean()`, `.agg()`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn code muốn loại bỏ các dòng trùng lặp khỏi `df`, nhưng sau đó `len(df)` vẫn không đổi. Tại sao?",
                    "code_snippet": "df.drop_duplicates()\nprint(len(df))",
                    "options_json": [
                        {"key": "A", "text": "`drop_duplicates()` trả về DataFrame mới chứ không sửa `df` gốc; phải gán lại `df = df.drop_duplicates()`", "distractor_error_type": None},
                        {"key": "B", "text": "Phải gọi `df.unique()` thay cho `drop_duplicates()`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "`len(df)` đếm cả các dòng đã xóa", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Cần gọi `df.reset_index()` trước `drop_duplicates()`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Hầu hết phương thức Pandas trả về đối tượng mới; hãy luôn gán lại `df = df.drop_duplicates()`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã Pandas sau dùng `.count()` sau `groupby` trên cột có giá trị `None`. Kết quả in ra là gì?",
                    "code_snippet": "df = pd.DataFrame({'k': ['A', 'A', 'B'], 'v': [10, None, 20]})\nprint(df.groupby('k')['v'].count().to_dict())",
                    "options_json": [
                        {"key": "A", "text": "`{'A': 2, 'B': 1}`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`{'A': 1, 'B': 1}`", "distractor_error_type": None},
                        {"key": "C", "text": "`{'A': 10, 'B': 20}`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError` vì có `None`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`.count()` chỉ đếm các giá trị **khác `NaN`** (nhóm `'A'` chỉ có `10`, bỏ qua `None`), khác với `.size()` đếm mọi dòng kể cả `NaN`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Câu lệnh cập nhật có điều kiện trong Pandas sau đây phát sinh `SettingWithCopyWarning` (hoặc không ghi đè trong Pandas Copy-on-Write). Cách viết đúng là gì?",
                    "code_snippet": "df[df['score'] >= 5]['status'] = 'Pass'",
                    "options_json": [
                        {"key": "A", "text": "Dùng một phép lập chỉ mục `.loc`: `df.loc[df['score'] >= 5, 'status'] = 'Pass'`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `['status']` thành `.status`", "distractor_error_type": "application"},
                        {"key": "C", "text": "Thêm `inplace=True` vào cuối dòng", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Dùng vòng lặp `for i in range(len(df)):` để gán từng ô", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chained indexing `df[cond][col] = val` gán lên bản copy tạm. Luôn dùng `df.loc[cond, col] = val`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi ghép bảng `orders` và `users` bằng câu lệnh sau, báo cáo doanh thu bị **hụt mất 15%** do các đơn hàng của khách vãng lai chưa có trong bảng `users` bị biến mất. Nguyên nhân và cách sửa?",
                    "code_snippet": "merged = pd.merge(orders, users, on='user_id')",
                    "options_json": [
                        {"key": "A", "text": "Phải đổi thứ tự `users` lên trước `orders`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "Phải gọi `orders.drop_duplicates()` trước khi merge", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Mặc định `how='inner'` loại bỏ các `user_id` không khớp; hãy truyền `how='left'` rồi điền `'Guest'` bằng `.fillna()`", "distractor_error_type": None},
                        {"key": "D", "text": "Truyền `how='right'` để giữ toàn bộ bảng `orders`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`pd.merge` mặc định `how='inner'` nên âm thầm bỏ mọi đơn hàng có `user_id` vắng mặt trong `users`. Dùng `how='left'` để giữ đủ 100% đơn hàng.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 5.5: Điền giá trị thiếu (Median Imputation) & Lọc DataFrame với Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas thật qua Pyodide / Python Server)*
Viết hàm `impute_and_filter(records: list[dict], min_score: float) -> list[dict]` sử dụng **Pandas** (`import pandas as pd`):
- Mỗi phần tử trong `records` có dạng `{"name": str, "score": float | None}`.
1. Nếu `records` rỗng → trả về `[]`.
2. Tạo `df = pd.DataFrame(records)`, tính trung vị `med = df["score"].median()` (nếu toàn bộ đều thiếu `pd.isna(med)` thì dùng `0.0`).
3. Điền giá trị thiếu bằng `df["score"] = df["score"].fillna(med).astype(float)`.
4. Lọc các học viên có `score >= min_score` và sắp xếp giảm dần theo `score`, nếu bằng điểm thì tăng dần theo `name` (`sort_values(by=["score", "name"], ascending=[False, True])`).
5. Trả về `list[dict]` với khóa `"name"` (`str`) và `"score"` (`float` làm tròn 2 chữ số thập phân).""",
                    "starter_code": """import pandas as pd


def impute_and_filter(records: list[dict], min_score: float) -> list[dict]:
    # Tạo DataFrame, điền thiếu cột score bằng median, lọc >= min_score và sắp xếp
    pass
""",
                    "solution_code": """import pandas as pd


def impute_and_filter(records: list[dict], min_score: float) -> list[dict]:
    if not records:
        return []
    df = pd.DataFrame(records)
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    med = df["score"].median()
    fill_val = 0.0 if pd.isna(med) else float(med)
    df["score"] = df["score"].fillna(fill_val)
    filtered = df[df["score"] >= min_score].sort_values(
        by=["score", "name"], ascending=[False, True]
    )
    return [
        {"name": str(row["name"]), "score": round(float(row["score"]), 2)}
        for row in filtered[["name", "score"]].to_dict("records")
    ]
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng `pd.to_numeric(df['score'], errors='coerce')` và `df['score'].median()`, kiểm tra `pd.isna(med)` cho trường hợp toàn bộ là `None`.",
                    "hint_level_2": "Lọc bằng `df[df['score'] >= min_score]` và sắp xếp bằng `.sort_values(by=['score', 'name'], ascending=[False, True])`.",
                    "primary_error_type": "syntax",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'name':'An','score':80},{'name':'Binh','score':None},{'name':'Chi','score':60},{'name':'Dung','score':90}]\nprint(impute_and_filter(recs, 75))",
                            "expected_output": "[{'name': 'Dung', 'score': 90.0}, {'name': 'An', 'score': 80.0}, {'name': 'Binh', 'score': 80.0}]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: điền median=80.0, lọc >= 75 và sắp xếp tie-break theo tên",
                        },
                        {
                            "input_data": "print(impute_and_filter([{'name':'B','score':None},{'name':'A','score':None}], 0))",
                            "expected_output": "[{'name': 'A', 'score': 0.0}, {'name': 'B', 'score': 0.0}]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: toàn bộ điểm đều thiếu -> điền 0.0",
                        },
                        {
                            "input_data": "print(impute_and_filter([], 50))",
                            "expected_output": "[]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: danh sách rỗng",
                        },
                        {
                            "input_data": "print(impute_and_filter([{'name':'Zoe','score':50},{'name':'Amy','score':50},{'name':'Bob','score':40}], 50))",
                            "expected_output": "[{'name': 'Amy', 'score': 50.0}, {'name': 'Zoe', 'score': 50.0}]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: lọc đúng ngưỡng biên và sắp xếp đồng hạng",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.6: Tổng hợp Doanh thu đa chỉ số với Pandas GroupBy & Agg",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas thật qua Pyodide / Python Server)*
Viết hàm `summarize_sales(records: list[dict]) -> list[dict]` sử dụng **Pandas** (`import pandas as pd`) để tính báo cáo doanh thu theo từng danh mục sản phẩm:
- Mỗi dòng trong `records`: `{"category": str, "price": float, "qty": int}`.
1. Nếu `records` rỗng → trả về `[]`.
2. Tạo cột vector hóa `df["revenue"] = df["price"].astype(float) * df["qty"].astype(int)`.
3. Dùng **`df.groupby("category", as_index=False).agg(...)`** tính 4 chỉ số cho mỗi danh mục:
   - `orders`: số đơn hàng (`count`)
   - `total_qty`: tổng số lượng (`sum`)
   - `total_revenue`: tổng doanh thu (`sum`, làm tròn 2 chữ số)
   - `avg_revenue`: doanh thu trung bình mỗi đơn (`mean`, làm tròn 2 chữ số)
4. Sắp xếp kết quả theo `category` tăng dần (A → Z) và trả về `list[dict]` với các kiểu Python chuẩn (`str`, `int`, `float`).""",
                    "starter_code": """import pandas as pd


def summarize_sales(records: list[dict]) -> list[dict]:
    # Tính cột revenue vector hóa rồi tổng hợp bằng groupby().agg()
    pass
""",
                    "solution_code": """import pandas as pd


def summarize_sales(records: list[dict]) -> list[dict]:
    if not records:
        return []
    df = pd.DataFrame(records)
    df["revenue"] = df["price"].astype(float) * df["qty"].astype(int)
    summary = (
        df.groupby("category", as_index=False)
        .agg(
            orders=("qty", "count"),
            total_qty=("qty", "sum"),
            total_revenue=("revenue", "sum"),
            avg_revenue=("revenue", "mean"),
        )
        .sort_values("category", ascending=True)
    )
    return [
        {
            "category": str(r["category"]),
            "orders": int(r["orders"]),
            "total_qty": int(r["total_qty"]),
            "total_revenue": round(float(r["total_revenue"]), 2),
            "avg_revenue": round(float(r["avg_revenue"]), 2),
        }
        for r in summary.to_dict("records")
    ]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Tính cột mới `df['revenue'] = df['price'] * df['qty']` trước khi gọi `groupby('category', as_index=False)`.",
                    "hint_level_2": "Dùng Named Aggregation `.agg(orders=('qty', 'count'), total_qty=('qty', 'sum'), ...)` rồi ép kiểu `int`/`float` chuẩn khi trả về.",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'category':'Book','price':100,'qty':2},{'category':'Book','price':150,'qty':1},{'category':'Tech','price':500,'qty':2}]\nprint(summarize_sales(recs))",
                            "expected_output": "[{'category': 'Book', 'orders': 2, 'total_qty': 3, 'total_revenue': 350.0, 'avg_revenue': 175.0}, {'category': 'Tech', 'orders': 1, 'total_qty': 2, 'total_revenue': 1000.0, 'avg_revenue': 1000.0}]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: 2 danh mục với nhiều đơn hàng",
                        },
                        {
                            "input_data": "print(summarize_sales([]))",
                            "expected_output": "[]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: danh sách rỗng",
                        },
                        {
                            "input_data": "recs=[{'category':'Food','price':12.5,'qty':3},{'category':'Food','price':7.5,'qty':1}]\nprint(summarize_sales(recs))",
                            "expected_output": "[{'category': 'Food', 'orders': 2, 'total_qty': 4, 'total_revenue': 45.0, 'avg_revenue': 22.5}]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: giá số thực và 1 danh mục",
                        },
                        {
                            "input_data": "recs=[{'category':'Z','price':10,'qty':1},{'category':'A','price':20,'qty':3},{'category':'M','price':5,'qty':2}]\nprint(summarize_sales(recs))",
                            "expected_output": "[{'category': 'A', 'orders': 1, 'total_qty': 3, 'total_revenue': 60.0, 'avg_revenue': 60.0}, {'category': 'M', 'orders': 1, 'total_qty': 2, 'total_revenue': 10.0, 'avg_revenue': 10.0}, {'category': 'Z', 'orders': 1, 'total_qty': 1, 'total_revenue': 10.0, 'avg_revenue': 10.0}]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: kiểm tra sắp xếp danh mục A -> Z",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.7: Ghép bảng Left Merge (SQL-style) & GroupBy theo Phân khúc bằng Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas thật qua Pyodide / Python Server)*
Viết hàm `revenue_by_segment(orders: list[dict], users: list[dict]) -> dict[str, dict]` sử dụng **Pandas** (`import pandas as pd`):
- `orders`: danh sách `{"user_id": int, "amount": float}`
- `users`: danh sách `{"user_id": int, "segment": str}`
1. Nếu `orders` rỗng → trả về `{}`.
2. Chuyển `orders` và `users` thành `DataFrame`, thực hiện **Left Merge** `pd.merge(df_orders, df_users, on="user_id", how="left")` (xử lý an toàn cả khi `users` rỗng).
3. Điền các phân khúc bị thiếu (`NaN`) bằng `"Guest"`.
4. Dùng `groupby("segment")` tính `{"count": int, "total": float, "avg": float}` (làm tròn `total`, `avg` tới 2 chữ số thập phân) và trả về `dict` sắp xếp khóa `segment` tăng dần A → Z.""",
                    "starter_code": """import pandas as pd


def revenue_by_segment(orders: list[dict], users: list[dict]) -> dict[str, dict]:
    # Dùng pd.merge(..., how='left'), fillna('Guest') và groupby('segment').agg(...)
    pass
""",
                    "solution_code": """import pandas as pd


def revenue_by_segment(orders: list[dict], users: list[dict]) -> dict[str, dict]:
    if not orders:
        return {}
    df_orders = pd.DataFrame(orders)
    if users:
        df_users = pd.DataFrame(users)
    else:
        df_users = pd.DataFrame(
            {"user_id": pd.Series(dtype="int64"), "segment": pd.Series(dtype="object")}
        )
    merged = pd.merge(df_orders, df_users, on="user_id", how="left")
    merged["segment"] = merged["segment"].fillna("Guest")
    summary = (
        merged.groupby("segment", as_index=False)
        .agg(
            count=("amount", "count"),
            total=("amount", "sum"),
            avg=("amount", "mean"),
        )
        .sort_values("segment", ascending=True)
    )
    return {
        str(r["segment"]): {
            "count": int(r["count"]),
            "total": round(float(r["total"]), 2),
            "avg": round(float(r["avg"]), 2),
        }
        for r in summary.to_dict("records")
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Khi `users` rỗng, khởi tạo `df_users` với cột `user_id` kiểu `int64` và `segment` kiểu `object` để `pd.merge` không bị lệch dtype.",
                    "hint_level_2": "Sau `pd.merge(..., on='user_id', how='left')`, gán `merged['segment'] = merged['segment'].fillna('Guest')` rồi `groupby('segment')`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "o=[{'user_id':1,'amount':300},{'user_id':2,'amount':500},{'user_id':1,'amount':700},{'user_id':3,'amount':200}]\nu=[{'user_id':1,'segment':'VIP'},{'user_id':2,'segment':'Regular'}]\nprint(revenue_by_segment(o, u))",
                            "expected_output": "{'Guest': {'count': 1, 'total': 200.0, 'avg': 200.0}, 'Regular': {'count': 1, 'total': 500.0, 'avg': 500.0}, 'VIP': {'count': 2, 'total': 1000.0, 'avg': 500.0}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đúng ví dụ Left Merge + GroupBy trong bài giảng 5.4",
                        },
                        {
                            "input_data": "print(revenue_by_segment([], [{'user_id':1,'segment':'VIP'}]))",
                            "expected_output": "{}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: không có đơn hàng",
                        },
                        {
                            "input_data": "o=[{'user_id':9,'amount':10},{'user_id':8,'amount':20}]\nprint(revenue_by_segment(o, []))",
                            "expected_output": "{'Guest': {'count': 2, 'total': 30.0, 'avg': 15.0}}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bảng users rỗng -> toàn bộ là Guest",
                        },
                        {
                            "input_data": "o=[{'user_id':1,'amount':10.5},{'user_id':1,'amount':20.0},{'user_id':1,'amount':30.25}]\nu=[{'user_id':1,'segment':'Pro'}]\nprint(revenue_by_segment(o, u))",
                            "expected_output": "{'Pro': {'count': 3, 'total': 60.75, 'avg': 20.25}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: đơn hàng số thực và làm tròn trung bình",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.8: Pipeline Làm sạch Đơn hàng (Khử trùng, Chuẩn hóa & Median) với Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas + NumPy thật qua Pyodide / Python Server)*
Viết hàm `clean_orders_df(rows: list[dict]) -> list[dict]` sử dụng **Pandas & NumPy** (`import numpy as np`, `import pandas as pd`) để xây dựng pipeline làm sạch dữ liệu chuẩn ngành trên bảng `{"id": int, "city": str, "amount": float | None}`:
1. Nếu `rows` rỗng → trả về `[]`.
2. **Khử trùng lặp theo `id`**: `drop_duplicates(subset=["id"], keep="first")` (nhớ `.copy()` để tránh cảnh báo Copy-on-Write).
3. **Chuẩn hóa chuỗi `city`**: `.str.strip().str.title()`.
4. **Xử lý giá trị bất thường ở `amount`**: ép về số bằng `pd.to_numeric(..., errors="coerce")`, thay mọi giá trị `<= 0` thành `np.nan` bằng `.where(df["amount"] > 0, np.nan)`.
5. **Điền thiếu bằng trung vị (`median`)** của các giá trị hợp lệ (nếu toàn bộ `NaN` thì điền `0.0`), trả về `list[dict]` chuẩn Python với `amount` làm tròn 2 chữ số thập phân.""",
                    "starter_code": """import numpy as np
import pandas as pd


def clean_orders_df(rows: list[dict]) -> list[dict]:
    # Xây dựng pipeline làm sạch bằng Pandas: drop_duplicates, str.strip().str.title(), where, fillna(median)
    pass
""",
                    "solution_code": """import numpy as np
import pandas as pd


def clean_orders_df(rows: list[dict]) -> list[dict]:
    if not rows:
        return []
    df = pd.DataFrame(rows).drop_duplicates(subset=["id"], keep="first").copy()
    df["city"] = df["city"].astype(str).str.strip().str.title()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["amount"] = df["amount"].where(df["amount"] > 0, np.nan)
    med = df["amount"].median()
    fill_val = 0.0 if pd.isna(med) else float(med)
    df["amount"] = df["amount"].fillna(fill_val)
    return [
        {
            "id": int(r["id"]),
            "city": str(r["city"]),
            "amount": round(float(r["amount"]), 2),
        }
        for r in df[["id", "city", "amount"]].to_dict("records")
    ]
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Gọi `df = pd.DataFrame(rows).drop_duplicates(subset=['id'], keep='first').copy()` rồi chuẩn hóa cột `city` bằng `.str.strip().str.title()`.",
                    "hint_level_2": "Dùng `df['amount'] = df['amount'].where(df['amount'] > 0, np.nan)` trước khi tính `median()` và `fillna()`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "rows=[{'id':1,'city':'  hà nội','amount':500},{'id':2,'city':'Huế','amount':None},{'id':2,'city':'Huế','amount':999},{'id':3,'city':'Đà Nẵng','amount':-50},{'id':4,'city':'Hà Nội','amount':700}]\nprint(clean_orders_df(rows))",
                            "expected_output": "[{'id': 1, 'city': 'Hà Nội', 'amount': 500.0}, {'id': 2, 'city': 'Huế', 'amount': 600.0}, {'id': 3, 'city': 'Đà Nẵng', 'amount': 600.0}, {'id': 4, 'city': 'Hà Nội', 'amount': 700.0}]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đủ khử trùng id=2, chuẩn hóa tên, giá âm và median=600.0",
                        },
                        {
                            "input_data": "print(clean_orders_df([{'id':1,'city':'  hcm ','amount':None},{'id':2,'city':'hà nội','amount':0}]))",
                            "expected_output": "[{'id': 1, 'city': 'Hcm', 'amount': 0.0}, {'id': 2, 'city': 'Hà Nội', 'amount': 0.0}]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: toàn bộ amount thiếu hoặc <= 0 -> điền 0.0",
                        },
                        {
                            "input_data": "print(clean_orders_df([]))",
                            "expected_output": "[]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bảng rỗng",
                        },
                        {
                            "input_data": "rows=[{'id':10,'city':'cần thơ','amount':100.5},{'id':10,'city':'CẦN THƠ','amount':999},{'id':11,'city':' hải phòng ','amount':200.5},{'id':12,'city':'huế','amount':300.5}]\nprint(clean_orders_df(rows))",
                            "expected_output": "[{'id': 10, 'city': 'Cần Thơ', 'amount': 100.5}, {'id': 11, 'city': 'Hải Phòng', 'amount': 200.5}, {'id': 12, 'city': 'Huế', 'amount': 300.5}]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: giữ bản ghi trùng đầu tiên và không sửa giá hợp lệ",
                        },
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G5-T3: Matplotlib & Seaborn
        # =====================================================================
        {
            "code": "G5-T3",
            "title": "Trực quan hóa Dữ liệu với Matplotlib & Seaborn",
            "description": "Hiểu kiến trúc Figure/Axes của Matplotlib, chọn đúng biểu đồ theo kiểu dữ liệu và phân tích thống kê với Seaborn.",
            "order_index": 3,
            "prerequisites": ["G5-T2"],
            "lessons": [
                {
                    "title": "Bài 5.5: Matplotlib (Figure / Axes) & Bản đồ chọn đúng loại Biểu đồ",
                    "order_index": 1,
                    "estimated_minutes": 18,
                    "content_md": """# Trực quan hóa Dữ liệu với Matplotlib (Chuẩn Object-Oriented API)

## 1. Giải thích bản chất
Con số trong bảng khó thấy ngay xu hướng hay ngoại lai — **trực quan hóa** biến hàng triệu dòng dữ liệu thành quyết định trong 3 giây.
- **Kiến trúc chuẩn của Matplotlib:** Luôn dùng **`fig, ax = plt.subplots()`** (Object-Oriented API):
  - `Figure (fig)`: toàn bộ khung ảnh / trang giấy.
  - `Axes (ax)`: từng biểu đồ cụ thể có trục X, trục Y, tiêu đề, chú giải.

## 2. Bảng chọn đúng loại biểu đồ theo mục đích phân tích

| Mục tiêu phân tích | Biểu đồ chuẩn | Hàm Matplotlib / Seaborn |
|---|---|---|
| Xu hướng theo **thời gian / epoch** | **Line Chart** | `ax.plot()` / `sns.lineplot()` |
| So sánh độ lớn giữa các **nhóm danh mục** | **Bar Chart** | `ax.bar()` / `sns.barplot()` |
| Phân phối của **1 biến liên tục** | **Histogram / KDE** | `ax.hist()` / `sns.histplot(kde=True)` |
| So sánh phân phối & tìm **Outliers** giữa nhiều nhóm | **Boxplot** | `sns.boxplot()` |
| Mối quan hệ giữa **2 biến số** | **Scatter Plot** | `ax.scatter()` / `sns.scatterplot()` |
| Ma trận **tương quan** giữa nhiều cột số | **Heatmap** | `sns.heatmap(corr, annot=True)` |

## 3. Cú pháp & Code mẫu (Vẽ đường Loss Train vs Validation trong AI)

```python
import matplotlib.pyplot as plt

epochs = [1, 2, 3, 4, 5]
train_loss = [0.92, 0.64, 0.45, 0.31, 0.22]
val_loss = [0.95, 0.68, 0.50, 0.49, 0.55]  # Bắt đầu tăng từ epoch 5 -> dấu hiệu Overfitting!

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(epochs, train_loss, marker="o", label="Train Loss", linewidth=2)
ax.plot(epochs, val_loss, marker="s", linestyle="--", label="Val Loss", linewidth=2)

ax.set_title("Theo dõi Hội tụ & Phát hiện Overfitting")
ax.set_xlabel("Epoch")
ax.set_ylabel("Cross-Entropy Loss")
ax.grid(True, alpha=0.3)
ax.legend()
fig.tight_layout()
# fig.savefig("training_curve.png", dpi=150)
```

## 4. Lỗi thường gặp (Pitfalls)
- **Thiếu tiêu đề, đơn vị trục X/Y và chú giải (`legend`):** Biểu đồ không có đơn vị khiến người xem không đọc được ý nghĩa.
- **Dùng Pie Chart (biểu đồ tròn) cho > 5 nhóm:** Mắt người rất kém so sánh góc tròn — hãy thay bằng **Horizontal Bar Chart** sắp xếp từ cao xuống thấp!
""",
                },
                {
                    "title": "Bài 5.6: Seaborn thống kê nâng cao (Histplot, Boxplot, Heatmap tương quan)",
                    "order_index": 2,
                    "estimated_minutes": 18,
                    "content_md": """# Seaborn — Trực quan hóa Thống kê cho Data Science & AI

## 1. Giải thích bản chất
**Seaborn** được xây dựng trên nền Matplotlib nhưng kết nối trực tiếp với **Pandas DataFrame**: chỉ cần truyền `data=df, x="...", y="...", hue="..."`, Seaborn tự tính toán khoảng tin cậy, đường mật độ KDE, nhóm màu và bố cục cực đẹp!

## 2. Cú pháp & Code mẫu (3 biểu đồ AI Engineer dùng mỗi ngày)

```python
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

# 1. Biểu đồ phân phối + đường mật độ KDE
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
sns.histplot(data=df, x="monthly_spend", kde=True, ax=axes[0])
axes[0].set_title("Phân phối chi tiêu tháng")

# 2. Boxplot so sánh phân phối & phát hiện Outlier theo phân khúc
sns.boxplot(data=df, x="segment", y="monthly_spend", ax=axes[1])
axes[1].set_title("So sánh chi tiêu & Outliers theo nhóm")

# 3. Heatmap ma trận tương quan (Correlation Matrix) chọn Feature cho ML
corr = df[["age", "visits", "monthly_spend", "tenure_months"]].corr(numeric_only=True)
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[2])
axes[2].set_title("Ma trận tương quan Pearson")

fig.tight_layout()
```

## 3. Diễn giải chỉ số tương quan Pearson `r` (rất hay hỏi phỏng vấn Data/AI!)
- `r` gần `+1.0`: Tương quan thuận mạnh (X tăng → Y tăng mạnh).
- `r` gần `-1.0`: Tương quan nghịch mạnh (X tăng → Y giảm mạnh).
- `r` gần `0.0`: Không có tương quan **tuyến tính** *(chú ý: vẫn có thể có quan hệ phi tuyến như hình Parabol!)*.
- **Cảnh báo kinh điển:** *Tương quan KHÔNG đồng nghĩa với Nhân quả (Correlation ≠ Causation)!*
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Để so sánh phân phối dữ liệu và nhìn rõ ngay **giá trị ngoại lai (outliers)** giữa 4 nhóm khách hàng, biểu đồ nào phù hợp nhất?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Boxplot (`sns.boxplot`)", "distractor_error_type": None},
                        {"key": "B", "text": "Pie Chart (`ax.pie`)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Line Chart (`ax.plot`)", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Word Cloud", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Boxplot hiển thị rõ Q1, Median (Q2), Q3, râu 1.5×IQR và chấm riêng các điểm Outlier của từng nhóm.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Khi theo dõi hai chỉ số `train_loss` và `val_loss` biến thiên theo từng `epoch` huấn luyện mô hình AI, loại biểu đồ nào phù hợp nhất?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Pie Chart (`ax.pie`)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Line Chart (`ax.plot` / `sns.lineplot`)", "distractor_error_type": None},
                        {"key": "C", "text": "Histogram (`ax.hist`)", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Heatmap (`sns.heatmap`)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Line Chart thể hiện rõ nhất xu hướng liên tục theo trục thời gian hoặc thứ tự `epoch`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Trong `sns.heatmap(corr, annot=True, vmin=-1, vmax=1)`, tham số `annot=True` có tác dụng gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Hiển thị trực tiếp giá trị số tương quan ngay trên từng ô màu của ma trận", "distractor_error_type": None},
                        {"key": "B", "text": "Tự động sắp xếp các cột theo thứ tự tăng dần", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Ẩn toàn bộ nhãn trục X và Y", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Lưu biểu đồ thành file PNG", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`annot=True` (annotate) in giá trị số lên từng ô, kết hợp `fmt='.2f'` để đọc tương quan cực nhanh.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Quan sát số liệu đường cong học tập sau: từ `epoch 4` sang `epoch 5`, hiện tượng nào đang xuất hiện rõ rệt?",
                    "code_snippet": "epochs     = [1,    2,    3,    4,    5   ]\ntrain_loss = [0.92, 0.64, 0.45, 0.31, 0.22]\nval_loss   = [0.95, 0.68, 0.50, 0.49, 0.55]",
                    "options_json": [
                        {"key": "A", "text": "Mô hình chưa học được gì (Underfitting nặng)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Dữ liệu bị thiếu nhãn ở tập Train", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Overfitting: `train_loss` tiếp tục giảm mạnh nhưng `val_loss` quay đầu tăng lên", "distractor_error_type": None},
                        {"key": "D", "text": "Mô hình đã đạt độ chính xác 100% ở epoch 5", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Khi `train_loss` giảm (`0.31 -> 0.22`) nhưng `val_loss` tăng (`0.49 -> 0.55`), mô hình đang học thuộc nhiễu tập Train (Overfitting).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi hệ số tương quan Pearson giữa hai biến `X` và `Y` bằng `0.0`, kết luận nào sau đây là **CHÍNH XÁC NHẤT**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`X` và `Y` không có tương quan tuyến tính, nhưng vẫn có thể có mối quan hệ phi tuyến (ví dụ `Y = X²`)", "distractor_error_type": None},
                        {"key": "B", "text": "`X` và `Y` chắc chắn hoàn toàn độc lập, không có bất kỳ liên hệ nào", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Dữ liệu chắc chắn bị lỗi `NaN`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`X` là nguyên nhân gây ra `Y`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Pearson chỉ đo độ mạnh quan hệ **tuyến tính**; luôn vẽ thêm Scatter Plot để phát hiện quan hệ phi tuyến!",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Vì sao nguyên tắc trực quan hóa chuyên nghiệp khuyên **tránh dùng Pie Chart (biểu đồ tròn)** khi cần so sánh hơn 5–8 danh mục?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Matplotlib không hỗ trợ vẽ quá 5 lát cắt trên Pie Chart", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Pie Chart chỉ vẽ được số nguyên dương", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Pie Chart tốn gấp 10 lần dung lượng RAM so với Heatmap", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Mắt người rất kém so sánh độ lớn góc tròn giữa nhiều lát cắt; nên thay bằng Horizontal Bar Chart sắp xếp giảm dần", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Chiều dài thanh ngang (Horizontal Bar Chart) dễ so sánh trực quan hơn nhiều so với góc/diện tích hình quạt khi có nhiều nhóm.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên hàm tạo cặp `(fig, ax)` theo chuẩn Object-Oriented của Matplotlib vào chỗ `___`:",
                    "code_snippet": "fig, ax = plt.___(figsize=(8, 4))",
                    "options_json": None,
                    "correct_answer": "subplots",
                    "explanation_md": "`plt.subplots(nrows, ncols, figsize=...)` là điểm khởi đầu chuẩn mực khi vẽ biểu đồ bằng Matplotlib.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên tham số vào chỗ `___` trong `sns.histplot` để vẽ kèm đường cong mật độ xác suất mượt (Kernel Density Estimate):",
                    "code_snippet": "sns.histplot(data=df, x='monthly_spend', ___=True)",
                    "options_json": None,
                    "correct_answer": "kde",
                    "explanation_md": "`kde=True` bổ sung đường cong Kernel Density Estimate giúp nhìn rõ hình dạng phân phối lệch hay đa đỉnh.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi vẽ 2 đường `Train Loss` và `Val Loss` bằng Matplotlib, chú giải (legend) không hề xuất hiện dù đã gọi `ax.legend()`. Thiếu gì?",
                    "code_snippet": "fig, ax = plt.subplots()\nax.plot(epochs, train_loss)\nax.plot(epochs, val_loss)\nax.legend()",
                    "options_json": [
                        {"key": "A", "text": "Thiếu tham số `label='...'` trong từng lệnh `ax.plot(...)`", "distractor_error_type": None},
                        {"key": "B", "text": "Phải gọi `ax.legend()` trước khi gọi `ax.plot()`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Matplotlib không hỗ trợ vẽ 2 đường trên cùng một `ax`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Thiếu `cmap='coolwarm'` trong `ax.plot()`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`ax.legend()` chỉ có thể hiển thị tên các đường nếu bạn đã truyền `label='Train Loss'`, `label='Val Loss'` trong `ax.plot()`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Biểu đồ Heatmap hiển thị sai sắc độ màu vì hệ số tương quan nhỏ nhất là `0.2` bị tô thành màu xanh đậm âm (`-1`). Nên bổ sung tham số nào để thang màu cân đối quanh `0`?",
                    "code_snippet": "sns.heatmap(corr, annot=True, cmap='coolwarm')",
                    "options_json": [
                        {"key": "A", "text": "Thêm `vmin=-1, vmax=1` (hoặc `center=0`) để cố định thang màu tương quan `[-1, 1]`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `annot=True` thành `annot=False`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Dùng `ax.bar()` thay cho `sns.heatmap()`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Xóa tham số `cmap`", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Mặc định `heatmap` co dãn màu theo min/max dữ liệu hiện có. Cố định `vmin=-1, vmax=1, center=0` giúp màu sắc phản ánh đúng bản chất tương quan âm/dương.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi chuẩn bị dữ liệu cho biểu đồ Histogram bằng `np.histogram`, đoạn code sau in ra hai số nào?",
                    "code_snippet": "counts, edges = np.histogram([1, 2, 5, 8, 10], bins=4)\nprint(len(counts), len(edges))",
                    "options_json": [
                        {"key": "A", "text": "`4 4`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`4 5`", "distractor_error_type": None},
                        {"key": "C", "text": "`5 4`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`5 5`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Với `k = 4` khoảng (bins), `counts` chứa `k = 4` tần suất đếm, còn `edges` chứa `k + 1 = 5` mốc biên chia khoảng.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã tạo 3 biểu đồ nằm ngang báo lỗi `AttributeError: 'numpy.ndarray' object has no attribute 'plot'`. Nguyên nhân và cách sửa?",
                    "code_snippet": "fig, axes = plt.subplots(1, 3, figsize=(15, 4))\naxes.plot(epochs, train_loss)",
                    "options_json": [
                        {"key": "A", "text": "Phải đổi `plt.subplots(1, 3)` thành `plt.subplots(3, 1)`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "Gọi `fig.plot(...)` thay cho `axes.plot(...)`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Khi có nhiều hơn 1 subplot, `axes` là mảng NumPy các đối tượng `Axes`; phải chỉ định phần tử như `axes[0].plot(...)`", "distractor_error_type": None},
                        {"key": "D", "text": "Thiếu lệnh `import numpy as np`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`plt.subplots(1, 3)` trả về mảng 1D gồm 3 `Axes` (`axes[0]`, `axes[1]`, `axes[2]`), cần lập chỉ mục để vẽ lên từng ô biểu đồ.",
                    "primary_error_type": "application",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 5.9: Tính Tần suất & Cạnh Khoảng cho Histogram bằng np.histogram",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên NumPy thật qua Pyodide / Python Server)*
Trước khi vẽ `ax.hist()` hay `sns.histplot()`, Matplotlib gọi `np.histogram()` để chia khoảng dữ liệu.
Viết hàm `build_histogram_data(values: list[float], bins: int) -> dict` dùng **NumPy** (`import numpy as np`):
1. Nếu `values` rỗng hoặc `bins <= 0` → trả về `{"counts": [], "edges": []}`.
2. Gọi `counts, edges = np.histogram(np.asarray(values, dtype=np.float64), bins=bins)`.
3. Trả về dictionary chuẩn Python:
   - `"counts"`: `[int(c) for c in counts.tolist()]`
   - `"edges"`: `[round(float(e), 2) for e in edges.tolist()]`.""",
                    "starter_code": """import numpy as np


def build_histogram_data(values: list[float], bins: int) -> dict:
    # Dùng np.histogram tính tần suất (counts) và các cạnh khoảng (edges)
    pass
""",
                    "solution_code": """import numpy as np


def build_histogram_data(values: list[float], bins: int) -> dict:
    if not values or bins <= 0:
        return {"counts": [], "edges": []}
    arr = np.asarray(values, dtype=np.float64)
    counts, edges = np.histogram(arr, bins=bins)
    return {
        "counts": [int(c) for c in counts.tolist()],
        "edges": [round(float(e), 2) for e in edges.tolist()],
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Kiểm tra điều kiện biên `if not values or bins <= 0:` trước khi gọi `np.histogram`.",
                    "hint_level_2": "Ép kiểu rõ `int(c)` cho `counts` và `round(float(e), 2)` cho `edges` để kết quả đồng nhất giữa mọi phiên bản NumPy.",
                    "primary_error_type": "syntax",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "print(build_histogram_data([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 2))",
                            "expected_output": "{'counts': [5, 5], 'edges': [1.0, 5.5, 10.0]}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: 10 phần tử chia đều thành 2 khoảng",
                        },
                        {
                            "input_data": "print(build_histogram_data([0, 10, 10, 20], 4))",
                            "expected_output": "{'counts': [1, 0, 2, 1], 'edges': [0.0, 5.0, 10.0, 15.0, 20.0]}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: có khoảng trống (tần suất = 0)",
                        },
                        {
                            "input_data": "print(build_histogram_data([], 5))",
                            "expected_output": "{'counts': [], 'edges': []}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: dữ liệu rỗng",
                        },
                        {
                            "input_data": "print(build_histogram_data([5, 5, 5], 2))",
                            "expected_output": "{'counts': [0, 3], 'edges': [4.5, 5.0, 5.5]}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: dữ liệu hằng số",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.10: Thống kê 5 Con số & Ngưỡng Ngoại lai cho Boxplot (np.percentile)",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên NumPy thật qua Pyodide / Python Server)*
Để dựng một biểu đồ **Boxplot (`sns.boxplot`)**, hệ thống cần tính thống kê 5 con số (`min`, `Q1`, `median`, `Q3`, `max`), khoảng tứ phân vị `IQR = Q3 - Q1` và danh sách điểm ngoại lai nằm ngoài `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]`.
Viết hàm `boxplot_stats(values: list[float]) -> dict` dùng **NumPy** (`import numpy as np`):
1. Nếu `values` rỗng → trả về `{}`.
2. Chuyển sang `arr = np.asarray(values, dtype=np.float64)` và tính `q1, median, q3 = np.percentile(arr, [25, 50, 75])`.
3. Lọc các phần tử `< q1 - 1.5 * iqr` hoặc `> q3 + 1.5 * iqr`, sắp xếp tăng dần.
4. Trả về `dict` chuẩn Python làm tròn **2 chữ số thập phân** với đúng 7 khóa:
   `{"min", "q1", "median", "q3", "max", "iqr", "outliers"}`.""",
                    "starter_code": """import numpy as np


def boxplot_stats(values: list[float]) -> dict:
    # Dùng np.percentile(arr, [25, 50, 75]) để tính thống kê 5 con số và outliers
    pass
""",
                    "solution_code": """import numpy as np


def boxplot_stats(values: list[float]) -> dict:
    if not values:
        return {}
    arr = np.asarray(values, dtype=np.float64)
    q1, median, q3 = np.percentile(arr, [25, 50, 75])
    iqr = q3 - q1
    low = q1 - 1.5 * iqr
    high = q3 + 1.5 * iqr
    outliers = np.sort(arr[(arr < low) | (arr > high)])
    return {
        "min": round(float(arr.min()), 2),
        "q1": round(float(q1), 2),
        "median": round(float(median), 2),
        "q3": round(float(q3), 2),
        "max": round(float(arr.max()), 2),
        "iqr": round(float(iqr), 2),
        "outliers": [round(float(x), 2) for x in outliers.tolist()],
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Gọi `q1, median, q3 = np.percentile(arr, [25, 50, 75])` để lấy đồng thời 3 mốc tứ phân vị.",
                    "hint_level_2": "Lọc ngoại lai bằng `np.sort(arr[(arr < low) | (arr > high)])` và ép về `float` chuẩn Python.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "print(boxplot_stats([10, 12, 11, 13, 12, 14, 100]))",
                            "expected_output": "{'min': 10.0, 'q1': 11.5, 'median': 12.0, 'q3': 13.5, 'max': 100.0, 'iqr': 2.0, 'outliers': [100.0]}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: phát hiện 1 outlier cực đại (100.0)",
                        },
                        {
                            "input_data": "print(boxplot_stats([10, 20, 30, 40, 50]))",
                            "expected_output": "{'min': 10.0, 'q1': 20.0, 'median': 30.0, 'q3': 40.0, 'max': 50.0, 'iqr': 20.0, 'outliers': []}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: phân phối đều không có outlier",
                        },
                        {
                            "input_data": "print(boxplot_stats([-50, 10, 11, 12, 13, 14, 15, 90]))",
                            "expected_output": "{'min': -50.0, 'q1': 10.75, 'median': 12.5, 'q3': 14.25, 'max': 90.0, 'iqr': 3.5, 'outliers': [-50.0, 90.0]}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: outlier cả 2 đầu (-50.0 và 90.0)",
                        },
                        {
                            "input_data": "print(boxplot_stats([]))",
                            "expected_output": "{}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: danh sách rỗng",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.11: Chuẩn bị Ma trận Tương quan Pearson cho Heatmap bằng Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas thật qua Pyodide / Python Server)*
Viết hàm `correlation_heatmap_data(records: list[dict]) -> dict[str, dict[str, float]]` dùng **Pandas** (`import pandas as pd`) để tạo dữ liệu ma trận tương quan Pearson cho `sns.heatmap()`:
- `records` có thể chứa lẫn các cột chuỗi (như `"track"`, `"name"`) và các cột số (như `"hours"`, `"score"`).
1. Nếu `records` rỗng → trả về `{}`.
2. Tạo `df = pd.DataFrame(records)` và tính `corr = df.corr(numeric_only=True).fillna(0.0)` (điền `0.0` cho cột hằng số sinh ra `NaN`).
3. Sắp xếp tên các cột số theo thứ tự A → Z và trả về dictionary lồng nhau `{col1: {col2: float, ...}}` với giá trị chuẩn Python làm tròn **4 chữ số thập phân** (đổi `-0.0` thành `0.0`).""",
                    "starter_code": """import pandas as pd


def correlation_heatmap_data(records: list[dict]) -> dict[str, dict[str, float]]:
    # Tính df.corr(numeric_only=True).fillna(0.0) và xuất dict lồng nhau sắp xếp theo tên cột
    pass
""",
                    "solution_code": """import pandas as pd


def correlation_heatmap_data(records: list[dict]) -> dict[str, dict[str, float]]:
    if not records:
        return {}
    df = pd.DataFrame(records)
    corr = df.corr(numeric_only=True).fillna(0.0)
    cols = sorted(str(c) for c in corr.columns)
    result: dict[str, dict[str, float]] = {}
    for c1 in cols:
        row_dict: dict[str, float] = {}
        for c2 in cols:
            val = round(float(corr.loc[c1, c2]), 4)
            row_dict[c2] = 0.0 if val == 0.0 else val
        result[c1] = row_dict
    return result
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Truyền `numeric_only=True` vào `df.corr(numeric_only=True)` để tự động bỏ qua cột chuỗi trên Pandas 2.x/3.x.",
                    "hint_level_2": "Gọi `.fillna(0.0)` sau `.corr(...)` để xử lý cột hằng số, rồi duyệt theo `sorted(corr.columns)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'track':'AI','hours':1,'score':10},{'track':'Data','hours':2,'score':20},{'track':'AI','hours':3,'score':30}]\nprint(correlation_heatmap_data(recs))",
                            "expected_output": "{'hours': {'hours': 1.0, 'score': 1.0}, 'score': {'hours': 1.0, 'score': 1.0}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: bỏ qua cột chuỗi 'track' và tính tương quan +1.0",
                        },
                        {
                            "input_data": "recs=[{'a':1,'b':10,'c':5},{'a':2,'b':8,'c':5},{'a':3,'b':6,'c':5}]\nprint(correlation_heatmap_data(recs))",
                            "expected_output": "{'a': {'a': 1.0, 'b': -1.0, 'c': 0.0}, 'b': {'a': -1.0, 'b': 1.0, 'c': 0.0}, 'c': {'a': 0.0, 'b': 0.0, 'c': 0.0}}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: tương quan nghịch -1.0 và cột hằng số c -> 0.0",
                        },
                        {
                            "input_data": "print(correlation_heatmap_data([]))",
                            "expected_output": "{}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bảng rỗng",
                        },
                        {
                            "input_data": "recs=[{'name':'A','x':1,'y':2},{'name':'B','x':2,'y':3},{'name':'C','x':3,'y':5},{'name':'D','x':4,'y':4},{'name':'E','x':5,'y':6}]\nprint(correlation_heatmap_data(recs))",
                            "expected_output": "{'x': {'x': 1.0, 'y': 0.9}, 'y': {'x': 0.9, 'y': 1.0}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: tương quan thực tế r = 0.9",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.12: Tạo Bảng Pivot (Grouped Bar Series) cho Biểu đồ Cột nhóm bằng Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas thật qua Pyodide / Python Server)*
Để vẽ **Grouped Bar Chart** (biểu đồ cột nhóm doanh thu theo Quý và Phân khúc khách hàng), ta cần xoay bảng dữ liệu dài thành bảng Pivot 2 chiều.
Viết hàm `grouped_bar_series(records: list[dict]) -> dict[str, dict[str, float]]` dùng **Pandas** (`import pandas as pd`):
- Mỗi bản ghi có dạng `{"quarter": str, "segment": str, "revenue": float}`.
1. Nếu `records` rỗng → trả về `{}`.
2. Tạo bảng xoay bằng **`pd.pivot_table(df, values="revenue", index="quarter", columns="segment", aggfunc="sum", fill_value=0.0)`** (hoặc `groupby` + `unstack`).
3. Trả về `dict` lồng nhau theo cấu trúc `{quarter: {segment: total_revenue}}` với cả khóa `quarter` và khóa `segment` sắp xếp tăng dần A → Z, giá trị làm tròn 2 chữ số thập phân.""",
                    "starter_code": """import pandas as pd


def grouped_bar_series(records: list[dict]) -> dict[str, dict[str, float]]:
    # Dùng pd.pivot_table tính tổng revenue theo quarter x segment (fill_value=0.0)
    pass
""",
                    "solution_code": """import pandas as pd


def grouped_bar_series(records: list[dict]) -> dict[str, dict[str, float]]:
    if not records:
        return {}
    df = pd.DataFrame(records)
    piv = pd.pivot_table(
        df,
        values="revenue",
        index="quarter",
        columns="segment",
        aggfunc="sum",
        fill_value=0.0,
    )
    quarters = sorted(str(q) for q in piv.index)
    segments = sorted(str(s) for s in piv.columns)
    return {
        q: {seg: round(float(piv.loc[q, seg]), 2) for seg in segments}
        for q in quarters
    }
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Dùng `pd.pivot_table(df, values='revenue', index='quarter', columns='segment', aggfunc='sum', fill_value=0.0)`.",
                    "hint_level_2": "Sắp xếp `piv.index` và `piv.columns` rồi đọc từng ô bằng `round(float(piv.loc[q, seg]), 2)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'quarter':'Q1','segment':'AI','revenue':100},{'quarter':'Q1','segment':'Data','revenue':80},{'quarter':'Q2','segment':'AI','revenue':150}]\nprint(grouped_bar_series(recs))",
                            "expected_output": "{'Q1': {'AI': 100.0, 'Data': 80.0}, 'Q2': {'AI': 150.0, 'Data': 0.0}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: điền 0.0 cho ô khuyết (Q2, Data)",
                        },
                        {
                            "input_data": "recs=[{'quarter':'Q1','segment':'VIP','revenue':50.5},{'quarter':'Q1','segment':'VIP','revenue':49.5}]\nprint(grouped_bar_series(recs))",
                            "expected_output": "{'Q1': {'VIP': 100.0}}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: cộng dồn nhiều bản ghi cùng quý & phân khúc",
                        },
                        {
                            "input_data": "print(grouped_bar_series([]))",
                            "expected_output": "{}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: danh sách rỗng",
                        },
                        {
                            "input_data": "recs=[{'quarter':'Q2','segment':'Web','revenue':40},{'quarter':'Q1','segment':'App','revenue':60},{'quarter':'Q1','segment':'Web','revenue':30}]\nprint(grouped_bar_series(recs))",
                            "expected_output": "{'Q1': {'App': 60.0, 'Web': 30.0}, 'Q2': {'App': 0.0, 'Web': 40.0}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: sắp xếp thứ tự quý và phân khúc A -> Z",
                        },
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G5-T4: Dự án Thực hành EDA Thu nhỏ chuẩn AI Engineer
        # =====================================================================
        {
            "code": "G5-T4",
            "title": "Dự án Thực hành: Quy trình EDA Thu nhỏ Chuẩn AI Engineer",
            "description": "Tạo dữ liệu giả lập thực tế, làm sạch bằng Pandas, phân tích thống kê NumPy/GroupBy, vẽ 3 biểu đồ chiến lược và rút ra Insight ML.",
            "order_index": 4,
            "prerequisites": ["G5-T3"],
            "lessons": [
                {
                    "title": "Bài 5.7: Quy trình EDA 4 bước — Sinh dữ liệu giả lập, Làm sạch & Tính toán KPI",
                    "order_index": 1,
                    "estimated_minutes": 22,
                    "content_md": """# Dự án EDA Thu nhỏ (Phần 1): Sinh dữ liệu, Làm sạch & Phân tích KPI

## 1. Mục tiêu bài toán thực chiến
Một nền tảng học trực tuyến (như **SmartLearn**) muốn hiểu yếu tố nào giúp học viên đạt điểm kiểm tra cao và hoàn thành khóa học. Trước khi huấn luyện mô hình Machine Learning dự đoán rủi ro bỏ học, AI Engineer **bắt buộc** thực hiện **EDA (Exploratory Data Analysis)**.

## 2. Code hoàn chỉnh Bước 1 & 2 (Sinh dữ liệu giả lập + Làm sạch Pandas + NumPy/GroupBy)

```python
import numpy as np
import pandas as pd

# Bước 1: Tạo dữ liệu giả lập 200 học viên có tính tái lập (seed=42)
rng = np.random.default_rng(42)
n = 200
study_hours = rng.normal(loc=10, scale=3.5, size=n).clip(1, 25)
quizzes_done = rng.integers(2, 20, size=n)
track = rng.choice(["Backend", "Data", "AI"], size=n, p=[0.35, 0.35, 0.30])
# Điểm cuối khóa phụ thuộc mạnh vào giờ học & số quiz + nhiễu ngẫu nhiên
final_score = (35 + 2.1 * study_hours + 1.2 * quizzes_done + rng.normal(0, 6, size=n)).clip(0, 100)

df = pd.DataFrame({
    "student_id": np.arange(1, n + 1),
    "track": track,
    "study_hours": np.round(study_hours, 1),
    "quizzes_done": quizzes_done,
    "final_score": np.round(final_score, 1),
})

# Cố tình chèn lỗi thực tế (missing & outlier) để thực hành Cleaning
df.loc[[5, 18, 44], "study_hours"] = np.nan
df.loc[10, "final_score"] = 250.0  # Lỗi nhập liệu vượt 100!

# Bước 2: Làm sạch dữ liệu chuẩn ngành
df["study_hours"] = df["study_hours"].fillna(df["study_hours"].median())
df.loc[df["final_score"] > 100, "final_score"] = np.nan
df["final_score"] = df["final_score"].fillna(df["final_score"].median())

# Bước 3: Tính toán KPI tổng hợp bằng NumPy + Pandas GroupBy
summary = df.groupby("track", as_index=False).agg(
    students=("student_id", "count"),
    avg_hours=("study_hours", "mean"),
    avg_score=("final_score", "mean"),
    pass_rate=("final_score", lambda s: round((s >= 75).mean() * 100, 1)),
)
print(summary.round(2))
```

**Output dự kiến (mẫu tổng hợp):**
```text
     track  students  avg_hours  avg_score  pass_rate
0       AI        61       9.84      68.12       32.8
1  Backend        72      10.21      69.45       36.1
2     Data        67       9.73      67.80       31.3
```
""",
                },
                {
                    "title": "Bài 5.8: Trực quan hóa 3 Biểu đồ Chiến lược & Rút ra Insight cho Mô hình AI",
                    "order_index": 2,
                    "estimated_minutes": 20,
                    "content_md": """# Dự án EDA Thu nhỏ (Phần 2): 3 Biểu đồ Trực quan hóa & Nhận xét AI Engineer

## 1. Code vẽ 3 biểu đồ trên cùng 1 Dashboard phân tích

```python
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

# Biểu đồ 1: Histogram + KDE kiểm tra hình dạng phân phối điểm cuối khóa
sns.histplot(data=df, x="final_score", bins=15, kde=True, color="#2563eb", ax=axes[0])
axes[0].axvline(75, color="#dc2626", linestyle="--", label="Ngưỡng Đạt (75)")
axes[0].set_title("1. Phân phối Điểm cuối khóa")
axes[0].legend()

# Biểu đồ 2: Scatter + đường hồi quy tuyến tính kiểm chứng giả thuyết giờ học vs điểm
sns.regplot(data=df, x="study_hours", y="final_score", scatter_kws={"alpha": 0.6}, ax=axes[1])
axes[1].set_title("2. Tương quan Giờ học vs Điểm")

# Biểu đồ 3: Heatmap tương quan giữa các biến số để chọn Feature
corr = df[["study_hours", "quizzes_done", "final_score"]].corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[2])
axes[2].set_title("3. Ma trận Tương quan Đặc trưng")

fig.tight_layout()
# fig.savefig("smartlearn_eda_dashboard.png", dpi=150)
```

## 2. Cách viết Nhận xét (Insight) chuẩn Senior AI Engineer
Một buổi EDA **chỉ thực sự có giá trị** khi kết thúc bằng 3 nhận xét hành động được:
1. **Chất lượng dữ liệu:** Đã phát hiện và xử lý `1.5%` giá trị thiếu ở `study_hours` bằng trung vị, đồng thời chặn outlier phi lý `final_score = 250.0` trước khi đưa vào mô hình (tránh sai lệch trọng số hồi quy).
2. **Tín hiệu đặc trưng (Feature Signal):** Biểu đồ Scatter và Heatmap cho thấy cả `study_hours` (`r ≈ 0.65+`) và `quizzes_done` (`r ≈ 0.50+`) đều có tương quan dương rõ rệt với `final_score` → hai đặc trưng cực mạnh cho mô hình dự báo điểm.
3. **Đề xuất sản phẩm & ML tiếp theo:** Có thể huấn luyện mô hình dự báo rủi ro sớm (Logistic Regression / LightGBM) ở tuần thứ 2 dựa trên tốc độ học và số quiz hoàn thành để SmartLearn tự động nhắc học viên kịp thời!

> **Chúc mừng bạn đã hoàn thành trọn vẹn Lộ trình 5 Giai đoạn Python → Data Science / AI trên SmartLearn!** Hãy hoàn tất bài trắc nghiệm và 4 bài tập lập trình thực chiến bằng NumPy/Pandas để mở khóa trạng thái **Thành thạo (Mastered)** toàn lộ trình!
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Tại sao cần đặt cố định `seed` (ví dụ `np.random.default_rng(42)`) khi tạo dữ liệu giả lập hoặc chia tập Train/Test?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Đảm bảo tính tái lập (Reproducibility): mọi lần chạy đều sinh cùng một bộ dữ liệu để so sánh công bằng", "distractor_error_type": None},
                        {"key": "B", "text": "Giúp thuật toán AI đạt độ chính xác cao hơn", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Bắt buộc phải là số `42` thì NumPy mới chạy được", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Giảm dung lượng RAM xuống 42%", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Reproducibility là nguyên tắc khoa học cốt lõi của Data Science & AI: cùng seed + cùng code = cùng kết quả kiểm chứng được.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Mục tiêu cốt lõi của giai đoạn **EDA (Exploratory Data Analysis)** trước khi huấn luyện mô hình Machine Learning là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Tự động tăng số lượng dòng dữ liệu lên gấp 10 lần", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Hiểu phân phối dữ liệu, phát hiện sớm giá trị thiếu/nhiễu/ngoại lai và kiểm chứng tín hiệu đặc trưng (feature signal)", "distractor_error_type": None},
                        {"key": "C", "text": "Thay thế hoàn toàn nhu cầu chia tập Train/Validation/Test", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Triển khai API sản phẩm lên máy chủ đám mây", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "EDA giúp hiểu bản chất dữ liệu, xử lý lỗi chất lượng dữ liệu trước khi đưa vào mô hình và chọn lọc đặc trưng giàu thông tin.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Với một Series điểm `s = pd.Series([60, 80, 90, 70])`, biểu thức `(s >= 75).mean() * 100` trả về giá trị bao nhiêu?",
                    "code_snippet": "pass_rate = (s >= 75).mean() * 100",
                    "options_json": [
                        {"key": "A", "text": "`50.0` (tỷ lệ phần trăm học viên đạt >= 75)", "distractor_error_type": None},
                        {"key": "B", "text": "`75.0`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`2.0`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError` vì không tính `mean()` trên kiểu `bool` được", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trong Python/NumPy/Pandas, `True == 1` và `False == 0`. Có 2/4 phần tử đạt (`80, 90`) nên `.mean() == 0.5`, nhân 100 ra `50.0%`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi xử lý ngoại lai (outliers) trong EDA, khi nào nên ưu tiên **cắt biên (Winsorization / IQR capping)** thay vì xóa hẳn cả dòng dữ liệu?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Khi toàn bộ giá trị trong cột đều bằng `0`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "Khi cột dữ liệu có kiểu chuỗi văn bản", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Khi tập dữ liệu có kích thước vừa/nhỏ và bạn muốn giữ lại thông tin hợp lệ ở các cột khác trên cùng bản ghi", "distractor_error_type": None},
                        {"key": "D", "text": "Khi muốn làm tăng phương sai của cột dữ liệu lên cực đại", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Cắt biên về ngưỡng `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]` giảm ảnh hưởng cực đoan của outlier mà không làm hao hụt mẫu dữ liệu quý giá.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Trong quy trình chuẩn bị dữ liệu cho Machine Learning, lỗi **Data Leakage (Rò rỉ dữ liệu)** xảy ra khi bạn làm điều nào sau đây?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Tính `mean`/`median`/`std` trên **toàn bộ dữ liệu (gồm cả tập Test)** rồi mới chia Train/Test", "distractor_error_type": None},
                        {"key": "B", "text": "Xóa các dòng trùng lặp hoàn toàn trước khi chia tập", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Vẽ biểu đồ Histogram trên tập Train", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Dùng `median` thay vì `mean` trên tập Train", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Mọi thống kê điền thiếu/chuẩn hóa (`fit`) phải chỉ học từ **tập Train**, sau đó mới áp (`transform`) lên tập Validation/Test để tránh rò rỉ thông tin tương lai.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Một cột đặc trưng có tứ phân vị `Q1 = 20` và `Q3 = 40`. Theo quy tắc `1.5 × IQR` của Boxplot, giá trị nào dưới đây là **Outlier phía trên**?",
                    "code_snippet": "Q1 = 20\nQ3 = 40\nIQR = Q3 - Q1\nupper_fence = Q3 + 1.5 * IQR",
                    "options_json": [
                        {"key": "A", "text": "`55`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`60`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`70`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "`71`", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "`IQR = 40 - 20 = 20`, nên ngưỡng trên `upper_fence = 40 + 1.5 * 20 = 70`. Chỉ các giá trị lớn hơn hẳn `70` (như `71`) mới bị coi là Outlier.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền phương thức Pandas vào chỗ `___` để xem nhanh bảng thống kê mô tả (`count`, `mean`, `std`, `min`, `25%`, `50%`, `75%`, `max`) của DataFrame `df`:",
                    "code_snippet": "print(df.___())",
                    "options_json": None,
                    "correct_answer": "describe",
                    "explanation_md": "`df.describe()` là lệnh đầu tiên mọi Data Scientist chạy để quét toàn cảnh phân phối và phát hiện outlier ngay lập tức.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên hàm Pandas vào chỗ `___` để thực hiện **One-Hot Encoding** chuyển cột danh mục `'track'` thành các cột nhị phân `0/1`:",
                    "code_snippet": "encoded = pd.___(df['track'], prefix='track', dtype=int)",
                    "options_json": None,
                    "correct_answer": "get_dummies",
                    "explanation_md": "`pd.get_dummies(series, prefix=..., dtype=int)` tạo các cột nhị phân 0/1 sẵn sàng cho các thuật toán Machine Learning.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi tính ma trận tương quan `df.corr()` trên DataFrame có chứa cột chuỗi `'track'` (`'AI'`, `'Data'`), Pandas 2.x/3.x báo `ValueError: could not convert string to float`. Sửa thế nào?",
                    "code_snippet": "corr = df.corr()",
                    "options_json": [
                        {"key": "A", "text": "Truyền `numeric_only=True` (`df.corr(numeric_only=True)`) hoặc chọn rõ các cột số", "distractor_error_type": None},
                        {"key": "B", "text": "Gọi `df.dropna().corr()` là hết lỗi", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Ép toàn bộ DataFrame sang `str`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Thay `.corr()` bằng `.describe()`", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Từ Pandas 2.0+, mặc định `numeric_only=False` nên cần truyền `numeric_only=True` hoặc lọc trước các cột số.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Trong quy trình EDA, sau khi lọc ra `final_score = 250.0` (lỗi nhập liệu), lập trình viên giữ nguyên giá trị `250.0` và tính `mean` của cột điểm. Hậu quả là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Giá trị trung bình và độ lệch chuẩn bị kéo lệch mạnh, làm sai méo nhận định EDA và mô hình tuyến tính", "distractor_error_type": None},
                        {"key": "B", "text": "Pandas tự động bỏ qua mọi số lớn hơn 100 khi tính `mean()`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Không ảnh hưởng gì nếu tập dữ liệu có 200 dòng", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Hàm `mean()` sẽ báo `OverflowError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Outlier bất hợp lý (vượt miền giá trị nghiệp vụ `[0, 100]`) phải được phát hiện ở bước EDA và xử lý trước khi thống kê hay huấn luyện mô hình.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã báo cáo dữ liệu thiếu trong Pandas dưới đây in ra kết quả nào?",
                    "code_snippet": "df = pd.DataFrame({'a': [1.0, np.nan, 3.0, np.nan]})\nprint(int(df['a'].isna().sum()), round(float(df['a'].isna().mean() * 100), 1))",
                    "options_json": [
                        {"key": "A", "text": "`2 25.0`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`2 50.0`", "distractor_error_type": None},
                        {"key": "C", "text": "`4 50.0`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`0 0.0`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Cột `'a'` có 2 giá trị `np.nan` trên tổng số 4 phần tử → `isna().sum()` bằng `2` và tỷ lệ thiếu `isna().mean() * 100` bằng `50.0`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn code muốn thay thế các điểm lỗi `> 100` (như `250.0`) bằng trung vị của các điểm hợp lệ, nhưng sau khi chạy xong giá trị `250.0` **vẫn còn nguyên** và trung vị bị tính sai. Lỗi nằm ở đâu?",
                    "code_snippet": "med = df['final_score'].median()\ndf['final_score'] = df['final_score'].fillna(med)\ndf.loc[df['final_score'] > 100, 'final_score'] = np.nan",
                    "options_json": [
                        {"key": "A", "text": "Phải dùng `mean()` thay cho `median()` thì mới xóa được `250.0`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Thiếu `inplace=True` trong `fillna(med)`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Thứ tự sai: phải đánh dấu các điểm `> 100` thành `np.nan` **TRƯỚC**, sau đó mới tính `median()` và gọi `fillna(med)`", "distractor_error_type": None},
                        {"key": "D", "text": "Phải đổi `> 100` thành `>= 100`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Nếu tính `median()` và `fillna()` trước rồi mới gán `np.nan` cho điểm `> 100`, trung vị bị ảnh hưởng bởi giá trị lỗi và các ô `> 100` cuối cùng vẫn là `NaN`!",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 5.13: Báo cáo Tỷ lệ Dữ liệu Thiếu (Missing Value Report) theo Cột bằng Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas thật qua Pyodide / Python Server)*
Bước đầu tiên trong mọi quy trình EDA chuyên nghiệp là lập **Báo cáo dữ liệu thiếu** cho từng cột.
Viết hàm `missing_value_report(records: list[dict]) -> dict[str, dict]` dùng **Pandas** (`import pandas as pd`):
1. Nếu `records` rỗng → trả về `{}`.
2. Tạo `df = pd.DataFrame(records)`.
3. Với mỗi cột (sắp xếp tên cột tăng dần A → Z), tính:
   - `"missing_count"`: số ô bị thiếu `int(df[col].isna().sum())`
   - `"missing_pct"`: tỷ lệ `%` bị thiếu `round(float(df[col].isna().mean() * 100.0), 2)`.
4. Trả về dictionary `{col: {"missing_count": int, "missing_pct": float}}`.""",
                    "starter_code": """import pandas as pd


def missing_value_report(records: list[dict]) -> dict[str, dict]:
    # Dùng df[col].isna().sum() và df[col].isna().mean() * 100 cho từng cột
    pass
""",
                    "solution_code": """import pandas as pd


def missing_value_report(records: list[dict]) -> dict[str, dict]:
    if not records:
        return {}
    df = pd.DataFrame(records)
    report: dict[str, dict] = {}
    for col in sorted(str(c) for c in df.columns):
        is_na = df[col].isna()
        report[col] = {
            "missing_count": int(is_na.sum()),
            "missing_pct": round(float(is_na.mean() * 100.0), 2),
        }
    return report
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Sử dụng `df[col].isna()` để nhận Series Boolean đánh dấu ô thiếu (`None`/`NaN`).",
                    "hint_level_2": "`int(is_na.sum())` cho số lượng thiếu và `round(float(is_na.mean() * 100.0), 2)` cho tỷ lệ phần trăm.",
                    "primary_error_type": "syntax",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'age':20,'city':'HN','score':80},{'age':None,'city':'HCM','score':90},{'age':25,'city':None,'score':None},{'age':None,'city':'DN','score':70}]\nprint(missing_value_report(recs))",
                            "expected_output": "{'age': {'missing_count': 2, 'missing_pct': 50.0}, 'city': {'missing_count': 1, 'missing_pct': 25.0}, 'score': {'missing_count': 1, 'missing_pct': 25.0}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: 4 dòng với tỷ lệ thiếu 50% và 25%",
                        },
                        {
                            "input_data": "print(missing_value_report([{'a':1,'b':2},{'a':3,'b':4}]))",
                            "expected_output": "{'a': {'missing_count': 0, 'missing_pct': 0.0}, 'b': {'missing_count': 0, 'missing_pct': 0.0}}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: dữ liệu đầy đủ 100%",
                        },
                        {
                            "input_data": "print(missing_value_report([]))",
                            "expected_output": "{}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bảng rỗng",
                        },
                        {
                            "input_data": "recs=[{'x':None,'y':1},{'x':None,'y':None},{'x':None,'y':3}]\nprint(missing_value_report(recs))",
                            "expected_output": "{'x': {'missing_count': 3, 'missing_pct': 100.0}, 'y': {'missing_count': 1, 'missing_pct': 33.33}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: cột thiếu 100% và làm tròn 33.33%",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.14: Phát hiện & Cắt biên Ngoại lai (IQR Winsorization) bằng Pandas & NumPy",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas + NumPy thật qua Pyodide / Python Server)*
Thay vì xóa bỏ toàn bộ hàng có ngoại lai, kỹ thuật **IQR Winsorization** cắt biên các giá trị vượt ngưỡng về đúng đoạn `[lower, upper]` với `lower = Q1 - 1.5*IQR`, `upper = Q3 + 1.5*IQR`.
Viết hàm `cap_outliers_iqr(values: list[float]) -> dict` dùng **Pandas & NumPy** (`import numpy as np`, `import pandas as pd`):
1. Nếu `values` rỗng → trả về `{"capped": [], "capped_count": 0, "lower": 0.0, "upper": 0.0}`.
2. Tạo `s = pd.Series(values, dtype="float64")`, tính `q1 = float(s.quantile(0.25))`, `q3 = float(s.quantile(0.75))`, `iqr = q3 - q1`.
3. Đếm số phần tử nằm ngoài `[lower, upper]` và cắt biên bằng `np.clip(s.to_numpy(), lower, upper)`.
4. Trả về dictionary chuẩn Python làm tròn **2 chữ số thập phân**:
   `{"capped": list[float], "capped_count": int, "lower": float, "upper": float}`.""",
                    "starter_code": """import numpy as np
import pandas as pd


def cap_outliers_iqr(values: list[float]) -> dict:
    # Tính Q1, Q3 bằng Series.quantile và cắt biên ngoại lai bằng np.clip
    pass
""",
                    "solution_code": """import numpy as np
import pandas as pd


def cap_outliers_iqr(values: list[float]) -> dict:
    if not values:
        return {"capped": [], "capped_count": 0, "lower": 0.0, "upper": 0.0}
    s = pd.Series(values, dtype="float64")
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    arr = s.to_numpy()
    capped_count = int(((arr < lower) | (arr > upper)).sum())
    capped = np.clip(arr, lower, upper)
    return {
        "capped": [round(float(x), 2) for x in capped.tolist()],
        "capped_count": capped_count,
        "lower": round(float(lower), 2),
        "upper": round(float(upper), 2),
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng `s.quantile(0.25)` và `s.quantile(0.75)` để tính `q1`, `q3`, rồi `iqr = q3 - q1`.",
                    "hint_level_2": "Đếm ngoại lai bằng `((arr < lower) | (arr > upper)).sum()` và cắt biên bằng `np.clip(arr, lower, upper)`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "print(cap_outliers_iqr([10, 12, 11, 13, 12, 14, 100]))",
                            "expected_output": "{'capped': [10.0, 12.0, 11.0, 13.0, 12.0, 14.0, 16.5], 'capped_count': 1, 'lower': 8.5, 'upper': 16.5}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: cắt 1 ngoại lai 100 xuống ngưỡng trên 16.5",
                        },
                        {
                            "input_data": "print(cap_outliers_iqr([10, 20, 30, 40, 50]))",
                            "expected_output": "{'capped': [10.0, 20.0, 30.0, 40.0, 50.0], 'capped_count': 0, 'lower': -10.0, 'upper': 70.0}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: không có ngoại lai nào bị cắt",
                        },
                        {
                            "input_data": "print(cap_outliers_iqr([-50, 10, 11, 12, 13, 14, 15, 90]))",
                            "expected_output": "{'capped': [5.5, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 19.5], 'capped_count': 2, 'lower': 5.5, 'upper': 19.5}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: cắt biên cả 2 đầu (-50 -> 5.5, 90 -> 19.5)",
                        },
                        {
                            "input_data": "print(cap_outliers_iqr([]))",
                            "expected_output": "{'capped': [], 'capped_count': 0, 'lower': 0.0, 'upper': 0.0}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: danh sách rỗng",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.15: Tạo Đặc trưng (Feature Engineering) & One-Hot Encoding bằng Pandas",
                    "problem_md": """### Đề bài *(Thực thi trực tiếp trên Pandas + NumPy thật qua Pyodide / Python Server)*
Viết hàm `engineer_student_features(records: list[dict]) -> dict` dùng **Pandas & NumPy** (`import numpy as np`, `import pandas as pd`) để tạo các đặc trưng chuẩn bị đưa vào mô hình ML từ danh sách học viên `{"track": str, "hours": float, "quizzes": int, "score": float}`:
1. Nếu `records` rỗng → trả về `{"avg_score_per_hour": 0.0, "high_performer_pct": 0.0, "encoded_columns": [], "track_counts": {}}`.
2. Tạo đặc trưng hiệu suất `score_per_hour = np.where(df["hours"] > 0, df["score"] / df["hours"], 0.0)`.
3. Tạo nhãn nhị phân `high_performer = (df["score"] >= 80.0).astype(int)`.
4. Mã hóa cột danh mục `track` bằng **One-Hot Encoding**: `dummies = pd.get_dummies(df["track"], prefix="track", dtype=int)`.
5. Trả về dictionary chuẩn Python:
   - `"avg_score_per_hour"`: trung bình `score_per_hour` (làm tròn 2 chữ số)
   - `"high_performer_pct"`: tỷ lệ `%` học viên có `score >= 80.0` (làm tròn 2 chữ số)
   - `"encoded_columns"`: danh sách tên cột One-Hot sắp xếp A → Z
   - `"track_counts"`: dict `{col_name: int(sum)}` tương ứng theo thứ tự `encoded_columns`.""",
                    "starter_code": """import numpy as np
import pandas as pd


def engineer_student_features(records: list[dict]) -> dict:
    # Tạo đặc trưng score_per_hour (np.where), high_performer và One-Hot Encoding (pd.get_dummies)
    pass
""",
                    "solution_code": """import numpy as np
import pandas as pd


def engineer_student_features(records: list[dict]) -> dict:
    if not records:
        return {
            "avg_score_per_hour": 0.0,
            "high_performer_pct": 0.0,
            "encoded_columns": [],
            "track_counts": {},
        }
    df = pd.DataFrame(records)
    hours = df["hours"].astype(float).to_numpy()
    scores = df["score"].astype(float).to_numpy()
    score_per_hour = np.where(hours > 0.0, scores / np.where(hours > 0.0, hours, 1.0), 0.0)
    high_performer = (scores >= 80.0).astype(int)
    dummies = pd.get_dummies(df["track"].astype(str), prefix="track", dtype=int)
    encoded_cols = sorted(str(c) for c in dummies.columns)
    track_counts = {c: int(dummies[c].sum()) for c in encoded_cols}
    return {
        "avg_score_per_hour": round(float(score_per_hour.mean()), 2),
        "high_performer_pct": round(float(high_performer.mean() * 100.0), 2),
        "encoded_columns": encoded_cols,
        "track_counts": track_counts,
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng `np.where(hours > 0.0, scores / safe_hours, 0.0)` để tránh lỗi chia cho 0 khi có học viên `hours == 0`.",
                    "hint_level_2": "Gọi `pd.get_dummies(df['track'], prefix='track', dtype=int)` rồi sắp xếp tên cột và tính tổng từng cột.",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'track':'AI','hours':10,'quizzes':5,'score':90},{'track':'Data','hours':8,'quizzes':4,'score':80},{'track':'AI','hours':5,'quizzes':2,'score':60},{'track':'Backend','hours':10,'quizzes':3,'score':70}]\nprint(engineer_student_features(recs))",
                            "expected_output": "{'avg_score_per_hour': 9.5, 'high_performer_pct': 50.0, 'encoded_columns': ['track_AI', 'track_Backend', 'track_Data'], 'track_counts': {'track_AI': 2, 'track_Backend': 1, 'track_Data': 1}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: 3 phân nhánh track và tỷ lệ high_performer = 50.0%",
                        },
                        {
                            "input_data": "recs=[{'track':'AI','hours':0,'quizzes':0,'score':50},{'track':'AI','hours':10,'quizzes':5,'score':100}]\nprint(engineer_student_features(recs))",
                            "expected_output": "{'avg_score_per_hour': 5.0, 'high_performer_pct': 50.0, 'encoded_columns': ['track_AI'], 'track_counts': {'track_AI': 2}}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: xử lý an toàn hours = 0",
                        },
                        {
                            "input_data": "print(engineer_student_features([]))",
                            "expected_output": "{'avg_score_per_hour': 0.0, 'high_performer_pct': 0.0, 'encoded_columns': [], 'track_counts': {}}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: danh sách rỗng",
                        },
                        {
                            "input_data": "recs=[{'track':'Data','hours':4,'quizzes':6,'score':80},{'track':'Data','hours':5,'quizzes':7,'score':95}]\nprint(engineer_student_features(recs))",
                            "expected_output": "{'avg_score_per_hour': 19.5, 'high_performer_pct': 100.0, 'encoded_columns': ['track_Data'], 'track_counts': {'track_Data': 2}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 100% học viên đạt ngưỡng >= 80",
                        },
                    ],
                },
                {
                    "title": "Bài tập 5.16 (Capstone Giai đoạn 5): Quy trình EDA Thu nhỏ Hoàn chỉnh (Pandas + NumPy)",
                    "problem_md": """### Đề bài chi tiết (Capstone Giai đoạn 5 — *Thực thi trực tiếp trên Pandas + NumPy thật*)
Xây dựng hàm `run_mini_eda(records: list[dict]) -> dict` dùng **Pandas & NumPy** (`import numpy as np`, `import pandas as pd`) thực hiện trọn vẹn 3 bước của quy trình **EDA thu nhỏ** trên dữ liệu học viên dạng `{"track": str, "hours": float | None, "score": float | None}`:
1. **Làm sạch dữ liệu bằng Pandas:**
   - Chuẩn hóa `track` bằng `.str.strip()`.
   - `hours` hợp lệ phải `> 0`; mọi giá trị thiếu hoặc `<= 0` chuyển thành `np.nan` rồi điền bằng **trung vị (`median`)** của các giá trị hợp lệ (hoặc `0.0` nếu toàn bộ không hợp lệ).
   - `score` hợp lệ phải nằm trong `[0, 100]`; mọi giá trị thiếu hoặc ngoài `[0, 100]` chuyển thành `np.nan` rồi điền bằng **trung vị (`median`)** (hoặc `0.0` nếu toàn bộ không hợp lệ).
2. **Thống kê KPI theo nhóm `track` (sắp xếp A → Z):**
   - Với mỗi `track`, tính `{"count": int, "avg_score": float, "pass_rate": float}` với `pass_rate` là tỷ lệ `%` học viên có `score >= 75.0` (làm tròn 2 chữ số).
3. **Tính hệ số tương quan Pearson** giữa `hours` và `score` sau làm sạch bằng `df["hours"].corr(df["score"])` (nếu `< 2` dòng hoặc `NaN` → `0.0`; làm tròn **4 chữ số thập phân**).

**Output:** Dictionary chuẩn Python gồm đúng 2 khóa: `{"by_track": {...}, "hours_score_corr": float}`.""",
                    "starter_code": """import numpy as np
import pandas as pd


def run_mini_eda(records: list[dict]) -> dict:
    # 1. Làm sạch hours (>0) và score (0..100) bằng Pandas + np.nan + fillna(median)
    # 2. GroupBy theo track tính count, avg_score, pass_rate (>= 75)
    # 3. Tính tương quan Pearson giữa hours và score bằng df['hours'].corr(df['score'])
    pass
""",
                    "solution_code": """import numpy as np
import pandas as pd


def run_mini_eda(records: list[dict]) -> dict:
    if not records:
        return {"by_track": {}, "hours_score_corr": 0.0}

    df = pd.DataFrame(records)
    df["track"] = df["track"].astype(str).str.strip()

    df["hours"] = pd.to_numeric(df["hours"], errors="coerce")
    df["hours"] = df["hours"].where(df["hours"] > 0, np.nan)
    med_h = df["hours"].median()
    df["hours"] = df["hours"].fillna(0.0 if pd.isna(med_h) else float(med_h))

    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["score"] = df["score"].where((df["score"] >= 0) & (df["score"] <= 100), np.nan)
    med_s = df["score"].median()
    df["score"] = df["score"].fillna(0.0 if pd.isna(med_s) else float(med_s))

    by_track: dict[str, dict] = {}
    for tr in sorted(df["track"].unique().tolist()):
        grp = df.loc[df["track"] == tr, "score"]
        by_track[str(tr)] = {
            "count": int(len(grp)),
            "avg_score": round(float(grp.mean()), 2),
            "pass_rate": round(float((grp >= 75.0).mean() * 100.0), 2),
        }

    if len(df) < 2:
        corr = 0.0
    else:
        raw_corr = df["hours"].corr(df["score"])
        if pd.isna(raw_corr):
            corr = 0.0
        else:
            corr = round(float(raw_corr), 4)
            if corr == 0.0:
                corr = 0.0

    return {"by_track": by_track, "hours_score_corr": corr}
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Đặt các giá trị `hours <= 0` và `score` ngoài `[0, 100]` về `np.nan` bằng `.where(...)` trước khi tính `.median()` và `.fillna()`.",
                    "hint_level_2": "Sau khi làm sạch, tính `pass_rate` bằng `(grp >= 75.0).mean() * 100.0` và tương quan bằng `df['hours'].corr(df['score'])` (xử lý `pd.isna`).",
                    "primary_error_type": "application",
                    "time_limit_sec": 10,
                    "test_cases": [
                        {
                            "input_data": "recs=[{'track':'AI','hours':5,'score':60},{'track':'AI','hours':10,'score':80},{'track':'Data','hours':None,'score':90},{'track':'Data','hours':15,'score':250}]\nprint(run_mini_eda(recs))",
                            "expected_output": "{'by_track': {'AI': {'count': 2, 'avg_score': 70.0, 'pass_rate': 50.0}, 'Data': {'count': 2, 'avg_score': 85.0, 'pass_rate': 100.0}}, 'hours_score_corr': 0.6489}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đủ bước cleaning (None + outlier 250), groupby và Pearson",
                        },
                        {
                            "input_data": "print(run_mini_eda([]))",
                            "expected_output": "{'by_track': {}, 'hours_score_corr': 0.0}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: danh sách rỗng",
                        },
                        {
                            "input_data": "recs=[{'track':'AI','hours':2,'score':50},{'track':'AI','hours':4,'score':75},{'track':'AI','hours':6,'score':100}]\nprint(run_mini_eda(recs))",
                            "expected_output": "{'by_track': {'AI': {'count': 3, 'avg_score': 75.0, 'pass_rate': 66.67}}, 'hours_score_corr': 1.0}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: tương quan hoàn hảo 1.0 và biên pass 75.0",
                        },
                        {
                            "input_data": "recs=[{'track':' Backend ','hours':-3,'score':85}]\nprint(run_mini_eda(recs))",
                            "expected_output": "{'by_track': {'Backend': {'count': 1, 'avg_score': 85.0, 'pass_rate': 100.0}}, 'hours_score_corr': 0.0}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 1 bản ghi duy nhất có hours âm và khoảng trắng quanh track",
                        },
                    ],
                },
            ],
        },
    ],
}
