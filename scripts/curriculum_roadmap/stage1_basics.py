"""Giai đoạn 1 (PY-G1): Python Cơ bản — Nền tảng bắt buộc (Phương án B chuyên sâu)."""

from __future__ import annotations

STAGE1_COURSE: dict = {
    "code": "PY-G1",
    "title": "Lớp 1: Python Cơ bản — Nền tảng Bắt buộc",
    "description": (
        "Giai đoạn 1 trong lộ trình Python đến Data Science/AI: rèn vững tư duy lập trình 7 bước "
        "(phân tích đề → Input/Output → trường hợp biên → thuật toán tự nhiên → code Python → kiểm thử) "
        "xuyên suốt Biến & Kiểu dữ liệu, Toán tử, Nhập xuất f-string, Câu điều kiện (if/elif/else & match-case), "
        "Vòng lặp, Xử lý Chuỗi (str) và Đọc Traceback & Debug cơ bản kèm 60 câu hỏi và 20 bài thực hành code."
    ),
    "is_published": True,
    "topics": [
        # =====================================================================
        # TOPIC G1-T1: Biến, Kiểu dữ liệu & Toán tử
        # =====================================================================
        {
            "code": "G1-T1",
            "title": "Biến, Kiểu dữ liệu (int, float, str, bool) & Toán tử",
            "description": "Hiểu bản chất tham chiếu biến, 4 kiểu dữ liệu cơ bản, ép kiểu an toàn, toán tử số học/logic và bẫy sai số float.",
            "order_index": 1,
            "prerequisites": [],
            "lessons": [
                {
                    "title": "Bài 1.1: Biến (Variables) và 4 Kiểu dữ liệu nền tảng (int, float, str, bool)",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# Biến và 4 Kiểu dữ liệu nền tảng trong Python 3.10+

## 1. Giải thích bản chất
- **Biến (Variable)** trong Python không phải là một "cái hộp cứng" cố định kiểu như trong C/C++, mà là một **nhãn tên (reference)** trỏ tới một đối tượng (object) đang nằm trong RAM.
- Python là ngôn ngữ **Dynamic Typing (kiểu động)**: bạn không cần khai báo kiểu trước, Python tự suy luận kiểu từ giá trị được gán.
- **4 kiểu dữ liệu nền tảng bắt buộc nắm chắc:**
  - `int` (Số nguyên): Không có phần thập phân (`-10`, `0`, `1_500_000`), độ lớn tùy ý theo RAM.
  - `float` (Số thực): Có dấu chấm thập phân hoặc dạng khoa học (`3.14`, `1e-4`).
  - `str` (Chuỗi ký tự): Văn bản Unicode đặt trong `'...'`, `"..."` hoặc `\"\"\"...\"\"\"`.
  - `bool` (Logic): Chỉ gồm `True` hoặc `False` (bắt buộc viết hoa chữ đầu).

> **Ví dụ thực tế trên SmartLearn:** Một hồ sơ học viên gồm tên (`"Nguyễn Minh Anh"` → `str`), số bài đã học (`12` → `int`), điểm trung bình (`8.75` → `float`) và trạng thái Pro (`True` → `bool`).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# Đặt tên biến chuẩn PEP 8: snake_case, rõ nghĩa
student_name = "Nguyễn Minh Anh"   # str
completed_lessons = 12             # int
tuition_fee = 1_500_000            # Dấu _ giúp đọc số lớn trực quan hơn
average_score = 8.75               # float
is_pro_member = True               # bool

# Kiểm tra kiểu dữ liệu thực tế bằng type()
print(student_name, "->", type(student_name))
print(completed_lessons, "->", type(completed_lessons))
print(average_score, "->", type(average_score))
print(is_pro_member, "->", type(is_pro_member))

# Ép kiểu dữ liệu (Type Casting)
age = int("21")                    # str -> int
score_floor = int(average_score)   # Cắt bỏ phần thập phân (KHÔNG làm tròn) -> 8
rate = float("0.001")              # str -> float
flag_str = str(is_pro_member)      # bool -> str

print(f"Tuổi: {age}, Điểm cắt nguyên: {score_floor}, Tỉ lệ: {rate}, Chuỗi: {flag_str}")
```

**Output dự kiến:**
```text
Nguyễn Minh Anh -> <class 'str'>
12 -> <class 'int'>
8.75 -> <class 'float'>
True -> <class 'bool'>
Tuổi: 21, Điểm cắt nguyên: 8, Tỉ lệ: 0.001, Chuỗi: True
```

## 3. Bảng Trace trạng thái biến trong bộ nhớ (Dry-run)

| Bước lệnh | Biến tác động | Kiểu dữ liệu | Giá trị mới | Ghi chú bản chất |
|---|---|---|---|---|
| `x = 10` | `x` | `int` | `10` | Nhãn `x` trỏ tới object `int(10)` |
| `y = x` | `y` | `int` | `10` | `y` cùng trỏ tới object `10` với `x` |
| `x = "AI"` | `x` | `str` | `"AI"` | `x` đổi nhãn sang object mới, `y` vẫn là `10` |
| `z = int(8.9)` | `z` | `int` | `8` | `int()` cắt bỏ `.9`, không làm tròn lên `9` |
| `b = bool("False")` | `b` | `bool` | `True` | Chuỗi khác rỗng luôn là `True` |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Bẫy sai số dấu phẩy động (`float`):** `0.1 + 0.2` trong chuẩn IEEE-754 ra `0.30000000000000004`, nên `0.1 + 0.2 == 0.3` là `False`. Hãy dùng module chuẩn `math` (`import math`, sau đó gọi `math.isclose(0.1 + 0.2, 0.3)`) khi so sánh số thực.
- **Bẫy `bool("False")` và `bool("0")`:** Cả hai đều trả về `True` vì chuỗi **khác rỗng**. Chỉ chuỗi rỗng `""` mới cho `False`.
- **Ghi đè hàm có sẵn (Shadowing):** Không bao giờ đặt tên biến là `str`, `int`, `list`, `type`, `sum` vì sẽ làm hỏng hàm built-in phía sau.
- **Best Practices:** Dùng `UPPER_SNAKE_CASE` cho hằng số (`MAX_EPOCHS = 50`), hoán đổi biến nhanh bằng `a, b = b, a`.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Lưu cấu hình server (`PORT = 8000`, `DEBUG = False`), dữ liệu người dùng, cờ phân quyền (`is_verified`).
- **Data / AI:** Khai báo siêu tham số (hyperparameters) khi huấn luyện mô hình: `learning_rate = 3e-4`, `batch_size = 32`, `use_gpu = True`, `model_id = "gemini-2.5-flash"`.

## 6. Khung Tư duy Giải Bài toán 7 Bước (Áp dụng xuyên suốt Lớp 1 & Lớp 2)
Học lập trình không phải học thuộc cú pháp mà là **học cách phân tích và chuyển ý tưởng thành thuật toán**. Trước mỗi bài tập code trong Lớp 1–2, hãy đi đủ 7 bước:
1. **Đọc kỹ đề bài:** Gạch chân yêu cầu chính và các quy tắc/ràng buộc.
2. **Xác định Input:** Đầu vào có mấy tham số, kiểu dữ liệu gì (`int`, `float`, `str`, `list`)?
3. **Xác định Output:** Kết quả trả về hay in ra, kiểu dữ liệu và định dạng chính xác ra sao?
4. **Phân tích các trường hợp & trường hợp biên (Edge Cases):** Giá trị `0`, số âm, rỗng, mốc chuyển bậc?
5. **Viết thuật toán bằng ngôn ngữ tự nhiên:** Chia bài toán thành từng bước ngắn 1–2 dòng tiếng Việt.
6. **Chuyển từng bước sang Python:** Đặt tên biến rõ nghĩa, mỗi bước tương ứng 1 khối lệnh nhỏ.
7. **Chạy vết (Trace) & kiểm tra kết quả với trường hợp biên:** Tự thay 2–3 bộ số nhỏ để đối chiếu trước khi nộp bài.

## 7. Tự luyện nhanh trước khi sang bài kế
- Hãy thử đoán trong đầu giá trị của `int(float("9.8"))` và `bool(" ")` (chuỗi có 1 dấu cách) rồi chuyển sang mục **Trắc nghiệm** và **Viết code** của chương này để kiểm chứng!
""",
                },
                {
                    "title": "Bài 1.2: Toán tử, Biểu thức & Cơ chế Đoản mạch (Short-circuiting)",
                    "order_index": 2,
                    "estimated_minutes": 28,
                    "content_md": """# Toán tử (Operators) và Biểu thức (Expressions)

## 1. Giải thích bản chất
- **Toán tử** là công cụ biến đổi, tính toán hoặc so sánh dữ liệu; **biểu thức** là tổ hợp biến/giá trị/toán tử luôn **trả về một giá trị**.
- **4 nhóm toán tử cốt lõi:**
  1. **Số học:** `+`, `-`, `*`, `/` (chia thực — luôn trả `float`), `//` (chia lấy phần nguyên), `%` (chia lấy dư), `**` (lũy thừa).
  2. **So sánh:** `==`, `!=`, `<`, `>`, `<=`, `>=` — hỗ trợ **so sánh liên tiếp** (`0 <= score <= 10`).
  3. **Logic:** `and`, `or`, `not` — hoạt động theo cơ chế **đoản mạch (Short-circuit)**: dừng đánh giá ngay khi đã biết chắc kết quả!
  4. **Gán kết hợp:** `+=`, `-=`, `*=`, `/=`, `//=`, `%=`, `**=`.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
total_samples = 105
batch_size = 32

# Toán tử số học quan trọng trong thực tế
print("Chia thực (/):", total_samples / batch_size)       # 3.28125 (float)
print("Chia nguyên (//):", total_samples // batch_size)   # 3 (int)
print("Chia lấy dư (%):", total_samples % batch_size)     # 9 (int)
print("Số batch đủ phủ hết:", (total_samples + batch_size - 1) // batch_size)  # 4
print("Lũy thừa (**):", 2 ** 8)                           # 256

# So sánh liên tiếp chuẩn Pythonic
score = 8.5
print("Điểm hợp lệ:", 0 <= score <= 10)

# Đoản mạch an toàn tránh ZeroDivisionError
divisor = 0
is_safe_gt_2 = (divisor != 0) and (10 / divisor > 2)
print("Kiểm tra an toàn khi divisor=0:", is_safe_gt_2)

# Gán kết hợp
xp = 100
xp += 50
xp *= 2
print("XP cuối cùng:", xp)
```

**Output dự kiến:**
```text
Chia thực (/): 3.28125
Chia nguyên (//): 3
Chia lấy dư (%): 9
Số batch đủ phủ hết: 4
Lũy thừa (**): 256
Điểm hợp lệ: True
Kiểm tra an toàn khi divisor=0: False
XP cuối cùng: 300
```

## 3. Bảng Trace thứ tự ưu tiên & đánh giá biểu thức

| Biểu thức | Thứ tự tính từng bước | Kết quả | Kiểu |
|---|---|---|---|
| `2 + 3 * 4 ** 2` | `4**2 = 16` → `3*16 = 48` → `2+48` | `50` | `int` |
| `10 / 2` | Chia thực luôn trả số thực | `5.0` | `float` |
| `-7 // 2` | Làm tròn xuống âm vô cùng (`-3.5` → `-4`) | `-4` | `int` |
| `0 != 0 and 10 / 0 > 1` | Vế trái `False` → dừng ngay, không chạy `10 / 0` | `False` | `bool` |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Nhầm `=` (gán) với `==` (so sánh bằng):** Gây `SyntaxError` trong `if`.
- **Quên `/` luôn trả `float`:** `8 / 2` ra `4.0` chứ không phải `4`. Nếu dùng làm chỉ số vòng lặp hoặc index, phải dùng `//`.
- **Nhầm `is` và `==`:** Dùng `==` để so sánh giá trị; chỉ dùng `is` khi kiểm tra `None` (`if value is None:`).
- **Best Practices:** Đừng bắt đồng đội phải thuộc lòng bảng ưu tiên toán tử — luôn đặt dấu ngoặc `()` ở biểu thức phức tạp để code rõ nghĩa ngay lập tức.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Tính `offset = (page - 1) * page_size` cho phân trang API; kiểm tra quyền `can_edit = is_admin or (user_id == owner_id)`.
- **Data / AI:** Chuẩn hóa Min-Max `(x - x_min) / (x_max - x_min)`; ghi log định kỳ mỗi 100 bước `if step % 100 == 0:`; tính tổng số mini-batch.
""",
                },
                {
                    "title": "Bài 1.2b: Làm quen nhanh với Hàm (def, return) & Cách đọc Type Hint",
                    "order_index": 3,
                    "estimated_minutes": 15,
                    "content_md": """# Làm quen nhanh với Hàm (`def`, `return`) & Cách đọc Type Hint

> **Tại sao có bài này ngay ở `G1-T1`?** Các bài tập lập trình từ **Bài tập 1.2** trở đi dùng khung hàm `def ...:` để hệ thống tự chấm nhiều test case tự động. Bài này chỉ trang bị **vừa đủ** để bạn đọc hiểu và điền lời giải vào hàm; phần nâng cao (`*args`, `**kwargs`, phạm vi biến `LEGB`, closure) sẽ học kỹ ở **Lớp 2 (`G2-T3`)** và **Lớp 4 (`G4-T2`)**.

## 1. Giải thích bản chất
Hãy tưởng tượng **hàm (function)** giống như một **chiếc máy xay sinh tố**:
- **Tên hàm** là tên máy (ví dụ `format_duration`, `calc_area`).
- **Tham số (parameters)** là nguyên liệu bạn bỏ vào trong ngoặc `(...)`.
- **Thân hàm** là các bước xử lý bên trong (thụt lề 4 khoảng trắng).
- **`return`** là thành phẩm máy **trả về** cho nơi gọi dùng tiếp.

## 2. Phân biệt `return` và `print` (Lỗi người mới gặp nhiều nhất!)

| Tiêu chí | `return gia_tri` | `print(gia_tri)` |
|---|---|---|
| Mục đích | **Trả kết quả** ra ngoài hàm để lưu biến hoặc chấm điểm | Chỉ **hiển thị chữ** lên màn hình |
| Giá trị trả về của hàm | Đúng `gia_tri` bạn chỉ định | Luôn là `None` (nếu hàm không có `return`) |
| Khi nào dùng ở bài chấm tự động | Khi đề ghi *"Viết hàm ... trả về ..."* | Khi đề ghi *"in ra màn hình"* (hoặc dùng `input()`) |

## 3. Cách đọc Type Hint (ghi chú kiểu dữ liệu)
Khi gặp chữ ký hàm như:
```python
def format_duration(total_seconds: int) -> str:
    ...
```
Hãy đọc tự nhiên bằng tiếng Việt:
- `total_seconds: int` → tham số đầu vào `total_seconds` có kiểu số nguyên (`int`).
- `-> str` → hàm **trả về** (`return`) một chuỗi văn bản (`str`).
- Bạn **không bắt buộc** phải tự viết type hint ở Lớp 1; chỉ cần đọc nó để biết đúng kiểu dữ liệu vào và ra!

## 4. Code mẫu chạy từng bước

```python
# Ví dụ: hàm quy đổi số phút thành chuỗi "X giờ Y phút"
def format_minutes(total_minutes: int) -> str:
    hours = total_minutes // 60
    minutes = total_minutes % 60
    return f"{hours} giờ {minutes} phút"   # Dùng return, KHÔNG dùng print ở đây!

# Gọi hàm và nhận kết quả trả về
result = format_minutes(135)
print(result)

# Minh họa lỗi kinh điển: dùng print thay vì return
def broken_double(n: int) -> int:
    print(n * 2)   # Chỉ in ra màn hình, KHÔNG trả về!

value = broken_double(5)
print("Giá trị biến value là:", value)   # Sẽ in ra None!
```

**Output dự kiến:**
```text
2 giờ 15 phút
10
Giá trị biến value là: None
```

## 5. Checklist trước khi bấm nộp bài có `def`
1. **Giữ nguyên tên hàm và tên tham số** trong `starter_code`.
2. **Viết toàn bộ logic thụt lề 4 dấu cách** bên dưới dòng `def ...:`.
3. **Không gọi `input()` bên trong hàm** khi tham số đã được truyền sẵn trong ngoặc.
4. **Dùng `return`** thay vì `print()` khi đề yêu cầu trả về giá trị.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong Python 3, kết quả và kiểu dữ liệu của biểu thức `10 / 2` là gì?",
                    "code_snippet": "res = 10 / 2\nprint(res, type(res))",
                    "options_json": [
                        {"key": "A", "text": "`5` và `<class 'int'>`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`5.0` và `<class 'float'>`", "distractor_error_type": None},
                        {"key": "C", "text": "`5.0` và `<class 'int'>`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Báo lỗi vì không ép kiểu trước khi chia", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Toán tử chia `/` trong Python 3 **luôn trả về `float`** ngay cả khi chia hết (`10 / 2 == 5.0`). Muốn lấy phần nguyên dùng `//`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Biểu thức `bool('False')` và `int(float('9.9'))` lần lượt cho kết quả nào?",
                    "code_snippet": "print(bool('False'), int(float('9.9')))",
                    "options_json": [
                        {"key": "A", "text": "`False` và `10`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`True` và `10`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`True` và `9`", "distractor_error_type": None},
                        {"key": "D", "text": "`False` và `9`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Mọi chuỗi khác rỗng (kể cả `'False'`) khi ép `bool()` đều là `True`. Hàm `int()` cắt bỏ phần thập phân nên `int(9.9) == 9`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra giá trị nào trên màn hình?",
                    "code_snippet": "a = 17\nb = 5\nx = a // b\ny = a % b\nprint(x * 10 + y)",
                    "options_json": [
                        {"key": "A", "text": "32", "distractor_error_type": None},
                        {"key": "B", "text": "34", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "23", "distractor_error_type": "logic"},
                        {"key": "D", "text": "36", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`17 // 5 = 3` (`x = 3`), `17 % 5 = 2` (`y = 2`). Do đó `x * 10 + y = 3 * 10 + 2 = 32`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dưới đây kiểm tra tổng `0.1 + 0.2` có bằng `0.3` hay không nhưng lại in ra `Sai`. Nguyên nhân gốc rễ là gì?",
                    "code_snippet": "total = 0.1 + 0.2\nif total == 0.3:\n    print('Đúng')\nelse:\n    print('Sai')",
                    "options_json": [
                        {"key": "A", "text": "Sai số nhị phân của `float` (`0.1 + 0.2` lệch khỏi `0.3`), cần dùng `math.isclose()`", "distractor_error_type": None},
                        {"key": "B", "text": "Phải dùng toán tử `===` để so sánh cả giá trị lẫn kiểu `float`, vì `==` chỉ so sánh địa chỉ bộ nhớ", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Python tự động làm tròn `total` thành số nguyên `0` khi gán tổng hai số thực vào cùng một biến", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Biểu thức `0.1 + 0.2` thiếu ngoặc đơn nên `if` chỉ kiểm tra `0.2 == 0.3` do độ ưu tiên toán tử", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Số thực dấu phẩy động nhị phân không biểu diễn chính xác `0.1` và `0.2`. Khi so sánh số thực trong Python/AI, luôn dùng `math.isclose(a, b)`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau muốn kiểm tra an toàn `100 / n > 10` khi `n` có thể bằng `0`, nhưng khi `n = 0` vẫn bị văng `ZeroDivisionError`. Vì sao?",
                    "code_snippet": "n = 0\nif (100 / n > 10) and (n != 0):\n    print('OK')",
                    "options_json": [
                        {"key": "A", "text": "Đặt vế chia `100 / n` trước `n != 0` nên cơ chế đoản mạch chưa kịp chặn khi `n == 0`", "distractor_error_type": None},
                        {"key": "B", "text": "Toán tử `and` trong Python luôn tính đồng thời cả hai vế rồi mới kết hợp kết quả, không có đoản mạch", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phải đổi toán tử `and` thành `or` để khi `n != 0` sai thì Python bỏ qua biểu thức chia `100 / n > 10`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Phải đổi phép chia thực `/` sang chia nguyên `//`, vì `100 // 0` trong Python trả về `0` thay vì báo lỗi", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Python đánh giá `and` từ trái sang phải. Phải đặt `(n != 0)` ở vế trái để khi `n == 0` thì dừng ngay trước khi thực hiện phép chia.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền biểu thức vào chỗ `___` để tính **số batch tối thiểu** cần có để chứa hết `total` mẫu dữ liệu với kích thước mỗi batch là `batch_size` (số nguyên dương):",
                    "code_snippet": "def count_batches(total: int, batch_size: int) -> int:\n    return ___",
                    "options_json": None,
                    "correct_answer": "(total + batch_size - 1) // batch_size || math.ceil(total / batch_size)",
                    "explanation_md": "Công thức chia làm tròn lên bằng số nguyên `(total + batch_size - 1) // batch_size` không bị sai số float và cực nhanh.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong Python, tên biến nào sau đây vi phạm quy tắc đặt tên (gây `SyntaxError`)?",
                    "code_snippet": "# Chọn tên biến KHÔNG hợp lệ theo cú pháp Python",
                    "options_json": [
                        {"key": "A", "text": "`student_1`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`_hidden_val`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`2nd_score`", "distractor_error_type": None},
                        {"key": "D", "text": "`MAX_EPOCHS`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Tên biến trong Python chỉ được bắt đầu bằng chữ cái hoặc dấu gạch dưới `_`, không được bắt đầu bằng chữ số (`2nd_score` gây `SyntaxError`).",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra kết quả nào trên màn hình?",
                    "code_snippet": "x = 10\ny = x\nx += 5\nprint(x, y)",
                    "options_json": [
                        {"key": "A", "text": "`15 15`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`15 10`", "distractor_error_type": None},
                        {"key": "C", "text": "`10 15`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`10 10`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Vì `int` là bất biến, `x += 5` gắn nhãn `x` sang object `15` mới, còn `y` vẫn trỏ tới object `10` ban đầu → in ra `15 10`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Kết quả của phép chia lấy nguyên `-7 // 2` và chia lấy dư `-7 % 2` trong Python là bao nhiêu?",
                    "code_snippet": "print(-7 // 2, -7 % 2)",
                    "options_json": [
                        {"key": "A", "text": "`-3` và `-1`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`-4` và `-1`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`-4` và `1`", "distractor_error_type": None},
                        {"key": "D", "text": "`-3` và `1`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Toán tử `//` làm tròn xuống về phía âm vô cùng (`-3.5` → `-4`), đồng thời luôn giữ bất biến `a == (a // b) * b + (a % b)` nên `-7 % 2 == 1`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã sau gây lỗi `TypeError: 'str' object is not callable` ở dòng cuối. Nguyên nhân là gì?",
                    "code_snippet": "str = 'SmartLearn'\nage = 20\nprint('Tuổi: ' + str(age))",
                    "options_json": [
                        {"key": "A", "text": "Đặt tên biến trùng với hàm built-in `str` (shadowing) nên không còn gọi được `str(age)`", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm `str()` chỉ tạo chuỗi rỗng, không chuyển đổi trực tiếp biến số nguyên `age` sang kiểu chuỗi được", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Thiếu dấu phẩy ngăn cách giữa `'Tuổi: '` và `str(age)`, khiến toán tử `+` gọi chuỗi như một hàm", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Vì `str` là từ khóa dành riêng giống `if`/`for`, dòng 1 đã tạo lỗi cú pháp ngay khi khai báo", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Gán `str = 'SmartLearn'` đã ghi đè tên hàm `str()` trong phạm vi hiện tại. Cần đổi tên biến thành `brand_name` hoặc tương tự.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền biểu thức vào chỗ `___` để kiểm tra `score` nằm trong đoạn `[0, 10]` theo chuẩn so sánh liên tiếp Pythonic:",
                    "code_snippet": "is_valid = ___",
                    "options_json": None,
                    "correct_answer": "0 <= score <= 10 || 0.0 <= score <= 10.0 || 0 <= score and score <= 10",
                    "explanation_md": "Python hỗ trợ so sánh liên tiếp `0 <= score <= 10`, gọn gàng và chỉ đánh giá biến `score` đúng một lần.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra giá trị và tên kiểu dữ liệu nào?",
                    "code_snippet": "val = 2 + 3 * 2 ** 3 // 4\nprint(val, type(val).__name__)",
                    "options_json": [
                        {"key": "A", "text": "`8 int`", "distractor_error_type": None},
                        {"key": "B", "text": "`8.0 float`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`10 int`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`25 int`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Thứ tự ưu tiên: `2 ** 3 = 8` → `3 * 8 = 24` → `24 // 4 = 6` (chia nguyên giữ `int`) → `2 + 6 = 8` (`int`).",
                    "primary_error_type": "code_tracing",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 1.1: Chuẩn hóa điểm Min-Max",
                    "problem_md": """### Đề bài
Trong tiền xử lý dữ liệu AI, chuẩn hóa Min-Max đưa giá trị `x` về đoạn `[0, 1]` theo công thức:
`x_norm = (x - x_min) / (x_max - x_min)`.

Hãy viết chương trình đọc từ bàn phím 3 dòng:
- Dòng 1: số thực `x`
- Dòng 2: số thực `x_min`
- Dòng 3: số thực `x_max` (đảm bảo `x_max > x_min`)

**Output:** In ra 1 dòng duy nhất là giá trị `x_norm` làm tròn đúng **4 chữ số thập phân** (ví dụ `0.5000`).

### Ràng buộc dữ liệu
- `x`, `x_min`, `x_max` là số thực hợp lệ (`float`).
- Đảm bảo `x_max > x_min` (tránh chia cho 0).

### Ví dụ
- Input:
```text
75
50
100
```
- Output:
```text
0.5000
```

### Bonus mở rộng
Tự nghĩ thêm: nếu `x_max == x_min` thì công thức trên bị lỗi gì và nên trả về bao nhiêu trong thực tế Data Science?""",
                    "starter_code": """x = float(input())
x_min = float(input())
x_max = float(input())

# Tính x_norm và in ra đúng 4 chữ số thập phân
""",
                    "solution_code": """x = float(input())
x_min = float(input())
x_max = float(input())

x_norm = (x - x_min) / (x_max - x_min)
print(f"{x_norm:.4f}")
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Áp dụng đúng ngoặc đơn: `(x - x_min) / (x_max - x_min)` để tránh sai thứ tự ưu tiên phép chia.",
                    "hint_level_2": "Dùng f-string định dạng 4 chữ số thập phân: `print(f\"{x_norm:.4f}\")`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "75\n50\n100\n", "expected_output": "0.5000", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: giá trị giữa khoảng"},
                        {"input_data": "10\n0\n40\n", "expected_output": "0.2500", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: 1/4 khoảng"},
                        {"input_data": "-5\n-10\n10\n", "expected_output": "0.2500", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: giá trị âm"},
                        {"input_data": "100\n0\n300\n", "expected_output": "0.3333", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: số thập phân vô hạn tuần hoàn"},
                    ],
                },
                {
                    "title": "Bài tập 1.2: Quy đổi giây sang HH:MM:SS",
                    "problem_md": """### Đề bài
Viết hàm `format_duration(total_seconds: int) -> str` quy đổi tổng số giây không âm thành chuỗi định dạng `HH:MM:SS` (mỗi thành phần luôn đủ 2 chữ số, ví dụ `01:05:09`).

### Input / Output & Ràng buộc
- **Input:** `total_seconds` (`int`), thỏa mãn `total_seconds >= 0`.
- **Output:** Chuỗi định dạng `HH:MM:SS` (giờ có thể vượt quá `23` nếu `total_seconds >= 86400`, luôn đệm số `0` ở đầu nếu nhỏ hơn 10).

### Gợi ý thuật toán
1. `hours = total_seconds // 3600`
2. `rem = total_seconds % 3600`
3. `minutes = rem // 60`
4. `seconds = rem % 60`
5. Dùng f-string `{hours:02d}:{minutes:02d}:{seconds:02d}`.

### Ví dụ
- `format_duration(3665)` → `"01:01:05"`
- `format_duration(59)` → `"00:00:59"`""",
                    "starter_code": """def format_duration(total_seconds: int) -> str:
    # Viết lời giải của bạn tại đây
    pass
""",
                    "solution_code": """def format_duration(total_seconds: int) -> str:
    hours = total_seconds // 3600
    rem = total_seconds % 3600
    minutes = rem // 60
    seconds = rem % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Sử dụng toán tử chia lấy nguyên `//` và chia lấy dư `%` với 3600 và 60.",
                    "hint_level_2": "Định dạng đủ 2 chữ số có số 0 ở đầu bằng `:02d` trong f-string.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(format_duration(3665))", "expected_output": "01:01:05", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 1 giờ 1 phút 5 giây"},
                        {"input_data": "print(format_duration(59))", "expected_output": "00:00:59", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: dưới 1 phút"},
                        {"input_data": "print(format_duration(0))", "expected_output": "00:00:00", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: mốc 0 giây"},
                        {"input_data": "print(format_duration(86399))", "expected_output": "23:59:59", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: cuối ngày"},
                    ],
                },
                {
                    "title": "Bài tập 1.1C: Tính Phân trang API (page, per_page, total_pages, offset, has_next, has_previous)",
                    "problem_md": """### Đề bài
Trong Backend API và phân chia mini-batch dữ liệu AI, bạn thường cần tính đầy đủ các thông số phân trang cho một danh sách gồm `total_items` phần tử, mỗi trang hiển thị `per_page` phần tử, đang yêu cầu xem trang thứ `page`.

Viết hàm `compute_pagination(total_items: int, per_page: int, page: int) -> str` thực hiện:
1. **Kiểm tra dữ liệu đầu vào:** Nếu `total_items < 0` hoặc `per_page <= 0` hoặc `page < 1` → trả về `"INVALID"`.
2. **Tính toán các thông số phân trang:**
   - `total_pages`: tổng số trang tối thiểu để chứa hết `total_items` (nếu `total_items == 0` thì `total_pages = 0`, ngược lại `(total_items + per_page - 1) // per_page`).
   - `offset`: chỉ số bắt đầu (0-based) của trang hiện tại: `(page - 1) * per_page`.
   - `page_count`: số phần tử thực tế hiển thị trên trang `page` (`min(per_page, max(0, total_items - offset))`).
   - `has_next`: `True` nếu còn trang kế tiếp (`page < total_pages`), ngược lại `False`.
   - `has_previous`: `True` nếu có trang trước hợp lệ (`total_pages > 0 and 1 < page <= total_pages`), ngược lại `False`.
3. **Output:** Trả về chuỗi đúng định dạng:
   `page=<page>|per_page=<per_page>|total_pages=<total_pages>|offset=<offset>|count=<page_count>|has_next=<has_next>|has_previous=<has_previous>`

### Ràng buộc dữ liệu
- `total_items`, `per_page`, `page` đều là số nguyên (`int`).
- Trường hợp hợp lệ: `total_items >= 0`, `per_page > 0`, `page >= 1`.

### Ví dụ
- `compute_pagination(105, 32, 2)` → `"page=2|per_page=32|total_pages=4|offset=32|count=32|has_next=True|has_previous=True"`
- `compute_pagination(105, 32, 4)` → `"page=4|per_page=32|total_pages=4|offset=96|count=9|has_next=False|has_previous=True"`
- `compute_pagination(0, 10, 1)` → `"page=1|per_page=10|total_pages=0|offset=0|count=0|has_next=False|has_previous=False"`
- `compute_pagination(20, 0, 1)` → `"INVALID"`""",
                    "starter_code": """def compute_pagination(total_items: int, per_page: int, page: int) -> str:
    # 1. Kiểm tra dữ liệu không hợp lệ -> "INVALID"
    # 2. Tính total_pages, offset, page_count, has_next, has_previous
    # 3. Trả về chuỗi đúng định dạng yêu cầu
    pass
""",
                    "solution_code": """def compute_pagination(total_items: int, per_page: int, page: int) -> str:
    if total_items < 0 or per_page <= 0 or page < 1:
        return "INVALID"
    total_pages = 0 if total_items == 0 else (total_items + per_page - 1) // per_page
    offset = (page - 1) * per_page
    remaining = max(0, total_items - offset)
    page_count = min(per_page, remaining)
    has_next = page < total_pages
    has_previous = total_pages > 0 and 1 < page <= total_pages
    return (
        f"page={page}|per_page={per_page}|total_pages={total_pages}"
        f"|offset={offset}|count={page_count}"
        f"|has_next={has_next}|has_previous={has_previous}"
    )
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Kiểm tra `total_items < 0 or per_page <= 0 or page < 1` trước tiên để trả về `'INVALID'`. Sau đó dùng công thức chia nguyên làm tròn lên `(total_items + per_page - 1) // per_page` khi `total_items > 0`.",
                    "hint_level_2": "Tính `has_next = page < total_pages` và `has_previous = total_pages > 0 and 1 < page <= total_pages`, rồi ghép bằng f-string đúng thứ tự khóa.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(compute_pagination(105, 32, 2))", "expected_output": "page=2|per_page=32|total_pages=4|offset=32|count=32|has_next=True|has_previous=True", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: trang giữa (có cả trước và sau)"},
                        {"input_data": "print(compute_pagination(105, 32, 4))", "expected_output": "page=4|per_page=32|total_pages=4|offset=96|count=9|has_next=False|has_previous=True", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: trang cuối lẻ phần tử"},
                        {"input_data": "print(compute_pagination(60, 20, 1))", "expected_output": "page=1|per_page=20|total_pages=3|offset=0|count=20|has_next=True|has_previous=False", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: trang đầu tiên chia hết"},
                        {"input_data": "print(compute_pagination(0, 10, 1))", "expected_output": "page=1|per_page=10|total_pages=0|offset=0|count=0|has_next=False|has_previous=False", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tập dữ liệu rỗng"},
                        {"input_data": "print(compute_pagination(25, 10, 5))", "expected_output": "page=5|per_page=10|total_pages=3|offset=40|count=0|has_next=False|has_previous=False", "is_hidden": True, "order_index": 5, "description": "Ẩn 3: trang vượt quá total_pages"},
                        {"input_data": "print(compute_pagination(-5, 10, 1), compute_pagination(10, 0, 1), compute_pagination(10, 5, 0))", "expected_output": "INVALID INVALID INVALID", "is_hidden": True, "order_index": 6, "description": "Ẩn 4: dữ liệu đầu vào không hợp lệ"},
                    ],
                },
                {
                    "title": "Bài tập 1.1D: Tính Lãi kép & So sánh Số thực An toàn (math.isclose)",
                    "problem_md": """### Đề bài
Viết hàm `check_compound_target(principal: float, annual_rate: float, years: int, target: float) -> str` tính số tiền cuối kỳ theo công thức lãi kép:
`final_amount = principal * ((1 + annual_rate) ** years)`

Sau đó kiểm tra xem `final_amount` đã **đạt mục tiêu** `target` hay chưa:
- Coi là **đạt (`REACHED`)** nếu `final_amount > target` **hoặc** `math.isclose(final_amount, target, rel_tol=1e-9, abs_tol=1e-6)` (tránh bẫy sai số `float` như `1000 * 1.1 ** 3` hay `0.1 + 0.2`).
- Ngược lại là **chưa đạt (`SHORT`)**.

**Output:** Trả về chuỗi `f"{final_amount:.2f}|REACHED"` hoặc `f"{final_amount:.2f}|SHORT"`.

### Ví dụ
- `check_compound_target(1000.0, 0.1, 3, 1331.0)` → `"1331.00|REACHED"`
- `check_compound_target(1000.0, 0.05, 2, 1200.0)` → `"1102.50|SHORT"`""",
                    "starter_code": """import math


def check_compound_target(principal: float, annual_rate: float, years: int, target: float) -> str:
    # Tính lãi kép và so sánh an toàn bằng math.isclose
    pass
""",
                    "solution_code": """import math


def check_compound_target(principal: float, annual_rate: float, years: int, target: float) -> str:
    final_amount = principal * ((1.0 + annual_rate) ** years)
    reached = (final_amount > target) or math.isclose(final_amount, target, rel_tol=1e-9, abs_tol=1e-6)
    status = "REACHED" if reached else "SHORT"
    return f"{final_amount:.2f}|{status}"
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Sử dụng toán tử lũy thừa `**` cho `(1.0 + annual_rate) ** years`.",
                    "hint_level_2": "Không dùng `final_amount >= target` thuần túy; hãy kết hợp `(final_amount > target) or math.isclose(final_amount, target, rel_tol=1e-9, abs_tol=1e-6)`.",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(check_compound_target(1000.0, 0.1, 3, 1331.0))", "expected_output": "1331.00|REACHED", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: khớp sát mục tiêu với float"},
                        {"input_data": "print(check_compound_target(1000.0, 0.05, 2, 1200.0))", "expected_output": "1102.50|SHORT", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chưa đạt mục tiêu"},
                        {"input_data": "print(check_compound_target(100.0, 0.2, 1, 120.00000000000001))", "expected_output": "120.00|REACHED", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: sai số IEEE-754 nhỏ hơn 1e-9"},
                        {"input_data": "print(check_compound_target(500.0, 0.0, 5, 500.0))", "expected_output": "500.00|REACHED", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: lãi suất 0% đạt đúng vốn gốc"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G1-T2: Nhập xuất & Câu điều kiện
        # =====================================================================
        {
            "code": "G1-T2",
            "title": "Nhập xuất dữ liệu (input, print) & Câu điều kiện (if/elif/else, match-case)",
            "description": "Đọc/ghi dữ liệu sạch với f-string, rẽ nhánh logic if-elif-else, Truthy/Falsy và cấu trúc match-case Python 3.10+.",
            "order_index": 2,
            "prerequisites": ["G1-T1"],
            "lessons": [
                {
                    "title": "Bài 1.3: Nhập xuất dữ liệu chuẩn Python 3.10+ & f-string thực chiến",
                    "order_index": 1,
                    "estimated_minutes": 25,
                    "content_md": """# Nhập xuất dữ liệu với `input()`, `print()` và f-string

## 1. Giải thích bản chất
- **`input(prompt)`** tạm dừng chương trình, đọc 1 dòng văn bản từ bàn phím và **luôn trả về kiểu `str`**, bất kể người dùng nhập chữ hay số.
- **`print(*objects, sep=" ", end="\\n")`** xuất dữ liệu ra màn hình console (`stdout`), hỗ trợ định dạng đẹp bằng **f-string** (chuẩn hiện đại từ Python 3.6+ và bổ sung `f"{var=}"` từ Python 3.8+).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# Giả lập dữ liệu nhập: "  Minh  " và "8.678"
student = "  Minh  ".strip()
score = float("8.678")
tuition = 2_450_000

# f-string định dạng số thập phân, phân tách hàng nghìn và căn lề bảng
print(f"Học viên: {student} | Điểm: {score:.2f} | Học phí: {tuition:,} VNĐ")

# Tùy chỉnh sep và end
print("Python", "Data", "AI", sep=" -> ", end=" [OK]\\n")

# Căn lề báo cáo kiểu bảng (trái <, phải >, giữa ^)
print(f"{'Môn học':<12} | {'Điểm':>6}")
print(f"{'Python':<12} | {9.25:>6.2f}")

# Debug nhanh giá trị biến bằng dấu =
epoch = 10
loss = 0.03142
print(f"Log nhanh: {epoch=}, {loss=:.4f}")
```

**Output dự kiến:**
```text
Học viên: Minh | Điểm: 8.68 | Học phí: 2,450,000 VNĐ
Python -> Data -> AI [OK]
Môn học      |   Điểm
Python       |   9.25
Log nhanh: epoch=10, loss=0.0314
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên ép kiểu `input()`:** `"10" + "20"` sẽ nối thành `"1020"` thay vì cộng thành `30`.
- **Không dùng `.strip()`:** Chuỗi người dùng nhập có khoảng trắng thừa ở cuối khiến so sánh `cmd == "exit"` bị sai.
- **Best Practices:** Tuyệt đối ưu tiên f-string thay cho nối chuỗi `+` hay `%s` — chạy nhanh hơn và đọc như tiếng Việt tự nhiên.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Data / AI:** In log theo dõi training từng epoch: `f"Epoch {epoch:03d} | Loss: {loss:.4f} | Acc: {acc:.2%}"`.
- **Backend / DevOps:** In bảng trạng thái các microservice căn cột gọn gàng trong CLI tool.
""",
                },
                {
                    "title": "Bài 1.4: Câu điều kiện if / elif / else, Truthy-Falsy & match-case (Python 3.10+)",
                    "order_index": 2,
                    "estimated_minutes": 30,
                    "content_md": """# Câu điều kiện `if / elif / else` và `match-case`

## 1. Giải thích bản chất
- Câu điều kiện giúp chương trình **rẽ nhánh hành vi** theo dữ liệu đầu vào.
- Python dùng **thụt lề 4 dấu cách (indentation)** để phân định khối lệnh thay vì `{}`.
- Trong chuỗi `if -> elif -> else`, Python kiểm tra tuần tự từ trên xuống; hễ gặp nhánh đầu tiên đúng (`True`), nó chạy nhánh đó rồi **bỏ qua toàn bộ phần còn lại**.
- **Truthy / Falsy:** `0`, `0.0`, `""`, `None`, `[]`, `{}` là Falsy (`False`); các giá trị khác rỗng/khác 0 là Truthy (`True`).
- Từ **Python 3.10+**, `match ... case` giúp xử lý menu/mã lệnh cực kỳ sáng sủa.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
score = 8.4

# Thứ tự nhánh luôn đi từ điều kiện HẸP/CAO xuống RỘNG/THẤP
if not (0 <= score <= 10):
    rank = "Không hợp lệ"
elif score >= 8.5:
    rank = "Xuất sắc"
elif score >= 7.0:
    rank = "Khá"
elif score >= 5.0:
    rank = "Trung bình"
else:
    rank = "Cần củng cố"

print("Xếp loại:", rank)

# Toán tử 3 ngôi (Ternary) cho biểu thức ngắn
prob = 0.72
label = "Spam" if prob >= 0.5 else "Normal"
print("Dự đoán AI:", label)

# match-case chuẩn Python 3.10+
http_status = 404
match http_status:
    case 200 | 201:
        msg = "Thành công"
    case 401 | 403:
        msg = "Không đủ quyền truy cập"
    case 404:
        msg = "Không tìm thấy tài nguyên"
    case _:
        msg = "Lỗi hệ thống khác"
print(f"HTTP {http_status}: {msg}")
```

**Output dự kiến:**
```text
Xếp loại: Khá
Dự đoán AI: Spam
HTTP 404: Không tìm thấy tài nguyên
```

## 3. Bảng Trace luồng rẽ nhánh với `score = 8.4`

| Nhánh kiểm tra | Biểu thức điều kiện | Kết quả | Hành động của Python |
|---|---|---|---|
| `if` | `not (0 <= 8.4 <= 10)` | `False` | Bỏ qua, kiểm tra `elif` tiếp theo |
| `elif 1` | `8.4 >= 8.5` | `False` | Bỏ qua, kiểm tra `elif` tiếp theo |
| `elif 2` | `8.4 >= 7.0` | `True` | Gán `rank = "Khá"` và **thoát khỏi chuỗi if-elif** |
| `elif 3`, `else` | *(Không kiểm tra)* | — | Bị bỏ qua hoàn toàn |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Dùng nhiều `if` rời rạc thay cho `elif`:** Điểm `9.0` sẽ khớp cả `>= 8.5`, `>= 7.0`, `>= 5.0` → ghi đè sai kết quả!
- **Đặt điều kiện rộng lên trước điều kiện hẹp:** Ví dụ `if score >= 5.0:` đặt trước `elif score >= 8.5:` khiến nhánh `8.5` thành **dead code** (không bao giờ chạy).
- **Best Practices:** Viết `if is_ready:` thay vì `if is_ready == True:`; ưu tiên Guard Clause (trả về/xử lý lỗi sớm) để tránh lồng `if` quá 3 tầng.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Phân luồng HTTP status code, kiểm tra luật nghiệp vụ khuyến mãi, kiểm soát phân quyền RBAC.
- **Data / AI:** Phân lớp theo ngưỡng xác suất (thresholding), lưu model checkpoint khi `val_loss < best_loss`.

## 6. Thực hành Tư duy 7 Bước qua Bài toán Tính Tiền điện Bậc thang
Trước khi gõ code cho bài tính tiền điện lũy tiến (`1–50`: 1800đ, `51–100`: 2000đ, `101–200`: 2500đ, `>200`: 3000đ), hãy đi từng bước:
1. **Đọc đề:** Tiền tính **lũy tiến từng bậc** — chỉ phần kWh vượt mốc mới áp dụng đơn giá bậc cao hơn.
2. **Input:** `kwh: int` (số điện tiêu thụ).
3. **Output:** `int` (tổng tiền điện tính bằng VNĐ).
4. **Phân tích các trường hợp & biên:**
   - Biên không hợp lệ/bằng 0: `kwh <= 0` → `0`.
   - Mốc chuyển bậc: `50`, `51`, `100`, `101`, `200`, `201`.
5. **Thuật toán bằng ngôn ngữ tự nhiên:**
   - Nếu `kwh <= 0`: trả về `0`.
   - Nếu `kwh <= 50`: tiền = `kwh × 1800`.
   - Nếu `kwh <= 100`: tiền = tiền 50 số bậc 1 + `(kwh - 50) × 2000`.
   - Nếu `kwh <= 200`: tiền = tiền bậc 1 + bậc 2 + `(kwh - 100) × 2500`.
   - Ngược lại (`> 200`): tiền = tiền 3 bậc đầu + `(kwh - 200) × 3000`.
6. **Chuyển sang Python:** Viết chuỗi `if / elif / else` theo đúng thứ tự ngưỡng tăng dần.
7. **Kiểm tra trường hợp biên:** Thử tay với `kwh = 0` (`0`), `kwh = 50` (`90000`), `kwh = 51` (`92000`), `kwh = 120` (`240000`).""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Hàm `input()` trong Python luôn trả về dữ liệu thuộc kiểu nào?",
                    "code_snippet": "x = input('Nhập số: ')  # Người dùng gõ 42",
                    "options_json": [
                        {"key": "A", "text": "`int` nếu người dùng gõ số nguyên", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Luôn luôn là `str`", "distractor_error_type": None},
                        {"key": "C", "text": "`float` nếu có chữ số", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`None` nếu không ép kiểu", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`input()` luôn đọc một dòng ký tự và trả về `str`. Muốn tính toán số học phải ép kiểu bằng `int()` hoặc `float()`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra gì?",
                    "code_snippet": "score = 9.0\nres = ''\nif score >= 8.5:\n    res += 'A'\nif score >= 7.0:\n    res += 'B'\nelse:\n    res += 'C'\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "`A`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`AB`", "distractor_error_type": None},
                        {"key": "C", "text": "`B`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "`ABC`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Vì dùng hai lệnh `if` độc lập thay vì `elif`, nên `score = 9.0` thỏa cả `>= 8.5` (nối `'A'`) lẫn `>= 7.0` (nối `'B'`) → in ra `AB`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Trong cấu trúc `match ... case` của Python 3.10+, mẫu `case _:` có ý nghĩa gì?",
                    "code_snippet": "match cmd:\n    case 'start': ...\n    case _: print('Unknown')",
                    "options_json": [
                        {"key": "A", "text": "Khớp với mọi giá trị còn lại (wildcard mặc định, tương tự `else`)", "distractor_error_type": None},
                        {"key": "B", "text": "Chỉ khớp khi `cmd` mang đúng giá trị là chuỗi dấu gạch dưới `'_'`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Chỉ khớp khi `cmd` bằng `None` hoặc biến chưa có giá trị", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Báo lỗi cú pháp vì `_` không phải hằng hay literal hợp lệ", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trong `match-case`, `case _:` là nhánh mặc định khớp với mọi trường hợp không rơi vào các `case` phía trên.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Người dùng nhập `10` và `20`, nhưng đoạn mã dưới đây lại in ra `1020`. Dòng lỗi nằm ở đâu?",
                    "code_snippet": "a = input()\nb = input()\nprint(a + b)",
                    "options_json": [
                        {"key": "A", "text": "Chưa ép kiểu `int()` hoặc `float()` sau `input()`, nên `+` thực hiện nối chuỗi", "distractor_error_type": None},
                        {"key": "B", "text": "Không được dùng `+` trong `print()`; phải gán `c = a + b` ở dòng riêng trước", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Thiếu tham số `sep=' '` trong `print()`, nên Python ghép sát hai kết quả", "distractor_error_type": "application"},
                        {"key": "D", "text": "Phải đổi `a + b` thành `a & b` để cộng giá trị thay vì ghép hai biến", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`input()` trả về chuỗi `'10'` và `'20'`. Toán tử `+` trên hai chuỗi sẽ nối chúng thành `'1020'`. Cần viết `int(input())`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm tính thuế cần áp `0%` nếu thu nhập `< 11`, `5%` nếu `< 18`, còn lại `10%`. Vì sao với `income = 8`, hàm lại trả về `5`?",
                    "code_snippet": "def tax_rate(income):\n    if income < 18:\n        return 5\n    elif income < 11:\n        return 0\n    return 10",
                    "options_json": [
                        {"key": "A", "text": "Nhánh `income < 18` rộng hơn bị đặt trước `income < 11`, làm nhánh `< 11` không bao giờ chạy", "distractor_error_type": None},
                        {"key": "B", "text": "Thiếu từ khóa `else:` trước `return 10`, khiến Python không nhận diện được ranh giới của khối `if-elif`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Phải đổi `elif` thành `if` riêng biệt; dùng `elif` làm nhánh sau chỉ kiểm tra khi hàm chưa gọi `return`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Biến `income` chưa ép sang `float` nên ngưỡng `< 11` bị bỏ qua khi so sánh", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Với `income = 8`, điều kiện `8 < 18` đúng ngay nhánh đầu tiên và trả về `5`. Cần đưa `if income < 11:` lên trước.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền biểu thức toán tử 3 ngôi vào chỗ `___` để trả về `'Pass'` nếu `score >= 5.0`, ngược lại trả về `'Fail'`:",
                    "code_snippet": "def grade_status(score: float) -> str:\n    return ___",
                    "options_json": None,
                    "correct_answer": "'Pass' if score >= 5.0 else 'Fail' || \"Pass\" if score >= 5.0 else \"Fail\" || 'Pass' if score >= 5 else 'Fail' || \"Pass\" if score >= 5 else \"Fail\"",
                    "explanation_md": "Cú pháp toán tử 3 ngôi trong Python là `<giá_trị_nếu_đúng> if <điều_kiện> else <giá_trị_nếu_sai>`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong Python, giá trị nào sau đây được đánh giá là **Truthy** (đúng) khi đặt trong điều kiện `if`?",
                    "code_snippet": "for item in [0, '', '0', None]:\n    if item:\n        print(repr(item))",
                    "options_json": [
                        {"key": "A", "text": "`0` (số nguyên không)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`''` (chuỗi rỗng độ dài 0)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`'0'` (chuỗi gồm ký tự 0)", "distractor_error_type": None},
                        {"key": "D", "text": "`None` (giá trị đặc biệt rỗng)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Chỉ các giá trị rỗng/bằng 0 (`0`, `0.0`, `''`, `None`, `[]`, `{}`) là Falsy; chuỗi `'0'` có độ dài 1 nên là Truthy.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Lệnh `print('A', 'B', 'C', sep='-', end='!')` xuất ra màn hình chuỗi ký tự nào?",
                    "code_snippet": "print('A', 'B', 'C', sep='-', end='!')",
                    "options_json": [
                        {"key": "A", "text": "`A B C-!`", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "`A-B-C!`", "distractor_error_type": None},
                        {"key": "C", "text": "`A-B-C-!`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`-A-B-C!`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`sep='-'` chỉ chèn giữa các đối số (`A-B-C`), còn `end='!'` thay cho ký tự xuống dòng ở cuối cùng → `A-B-C!`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dùng `match-case` dưới đây in ra kết quả nào khi `status = 403`?",
                    "code_snippet": "status = 403\nmatch status:\n    case 200 | 201:\n        out = 'OK'\n    case 401 | 403:\n        out = 'AUTH'\n    case 403:\n        out = 'FORBIDDEN'\n    case _:\n        out = 'OTHER'\nprint(out)",
                    "options_json": [
                        {"key": "A", "text": "`FORBIDDEN`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "`AUTH`", "distractor_error_type": None},
                        {"key": "C", "text": "`AUTHFORBIDDEN`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Báo `SyntaxError` vì trùng giá trị `403`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`match-case` trong Python khớp nhánh đầu tiên thỏa điều kiện (`case 401 | 403:`) rồi thoát ngay, không trôi xuống nhánh sau (không fall-through như C/Java).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Người dùng gõ `'  EXIT  '` (có khoảng trắng hai đầu và viết hoa) nhưng chương trình không nhận diện được lệnh thoát. Cách sửa sạch nhất là gì?",
                    "code_snippet": "cmd = input('Lệnh: ')\nif cmd == 'exit':\n    print('Thoát')",
                    "options_json": [
                        {"key": "A", "text": "Chuẩn hóa đầu vào: `cmd = input('Lệnh: ').strip().lower()` trước khi so sánh", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi toán tử `==` thành `is`, vì `==` chỉ so sánh độ dài hai chuỗi chứ không so sánh nội dung", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Ép kiểu `int(cmd)` trước khi so sánh để bỏ khoảng trắng thừa hai đầu", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Đổi `'exit'` thành nháy kép `\"exit\"`, vì nháy đơn phân biệt hoa thường", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Gọi `.strip().lower()` loại bỏ khoảng trắng thừa hai đầu và đưa về chữ thường giúp so sánh lệnh đầu vào ổn định.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền phần định dạng trong f-string vào chỗ `___` để in biến `loss = 0.03142` làm tròn đúng 4 chữ số thập phân (`0.0314`):",
                    "code_snippet": "loss = 0.03142\nprint(f\"{___}\")",
                    "options_json": None,
                    "correct_answer": "loss:.4f",
                    "explanation_md": "Định dạng `:.4f` trong f-string hiển thị số thực với đúng 4 chữ số sau dấu chấm thập phân.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Với `x = 0` và `y = 5`, đoạn mã sau in ra giá trị nào?",
                    "code_snippet": "x = 0\ny = 5\nres = 'A' if x else ('B' if y > 10 else 'C')\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "`A`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`B`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`C`", "distractor_error_type": None},
                        {"key": "D", "text": "`0`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`x = 0` là Falsy nên chạy nhánh `else`; tiếp tục kiểm tra `y > 10` (`5 > 10` là `False`) nên trả về `'C'`.",
                    "primary_error_type": "code_tracing",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 1.3 (Dự án G1): Máy tính cơ bản (CLI Calculator)",
                    "problem_md": """### Đề bài chi tiết
Xây dựng hàm `calculate(a: float, op: str, b: float) -> str` thực hiện các phép tính cơ bản:
- **Input:** `a` (số thực), `op` (chuỗi phép toán thuộc `+`, `-`, `*`, `/`, `//`, `%`, `**`), `b` (số thực).
- **Output (chuỗi trả về):**
  - Nếu `op` không nằm trong 7 phép toán trên → trả về `"INVALID_OP"`.
  - Nếu `op` là `/`, `//`, `%` và `b == 0` → trả về `"DIV_BY_ZERO"`.
  - Ngược lại, trả về kết quả làm tròn **2 chữ số thập phân** (ví dụ `"12.50"`).

### Gợi ý thuật toán từng bước
1. Kiểm tra `op` có thuộc tập hợp lệ hay không.
2. Kiểm tra điều kiện chia cho 0 (`op in ("/", "//", "%") and b == 0`).
3. Dùng `match op:` (Python 3.10+) hoặc `if/elif` để tính `res`.
4. Trả về `f"{res:.2f}"`.

### Bài tập mở rộng (Bonus)
Sau khi pass hết test case, hãy thử mở rộng trên máy cá nhân thành vòng lặp nhập liên tục đến khi gõ `'q'` và hỗ trợ biến nhớ `ans`.""",
                    "starter_code": """def calculate(a: float, op: str, b: float) -> str:
    # Cài đặt máy tính hỗ trợ +, -, *, /, //, %, **
    pass
""",
                    "solution_code": """def calculate(a: float, op: str, b: float) -> str:
    if op not in ("+", "-", "*", "/", "//", "%", "**"):
        return "INVALID_OP"
    if op in ("/", "//", "%") and b == 0:
        return "DIV_BY_ZERO"

    match op:
        case "+":
            res = a + b
        case "-":
            res = a - b
        case "*":
            res = a * b
        case "/":
            res = a / b
        case "//":
            res = a // b
        case "%":
            res = a % b
        case "**":
            res = a ** b
    return f"{res:.2f}"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Nhớ kiểm tra `b == 0` cho cả 3 phép toán `/`, `//`, `%` trước khi tính.",
                    "hint_level_2": "Dùng `match op:` kết hợp trả về `f\"{res:.2f}\"` để đảm bảo luôn có 2 chữ số sau dấu phẩy.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(calculate(10, '/', 4))", "expected_output": "2.50", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: phép chia thực"},
                        {"input_data": "print(calculate(7, '/', 0))", "expected_output": "DIV_BY_ZERO", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chia cho 0"},
                        {"input_data": "print(calculate(2, '**', 5))", "expected_output": "32.00", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: lũy thừa"},
                        {"input_data": "print(calculate(9, '^', 2))", "expected_output": "INVALID_OP", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: phép toán không hợp lệ"},
                    ],
                },
                {
                    "title": "Bài tập 1.4: Kiểm tra năm nhuận (Leap Year)",
                    "problem_md": """### Đề bài
Viết hàm `is_leap_year(year: int) -> bool` trả về `True` nếu `year` là năm nhuận theo lịch Gregory, ngược lại `False`.

**Quy tắc năm nhuận:**
- Chia hết cho `400` → Năm nhuận (`True`)
- Hoặc chia hết cho `4` **và không** chia hết cho `100` → Năm nhuận (`True`)
- Các trường hợp còn lại → `False`

### Ràng buộc dữ liệu
- `year` là số nguyên dương (`year >= 1`).

### Ví dụ
- `is_leap_year(2024)` → `True`
- `is_leap_year(1900)` → `False`
- `is_leap_year(2000)` → `True`""",
                    "starter_code": """def is_leap_year(year: int) -> bool:
    # Viết điều kiện kiểm tra năm nhuận
    pass
""",
                    "solution_code": """def is_leap_year(year: int) -> bool:
    return (year % 400 == 0) or (year % 4 == 0 and year % 100 != 0)
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Kết hợp 2 điều kiện bằng `or`: chia hết cho 400 HOẶC (chia hết cho 4 và không chia hết cho 100).",
                    "hint_level_2": "Năm 1900 chia hết cho 4 nhưng chia hết cho 100 và không chia hết cho 400 nên KHÔNG nhuận.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(is_leap_year(2024))", "expected_output": "True", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: năm 2024"},
                        {"input_data": "print(is_leap_year(1900))", "expected_output": "False", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: năm thế kỷ không chia hết 400"},
                        {"input_data": "print(is_leap_year(2000))", "expected_output": "True", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chia hết cho 400"},
                        {"input_data": "print(is_leap_year(2026))", "expected_output": "False", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: năm thường"},
                    ],
                },
                {
                    "title": "Bài tập 1.4b: Xếp loại học lực theo thang điểm 10",
                    "problem_md": """### Đề bài
Trong hệ thống quản lý đào tạo SmartLearn, bạn cần viết hàm `classify_score(score: float) -> str` xếp loại học lực của học viên dựa trên điểm tổng kết theo thang điểm 10.

**Quy tắc xếp loại:**
- Nếu `score < 0` hoặc `score > 10` → `"INVALID"`
- Nếu `score >= 8.5` → `"Giỏi"`
- Nếu `score >= 7.0` → `"Khá"`
- Nếu `score >= 5.0` → `"Trung bình"`
- Còn lại (`0 <= score < 5.0`) → `"Yếu"`

### Input / Output & Ràng buộc
- **Input:** `score` (`float`) là điểm số bất kỳ (có thể nằm ngoài `[0, 10]`).
- **Output:** Chuỗi xếp loại đúng chính tả và hoa/thường như trên.

### Ví dụ
- `classify_score(9.0)` → `"Giỏi"`
- `classify_score(7.0)` → `"Khá"`
- `classify_score(10.5)` → `"INVALID"`""",
                    "starter_code": """def classify_score(score: float) -> str:
    # Kiểm tra hợp lệ [0, 10] và phân loại theo thứ tự từ cao xuống thấp
    pass
""",
                    "solution_code": """def classify_score(score: float) -> str:
    if score < 0 or score > 10:
        return "INVALID"
    if score >= 8.5:
        return "Giỏi"
    elif score >= 7.0:
        return "Khá"
    elif score >= 5.0:
        return "Trung bình"
    else:
        return "Yếu"
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Luôn kiểm tra dữ liệu không hợp lệ `score < 0 or score > 10` trước khi xét các ngưỡng điểm.",
                    "hint_level_2": "Sắp xếp các nhánh `if / elif` giảm dần: `>= 8.5`, `>= 7.0`, `>= 5.0`, còn lại là `else`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(classify_score(9.0), classify_score(7.5))", "expected_output": "Giỏi Khá", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: mức Giỏi và Khá"},
                        {"input_data": "print(classify_score(5.5), classify_score(3.2))", "expected_output": "Trung bình Yếu", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: mức Trung bình và Yếu"},
                        {"input_data": "print(classify_score(8.5), classify_score(7.0), classify_score(5.0))", "expected_output": "Giỏi Khá Trung bình", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: đúng các mốc biên dưới"},
                        {"input_data": "print(classify_score(0.0), classify_score(10.0))", "expected_output": "Yếu Giỏi", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: hai biên cực trị 0 và 10"},
                        {"input_data": "print(classify_score(-0.1), classify_score(10.1))", "expected_output": "INVALID INVALID", "is_hidden": True, "order_index": 5, "description": "Ẩn 3: điểm ngoài khoảng hợp lệ"},
                    ],
                },
                {
                    "title": "Bài tập 1.2C: Tính Tiền điện Bậc thang (Progressive Pricing)",
                    "problem_md": """### Đề bài
Viết hàm `calc_electricity_bill(kwh: int) -> int` tính tổng tiền điện (VNĐ) theo biểu giá **lũy tiến từng bậc**:
- Nếu `kwh <= 0` → trả về `0`.
- **Bậc 1** (`1` đến `50` kWh đầu tiên): `1800` VNĐ/kWh.
- **Bậc 2** (`51` đến `100` kWh tiếp theo): `2000` VNĐ/kWh.
- **Bậc 3** (`101` đến `200` kWh tiếp theo): `2500` VNĐ/kWh.
- **Bậc 4** (từ kWh thứ `201` trở lên): `3000` VNĐ/kWh.

### Hướng dẫn phân tích bài toán (7 bước tư duy lập trình)
1. **Input / Output:** Nhận `kwh` (`int`) → trả về tổng tiền (`int`).
2. **Các trường hợp cần tách nhánh:** `kwh <= 0`, `1..50`, `51..100`, `101..200`, `>= 201`.
3. **Thuật toán ngôn ngữ tự nhiên:** Cộng dồn tiền cố định của các bậc đã dùng hết, rồi chỉ nhân **phần dư vượt mốc** với đơn giá của bậc hiện tại.
4. **Kiểm tra biên trước khi nộp:** Tự kiểm tra bằng tay các mốc `kwh = 0`, `kwh = 50`, `kwh = 51`, `kwh = 200`, `kwh = 250`.

### Ví dụ
- `calc_electricity_bill(40)` → `40 * 1800 = 72000`
- `calc_electricity_bill(120)` → `50 * 1800 + 50 * 2000 + 20 * 2500 = 240000`""",
                    "starter_code": """def calc_electricity_bill(kwh: int) -> int:
    # Tính tiền điện theo 4 bậc lũy tiến
    pass
""",
                    "solution_code": """def calc_electricity_bill(kwh: int) -> int:
    if kwh <= 0:
        return 0
    if kwh <= 50:
        return kwh * 1800
    if kwh <= 100:
        return 50 * 1800 + (kwh - 50) * 2000
    if kwh <= 200:
        return 50 * 1800 + 50 * 2000 + (kwh - 100) * 2500
    return 50 * 1800 + 50 * 2000 + 100 * 2500 + (kwh - 200) * 3000
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Chia thành các nhánh `if/elif` theo ngưỡng `<= 0`, `<= 50`, `<= 100`, `<= 200` và `> 200`.",
                    "hint_level_2": "Chỉ nhân phần kWh vượt ngưỡng với đơn giá bậc mới, không nhân toàn bộ `kwh` với đơn giá cao nhất!",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(calc_electricity_bill(40))", "expected_output": "72000", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: chỉ ở bậc 1"},
                        {"input_data": "print(calc_electricity_bill(120))", "expected_output": "240000", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: bậc 3"},
                        {"input_data": "print(calc_electricity_bill(0))", "expected_output": "0", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: mốc 0 kWh"},
                        {"input_data": "print(calc_electricity_bill(250))", "expected_output": "590000", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: vượt bậc 4"},
                    ],
                },
                {
                    "title": "Bài tập 1.2D: Bộ định tuyến Lệnh CLI bằng match-case (Python 3.10+)",
                    "problem_md": """### Đề bài
Xây dựng hàm `dispatch_command(raw_cmd: str) -> str` phân tích và định tuyến lệnh CLI theo cấu trúc `match-case` (Python 3.10+):
1. Chuẩn hóa chuỗi bằng `tokens = raw_cmd.strip().lower().split()`.
2. Xử lý các mẫu lệnh:
   - `["help"]` → `"HELP_OK"`
   - `["ping"]` → `"PONG"`
   - `["status", env]` nếu `env` thuộc `("dev", "staging", "prod")` → `f"STATUS:{env.upper()}"`
   - `["scale", service, replicas]` nếu `replicas.isdigit()` và `1 <= int(replicas) <= 10` → `f"SCALED:{service}:{int(replicas)}"`
   - `["scale", service, _]` (số replica không hợp lệ) → `"INVALID_REPLICAS"`
   - Mọi trường hợp khác → `"UNKNOWN_CMD"`

### Ví dụ
- `dispatch_command("  STATUS  prod ")` → `"STATUS:PROD"`
- `dispatch_command("scale api 4")` → `"SCALED:api:4"`
- `dispatch_command("scale api 0")` → `"INVALID_REPLICAS"`""",
                    "starter_code": """def dispatch_command(raw_cmd: str) -> str:
    # Dùng match-case trên danh sách tokens
    pass
""",
                    "solution_code": """def dispatch_command(raw_cmd: str) -> str:
    tokens = raw_cmd.strip().lower().split()
    match tokens:
        case ["help"]:
            return "HELP_OK"
        case ["ping"]:
            return "PONG"
        case ["status", env] if env in ("dev", "staging", "prod"):
            return f"STATUS:{env.upper()}"
        case ["scale", service, replicas] if replicas.isdigit() and 1 <= int(replicas) <= 10:
            return f"SCALED:{service}:{int(replicas)}"
        case ["scale", _, _]:
            return "INVALID_REPLICAS"
        case _:
            return "UNKNOWN_CMD"
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Tách lệnh sạch bằng `raw_cmd.strip().lower().split()` trước khi đưa vào `match tokens:`.",
                    "hint_level_2": "Kết hợp điều kiện bảo vệ (guard) ngay sau `case`, ví dụ: `case ['scale', service, replicas] if replicas.isdigit() and 1 <= int(replicas) <= 10:`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(dispatch_command('  STATUS  prod '))", "expected_output": "STATUS:PROD", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: kiểm tra môi trường prod"},
                        {"input_data": "print(dispatch_command('scale api 4'))", "expected_output": "SCALED:api:4", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: scale hợp lệ"},
                        {"input_data": "print(dispatch_command('scale worker 15'))", "expected_output": "INVALID_REPLICAS", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: vượt ngưỡng replica"},
                        {"input_data": "print(dispatch_command('status local'))", "expected_output": "UNKNOWN_CMD", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: môi trường không thuộc danh sách hỗ trợ"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G1-T3: Vòng lặp & Điều khiển luồng
        # =====================================================================
        {
            "code": "G1-T3",
            "title": "Vòng lặp (for, while) & Điều khiển vòng lặp (range, break, continue)",
            "description": "Làm chủ vòng lặp for/while, bảng trace biến lặp, range() nửa mở, break/continue và đặc sản for...else.",
            "order_index": 3,
            "prerequisites": ["G1-T2"],
            "lessons": [
                {
                    "title": "Bài 1.5: Vòng lặp for, while & Bảng Trace chạy từng bước",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# Vòng lặp `for` và `while` trong Python

## 1. Giải thích bản chất
- **Vòng lặp `for`:** Dùng khi bạn **biết trước số lần lặp** hoặc cần duyệt từng phần tử trong một dãy (chuỗi, `range`, danh sách...).
- **Vòng lặp `while`:** Dùng khi bạn **chưa biết trước số lần lặp**, chỉ biết cần lặp **chừng nào điều kiện còn đúng** (retry kết nối, thuật toán hội tụ, trò chơi đoán số).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# 1. Vòng lặp for tính giai thừa của 5 (5! = 1 * 2 * 3 * 4 * 5)
fact = 1
for i in range(1, 6):
    fact *= i
print("5! =", fact)

# 2. Vòng lặp while tính tổng các chữ số của 2026
n = 2026
digit_sum = 0
while n > 0:
    digit_sum += n % 10   # Lấy chữ số cuối
    n //= 10              # Bỏ chữ số cuối
print("Tổng chữ số của 2026:", digit_sum)
```

**Output dự kiến:**
```text
5! = 120
Tổng chữ số của 2026: 10
```

## 3. Bảng Trace chạy từng bước vòng lặp `while` (`n = 2026`)

| Lượt lặp | `n` đầu lượt | `n > 0`? | `n % 10` | `digit_sum` mới | `n //= 10` cuối lượt |
|---|---|---|---|---|---|
| 1 | `2026` | `True` | `6` | `0 + 6 = 6` | `202` |
| 2 | `202` | `True` | `2` | `6 + 2 = 8` | `20` |
| 3 | `20` | `True` | `0` | `8 + 0 = 8` | `2` |
| 4 | `2` | `True` | `2` | `8 + 2 = 10` | `0` |
| 5 | `0` | `False` | — | **Dừng vòng lặp** | — |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Vòng lặp vô hạn (Infinite Loop):** Quên cập nhật biến điều kiện trong `while` (ví dụ quên `n //= 10`).
- **Sai biến tích lũy ban đầu:** Tính tích/giai thừa nhưng khởi tạo `fact = 0` khiến kết quả mãi bằng `0` (phải là `1`).
- **Best Practices:** Dùng dấu gạch dưới `_` nếu không cần giá trị biến lặp: `for _ in range(3): print("Ping")`.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Retry request API tối đa 3 lần khi mạng chập chờn; polling trạng thái tác vụ nền.
- **Data / AI:** Vòng lặp huấn luyện `for epoch in range(epochs):`; vòng lặp hội tụ Gradient Descent `while delta > 1e-6:`.
""",
                },
                {
                    "title": "Bài 1.6: Điều khiển luồng với range(), break, continue & for...else",
                    "order_index": 2,
                    "estimated_minutes": 28,
                    "content_md": """# Kiểm soát vòng lặp: `range()`, `break`, `continue` và `for...else`

## 1. Giải thích bản chất
- **`range(start, stop, step)`** sinh dãy số theo nguyên tắc **nửa mở `[start, stop)`** (bao gồm `start`, **không bao gồm `stop`**) và không tốn RAM tạo sẵn cả mảng.
- **`break`:** Thoát khỏi vòng lặp gần nhất **ngay lập tức**.
- **`continue`:** Bỏ qua phần còn lại của lượt hiện tại, nhảy thẳng sang lượt tiếp theo.
- **`for ... else` / `while ... else`:** Khối `else` **chỉ chạy nếu vòng lặp kết thúc tự nhiên mà KHÔNG gặp `break`** — cực gọn cho bài toán tìm kiếm và kiểm tra số nguyên tố!

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# 1. Các cách gọi range()
print("0..4:", list(range(5)))
print("Số chẵn 2..8:", list(range(2, 10, 2)))
print("Đếm ngược 5..1:", list(range(5, 0, -1)))

# 2. continue: cộng các số lẻ trong 1..9
odd_total = 0
for i in range(1, 10):
    if i % 2 == 0:
        continue
    odd_total += i
print("Tổng số lẻ 1..9:", odd_total)

# 3. break + for...else: tìm số đầu tiên chia hết cho 7 trong 15..20
for num in range(15, 21):
    if num % 7 == 0:
        print("Tìm thấy:", num)
        break
else:
    print("Không có số nào chia hết cho 7.")
```

**Output dự kiến:**
```text
0..4: [0, 1, 2, 3, 4]
Số chẵn 2..8: [2, 4, 6, 8]
Đếm ngược 5..1: [5, 4, 3, 2, 1]
Tổng số lẻ 1..9: 25
Không có số nào chia hết cho 7.
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Hiểu nhầm cận trên `range(1, 10)`:** Chỉ chạy đến `9`, muốn có `10` phải viết `range(1, 11)`.
- **Đặt `continue` trước lệnh tăng biến đếm trong `while`:** Gây vòng lặp vô hạn ngay lập tức!
- **`break` chỉ thoát 1 vòng lặp trong cùng:** Không thoát được vòng ngoài khi có 2 vòng lồng nhau.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Data / AI:**
  - **Early Stopping:** Nếu 5 epoch liên tiếp `val_loss` không giảm → `break` để tiết kiệm GPU và chống overfitting.
  - **Làm sạch dữ liệu:** Gặp bản ghi lỗi/ảnh hỏng → ghi log và `continue` thay vì crash cả pipeline.
  - **Mini-batching:** `for start in range(0, len(data), batch_size):`.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Dãy số nào được sinh ra bởi `list(range(2, 10, 3))`?",
                    "code_snippet": "print(list(range(2, 10, 3)))",
                    "options_json": [
                        {"key": "A", "text": "`[2, 5, 8]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[2, 5, 8, 11]`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`[2, 4, 6, 8]`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`[3, 6, 9]`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Bắt đầu tại `2`, mỗi bước tăng `3`, dừng trước `10`: `2 -> 5 -> 8` (số tiếp theo là `11 >= 10` nên dừng).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra giá trị nào?",
                    "code_snippet": "s = 0\nfor i in range(1, 7):\n    if i % 3 == 0:\n        continue\n    if i == 5:\n        break\n    s += i\nprint(s)",
                    "options_json": [
                        {"key": "A", "text": "7", "distractor_error_type": None},
                        {"key": "B", "text": "10", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "12", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "3", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "i=1 -> s=1; i=2 -> s=3; i=3 gặp continue; i=4 -> s=7; i=5 gặp break và dừng ngay. Kết quả cuối là `7`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khối `else:` đi kèm vòng lặp `for` trong Python được thực thi khi nào?",
                    "code_snippet": "for x in data:\n    if x < 0:\n        break\nelse:\n    print('All non-negative')",
                    "options_json": [
                        {"key": "A", "text": "Chỉ khi vòng lặp chạy hết bình thường mà KHÔNG gặp lệnh `break`", "distractor_error_type": None},
                        {"key": "B", "text": "Chỉ khi vòng lặp thoát sớm bằng lệnh `break` (giống nhánh dự phòng)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Luôn chạy một lần sau khi kết thúc vòng lặp, bất kể có `break` hay không", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Báo lỗi `SyntaxError` vì `else:` trong Python chỉ đi kèm `if`/`elif`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Nhánh `else:` của `for`/`while` chỉ chạy khi vòng lặp không bị ngắt bởi `break`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dưới đây muốn in các số từ `1` đến `5` trừ số `3`, nhưng lại bị **treo vô hạn**. Vì sao?",
                    "code_snippet": "i = 1\nwhile i <= 5:\n    if i == 3:\n        continue\n    print(i)\n    i += 1",
                    "options_json": [
                        {"key": "A", "text": "Khi `i == 3`, lệnh `continue` nhảy qua dòng `i += 1`, khiến `i` mãi bằng `3`", "distractor_error_type": None},
                        {"key": "B", "text": "Điều kiện `i <= 5` phải đổi thành `i < 5`, vì dấu `=` làm biến `i` tăng vượt ngưỡng và lặp mãi", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Python cấm dùng `continue` bên trong vòng `while`; lệnh này chỉ hợp lệ khi duyệt bằng `for`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Phải thay `continue` bằng `break`, vì `break` chỉ bỏ qua lượt lặp hiện tại còn `continue` lặp lại", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khi `i == 3`, `continue` quay ngay lên đầu vòng `while` trước khi `i += 1` được thực thi -> lặp vô hạn! Cần tăng `i` trước `continue` hoặc dùng vòng `for`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm tính tổng các số nguyên từ `1` đến `n` (bao gồm `n`) nhưng luôn bị thiếu số `n`. Nguyên nhân là gì?",
                    "code_snippet": "def sum_to_n(n: int) -> int:\n    total = 0\n    for i in range(1, n):\n        total += i\n    return total",
                    "options_json": [
                        {"key": "A", "text": "`range(1, n)` chỉ chạy đến `n - 1`, phải sửa thành `range(1, n + 1)`", "distractor_error_type": None},
                        {"key": "B", "text": "Phải khởi tạo `total = 1` thay vì `total = 0` để cộng bù phần tử đầu tiên bị bỏ sót", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Thiếu `return total` bên trong vòng `for` để cập nhật giá trị tổng sau mỗi lượt lặp", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Cấu trúc `for` chỉ lặp số cố định, phải dùng `while` mới tới `n`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`range(start, stop)` có cận trên mở nên không bao gồm `stop`. Muốn lấy cả `n` phải viết `range(1, n + 1)`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền lệnh gọi `range(...)` vào chỗ `___` để vòng lặp đếm ngược từ `10` về `2` theo bước giảm `2` (`10, 8, 6, 4, 2`):",
                    "code_snippet": "for x in ___:\n    print(x)",
                    "options_json": None,
                    "correct_answer": "range(10, 0, -2) || range(10, 1, -2)",
                    "explanation_md": "Với `step = -2`, cận dừng phải nhỏ hơn `2` (là `1` hoặc `0`) để số `2` được bao gồm và dừng trước `0`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Vòng lặp `for i in range(4):` chạy bao nhiêu lượt và biến `i` nhận những giá trị nào?",
                    "code_snippet": "for i in range(4):\n    print(i)",
                    "options_json": [
                        {"key": "A", "text": "4 lượt: `1, 2, 3, 4`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "4 lượt: `0, 1, 2, 3`", "distractor_error_type": None},
                        {"key": "C", "text": "5 lượt: `0, 1, 2, 3, 4`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "3 lượt: `0, 1, 2`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`range(n)` mặc định bắt đầu từ `0` và dừng trước `n`, tạo ra đúng `n` số nguyên `0, 1, ..., n - 1`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi có hai vòng lặp `for` lồng nhau, lệnh `break` đặt ở vòng lặp bên trong có tác dụng gì?",
                    "code_snippet": "for i in range(3):\n    for j in range(3):\n        if j == 1:\n            break",
                    "options_json": [
                        {"key": "A", "text": "Thoát đồng thời cả vòng lặp ngoài (`i`) lẫn vòng lặp trong (`j`) ngay lập tức", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Chỉ thoát vòng lặp bên trong (theo `j`), vòng ngoài vẫn tiếp tục lượt `i` kế tiếp", "distractor_error_type": None},
                        {"key": "C", "text": "Chỉ bỏ qua lượt hiện tại của `j` rồi tiếp tục vòng trong như lệnh `continue`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Kết thúc toàn bộ hàm hoặc chương trình Python hiện tại giống lệnh `return`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`break` luôn chỉ thoát khỏi đúng một vòng lặp gần nhất bao quanh nó.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã gồm hai vòng lặp `for` lồng nhau kèm `break` sau in ra giá trị `count` bằng bao nhiêu?",
                    "code_snippet": "count = 0\nfor i in range(1, 5):\n    for j in range(i):\n        if j == 2:\n            break\n        count += 1\nprint(count)",
                    "options_json": [
                        {"key": "A", "text": "6", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "7", "distractor_error_type": None},
                        {"key": "C", "text": "10", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "4", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`i=1`: `j=0` (+1 → 1); `i=2`: `j=0,1` (+2 → 3); `i=3`: `j=0,1`, gặp `j=2` thì `break` (+2 → 5); `i=4`: `j=0,1`, gặp `j=2` thì `break` (+2 → 7).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã tính giai thừa `5!` nhưng luôn in ra `0`. Nguyên nhân nằm ở đâu?",
                    "code_snippet": "fact = 0\nfor i in range(1, 6):\n    fact *= i\nprint(fact)",
                    "options_json": [
                        {"key": "A", "text": "Khởi tạo `fact = 0` khiến mọi phép nhân đều bằng `0`; phải đổi thành `fact = 1`", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm `range(1, 6)` dừng ở `4` nên thiếu thừa số `5` và `6`, làm kết quả bị mất giá trị", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Toán tử `*=` không hợp lệ trong thân vòng `for`; phải viết tách thành `fact = fact * i`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Thiếu khai báo `i = 1` trước vòng `for` nên Python gán mặc định `i = 0`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Phần tử đơn vị của phép nhân là `1` (còn của phép cộng là `0`). Khởi tạo `fact = 0` làm tích luôn giữ nguyên `0`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền từ khóa điều khiển vòng lặp vào chỗ `___` để bỏ qua các số âm trong vòng lặp tính tổng số dương:",
                    "code_snippet": "total = 0\nfor x in [4, -2, 7, -1, 3]:\n    if x < 0:\n        ___\n    total += x",
                    "options_json": None,
                    "correct_answer": "continue",
                    "explanation_md": "Lệnh `continue` bỏ qua phần thân còn lại (`total += x`) khi gặp số âm và chuyển ngay sang phần tử tiếp theo.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dùng `for...else` sau in ra chuỗi nào?",
                    "code_snippet": "res = ''\nfor n in [2, 4, 6, 8]:\n    if n % 2 != 0:\n        res = 'ODD'\n        break\nelse:\n    res = 'ALL_EVEN'\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "`ODD`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "`ALL_EVEN`", "distractor_error_type": None},
                        {"key": "C", "text": "Chuỗi rỗng `''`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`ODDALL_EVEN`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Không có số lẻ nào nên lệnh `break` không bao giờ chạy → vòng lặp kết thúc tự nhiên và nhánh `else:` được thực thi (`'ALL_EVEN'`).",
                    "primary_error_type": "code_tracing",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 1.5 (Dự án G1): Kiểm tra Số nguyên tố tối ưu O(√n)",
                    "problem_md": """### Đề bài chi tiết
Viết hàm `is_prime(n: int) -> bool` kiểm tra số nguyên `n` có phải là **số nguyên tố** hay không.
- **Input:** Số nguyên `n` (có thể âm, `0`, `1` hoặc rất lớn tới `10^9`).
- **Output:** `True` nếu `n` là số nguyên tố, ngược lại `False`.

### Gợi ý thuật toán từng bước (Tối ưu O(√n))
1. Nếu `n < 2`: trả về `False`.
2. Nếu `n == 2`: trả về `True`.
3. Nếu `n % 2 == 0`: trả về `False` (loại nhanh mọi số chẵn > 2).
4. Duyệt các ước lẻ `d` trong `range(3, int(n ** 0.5) + 1, 2)`: nếu `n % d == 0` thì trả về `False`.
5. Kết thúc vòng lặp mà không tìm thấy ước nào → trả về `True`.

### Bonus mở rộng
Viết thêm hàm đếm số lượng số nguyên tố trong đoạn `[a, b]`.""",
                    "starter_code": """def is_prime(n: int) -> bool:
    # Cài đặt thuật toán kiểm tra số nguyên tố tối ưu đến căn bậc hai của n
    pass
""",
                    "solution_code": """def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = int(n ** 0.5) + 1
    for d in range(3, limit, 2):
        if n % d == 0:
            return False
    return True
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Xử lý riêng `n < 2`, `n == 2` và số chẵn `n % 2 == 0` trước khi vào vòng lặp.",
                    "hint_level_2": "Chỉ cần duyệt các ước lẻ `range(3, int(n ** 0.5) + 1, 2)` để đạt tốc độ cực nhanh ngay cả với số lớn.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(is_prime(17))", "expected_output": "True", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: số nguyên tố 17"},
                        {"input_data": "print(is_prime(1))", "expected_output": "False", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: số 1 không phải nguyên tố"},
                        {"input_data": "print(is_prime(2), is_prime(-7), is_prime(49))", "expected_output": "True False False", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: biên 2, số âm và bình phương số nguyên tố"},
                        {"input_data": "print(is_prime(1000000007))", "expected_output": "True", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: số nguyên tố lớn kiểm tra độ phức tạp O(√n)"},
                    ],
                },
                {
                    "title": "Bài tập 1.6 (Dự án G1): In Bảng Cửu Chương chuẩn định dạng",
                    "problem_md": """### Đề bài chi tiết
Viết chương trình đọc 1 số nguyên `k` (`1 <= k <= 10`) từ bàn phím và in ra **bảng cửu chương của `k`** từ `1` đến `10` theo đúng định dạng:
`k x i = res` (cách nhau đúng 1 khoảng trắng quanh `x` và `=`).

### Ví dụ
- Input: `3`
- Output:
```text
3 x 1 = 3
3 x 2 = 6
3 x 3 = 9
3 x 4 = 12
3 x 5 = 15
3 x 6 = 18
3 x 7 = 21
3 x 8 = 24
3 x 9 = 27
3 x 10 = 30
```""",
                    "starter_code": """k = int(input())
# In bảng cửu chương của k từ 1 đến 10
""",
                    "solution_code": """k = int(input())
for i in range(1, 11):
    print(f"{k} x {i} = {k * i}")
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng vòng lặp `for i in range(1, 11):` để chạy đủ từ 1 đến 10.",
                    "hint_level_2": "In từng dòng bằng f-string: `print(f\"{k} x {i} = {k * i}\")`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": "2\n",
                            "expected_output": "2 x 1 = 2\n2 x 2 = 4\n2 x 3 = 6\n2 x 4 = 8\n2 x 5 = 10\n2 x 6 = 12\n2 x 7 = 14\n2 x 8 = 16\n2 x 9 = 18\n2 x 10 = 20",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: bảng cửu chương 2",
                        },
                        {
                            "input_data": "5\n",
                            "expected_output": "5 x 1 = 5\n5 x 2 = 10\n5 x 3 = 15\n5 x 4 = 20\n5 x 5 = 25\n5 x 6 = 30\n5 x 7 = 35\n5 x 8 = 40\n5 x 9 = 45\n5 x 10 = 50",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: bảng cửu chương 5",
                        },
                        {
                            "input_data": "9\n",
                            "expected_output": "9 x 1 = 9\n9 x 2 = 18\n9 x 3 = 27\n9 x 4 = 36\n9 x 5 = 45\n9 x 6 = 54\n9 x 7 = 63\n9 x 8 = 72\n9 x 9 = 81\n9 x 10 = 90",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bảng cửu chương 9",
                        },
                        {
                            "input_data": "10\n",
                            "expected_output": "10 x 1 = 10\n10 x 2 = 20\n10 x 3 = 30\n10 x 4 = 40\n10 x 5 = 50\n10 x 6 = 60\n10 x 7 = 70\n10 x 8 = 80\n10 x 9 = 90\n10 x 10 = 100",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: bảng cửu chương 10 (biên trên)",
                        },
                    ],
                },
                {
                    "title": "Bài tập 1.7 (Dự án G1): Mô phỏng Trò chơi Đoán Số có giới hạn lượt",
                    "problem_md": """### Đề bài chi tiết
Xây dựng lõi xử lý của **Trò chơi Đoán số** bằng hàm `play_guessing_game(secret: int, guesses: list[int], max_attempts: int = 7) -> list[str]`.
- Duyệt tối đa `max_attempts` lượt đoán trong danh sách `guesses`:
  - Nếu `g < secret`: thêm `"HIGHER"` vào danh sách kết quả.
  - Nếu `g > secret`: thêm `"LOWER"` vào danh sách kết quả.
  - Nếu `g == secret`: thêm `f"WIN:{attempt}"` (với `attempt` là số lượt đã dùng, tính từ 1) và **dừng trò chơi ngay (`break`)**.
- Nếu hết `max_attempts` lượt (hoặc hết danh sách `guesses`) mà vẫn chưa đoán trúng, thêm `f"LOSE:{secret}"` vào cuối danh sách kết quả.

### Gợi ý thuật toán
1. Khởi tạo `logs = []`, `attempts = 0`.
2. Duyệt `for g in guesses:`: nếu `attempts >= max_attempts` thì dừng.
3. Tăng `attempts += 1`, so sánh `g` với `secret`, nếu thắng thì `break`.
4. Dùng nhánh `else:` hoặc biến cờ để gắn `f"LOSE:{secret}"` khi chưa thắng.""",
                    "starter_code": """def play_guessing_game(secret: int, guesses: list[int], max_attempts: int = 7) -> list[str]:
    # Viết logic trò chơi đoán số tại đây
    pass
""",
                    "solution_code": """def play_guessing_game(secret: int, guesses: list[int], max_attempts: int = 7) -> list[str]:
    logs: list[str] = []
    attempts = 0
    for g in guesses:
        if attempts >= max_attempts:
            break
        attempts += 1
        if g == secret:
            logs.append(f"WIN:{attempts}")
            return logs
        elif g < secret:
            logs.append("HIGHER")
        else:
            logs.append("LOWER")
    logs.append(f"LOSE:{secret}")
    return logs
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Khi đoán trúng `g == secret`, thêm `f\"WIN:{attempts}\"` và `return logs` ngay để bỏ qua các lượt thừa phía sau.",
                    "hint_level_2": "Nhớ kiểm tra giới hạn `attempts >= max_attempts` trước khi xử lý thêm lượt đoán.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(play_guessing_game(50, [25, 75, 50, 60]))", "expected_output": "['HIGHER', 'LOWER', 'WIN:3']", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đoán trúng ở lượt 3"},
                        {"input_data": "print(play_guessing_game(42, [10, 20, 30], max_attempts=3))", "expected_output": "['HIGHER', 'HIGHER', 'HIGHER', 'LOSE:42']", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hết 3 lượt vẫn thua"},
                        {"input_data": "print(play_guessing_game(10, [10]))", "expected_output": "['WIN:1']", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: trúng ngay lượt 1"},
                        {"input_data": "print(play_guessing_game(99, [1, 2, 3, 4, 99], max_attempts=3))", "expected_output": "['HIGHER', 'HIGHER', 'HIGHER', 'LOSE:99']", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: đoán đúng nhưng đã vượt max_attempts"},
                    ],
                },
                {
                    "title": "Bài tập 1.3D: Mô phỏng Early Stopping trong Huấn luyện AI",
                    "problem_md": """### Đề bài
Trong huấn luyện mô hình Machine Learning / Deep Learning, kỹ thuật **Early Stopping** dừng sớm vòng lặp huấn luyện nếu `val_loss` không giảm (không cải thiện nghiêm ngặt `< best_loss`) trong `patience` epoch liên tiếp.

Viết hàm `run_early_stopping(val_losses: list[float], patience: int) -> str`:
- Nếu `val_losses` rỗng → trả về `"EMPTY"`.
- Epoch được đánh số từ `1`. Tại epoch `1`, `best_loss = val_losses[0]`, `best_epoch = 1`, `no_improve = 0`.
- Từ epoch `2` trở đi:
  - Nếu `loss < best_loss`: cập nhật `best_loss = loss`, `best_epoch = epoch`, đặt lại `no_improve = 0`.
  - Ngược lại (`loss >= best_loss`): tăng `no_improve += 1`. Nếu `no_improve >= patience` → dừng ngay (`break`) và trả về `f"STOP@{epoch}|BEST@{best_epoch}:{best_loss:.4f}"`.
- Nếu chạy hết danh sách mà không bị dừng sớm → trả về `f"DONE@{len(val_losses)}|BEST@{best_epoch}:{best_loss:.4f}"`.

### Ví dụ
- `run_early_stopping([0.9, 0.7, 0.72, 0.75, 0.6], 2)` → `"STOP@4|BEST@2:0.7000"`
- `run_early_stopping([0.8, 0.6, 0.5], 2)` → `"DONE@3|BEST@3:0.5000"`""",
                    "starter_code": """def run_early_stopping(val_losses: list[float], patience: int) -> str:
    # Cài đặt vòng lặp Early Stopping dùng break và for...else
    pass
""",
                    "solution_code": """def run_early_stopping(val_losses: list[float], patience: int) -> str:
    if not val_losses:
        return "EMPTY"
    best_loss = val_losses[0]
    best_epoch = 1
    no_improve = 0
    for epoch in range(2, len(val_losses) + 1):
        loss = val_losses[epoch - 1]
        if loss < best_loss:
            best_loss = loss
            best_epoch = epoch
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= patience:
                return f"STOP@{epoch}|BEST@{best_epoch}:{best_loss:.4f}"
    return f"DONE@{len(val_losses)}|BEST@{best_epoch}:{best_loss:.4f}"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Khởi tạo `best_loss = val_losses[0]`, `best_epoch = 1`, `no_improve = 0`, rồi duyệt `epoch` từ `2` đến `len(val_losses)`.",
                    "hint_level_2": "Khi có `loss < best_loss` nhớ reset `no_improve = 0`; khi `no_improve >= patience` thì dừng và trả về ngay chuỗi `STOP@...`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(run_early_stopping([0.9, 0.7, 0.72, 0.75, 0.6], 2))", "expected_output": "STOP@4|BEST@2:0.7000", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: dừng sớm tại epoch 4"},
                        {"input_data": "print(run_early_stopping([0.8, 0.6, 0.5], 2))", "expected_output": "DONE@3|BEST@3:0.5000", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: giảm đều đến cuối"},
                        {"input_data": "print(run_early_stopping([1.0, 0.8, 0.85, 0.75, 0.75, 0.76], 2))", "expected_output": "STOP@6|BEST@4:0.7500", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: reset patience khi cải thiện rồi mới dừng"},
                        {"input_data": "print(run_early_stopping([], 3))", "expected_output": "EMPTY", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: danh sách rỗng"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G1-T4: Xử lý Chuỗi (String) & Tổng hợp Giai đoạn 1
        # =====================================================================
        {
            "code": "G1-T4",
            "title": "String (Chuỗi) & Các phương thức xử lý văn bản thực chiến",
            "description": "Hiểu tính bất biến (immutable) của chuỗi, làm sạch văn bản với strip/split/join/replace/lower và ứng dụng NLP.",
            "order_index": 4,
            "prerequisites": ["G1-T3"],
            "lessons": [
                {
                    "title": "Bài 1.7: Bản chất String (Immutable) & Bộ phương thức xử lý chuỗi",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# String và Các phương thức xử lý chuỗi

## 1. Giải thích bản chất
- `str` là một **chuỗi ký tự Unicode có thứ tự** và **bất biến (Immutable)**: mọi phương thức như `.lower()`, `.strip()`, `.replace()` đều **không sửa chuỗi gốc** mà trả về một chuỗi mới.
- **4 nhóm phương thức dùng hàng ngày:**
  - **Làm sạch:** `.strip()`, `.lstrip()`, `.rstrip()`
  - **Đổi kiểu chữ:** `.lower()`, `.upper()`, `.title()`
  - **Tìm kiếm & kiểm tra:** `in`, `.find()`, `.count()`, `.startswith()`, `.endswith()`, `.isdigit()`
  - **Tách, ghép & thay thế:** `.split()`, `.join()`, `.replace()`

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
raw_name = "   nguyễn   VĂN   an   "
# Làm sạch mọi khoảng trắng thừa và viết hoa chuẩn tên riêng
clean_name = " ".join(raw_name.strip().split()).title()
print("Tên chuẩn:", clean_name)

# Phân tích email
email = "HocVien.AI@SmartLearn.VN".strip().lower()
username, domain = email.split("@")
print(f"User: {username} | Domain: {domain} | Đuôi .vn?: {domain.endswith('.vn')}")

# Tìm kiếm & thay thế
text = "Học Python thực chiến cùng SmartLearn, Python rất thú vị!"
print("Số lần gặp 'python':", text.lower().count("python"))
print("Vị trí 'AI':", text.find("AI"))  # Không thấy trả -1 (an toàn)
```

**Output dự kiến:**
```text
Tên chuẩn: Nguyễn Văn An
User: hocvien.ai | Domain: smartlearn.vn | Đuôi .vn?: True
Số lần gặp 'python': 2
Vị trí 'AI': -1
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên gán lại kết quả:** Viết `s.lower()` mà không viết `s = s.lower()` → chuỗi `s` không hề thay đổi!
- **Nối chuỗi bằng `+=` trong vòng lặp lớn:** Tốn thời gian `O(n²)` vì mỗi lần nối đều copy lại toàn bộ chuỗi cũ. Hãy gom vào `list` rồi ghép 1 lần bằng `"".join(parts)` (`O(n)`).
- **Khác biệt `.find()` và `.index()`:** `.find()` trả `-1` khi không thấy, còn `.index()` ném ra `ValueError`.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Chuẩn hóa email đăng nhập (`.strip().lower()`), sinh URL slug (`"Học Python"` → `"hoc-python"`), lọc log.
- **Data / AI (NLP & LLM):** Tiền xử lý văn bản đầu vào (lowercase, tách từ token, xóa ký tự rác) và lắp ghép Prompt Template cho mô hình ngôn ngữ lớn.
""",
                },
                {
                    "title": "Bài 1.8: Tổng kết Giai đoạn 1 — Tư duy phân rã bài toán 7 bước & Chuẩn bị sang Giai đoạn 2",
                    "order_index": 2,
                    "estimated_minutes": 25,
                    "content_md": """# Tổng kết Giai đoạn 1 & Quy trình Tư duy Giải quyết Bài toán 7 Bước

## 1. Quy trình 7 bước giải mọi bài lập trình thực tế
Trước khi gõ dòng code đầu tiên cho các bài tổng hợp (Máy tính, Tính tiền điện, Số nguyên tố, Bảng cửu chương, Trò chơi đoán số, Chuẩn hóa văn bản), lập trình viên luôn đi qua **7 bước hệ thống**:
1. **Đọc kỹ đề bài:** Tách biệt dữ kiện cho sẵn và yêu cầu cần tính.
2. **Xác định Input:** Liệt kê kiểu dữ liệu, phạm vi giá trị hợp lệ của đầu vào.
3. **Xác định Output:** Xác định đúng kiểu trả về (`return`) hoặc định dạng in (`print`).
4. **Phân tích các trường hợp & trường hợp biên (Edge Cases):** Số âm? Số `0`? Chuỗi rỗng `""`? Khoảng trắng thừa? Mốc chuyển bậc?
5. **Viết thuật toán bằng ngôn ngữ tự nhiên (Pseudocode):** Ghi rõ từng bước bằng tiếng Việt: khi nào rẽ nhánh `if/elif`, khi nào lặp `for/while`, điều kiện dừng là gì.
6. **Chuyển thuật toán sang Python:** Viết code sạch chuẩn PEP 8, đặt tên biến mô tả đúng ý nghĩa.
7. **Trace từng dòng & kiểm thử biên:** Tự chạy tay trên 1–2 ví dụ bình thường và 2 ví dụ biên để chặn sớm lỗi off-by-one hoặc lặp vô hạn.

## 2. Ví dụ tổng hợp: Chuẩn hóa dữ liệu đầu vào trước khi phân tích

```python
def build_slug(title: str) -> str:
    # 1. Xóa khoảng trắng thừa hai đầu và đưa về chữ thường
    cleaned = title.strip().lower()
    # 2. Thay dấu gạch ngang thừa bằng khoảng trắng rồi tách từ
    words = cleaned.replace("-", " ").split()
    # 3. Ghép thành URL slug chuẩn
    return "-".join(words)

print(build_slug("   Python   3.10 - AI   Engineer   "))
```

**Output dự kiến:**
```text
python-3.10-ai-engineer
```

## 3. Checklist năng lực hoàn tất Lớp 1
- Nắm vững `int`, `float`, `str`, `bool` và cách ép kiểu an toàn.
- Phân biệt rõ `/`, `//`, `%`, `=`, `==`, `is`.
- Viết thành thạo f-string, `if/elif/else`, `match-case`.
- Làm chủ `for`, `while`, `range()`, `break`, `continue`, `for...else`.
- Thành thạo bộ phương thức làm sạch và phân tích chuỗi `str`.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Chuỗi (`str`) trong Python có tính chất nào sau đây?",
                    "code_snippet": "s = 'python'\n# s[0] = 'P'  -> ???",
                    "options_json": [
                        {"key": "A", "text": "Bất biến (Immutable) — không thể sửa trực tiếp từng ký tự tại chỗ", "distractor_error_type": None},
                        {"key": "B", "text": "Khả biến (Mutable) — có thể gán `s[0] = 'P'` sửa ký tự trực tiếp", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Không có thứ tự nên không truy cập được theo chỉ số `s[0]`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Chỉ lưu được ký tự ASCII, không biểu diễn trực tiếp tiếng Việt", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chuỗi `str` trong Python là kiểu bất biến (immutable). Gán `s[0] = 'P'` sẽ báo `TypeError`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra gì?",
                    "code_snippet": "s = '  Smart   Learn  '\nparts = s.strip().split()\nprint('-'.join(parts).lower())",
                    "options_json": [
                        {"key": "A", "text": "`smart-learn`", "distractor_error_type": None},
                        {"key": "B", "text": "`smart---learn`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`-smart-learn-`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`Smart-Learn`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`.split()` không truyền tham số sẽ tự động gom mọi khoảng trắng liên tiếp thành 1 điểm tách -> `['Smart', 'Learn']` -> ghép bằng `'-'` và `.lower()` ra `'smart-learn'`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi cần ghép `100.000` chuỗi con trong một vòng lặp, cách nào tối ưu hiệu năng nhất?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Thu thập vào `list` rồi ghép 1 lần bằng `''.join(parts)` (`O(n)`)", "distractor_error_type": None},
                        {"key": "B", "text": "Dùng `result += item` trong vòng lặp vì Python luôn sửa chuỗi tại chỗ (`O(n)`)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Dùng `result = result + item` để tránh cấp phát vùng nhớ phụ", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Khởi tạo chuỗi mẫu rồi gọi `str.replace()` liên tục", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Do `str` bất biến, `+=` liên tục tạo chuỗi trung gian tốn `O(n²)`; `''.join(list)` tính tổng kích thước 1 lần rồi cấp phát bộ nhớ `O(n)`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã muốn in chuỗi `name` bằng chữ in hoa, nhưng vẫn in ra `smartlearn`. Lỗi ở đâu?",
                    "code_snippet": "name = 'smartlearn'\nname.upper()\nprint(name)",
                    "options_json": [
                        {"key": "A", "text": "`.upper()` trả về chuỗi mới chứ không sửa tại chỗ — cần viết `name = name.upper()`", "distractor_error_type": None},
                        {"key": "B", "text": "Tên phương thức bị viết sai chuẩn; trong Python phải gọi là `name.toUpper()`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Phương thức cần đối số đầu vào nên phải viết `name.upper(name)` để sửa biến", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Hàm `print()` mặc định hạ chuỗi về chữ thường nếu không truyền `upper=True`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Vì chuỗi bất biến, gọi `name.upper()` mà không gán lại biến thì kết quả sẽ bị bỏ đi.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau muốn kiểm tra từ `'ai'` có xuất hiện trong `text` hay không, nhưng lại báo lỗi `ValueError` khi không có `'ai'`. Nên sửa thế nào?",
                    "code_snippet": "def has_ai(text: str) -> bool:\n    return text.lower().index('ai') >= 0",
                    "options_json": [
                        {"key": "A", "text": "Thay `.index('ai') >= 0` bằng `'ai' in text.lower()` hoặc `.find('ai') != -1`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `>= 0` thành `> 0`, vì `.index()` trả về `0` khi không tìm thấy chuỗi con trong `text`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Bỏ `.lower()` trước `.index()`, vì `.lower()` làm mất vị trí gốc của từ `'ai'` trong chuỗi", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Thay `.index('ai')` bằng `.count('ai') == -1` để không bị văng `ValueError`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`.index()` ném ra `ValueError` nếu không tìm thấy chuỗi con, còn `.find()` trả về `-1` và toán tử `in` trả về `bool` trực tiếp.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền biểu thức vào chỗ `___` để ghép danh sách từ `words` thành chuỗi cách nhau bằng dấu gạch ngang `'-'`:",
                    "code_snippet": "words = ['python', 'ai', 'engineer']\nslug = ___",
                    "options_json": None,
                    "correct_answer": "'-'.join(words) || \"-\".join(words)",
                    "explanation_md": "Trong Python, chuỗi phân cách đứng trước `.join(iterable)`: `'-'.join(words)` -> `'python-ai-engineer'`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Sự khác biệt chính giữa `'a  b'.split()` và `'a  b'.split(' ')` là gì?",
                    "code_snippet": "print('a  b'.split())\nprint('a  b'.split(' '))",
                    "options_json": [
                        {"key": "A", "text": "`.split()` gom khoảng trắng liên tiếp (`['a', 'b']`); `.split(' ')` tách từng dấu cách (`['a', '', 'b']`)", "distractor_error_type": None},
                        {"key": "B", "text": "Cả hai luôn trả về danh sách giống hệt nhau `['a', 'b']` vì khoảng trắng thừa tự động bị bỏ khi tách chuỗi", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`.split(' ')` chỉ tách tại dấu cách đầu tiên (`['a', ' b']`), còn `.split()` tách toàn bộ các khoảng trắng trong chuỗi", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`.split()` báo lỗi `ValueError` khi gặp hai dấu cách liên tiếp không có ký tự ở giữa", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Gọi `.split()` không tham số xử lý mọi ký tự trắng liên tiếp (space, tab, newline) và tự loại bỏ khoảng trắng đầu/cuối.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Với `s = 'Python'`, kết quả của `s[::-1]` và `s[1:4]` lần lượt là gì?",
                    "code_snippet": "s = 'Python'\nprint(s[::-1], s[1:4])",
                    "options_json": [
                        {"key": "A", "text": "`nohtyP` và `ytho`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "`nohtyP` và `yth`", "distractor_error_type": None},
                        {"key": "C", "text": "`Pytho` và `yth`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`nohtyP` và `Pyt`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`s[::-1]` đảo ngược toàn bộ chuỗi (`'nohtyP'`); `s[1:4]` lấy các chỉ số `1, 2, 3` theo quy tắc nửa mở → `'yth'`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra giá trị nào?",
                    "code_snippet": "text = 'data_ai_data_ml'\nres = text.replace('data', 'py', 1).count('data')\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "0", "distractor_error_type": "logic"},
                        {"key": "B", "text": "1", "distractor_error_type": None},
                        {"key": "C", "text": "2", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo `TypeError` vì `.replace()` chỉ nhận 2 tham số", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Tham số thứ 3 (`1`) của `.replace(old, new, count)` chỉ thay thế lần xuất hiện đầu tiên → `'py_ai_data_ml'`, nên còn lại đúng `1` lần `'data'`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên phương thức của `str` vào chỗ `___` để kiểm tra `filename` có kết thúc bằng `'.csv'` hay không:",
                    "code_snippet": "is_csv = filename.___('.csv')",
                    "options_json": None,
                    "correct_answer": "endswith",
                    "explanation_md": "Phương thức `str.endswith(suffix)` trả về `True` nếu chuỗi kết thúc đúng bằng `suffix`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau muốn đổi ký tự đầu tiên của `s` thành `'P'` nhưng báo `TypeError: 'str' object does not support item assignment`. Cách sửa đúng là gì?",
                    "code_snippet": "s = 'python'\ns[0] = 'P'\nprint(s)",
                    "options_json": [
                        {"key": "A", "text": "Tạo chuỗi mới bằng slicing `s = 'P' + s[1:]` (hoặc `s = s.capitalize()`)", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `s[0]` thành `s[1]`, vì chỉ số chuỗi trong Python bắt đầu từ `1` giống vị trí ký tự", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Gọi `s.mutate(0, 'P')` thay vì dùng dấu `=` khi thay ký tự trong chuỗi", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Dùng nháy kép `s[0] = \"P\"` để Python cho phép ghi đè ký tự tại vị trí `0`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chuỗi là bất biến (immutable), không thể gán trực tiếp `s[0] = ...`. Phải tạo chuỗi mới và gán lại cho `s`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra kết quả nào?",
                    "code_snippet": "s = '  AI-2026  '\npart = s.strip().split('-')[1]\nprint(part.isdigit(), int(part) % 100)",
                    "options_json": [
                        {"key": "A", "text": "`False 26`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`True 20`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`True 26`", "distractor_error_type": None},
                        {"key": "D", "text": "Báo `IndexError`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`s.strip()` → `'AI-2026'`; `.split('-')[1]` → `'2026'`; `'2026'.isdigit()` là `True`; `2026 % 100 == 26`.",
                    "primary_error_type": "code_tracing",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 1.8: Chuẩn hóa họ tên",
                    "problem_md": """### Đề bài
Viết hàm `normalize_full_name(raw: str) -> str` thực hiện:
1. Xóa toàn bộ khoảng trắng thừa ở đầu, cuối và giữa các từ (chỉ giữ đúng 1 dấu cách giữa hai từ).
2. Viết hoa chữ cái đầu mỗi từ, các chữ cái còn lại viết thường (chuẩn `.title()`).

### Ràng buộc dữ liệu
- `raw` là chuỗi ký tự Unicode bất kỳ (có thể rỗng hoặc chỉ gồm khoảng trắng).

### Ví dụ
- `normalize_full_name("   nguyễn   VĂN   an   ")` → `"Nguyễn Văn An"`
- `normalize_full_name("trần  thị   BÌNH")` → `"Trần Thị Bình"`""",
                    "starter_code": """def normalize_full_name(raw: str) -> str:
    # Làm sạch khoảng trắng thừa và chuẩn hóa hoa/thường
    pass
""",
                    "solution_code": """def normalize_full_name(raw: str) -> str:
    return " ".join(raw.strip().split()).title()
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Gọi `.strip().split()` để tách sạch các từ mà không còn phần tử rỗng.",
                    "hint_level_2": "Dùng `\" \".join(...)` để nối lại bằng đúng 1 dấu cách rồi gọi `.title()`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(normalize_full_name('   nguyễn   VĂN   an   '))", "expected_output": "Nguyễn Văn An", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: tiếng Việt nhiều khoảng trắng"},
                        {"input_data": "print(normalize_full_name('LE  minh   HOANG'))", "expected_output": "Le Minh Hoang", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hỗn hợp hoa thường"},
                        {"input_data": "print(normalize_full_name('   python   '))", "expected_output": "Python", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: một từ duy nhất"},
                        {"input_data": "print(normalize_full_name('   '))", "expected_output": "", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: chuỗi toàn khoảng trắng"},
                    ],
                },
                {
                    "title": "Bài tập 1.8b: Tạo Email doanh nghiệp tự động từ họ tên",
                    "problem_md": """### Đề bài
Bộ phận nhân sự cần cấp tự động email nội bộ cho nhân viên mới từ họ tên tiếng Anh / không dấu.

Viết hàm `generate_corp_email(full_name: str, domain: str = "smartlearn.vn") -> str`:
1. Chuẩn hóa `full_name` bằng `.strip().lower().split()` để lấy danh sách từ `parts`, và chuẩn hóa `clean_domain = domain.strip().lower()`.
2. Nếu `parts` rỗng hoặc `clean_domain` rỗng (hoặc không chứa dấu `'.'`) → trả về `"INVALID"`.
3. Quy tắc tạo `username`:
   - Nếu chỉ có **1 từ** (ví dụ `["minh"]`) → `"minh"`.
   - Nếu có **từ 2 từ trở lên**: ghép `<tên_cuối>.<chữ_cái_đầu_của_từng_từ_còn_lại>` (ví dụ `["nguyen", "van", "an"]` → `"an.nv"`).
4. Trả về `f"{username}@{clean_domain}"`.

### Ràng buộc dữ liệu
- `full_name` chỉ chứa chữ cái Latin không dấu và khoảng trắng (hoặc rỗng).

### Ví dụ
- `generate_corp_email("  Nguyen  Van   An  ")` → `"an.nv@smartlearn.vn"`
- `generate_corp_email("Minh", "  AI.EDU.VN ")` → `"minh@ai.edu.vn"`
- `generate_corp_email("   ")` → `"INVALID"`""",
                    "starter_code": """def generate_corp_email(full_name: str, domain: str = "smartlearn.vn") -> str:
    # Tách các từ chữ thường, tạo username theo quy tắc và ghép @domain
    pass
""",
                    "solution_code": """def generate_corp_email(full_name: str, domain: str = "smartlearn.vn") -> str:
    parts = full_name.strip().lower().split()
    clean_domain = domain.strip().lower()
    if not parts or not clean_domain or "." not in clean_domain:
        return "INVALID"
    if len(parts) == 1:
        username = parts[0]
    else:
        initials = "".join(word[0] for word in parts[:-1])
        username = f"{parts[-1]}.{initials}"
    return f"{username}@{clean_domain}"
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng `parts = full_name.strip().lower().split()`; tên chính là `parts[-1]`, phần họ và tên đệm là `parts[:-1]`.",
                    "hint_level_2": "Lấy chữ cái đầu của từng từ trước tên chính bằng `''.join(word[0] for word in parts[:-1])`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(generate_corp_email('  Nguyen  Van   An  '))", "expected_output": "an.nv@smartlearn.vn", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: họ tên 3 từ mặc định domain"},
                        {"input_data": "print(generate_corp_email('Tran Binh'))", "expected_output": "binh.t@smartlearn.vn", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: họ tên 2 từ"},
                        {"input_data": "print(generate_corp_email('  Minh ', '  AI.EDU.VN '))", "expected_output": "minh@ai.edu.vn", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: tên 1 từ và domain tùy chỉnh"},
                        {"input_data": "print(generate_corp_email('Le Hoang Gia Bao'))", "expected_output": "bao.lhg@smartlearn.vn", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: họ tên 4 từ"},
                        {"input_data": "print(generate_corp_email('   '), generate_corp_email('An', 'nodot'))", "expected_output": "INVALID INVALID", "is_hidden": True, "order_index": 5, "description": "Ẩn 3: họ tên rỗng hoặc domain thiếu dấu chấm"},
                    ],
                },
                {
                    "title": "Bài tập 1.9: Kiểm tra chuỗi đối xứng (Palindrome) bỏ qua dấu cách & hoa thường",
                    "problem_md": """### Đề bài
Viết hàm `is_palindrome(text: str) -> bool` kiểm tra một chuỗi có đọc xuôi ngược giống nhau hay không, **chỉ xét ký tự chữ và số** (`.isalnum()`) và **không phân biệt chữ hoa/thường**.

### Ví dụ
- `is_palindrome("A man a plan a canal Panama")` → `True`
- `is_palindrome("Race car!")` → `True`
- `is_palindrome("SmartLearn")` → `False`""",
                    "starter_code": """def is_palindrome(text: str) -> bool:
    # Lọc các ký tự chữ/số, đưa về chữ thường và so sánh với bản đảo ngược
    pass
""",
                    "solution_code": """def is_palindrome(text: str) -> bool:
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Duyệt từng ký tự `ch` trong `text`, chỉ giữ lại nếu `ch.isalnum()` và chuyển sang `ch.lower()`.",
                    "hint_level_2": "So sánh chuỗi đã lọc `cleaned` với chuỗi đảo ngược `cleaned[::-1]`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(is_palindrome('A man a plan a canal Panama'))", "expected_output": "True", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: câu palindrome kinh điển"},
                        {"input_data": "print(is_palindrome('SmartLearn'))", "expected_output": "False", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: không đối xứng"},
                        {"input_data": "print(is_palindrome('Race, car!'))", "expected_output": "True", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chứa dấu câu"},
                        {"input_data": "print(is_palindrome('12321'))", "expected_output": "True", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: chuỗi chữ số"},
                    ],
                },
                {
                    "title": "Bài tập 1.4C: Chuẩn hóa & Ẩn thông tin Email nhạy cảm (Mask Email)",
                    "problem_md": """### Đề bài
Trong hệ thống Backend bảo mật thông tin người dùng (PII), khi hiển thị email ra log hoặc giao diện cần ẩn bớt phần tên người dùng (`username`).

Viết hàm `mask_email(raw_email: str) -> str`:
1. Làm sạch chuỗi bằng `.strip().lower()`.
2. Kiểm tra hợp lệ cơ bản:
   - Phải chứa **đúng 1** ký tự `'@'` (tách thành `user, domain`).
   - `user` khác rỗng; `domain` chứa dấu `'.'` và không bắt đầu hoặc kết thúc bằng `'.'`.
   - Nếu không hợp lệ → trả về `"INVALID"`.
3. Quy tắc ẩn `user`:
   - Nếu `len(user) == 1` → `"*"`
   - Nếu `len(user) == 2` → `user[0] + "*"`
   - Nếu `len(user) >= 3` → giữ ký tự đầu và ký tự cuối, thay toàn bộ ở giữa bằng dấu `'*'`: `user[0] + ("*" * (len(user) - 2)) + user[-1]`
4. Trả về `f"{masked_user}@{domain}"`.

### Ví dụ
- `mask_email("  Nguyen.An@SmartLearn.VN  ")` → `"n*******n@smartlearn.vn"`
- `mask_email("ab@ai.vn")` → `"a*@ai.vn"`
- `mask_email("bad-email")` → `"INVALID"`""",
                    "starter_code": """def mask_email(raw_email: str) -> str:
    # Chuẩn hóa, kiểm tra hợp lệ và che dấu phần username
    pass
""",
                    "solution_code": """def mask_email(raw_email: str) -> str:
    cleaned = raw_email.strip().lower()
    if cleaned.count("@") != 1:
        return "INVALID"
    user, domain = cleaned.split("@")
    if not user or "." not in domain or domain.startswith(".") or domain.endswith("."):
        return "INVALID"
    if len(user) == 1:
        masked = "*"
    elif len(user) == 2:
        masked = user[0] + "*"
    else:
        masked = user[0] + ("*" * (len(user) - 2)) + user[-1]
    return f"{masked}@{domain}"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng `cleaned.count('@') != 1` để loại nhanh chuỗi thiếu hoặc dư `@`, sau đó dùng `.split('@')`.",
                    "hint_level_2": "Xử lý đủ 3 trường hợp độ dài `user`: `1`, `2`, và `>= 3` với phép nhân chuỗi `'*' * (len(user) - 2)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(mask_email('  Nguyen.An@SmartLearn.VN  '))", "expected_output": "n*******n@smartlearn.vn", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: email thường có khoảng trắng và chữ hoa"},
                        {"input_data": "print(mask_email('bad-email'))", "expected_output": "INVALID", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: thiếu @"},
                        {"input_data": "print(mask_email('a@b.vn'), mask_email('ab@b.vn'))", "expected_output": "*@b.vn a*@b.vn", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: username dài 1 và 2 ký tự"},
                        {"input_data": "print(mask_email('u@domain'), mask_email('u@.vn'))", "expected_output": "INVALID INVALID", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: domain không hợp lệ"},
                    ],
                },
                {
                    "title": "Bài tập 1.4D: Nén Chuỗi Run-Length Encoding (RLE) tối ưu O(n)",
                    "problem_md": """### Đề bài
Thuật toán nén **Run-Length Encoding (RLE)** gom các ký tự giống nhau đứng liên tiếp thành dạng `<ký_tự><số_lần_lặp>`.

Viết hàm `rle_compress(text: str) -> str`:
- Nếu `text` rỗng (`""`) → trả về `""`.
- Ngược lại, nén các nhóm ký tự liên tiếp giống nhau (phân biệt hoa/thường), ví dụ `"aaabbc"` → `"a3b2c1"`.
- **Yêu cầu tư duy hiệu năng:** Gom các đoạn vào `list` và ghép một lần bằng `"".join(parts)` để đạt `O(n)`, tránh nối chuỗi `+=` trong vòng lặp.

### Ví dụ
- `rle_compress("aaabbc")` → `"a3b2c1"`
- `rle_compress("AaaB")` → `"A1a2B1"`
- `rle_compress("")` → `""`""",
                    "starter_code": """def rle_compress(text: str) -> str:
    # Cài đặt thuật toán nén RLE bằng list và "".join()
    pass
""",
                    "solution_code": """def rle_compress(text: str) -> str:
    if not text:
        return ""
    parts: list[str] = []
    current_char = text[0]
    count = 1
    for ch in text[1:]:
        if ch == current_char:
            count += 1
        else:
            parts.append(f"{current_char}{count}")
            current_char = ch
            count = 1
    parts.append(f"{current_char}{count}")
    return "".join(parts)
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Giữ hai biến `current_char = text[0]` và `count = 1`, rồi duyệt từ `text[1:]`.",
                    "hint_level_2": "Đừng quên thêm nhóm ký tự cuối cùng `parts.append(f\"{current_char}{count}\")` sau khi kết thúc vòng lặp!",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(rle_compress('aaabbc'))", "expected_output": "a3b2c1", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: nén chuỗi cơ bản"},
                        {"input_data": "print(rle_compress('AaaB'))", "expected_output": "A1a2B1", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: phân biệt chữ hoa chữ thường"},
                        {"input_data": "print(repr(rle_compress('')))", "expected_output": "''", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chuỗi rỗng"},
                        {"input_data": "print(rle_compress('zzzzz'))", "expected_output": "z5", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: toàn bộ giống nhau"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G1-T5: Đọc Traceback, Phân loại Lỗi & Kỹ năng Debug cơ bản
        # =====================================================================
        {
            "code": "G1-T5",
            "title": "Đọc Traceback, Phân loại Lỗi & Kỹ năng Debug cơ bản",
            "description": "Đọc hiểu Traceback từ dưới lên, phân biệt 6 loại lỗi kinh điển (SyntaxError, NameError, TypeError, ValueError, IndexError, ZeroDivisionError) và thành thạo kỹ thuật Debug với print/f-string, edge-case testing, assert & pdb.",
            "order_index": 5,
            "prerequisites": ["G1-T4"],
            "lessons": [
                {
                    "title": "Bài 1.9: Đọc hiểu Python Traceback từ dưới lên & 6 loại Lỗi kinh điển",
                    "order_index": 1,
                    "estimated_minutes": 30,
                    "content_md": """# Đọc hiểu Python Traceback từ dưới lên & 6 loại Lỗi kinh điển

## 1. Giải thích bản chất: Đừng sợ chữ đỏ — Traceback là "bản đồ kho báu"!
Khi chương trình Python gặp sự cố và dừng đột ngột, trình thông dịch sẽ in ra **Traceback** (dấu vết ngăn xếp cuộc gọi — call stack). Người mới thường hoảng hốt hoặc chỉ nhìn dòng đầu tiên rồi đoán mò, trong khi kỹ sư Python chuyên nghiệp luôn đọc Traceback theo quy tắc **Bottom-Up (từ dưới lên trên)**:

1. **Dòng cuối cùng (Quan trọng nhất):** Cho biết chính xác **Tên loại lỗi (`Exception Type`)** và **Thông điệp chi tiết (`Error Message`)**, ví dụ: `ZeroDivisionError: division by zero`.
2. **Cụm dòng ngay phía trên dòng cuối:** Chỉ ra chính xác **tên tệp (`File "..."`)**, **số dòng (`line N`)**, **tên hàm (`in func_name`)**, cùng đoạn code gây lỗi và mũi tên `^` / `~~~` (từ Python 3.11+ còn tô rõ toán hạng sai).
3. **Các khung (frame) phía trên nữa:** Là chuỗi hàm đã gọi dẫn tới dòng lỗi. Hãy tìm **frame gần đáy nhất nằm trong file code của chính bạn** (bỏ qua các file thư viện bên ngoài nếu có).

## 2. Phân biệt lỗi Cú pháp (Compile-time) vs lỗi Thực thi (Runtime)
- **`SyntaxError` / `IndentationError`:** Xảy ra **trước khi chạy bất kỳ dòng lệnh nào**. Python quét toàn bộ file trước; nếu dòng 50 thiếu dấu `:`, thì ngay cả lệnh `print("Start")` ở dòng 1 cũng **không chạy**.
- **Runtime Exceptions (`NameError`, `TypeError`, `ValueError`, `IndexError`, `ZeroDivisionError`):** Chương trình chạy bình thường cho đến đúng dòng gặp dữ liệu hoặc trạng thái bất hợp lệ rồi mới ném ra ngoại lệ.

## 3. Code mẫu minh họa & Cách tự quan sát 6 loại lỗi kinh điển (Python 3.10+)

```python
# Ví dụ chạy được: chủ động tái hiện và bắt từng loại lỗi để đọc thông điệp chuẩn
samples = [
    ("NameError", lambda: eval("unknown_variable + 1")),
    ("TypeError", lambda: "10" + 5),
    ("ValueError", lambda: int("12.5abc")),
    ("IndexError", lambda: [10, 20, 30][3]),
    ("ZeroDivisionError", lambda: 100 / 0),
]

for label, action in samples:
    try:
        action()
    except Exception as exc:
        print(f"[{label}] -> {type(exc).__name__}: {exc}")

# Ví dụ đọc Traceback nhiều tầng (hàm gọi hàm)
def compute_ratio(total: float, count: int) -> float:
    return total / count  # <-- Nơi lỗi thực sự bùng nổ khi count == 0

def summarize_batch(scores: list[float]) -> float:
    return compute_ratio(sum(scores), len(scores))

try:
    summarize_batch([])
except ZeroDivisionError as exc:
    print("Bắt được lỗi ở tầng ngoài:", type(exc).__name__, "|", exc)
```

**Output dự kiến:**
```text
[NameError] -> NameError: name 'unknown_variable' is not defined
[TypeError] -> TypeError: can only concatenate str (not "int") to str
[ValueError] -> ValueError: invalid literal for int() with base 10: '12.5abc'
[IndexError] -> IndexError: list index out of range
[ZeroDivisionError] -> ZeroDivisionError: division by zero
Bắt được lỗi ở tầng ngoài: ZeroDivisionError | division by zero
```

## 4. Bảng tra cứu nhanh 6 loại lỗi nền tảng

| Loại lỗi | Thời điểm | Nguyên nhân kinh điển | Ví dụ kích hoạt | Hướng sửa dứt điểm |
|---|---|---|---|---|
| `SyntaxError` | Trước khi chạy | Thiếu `:`, ngoặc không khớp, sai thụt lề (`IndentationError`), dùng `=` trong `if` | `if x == 1` *(thiếu `:`)* | Kiểm tra dòng báo lỗi **và cả dòng ngay phía trên nó** (hay thiếu ngoặc `)`). |
| `NameError` | Runtime | Gõ sai chính tả tên biến/hàm, dùng biến trước khi gán, quên `import` | `prnit("Hi")` | Rà đúng chính tả, kiểm tra thứ tự gán và phạm vi biến. |
| `TypeError` | Runtime | Phép toán/hàm nhận **sai kiểu dữ liệu**, hoặc gọi biến như hàm | `"5" + 3`, `len(123)` | In `type(var)` để kiểm tra kiểu thực tế, ép kiểu rõ ràng. |
| `ValueError` | Runtime | **Đúng kiểu** nhưng **giá trị không hợp lệ** cho phép biến đổi | `int("abc")`, `float("")` | Làm sạch `.strip()`, kiểm tra định dạng hoặc bọc `try/except ValueError`. |
| `IndexError` | Runtime | Truy cập chỉ số vượt ngoài `[0, len(seq) - 1]` | `arr[len(arr)]` | Nhớ chỉ số cuối là `len(arr) - 1` hoặc `arr[-1]`; kiểm tra danh sách rỗng trước. |
| `ZeroDivisionError` | Runtime | Chia (`/`, `//`, `%`) cho `0` hoặc `0.0` | `total / len([])` | Chặn sớm bằng `if count == 0:` (Guard Clause) trước khi chia. |

## 5. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Bẫy dòng `SyntaxError` bị lệch xuống 1 dòng:** Nếu dòng 10 quên đóng ngoặc `)`, Python thường báo `SyntaxError` ở dòng 11! Luôn nhìn ngược lên 1–2 dòng phía trên.
- **Nhầm `TypeError` với `ValueError`:** `int(None)` là `TypeError` (sai kiểu: `int` không nhận `NoneType`), còn `int("abc")` là `ValueError` (đúng kiểu `str` nhưng nội dung không phải số).
- **Best Practices:** Tập thói quen đọc kỹ toàn bộ thông điệp lỗi trong 10 giây trước khi sửa code — 80% câu trả lời đã nằm sẵn trong dòng cuối cùng của Traceback!

## 6. Ứng dụng thực tế (Backend / Data / AI)
- **Backend API:** Đọc nhanh stack trace từ log Docker/Sentry để phân biệt lỗi dữ liệu client gửi lên (`ValueError`) với bug lập trình (`TypeError`, `IndexError`).
- **Data / AI Pipeline:** Một dòng CSV lỗi `"N/A"` hoặc tệp rỗng ở dòng 500.000 có thể làm sập cả tiến trình huấn luyện nhiều giờ nếu bạn không nắm rõ `ValueError` và `ZeroDivisionError`.
""",
                },
                {
                    "title": "Bài 1.10: Kỹ thuật Debug thực chiến — Print-debugging, Edge-case Testing, assert & pdb cơ bản",
                    "order_index": 2,
                    "estimated_minutes": 30,
                    "content_md": """# Kỹ thuật Debug thực chiến: Print-debugging, Edge-case, `assert` & `pdb`

## 1. Giải thích bản chất: Tư duy gỡ lỗi có hệ thống (Scientific Debugging)
Có hai nhóm bug trong lập trình:
1. **Crash bug (Lỗi văng Exception):** Chương trình dừng ngay kèm Traceback — dễ phát hiện.
2. **Silent bug (Lỗi logic âm thầm):** Chương trình chạy êm ru không báo lỗi nhưng cho **kết quả sai** (ví dụ: `"10" < "2"` ra `True`, off-by-one thiếu phần tử cuối, quên reset biến đếm).

Thay vì sửa bừa kiểu "đoán rồi chạy thử", kỹ sư Python luôn bám theo **quy trình 4 bước**:
1. **Tái hiện (Reproduce):** Tìm bộ input nhỏ nhất luôn làm lỗi xảy ra.
2. **Khoanh vùng (Isolate):** Xác định chính xác biến/dòng đầu tiên có giá trị lệch kỳ vọng (giống tìm kiếm nhị phân trên luồng chạy).
3. **Quan sát trạng thái (Inspect):** Kiểm tra **giá trị thực (`repr`)** và **kiểu dữ liệu (`type`)** — không bao giờ giả định!
4. **Sửa & Kiểm thử biên (Fix & Verify):** Sửa tận gốc rồi chạy lại cả test thường lẫn **edge cases** (trường hợp biên).

## 2. Bộ 4 vũ khí Debug cơ bản ai cũng phải thành thạo (Python 3.10+)

### Vũ khí 1: Print-debugging thông minh với `f"{var=}"`, `repr()` và `type()`
Đừng chỉ `print(x)` — chuỗi `"10 "` và số `10` khi in bằng `print()` trông giống hệt nhau! Hãy dùng `f"{x=!r}"` (Python 3.8+) và `type(x).__name__`.

### Vũ khí 2: Kiểm thử trường hợp biên (Edge-case Testing)
Mọi hàm bạn viết nên được thử ngay với 5 nhóm đầu vào biên:
- Rỗng: `""`, `[]`, `"   "`
- Mốc `0` và số âm: `0`, `-1`, `-100`
- Đúng 1 phần tử: `[42]`, `"a"`
- Giá trị đúng ngưỡng (boundary): `score == 5.0`, `kwh == 50`, `max_attempts == 1`
- Dữ liệu bẩn / hỗn hợp hoa-thường: `" 12.5 "`, `"N/A"`

### Vũ khí 3: Khẳng định bất biến với `assert`
`assert <điều_kiện>, "<thông_điệp>"` ném `AssertionError` ngay khi điều kiện sai — cực tiện để viết test nhanh tại chỗ hoặc kiểm tra giả định nội bộ khi phát triển.

### Vũ khí 4: Trình gỡ lỗi tương tác `pdb` & `breakpoint()`
Đặt `breakpoint()` (chuẩn từ Python 3.7+, tự mở `pdb`) ngay trước dòng nghi ngờ và chạy script trong terminal. Khi chương trình tạm dừng tại dấu nhắc `(Pdb)`, bạn dùng 6 lệnh cốt lõi:
- `l` (list): xem đoạn code xung quanh dòng hiện tại
- `p <expr>` (print): in giá trị biểu thức/biến ngay tại điểm dừng
- `n` (next): chạy sang dòng kế tiếp (bước qua lời gọi hàm — *step over*)
- `s` (step): đi sâu vào bên trong hàm đang gọi (*step into*)
- `w` (where): in toàn bộ call stack hiện tại
- `c` (continue) / `q` (quit): chạy tiếp đến breakpoint kế hoặc thoát debugger

## 3. Code mẫu thực chiến (chạy trực tiếp được)

```python
# 1. Print-debugging phân biệt Silent Bug chuỗi vs số bằng f"{var=!r}"
raw_a, raw_b = "10 ", "2"
print(f"Debug kiểu & giá trị: {raw_a=!r} ({type(raw_a).__name__}), {raw_b=!r}")
print("So sánh sai kiểu str:", raw_a < raw_b)                # True (bẫy từ điển!)
print("So sánh đúng kiểu int:", int(raw_a) < int(raw_b))     # False (đúng toán học!)

# 2. Hàm sạch kèm Edge-case Testing bằng assert
def safe_average(numbers: list[float]) -> float:
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)

# Bộ kiểm thử nhanh (normal + edge cases)
assert safe_average([8.0, 9.0, 10.0]) == 9.0, "Sai với danh sách chuẩn"
assert safe_average([7.5]) == 7.5, "Sai với danh sách 1 phần tử"
assert safe_average([]) == 0.0, "Sai với danh sách rỗng (ZeroDivisionError)"
assert safe_average([-4.0, 4.0]) == 0.0, "Sai với số âm"
print("Tất cả assert edge-case đều PASS!")

# 3. Mẫu đặt breakpoint() khi chạy trên máy cá nhân (được chú thích để không treo script):
# def debug_demo(items: list[int]) -> int:
#     total = 0
#     for idx, val in enumerate(items):
#         if val < 0:
#             breakpoint()  # Trong (Pdb): gõ 'p idx, val, total', 'n', rồi 'c'
#         total += val
#     return total
```

**Output dự kiến:**
```text
Debug kiểu & giá trị: raw_a='10 ' (str), raw_b='2'
So sánh sai kiểu str: True
So sánh đúng kiểu int: False
Tất cả assert edge-case đều PASS!
```

## 4. Bảng tổng hợp lệnh `pdb` & So sánh công cụ Debug

| Công cụ | Khi nào dùng | Ưu điểm | Lưu ý quan trọng |
|---|---|---|---|
| `print(f"{x=!r}")` | Bug nhỏ, cần xem luồng vòng lặp nhanh | Cực nhanh, không cần cài đặt | Nhớ xóa hoặc chuyển sang `logging` trước khi nộp/deploy |
| `assert cond, msg` | Kiểm tra bất biến nội bộ & viết smoke test nhanh | Bắt lỗi ngay tại nguồn phát sinh | **KHÔNG dùng thay `if/raise` để validate input production** vì `python -O` sẽ tắt hết `assert`! |
| `breakpoint()` (`pdb`) | Logic phức tạp nhiều tầng hàm, cần dừng từng dòng | Soi được mọi biến & call stack mà không sửa code nhiều | Nhớ gỡ bỏ `breakpoint()` trước khi đẩy code lên server |

## 5. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Dùng `assert` để kiểm tra quyền admin hoặc dữ liệu người dùng:** Khi hệ thống chạy `python -O app.py` (chế độ tối ưu), toàn bộ `assert` bị bỏ qua hoàn toàn → lỗ hổng bảo mật nghiêm trọng! Hãy luôn dùng `if ...: raise ValueError(...)`.
- **Quên xóa `breakpoint()`:** Làm treo worker/CI pipeline khi chạy tự động.
- **Best Practices:** Mỗi khi sửa xong một bug, hãy biến chính input gây bug đó thành một test case (hoặc `assert`) vĩnh viễn để lỗi không bao giờ quay lại (*regression test*).

## 6. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Dùng edge-case testing (`0`, chuỗi rỗng, vượt giới hạn trang) để ngăn lỗi `500 Internal Server Error` trước khi lên production.
- **Data / AI:** Khi mô hình cho độ chính xác lạ thường hoặc `loss = NaN`, kỹ sư AI luôn kiểm tra kiểu cột (`str` vs `float`), mẫu rỗng, và phép chia cho độ lệch chuẩn bằng `0` (`std == 0`) bằng chính bộ công cụ debug này.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Khi gặp một Python Traceback dài nhiều dòng, nguyên tắc đọc chuẩn xác và nhanh nhất là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Đọc từ trên xuống dưới và sửa ngay dòng đầu tiên sau `Traceback`, vì đó luôn là nơi phát sinh lỗi gốc", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Đọc từ dưới lên: xem loại lỗi & thông điệp cuối trước, rồi truy ngược lên dòng code của mình", "distractor_error_type": None},
                        {"key": "C", "text": "Bỏ qua dòng cuối và chỉ tìm dòng có `<module>`, vì Python báo lỗi chính ở đầu file", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Ưu tiên mở và chỉnh sửa các file thuộc thư viện bên ngoài (`site-packages`) được liệt kê ở gần cuối", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Dòng cuối Traceback luôn nêu rõ tên Exception và lý do; ngay phía trên là số dòng và hàm gần nhất nơi lỗi bùng phát.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Điểm khác biệt cốt lõi giữa `SyntaxError` và lỗi thực thi (Runtime Exception như `ZeroDivisionError`) khi chạy đoạn mã dưới đây là gì?",
                    "code_snippet": "print('Bắt đầu')\nif True\n    print('Thiếu dấu hai chấm')",
                    "options_json": [
                        {"key": "A", "text": "`SyntaxError` bị phát hiện trước khi chạy mã, nên `'Bắt đầu'` không được in ra", "distractor_error_type": None},
                        {"key": "B", "text": "`SyntaxError` chỉ ném ra khi người dùng nhập sai dữ liệu vào hàm `input()`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Python chạy tuần tự từng dòng nên `'Bắt đầu'` vẫn in ra trước khi dừng lỗi", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`ZeroDivisionError` bị chặn ngay lúc phân tích cú pháp trước khi chạy mã", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Python biên dịch toàn bộ file sang bytecode trước khi thực thi; chỉ cần 1 lỗi `SyntaxError` ở bất kỳ đâu thì toàn bộ file không chạy dòng nào.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Hai biểu thức `int('12a')` và `'12' + 5` lần lượt ném ra hai loại Exception nào?",
                    "code_snippet": "# Biểu thức 1: int('12a')\n# Biểu thức 2: '12' + 5",
                    "options_json": [
                        {"key": "A", "text": "`TypeError` và `ValueError`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`ValueError` và `TypeError`", "distractor_error_type": None},
                        {"key": "C", "text": "`SyntaxError` và `TypeError`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`NameError` và `ValueError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`int('12a')` nhận đúng kiểu `str` nhưng nội dung không chuyển thành số được → `ValueError`. `'12' + 5` ghép sai kiểu `str` và `int` → `TypeError`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đọc Traceback dưới đây và xác định dòng code trực tiếp gây ra lỗi cùng nguyên nhân:",
                    "code_snippet": "Traceback (most recent call last):\n  File \"main.py\", line 14, in <module>\n    print(compute_avg([]))\n  File \"main.py\", line 6, in compute_avg\n    return sum(nums) / len(nums)\nZeroDivisionError: division by zero",
                    "options_json": [
                        {"key": "A", "text": "Dòng 14 trong `<module>`, lỗi `ValueError`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "Dòng 6 trong hàm `compute_avg`, lỗi `ZeroDivisionError` do `len(nums) == 0`", "distractor_error_type": None},
                        {"key": "C", "text": "Dòng 14 trong hàm `compute_avg`, lỗi `IndexError`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Dòng 6, lỗi `TypeError` do không thể gọi `sum([])`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Đọc từ đáy lên: `ZeroDivisionError` bùng phát tại dòng 6 trong `compute_avg` khi chia `sum([])` (`0`) cho `len([])` (`0`).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Vì sao **KHÔNG** nên dùng câu lệnh `assert` để kiểm tra quyền truy cập hoặc dữ liệu người dùng nhập trong môi trường production?",
                    "code_snippet": "assert user_is_admin, 'Không có quyền truy cập!'",
                    "options_json": [
                        {"key": "A", "text": "Khi chạy Python với cờ tối ưu hóa `python -O`, toàn bộ lệnh `assert` sẽ bị bỏ qua hoàn toàn", "distractor_error_type": None},
                        {"key": "B", "text": "Lệnh `assert` chỉ kiểm tra được biểu thức số nguyên `int`, không hỗ trợ biến `bool` hay chuỗi", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Khi điều kiện sai, `assert` chỉ in cảnh báo rồi tự bỏ qua thay vì ném ngoại lệ", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Từ khóa `assert` đã bị loại bỏ khỏi cú pháp Python từ phiên bản 3.10", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`assert` chỉ dành cho debug/testing; với cờ `-O` (`__debug__ == False`), Python loại bỏ toàn bộ lệnh `assert`. Hãy dùng `if ...: raise ...` cho bảo mật và validate input.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Trong trình gỡ lỗi tương tác `pdb` (khi dừng tại `breakpoint()`), sự khác nhau giữa lệnh `n` (next) và `s` (step) là gì?",
                    "code_snippet": "breakpoint()\nres = helper_func(x)",
                    "options_json": [
                        {"key": "A", "text": "`n` bước qua lời gọi hàm `helper_func` (step over), còn `s` đi sâu vào thân hàm (step into)", "distractor_error_type": None},
                        {"key": "B", "text": "`n` đi sâu vào thân hàm `helper_func` (step into), còn `s` nhảy qua để sang dòng kế tiếp (step over)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`s` chạy tiếp tới hết chương trình (giống `c`), còn `n` bỏ qua hoàn toàn dòng `res = helper_func(x)`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`n` và `s` đều bước sang dòng tiếp theo giống nhau, chỉ khác ở việc `s` in thêm giá trị biến cục bộ", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`n` (next) thực thi xong dòng hiện tại mà không chui vào hàm con; `s` (step) nhảy vào dòng đầu tiên bên trong hàm con để soi chi tiết.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã sau ném ra `NameError` khi chạy. Nguyên nhân chính xác là gì?",
                    "code_snippet": "total_score = 85\ntotal_scroe += 10\nprint(total_score)",
                    "options_json": [
                        {"key": "A", "text": "Gõ sai chính tả tên biến `total_scroe` (chưa từng được gán) thay vì `total_score`", "distractor_error_type": None},
                        {"key": "B", "text": "Không thể dùng toán tử `+=` với kiểu `int`; phải viết đầy đủ là `total_score = total_score + 10`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Số `10` chưa được bọc `int(10)` nên Python không nhận diện đây là toán hạng cùng kiểu để cộng dồn", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Tên biến trong Python không được chứa dấu gạch dưới `_`, phải viết liền kiểu camelCase `totalScore`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Dòng 2 đọc biến `total_scroe` trước khi gán nhưng tên đã khai báo ở dòng 1 là `total_score` → gây `NameError: name 'total_scroe' is not defined`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền biểu thức vào chỗ `___` (chuẩn f-string debug Python 3.8+) để `print()` tự động in ra tên biến kèm giá trị dạng `score=9.5`:",
                    "code_snippet": "score = 9.5\nprint(f\"{___}\")",
                    "options_json": None,
                    "correct_answer": "score=",
                    "explanation_md": "Thêm dấu `=` ngay sau tên biểu thức trong f-string (`f\"{score=}\"`) sẽ in ra `score=9.5`, rất tiện khi print-debugging.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã muốn in phần tử cuối cùng của danh sách `scores` nhưng bị văng `IndexError: list index out of range`. Cần sửa thế nào?",
                    "code_snippet": "scores = [7.5, 8.0, 9.5]\nlast = scores[len(scores)]\nprint(last)",
                    "options_json": [
                        {"key": "A", "text": "Sửa `scores[len(scores)]` thành `scores[len(scores) - 1]` hoặc `scores[-1]`", "distractor_error_type": None},
                        {"key": "B", "text": "Sửa `len(scores)` thành `len(scores) + 1`, vì `len()` không tính phần tử cuối của danh sách", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Gọi `scores.append(None)` ở cuối danh sách để chỉ số `len(scores)` truy cập được", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Ép kiểu `str(scores)` trước khi lấy chỉ số để tránh lỗi tràn biên của list", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Danh sách dài `3` chỉ có chỉ số hợp lệ là `0, 1, 2`; truy cập `scores[3]` bị vượt biên (`off-by-one`). Dùng `scores[-1]` là gọn và chuẩn nhất.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền từ khóa thích hợp vào chỗ `___` để khẳng định bất biến rằng `n` phải lớn hơn `0` trong lúc debug/test:",
                    "code_snippet": "___ n > 0, 'n phải là số dương'",
                    "options_json": None,
                    "correct_answer": "assert",
                    "explanation_md": "Câu lệnh `assert n > 0, 'n phải là số dương'` sẽ ném `AssertionError` kèm thông điệp nếu điều kiện `n > 0` sai.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dưới đây không văng lỗi (silent bug) nhưng lại in ra `True` cho phép kiểm tra `'10' < '2'`. Nguyên nhân gốc rễ là gì?",
                    "code_snippet": "a = '10'\nb = '2'\nprint(a < b)  # In ra True!",
                    "options_json": [
                        {"key": "A", "text": "Hai biến là `str` nên Python so sánh từ điển (`'1' < '2'`); cần ép `int(a) < int(b)`", "distractor_error_type": None},
                        {"key": "B", "text": "Toán tử `<` với chuỗi có 2 chữ số luôn ưu tiên trả về `True` khi so sánh cùng chuỗi 1 chữ số", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Cần thay bằng `len(a) < len(b)` để so sánh đúng giá trị số của hai chuỗi đầu vào", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Do sai số dấu phẩy động IEEE-754 khi Python tự chuyển ngầm `'10'` và `'2'` sang `float`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Đây là silent bug cực phổ biến khi quên ép kiểu dữ liệu từ `input()` hoặc CSV. Dùng `print(f\"{a=!r}, {type(a)}\")` sẽ lộ ngay kiểu `str`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi thực thi đoạn mã dưới đây, loại Exception **ĐẦU TIÊN** được ném ra là gì?",
                    "code_snippet": "data = ['10', '20']\nx = int(data[0])\ny = data[2]\nz = x / 0",
                    "options_json": [
                        {"key": "A", "text": "`ValueError`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`IndexError`", "distractor_error_type": None},
                        {"key": "C", "text": "`ZeroDivisionError`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`TypeError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Dòng 2 chạy thành công (`x = 10`). Tới dòng 3, `data` chỉ có chỉ số `0` và `1` nên `data[2]` lập tức ném `IndexError`, dòng 4 không bao giờ được chạy.",
                    "primary_error_type": "code_tracing",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 1.10: Chia số An toàn & Phân loại Lỗi Đầu vào",
                    "problem_md": """### Đề bài
Viết hàm `safe_divide(a_str: str, b_str: str) -> str` nhận hai chuỗi đầu vào `a_str` và `b_str` rồi thực hiện phép chia an toàn `a / b`:
1. Thử ép kiểu `float(a_str.strip())` và `float(b_str.strip())`.
   - Nếu không phải số hợp lệ (`ValueError`) → trả về `"VALUE_ERROR"`.
2. Nếu mẫu số bằng `0` (`ZeroDivisionError`) → trả về `"ZERO_DIVISION"`.
3. Ngược lại → trả về thương `a / b` làm tròn đúng **2 chữ số thập phân** (ví dụ `"2.50"`).

### Ví dụ
- `safe_divide(" 10 ", "4")` → `"2.50"`
- `safe_divide("abc", "2")` → `"VALUE_ERROR"`
- `safe_divide("10", "0")` → `"ZERO_DIVISION"`""",
                    "starter_code": """def safe_divide(a_str: str, b_str: str) -> str:
    # Ép kiểu an toàn, chặn ValueError và ZeroDivisionError
    pass
""",
                    "solution_code": """def safe_divide(a_str: str, b_str: str) -> str:
    try:
        a = float(a_str.strip())
        b = float(b_str.strip())
    except ValueError:
        return "VALUE_ERROR"
    if b == 0:
        return "ZERO_DIVISION"
    return f"{a / b:.2f}"
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Bọc hai lệnh `float(a_str.strip())` và `float(b_str.strip())` trong khối `try ... except ValueError:`.",
                    "hint_level_2": "Kiểm tra `if b == 0: return 'ZERO_DIVISION'` trước khi chia và định dạng kết quả bằng `f\"{a / b:.2f}\"`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(safe_divide(' 10 ', '4'))", "expected_output": "2.50", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: chia hợp lệ có khoảng trắng"},
                        {"input_data": "print(safe_divide('abc', '2'))", "expected_output": "VALUE_ERROR", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chuỗi không phải số"},
                        {"input_data": "print(safe_divide('7', '0.0'))", "expected_output": "ZERO_DIVISION", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chia cho 0.0"},
                        {"input_data": "print(safe_divide('-9', '4'))", "expected_output": "-2.25", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: số âm"},
                    ],
                },
                {
                    "title": "Bài tập 1.11: Trích xuất Thông tin Lỗi từ Python Traceback (Bottom-Up)",
                    "problem_md": """### Đề bài
Xây dựng công cụ đọc Traceback tự động bằng hàm `parse_traceback(tb_text: str) -> str` tuân theo nguyên tắc đọc **từ dưới lên trên**:
1. Tách các dòng không rỗng từ `tb_text`.
2. **Dòng cuối cùng** có dạng `<ErrorType>: <message>` (hoặc chỉ `<ErrorType>` nếu không có dấu `:`):
   - Tách theo dấu `:` đầu tiên (`split(":", 1)`): lấy `error_type` (`.strip()`) và `message` (`.strip()`, bằng `""` nếu không có dấu `:`).
3. Duyệt ngược từ dưới lên tìm dòng **đầu tiên gặp** bắt đầu bằng `File "` (sau khi `.strip()`), trích xuất **số dòng** đứng ngay sau cụm `line ` (ví dụ: `File "app.py", line 42, in run` → `42`). Nếu không tìm thấy dòng `File "` nào thì `line_no = 0`.
4. Trả về chuỗi: `f"line={line_no}|type={error_type}|msg={message}"`.

### Ví dụ
Với Traceback kết thúc bằng:
```text
  File "main.py", line 6, in compute_avg
    return sum(nums) / len(nums)
ZeroDivisionError: division by zero
```
→ Kết quả: `"line=6|type=ZeroDivisionError|msg=division by zero"`""",
                    "starter_code": """def parse_traceback(tb_text: str) -> str:
    # Đọc tb_text từ dưới lên để trích line_no, error_type và message
    pass
""",
                    "solution_code": """def parse_traceback(tb_text: str) -> str:
    lines = [ln.strip() for ln in tb_text.splitlines() if ln.strip()]
    if not lines:
        return "line=0|type=UNKNOWN|msg="
    last_line = lines[-1]
    if ":" in last_line:
        error_type, message = last_line.split(":", 1)
        error_type = error_type.strip()
        message = message.strip()
    else:
        error_type = last_line.strip()
        message = ""

    line_no = 0
    for ln in reversed(lines[:-1]):
        if ln.startswith('File "') and ", line " in ln:
            after_line = ln.split(", line ", 1)[1]
            digits = after_line.split(",", 1)[0].strip()
            if digits.isdigit():
                line_no = int(digits)
                break
    return f"line={line_no}|type={error_type}|msg={message}"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Lọc các dòng khác rỗng vào danh sách `lines`; dòng cuối là `lines[-1]`, dùng `.split(':', 1)` để giữ nguyên dấu `:` nếu có bên trong `message`.",
                    "hint_level_2": "Dùng `reversed(lines[:-1])` tìm dòng đầu tiên bắt đầu bằng `File \"` có chứa `, line `, rồi tách lấy phần số trước dấu phẩy tiếp theo.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": 'tb = """Traceback (most recent call last):\n  File "main.py", line 14, in <module>\n    compute_avg([])\n  File "main.py", line 6, in compute_avg\n    return sum(nums) / len(nums)\nZeroDivisionError: division by zero"""\nprint(parse_traceback(tb))',
                            "expected_output": "line=6|type=ZeroDivisionError|msg=division by zero",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: Traceback 2 frame",
                        },
                        {
                            "input_data": 'tb = """Traceback (most recent call last):\n  File "calc.py", line 21, in parse\n    return int(s)\nValueError: invalid literal for int(): \'abc\'"""\nprint(parse_traceback(tb))',
                            "expected_output": "line=21|type=ValueError|msg=invalid literal for int(): 'abc'",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: thông điệp có chứa dấu hai chấm",
                        },
                        {
                            "input_data": 'tb = """Traceback (most recent call last):\n  File "worker.py", line 99, in run\n    raise StopIteration\nStopIteration"""\nprint(parse_traceback(tb))',
                            "expected_output": "line=99|type=StopIteration|msg=",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: Exception không kèm thông điệp",
                        },
                        {
                            "input_data": 'print(parse_traceback("NameError: name \'x\' is not defined"))',
                            "expected_output": "line=0|type=NameError|msg=name 'x' is not defined",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: không có dòng File",
                        },
                    ],
                },
                {
                    "title": "Bài tập 1.12 (Debug thực chiến): Sửa 3 Lỗi ẩn trong Hàm Tính Điểm Trung bình Đạt",
                    "problem_md": """### Đề bài
Đoạn code khởi đầu (`starter_code`) dưới đây có **3 lỗi kinh điển** (`IndexError` off-by-one, lỗi so sánh/ép kiểu chuỗi `str` vs `float`, và lỗi `ZeroDivisionError` khi không có điểm nào đạt).

Hãy **debug và sửa lại** hàm `passing_average(raw_scores: list[str], pass_mark: float = 5.0) -> str` sao cho:
1. Duyệt **đủ mọi phần tử** trong `raw_scores` (từ đầu đến cuối).
2. Bỏ qua các chuỗi không thể chuyển sang `float` (ví dụ `"N/A"`, `""`) và các điểm nằm ngoài đoạn hợp lệ `[0.0, 10.0]`.
3. Giữ lại các điểm hợp lệ thỏa mãn `score >= pass_mark`.
4. Nếu không có điểm nào đạt → trả về `"NO_PASS"`.
5. Ngược lại → trả về điểm trung bình làm tròn **2 chữ số thập phân** (ví dụ `"8.50"`).

### Ví dụ
- `passing_average(["10", "4.5", "N/A", "7.0"])` → `"8.50"` (giữ `10.0` và `7.0`)
- `passing_average(["2.0", "bad", "15"])` → `"NO_PASS"`""",
                    "starter_code": """def passing_average(raw_scores: list[str], pass_mark: float = 5.0) -> str:
    # CODE ĐANG CÓ 3 BUG — HÃY DEBUG VÀ SỬA LẠI!
    total = 0.0
    count = 0
    for i in range(1, len(raw_scores) + 1):  # Bug 1: off-by-one gây sót phần tử đầu & IndexError!
        item = raw_scores[i]
        if item >= str(pass_mark):           # Bug 2: so sánh chuỗi ('10' < '5.0') và không lọc rác/ngoài [0, 10]!
            total += float(item)
            count += 1
    return f"{total / count:.2f}"            # Bug 3: ZeroDivisionError khi count == 0!
""",
                    "solution_code": """def passing_average(raw_scores: list[str], pass_mark: float = 5.0) -> str:
    total = 0.0
    count = 0
    for item in raw_scores:
        try:
            score = float(item.strip())
        except ValueError:
            continue
        if 0.0 <= score <= 10.0 and score >= pass_mark:
            total += score
            count += 1
    if count == 0:
        return "NO_PASS"
    return f"{total / count:.2f}"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Thay `for i in range(1, len(raw_scores) + 1):` bằng duyệt trực tiếp `for item in raw_scores:` để diệt tận gốc lỗi `IndexError`.",
                    "hint_level_2": "Ép kiểu `float(item.strip())` trong `try/except ValueError`, kiểm tra `0.0 <= score <= 10.0 and score >= pass_mark`, và chặn `if count == 0: return 'NO_PASS'`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(passing_average(['10', '4.5', 'N/A', '7.0']))", "expected_output": "8.50", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: có '10' (bẫy so sánh chuỗi) và 'N/A'"},
                        {"input_data": "print(passing_average(['2.0', 'bad', '15']))", "expected_output": "NO_PASS", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: không có điểm nào đạt hợp lệ"},
                        {"input_data": "print(passing_average([]))", "expected_output": "NO_PASS", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: danh sách rỗng"},
                        {"input_data": "print(passing_average([' 5.0 ', '-3', '10.0', '6.5'], pass_mark=6.0))", "expected_output": "8.25", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: ngưỡng tùy chỉnh và khoảng trắng thừa"},
                    ],
                },
                {
                    "title": "Bài tập 1.13: Bộ Kiểm toán & Phân loại Lỗi Dữ liệu Pipeline (Mini Data Auditor)",
                    "problem_md": """### Đề bài
Trong một pipeline tiền xử lý dữ liệu bán hàng, mỗi dòng trong danh sách `lines: list[str]` có định dạng chuẩn `"item_name,total_cost,quantity"`.

Hãy viết hàm `audit_records(lines: list[str]) -> str` duyệt từng dòng, **phân loại lỗi theo đúng thứ tự ưu tiên sau** (mỗi dòng lỗi chỉ tính vào 1 nhóm đầu tiên bị vi phạm):
1. **`format`:** Tách bằng `","` không có đúng 3 phần tử hoặc `item_name.strip() == ""`.
2. **`value`:** Không thể ép `total_cost = float(parts[1].strip())` hoặc `quantity = int(parts[2].strip())` (`ValueError`).
3. **`zero`:** `quantity == 0` (tránh `ZeroDivisionError`).
4. **`logic`:** `total_cost < 0` hoặc `quantity < 0` (dữ liệu âm bất hợp lý).
5. **Hợp lệ (`valid`):** Tính đơn giá `unit_price = total_cost / quantity`, cộng dồn để tính đơn giá trung bình `avg` trên các bản ghi hợp lệ (`"0.00"` nếu `valid == 0`).

**Output:** Trả về chuỗi đúng định dạng:
`f"valid={valid}|avg={avg_str}|format={format_err}|value={value_err}|zero={zero_err}|logic={logic_err}"`

### Ví dụ
```python
lines = [
    "Book,100,4",      # valid -> unit_price = 25.0
    "Pen,30,2",        # valid -> unit_price = 15.0
    "BadRow",          # format
    "Cup,abc,3",       # value
    "Mug,50,0",        # zero
    "Hat,-10,2",       # logic
]
# Kết quả: "valid=2|avg=20.00|format=1|value=1|zero=1|logic=1"
```""",
                    "starter_code": """def audit_records(lines: list[str]) -> str:
    # Kiểm toán từng bản ghi CSV và thống kê theo đúng 4 nhóm lỗi + valid/avg
    pass
""",
                    "solution_code": """def audit_records(lines: list[str]) -> str:
    valid = 0
    unit_sum = 0.0
    format_err = 0
    value_err = 0
    zero_err = 0
    logic_err = 0

    for raw in lines:
        parts = raw.split(",")
        if len(parts) != 3 or not parts[0].strip():
            format_err += 1
            continue
        try:
            total_cost = float(parts[1].strip())
            quantity = int(parts[2].strip())
        except ValueError:
            value_err += 1
            continue
        if quantity == 0:
            zero_err += 1
            continue
        if total_cost < 0 or quantity < 0:
            logic_err += 1
            continue
        valid += 1
        unit_sum += total_cost / quantity

    avg_str = f"{unit_sum / valid:.2f}" if valid > 0 else "0.00"
    return f"valid={valid}|avg={avg_str}|format={format_err}|value={value_err}|zero={zero_err}|logic={logic_err}"
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Tuân thủ đúng thứ tự kiểm tra `format` → `value` (`try/except ValueError`) → `zero` (`quantity == 0`) → `logic` (`< 0`), dùng `continue` ngay khi gặp lỗi.",
                    "hint_level_2": "Nhớ kiểm tra `if valid > 0` trước khi tính `unit_sum / valid` để tránh `ZeroDivisionError` khi toàn bộ batch đều lỗi hoặc rỗng.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": "print(audit_records(['Book,100,4', 'Pen,30,2', 'BadRow', 'Cup,abc,3', 'Mug,50,0', 'Hat,-10,2']))",
                            "expected_output": "valid=2|avg=20.00|format=1|value=1|zero=1|logic=1",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đủ cả 4 loại lỗi và 2 dòng hợp lệ",
                        },
                        {
                            "input_data": "print(audit_records([' ,100,2', 'Item,50,-1', 'Item,10.5,2.5']))",
                            "expected_output": "valid=0|avg=0.00|format=1|value=1|zero=0|logic=1",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: tên rỗng, số lượng âm và số lượng thập phân",
                        },
                        {
                            "input_data": "print(audit_records([]))",
                            "expected_output": "valid=0|avg=0.00|format=0|value=0|zero=0|logic=0",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: danh sách đầu vào rỗng",
                        },
                        {
                            "input_data": "print(audit_records(['Laptop, 2000 , 2', 'Mouse,0,5', 'Extra,1,2,3', 'ZeroNeg,-5,0']))",
                            "expected_output": "valid=2|avg=500.00|format=1|value=0|zero=1|logic=0",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: ưu tiên zero trước logic và chấp nhận total_cost=0",
                        },
                    ],
                },
            ],
        },
    ],
}
