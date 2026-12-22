"""Giai đoạn 4 (PY-G4): Python Nâng cao — Tư duy lập trình chuyên nghiệp (Phương án B chuyên sâu)."""

from __future__ import annotations

STAGE4_COURSE: dict = {
    "code": "PY-G4",
    "title": "Lớp 4: Python Nâng cao — Tư duy Kỹ sư Chuyên nghiệp",
    "description": (
        "Giai đoạn 4 trong lộ trình Python đến Data Science/AI — phân tầng rõ 2 nhánh để tránh quá tải cho người mới: "
        "Nhánh Bắt buộc (Regex/Logging/Testing/Deep Copy → Gọi API HTTP/JSON & SQL sqlite3) dẫn thẳng lên Lớp 5 Data Science; "
        "Nhánh Mở rộng nâng cao (Closure/Decorator, Dunder Methods/Dataclass, Concurrency/Async/Await) có thể học song song hoặc quay lại sau."
    ),
    "is_published": True,
    "topics": [
        # =====================================================================
        # TOPIC G4-T1: Closure, Higher-Order Functions & Decorator
        # =====================================================================
        {
            "code": "G4-T1",
            "title": "Closure, Higher-Order Functions & Decorator chuyên nghiệp",
            "description": "Mở rộng (Nâng cao): Hiểu hàm bậc nhất (first-class), trạng thái đóng (Closure) với nonlocal và viết Decorator chuẩn @functools.wraps. Không chặn lộ trình sang Data Science/ML.",
            "order_index": 3,
            "is_optional": True,
            "prerequisites": ["PY-G3:G3-T5"],
            "lessons": [
                {
                    "title": "Bài 4.1: Higher-Order Functions, Closure & Bảng Trace trạng thái đóng",
                    "order_index": 1,
                    "estimated_minutes": 32,
                    "content_md": """# Higher-Order Functions và Closure

## 1. Giải thích bản chất
- Trong Python, **Hàm là đối tượng hạng nhất (First-Class Object)**: có thể gán cho biến, truyền làm tham số cho hàm khác và trả về từ một hàm khác.
- **Higher-Order Function:** Hàm nhận vào một hàm khác (như `sorted`, `map`) hoặc trả về một hàm mới.
- **Closure (Bao đóng):** Một hàm lồng bên trong **ghi nhớ được các biến của hàm bao ngoài (Enclosing scope)** ngay cả khi hàm bao ngoài đã chạy xong và kết thúc! Dùng `nonlocal` khi cần sửa biến Enclosing đó.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# Closure tạo bộ đếm độc lập không cần dùng biến global
def make_counter(start: int = 0):
    count = start  # Biến tự do nằm trong Enclosing Scope

    def increment(step: int = 1) -> int:
        nonlocal count  # Cho phép cập nhật biến ở hàm bao ngoài
        count += step
        return count

    return increment

c_a = make_counter(10)
c_b = make_counter(0)
print("Counter A:", c_a(), c_a(5))
print("Counter B (độc lập):", c_b())
```

**Output dự kiến:**
```text
Counter A: 11 16
Counter B (độc lập): 1
```

## 3. Bảng Trace trạng thái đóng của `c_a` và `c_b`

| Lời gọi | `c_a` cell (`count`) | `c_b` cell (`count`) | Giá trị trả về |
|---|---|---|---|
| `c_a = make_counter(10)` | `10` | *(chưa tạo)* | Hàm `increment` gắn cell `10` |
| `c_b = make_counter(0)` | `10` | `0` | Hàm `increment` gắn cell `0` |
| `c_a()` | `11` | `0` | `11` |
| `c_a(5)` | `16` | `0` | `16` |
| `c_b()` | `16` | `1` | `1` |

## 4. Ví dụ chạy từng bước: So sánh lỗi Late-Binding trong vòng lặp

```python
# Sai: cả 3 lambda cùng giữ tham chiếu tới biến `i` sau khi vòng lặp kết thúc (i == 2)
broken_funcs = [lambda x: x + i for i in range(3)]
print("Sai (late binding):", [f(10) for f in broken_funcs])

# Đúng: chốt giá trị hiện tại của `i` vào tham số mặc định `offset=i` tại thời điểm tạo hàm
fixed_funcs = [lambda x, offset=i: x + offset for i in range(3)]
print("Đúng (default arg):", [f(10) for f in fixed_funcs])
```

**Output dự kiến:**
```text
Sai (late binding): [12, 12, 12]
Đúng (default arg): [10, 11, 12]
```

## 5. Lỗi thường gặp (Pitfalls)
- **Quên từ khóa `nonlocal` khi gán lại biến Enclosing:** `count += step` trong hàm con sẽ văng `UnboundLocalError: cannot access local variable 'count' where it is not associated with a value`.
- **Dính bẫy late-binding khi tạo nhiều hàm/callback trong vòng lặp `for`:** Các hàm con chỉ đọc biến vòng lặp tại lúc **được gọi**, không phải lúc **được tạo** → chốt giá trị bằng tham số mặc định (`offset=i`) hoặc tách factory function.
- **Nhầm `nonlocal` với `global`:** `nonlocal` sửa biến ở hàm bao ngoài gần nhất; `global` trỏ hẳn ra module scope (bỏ qua hàm bao ngoài).

## 6. Ứng dụng thực tế (Backend / Data / AI)
- Tạo factory sinh hàm chuẩn hóa/phân loại cấu hình trước (currying), nền tảng trực tiếp để xây dựng **Decorator** ở bài kế tiếp.
""",
                },
                {
                    "title": "Bài 4.2: Decorator thực chiến (@functools.wraps, Logging, Retry & Cache)",
                    "order_index": 2,
                    "estimated_minutes": 35,
                    "content_md": """# Decorator trong Python 3.10+

## 1. Giải thích bản chất
- **Decorator** là một hàm bọc (wrapper) nhận vào một hàm gốc `func`, bổ sung hành vi trước/sau (đo thời gian, ghi log, kiểm tra quyền, retry khi lỗi mạng) rồi trả về hàm mới mà **không phải sửa 1 dòng nào bên trong hàm gốc**!
- Cú pháp `@my_decorator` ngay phía trên `def f():` thực chất là viết tắt của `f = my_decorator(f)`.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
from functools import wraps

def retry(max_attempts: int = 3):
    \"\"\"Decorator có tham số: tự động thử lại khi hàm văng ValueError.\"\"\"
    def decorator(func):
        @wraps(func)  # QUAN TRỌNG: giữ nguyên __name__ và __doc__ của hàm gốc
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except ValueError as err:
                    last_error = err
                    print(f"[Retry {attempt}/{max_attempts}] Lỗi: {err}")
            raise last_error
        return wrapper
    return decorator

state = {"tries": 0}

@retry(max_attempts=3)
def fetch_data() -> str:
    \"\"\"Giả lập gọi API thành công ở lần thứ 2.\"\"\"
    state["tries"] += 1
    if state["tries"] < 2:
        raise ValueError("Mất kết nối tạm thời")
    return "DATA_OK"

print("Kết quả:", fetch_data(), "| Tên hàm gốc:", fetch_data.__name__)
```

**Output dự kiến:**
```text
[Retry 1/3] Lỗi: Mất kết nối tạm thời
Kết quả: DATA_OK | Tên hàm gốc: fetch_data
```

## 3. Ví dụ chạy từng bước: Thứ tự thực thi khi chồng nhiều Decorator (`@outer` trên `@inner`)

```python
from functools import wraps

def log_step(tag: str):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            print(f"-> Vào {tag}")
            res = func(*args, **kwargs)
            print(f"<- Ra {tag} (kq={res})")
            return res
        return wrapper
    return decorator

@log_step("OUTER")   # Tương đương: add = log_step("OUTER")(log_step("INNER")(add))
@log_step("INNER")
def add(a: int, b: int) -> int:
    print(f"   Tính {a} + {b}")
    return a + b

print("Kết quả cuối:", add(2, 3))
```

**Output dự kiến:**
```text
-> Vào OUTER
-> Vào INNER
   Tính 2 + 3
<- Ra INNER (kq=5)
<- Ra OUTER (kq=5)
Kết quả cuối: 5
```

> **Quy tắc ghi nhớ:** Decorator được **áp dụng từ dưới lên trên** khi định nghĩa hàm, nhưng khi gọi hàm thì lớp **ngoài cùng chạy trước** (kiểu củ hành: `OUTER → INNER → hàm gốc → INNER → OUTER`).

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên `@wraps(func)`:** Làm `func.__name__` và `func.__doc__` bị biến thành `'wrapper'`, gây hỏng tài liệu OpenAPI/FastAPI và công cụ logging/profiling!
- **Quên `return func(*args, **kwargs)` trong `wrapper`:** Hàm được trang trí chạy xong nhưng luôn trả về `None`!
- **Quên `*args, **kwargs` trong chữ ký `wrapper`:** Chỉ dùng được cho hàm không tham số; hễ áp lên hàm có tham số là văng `TypeError`.
- **Thực thi hàm ngay trong decorator (`return func(...)` thay vì `return wrapper`):** Khiến hàm chạy ngay lúc `import` thay vì lúc được gọi!

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** `@app.get("/api/courses")` (FastAPI), `@login_required`, `@rate_limit`.
- **Data / AI:** `@torch.no_grad()`, `@functools.lru_cache`, `@retry` khi gọi API LLM (Gemini/OpenAI).
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Cú pháp `@dec` đặt trên `def foo():` tương đương với câu lệnh nào sau đây?",
                    "code_snippet": "@dec\ndef foo():\n    return 1",
                    "options_json": [
                        {"key": "A", "text": "`foo = dec(foo)`", "distractor_error_type": None},
                        {"key": "B", "text": "`foo = dec(foo())`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`dec = foo(dec)`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`foo.dec()`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Decorator nhận đối tượng hàm `foo` (không gọi `foo()`), bọc nó rồi gán hàm trả về lại cho tên `foo`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Vì sao luôn nên dùng `@functools.wraps(func)` bên trong hàm `wrapper` của Decorator?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Để bảo toàn metadata (`__name__`, `__doc__`, chữ ký hàm) của hàm gốc `func`", "distractor_error_type": None},
                        {"key": "B", "text": "Để Python chuyển tiếp đúng `*args` và `**kwargs` từ hàm `wrapper` xuống hàm gốc `func`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Vì thiếu `@wraps` khiến `wrapper` không được nhận diện là decorator hợp lệ và báo `SyntaxError`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Để tự động lưu cache kết quả trả về như `@functools.lru_cache`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Không có `@wraps(func)`, tên hàm sẽ bị đổi thành `'wrapper'` và docstring gốc bị mất.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã với 2 decorator xếp chồng dưới đây in ra kết quả nào?",
                    "code_snippet": "def add_one(f):\n    return lambda x: f(x) + 1\ndef double(f):\n    return lambda x: f(x) * 2\n\n@add_one\n@double\ndef val(x):\n    return x\n\nprint(val(3))",
                    "options_json": [
                        {"key": "A", "text": "7", "distractor_error_type": None},
                        {"key": "B", "text": "8", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "6", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "4", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Decorator áp từ **dưới lên trên**: `val = add_one(double(val))`. Do đó `double(val)(3) = 6`, sau đó `+ 1 = 7`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Decorator ghi log dưới đây khiến `add(2, 3)` luôn trả về `None` thay vì `5`. Lỗi ở đâu?",
                    "code_snippet": "def log_call(func):\n    def wrapper(*args, **kwargs):\n        print('Calling', func.__name__)\n        func(*args, **kwargs)\n    return wrapper",
                    "options_json": [
                        {"key": "A", "text": "Thiếu `return` trước `func(*args, **kwargs)` bên trong `wrapper`", "distractor_error_type": None},
                        {"key": "B", "text": "Phải viết `return wrapper()` có dấu ngoặc mới gọi hàm bọc", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Thiếu `@wraps(func)` nên `wrapper` không tự chuyển tiếp giá trị trả về", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Phải gọi `func(*args, **kwargs)` trước `print`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`wrapper` đã gọi `func(*args, **kwargs)` nhưng không `return` kết quả của nó ra ngoài.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm Closure dưới đây báo `UnboundLocalError` khi gọi `inc()`. Cần thêm dòng nào để sửa?",
                    "code_snippet": "def make_inc():\n    n = 0\n    def inc():\n        n += 1\n        return n\n    return inc",
                    "options_json": [
                        {"key": "A", "text": "Thêm `nonlocal n` ở đầu hàm `inc()`", "distractor_error_type": None},
                        {"key": "B", "text": "Thêm `global n` ở đầu hàm `inc()` vì `n` nằm ngoài hàm con", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Đổi `n += 1` thành `n = n + 1` để Python không báo lỗi toán tử gán", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Dùng tham số mặc định `def inc(n=n):` rồi trả về `n` sau khi cộng thêm 1", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`n` thuộc Enclosing Scope (không phải Global Scope), nên muốn gán lại trong hàm lồng phải khai báo `nonlocal n`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền từ khóa vào chỗ `___` để sửa biến `total` thuộc hàm bao ngoài bên trong Closure:",
                    "code_snippet": "def outer():\n    total = 0\n    def add(x):\n        ___ total\n        total += x\n        return total\n    return add",
                    "options_json": None,
                    "correct_answer": "nonlocal",
                    "explanation_md": "`nonlocal` liên kết biến trong hàm con tới biến cùng tên ở hàm bao ngoài gần nhất.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Phát biểu nào mô tả đúng khái niệm **Higher-Order Function** (Hàm bậc cao) trong Python?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Hàm chỉ nhận và xử lý các kiểu dữ liệu phức hợp như `list`, `dict` hoặc đối tượng tùy chỉnh", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Hàm nhận một hoặc nhiều hàm khác làm đối số, hoặc trả về một hàm làm kết quả", "distractor_error_type": None},
                        {"key": "C", "text": "Hàm gọi đệ quy chính nó với điều kiện dừng rõ ràng để chia nhỏ bài toán", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Hàm được khai báo bên trong một `class` và truy cập trực tiếp `self`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Vì hàm trong Python là đối tượng hạng nhất (first-class object), Higher-Order Function có thể nhận hàm khác (như `sorted(..., key=...)`, `map`, `filter`) hoặc trả về một hàm mới (như factory/decorator).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã tạo danh sách hàm Closure trong vòng lặp dưới đây in ra kết quả nào?",
                    "code_snippet": "funcs = [lambda: i for i in range(3)]\nprint([f() for f in funcs])",
                    "options_json": [
                        {"key": "A", "text": "`[0, 1, 2]`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[2, 2, 2]`", "distractor_error_type": None},
                        {"key": "C", "text": "`[0, 0, 0]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `NameError` vì `i` đã hết vòng lặp", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Closure trong Python sử dụng **late binding**: các hàm `lambda` tham chiếu tới cùng biến `i`, nên khi được gọi sau khi vòng lặp kết thúc, giá trị hiện tại của `i` là `2` cho cả 3 hàm.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Cú pháp Decorator có tham số `@retry(max_attempts=3)` đặt trên `def fetch():` tương đương với biểu thức nào?",
                    "code_snippet": "@retry(max_attempts=3)\ndef fetch():\n    return 'OK'",
                    "options_json": [
                        {"key": "A", "text": "`fetch = retry(fetch, max_attempts=3)`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`fetch = retry(max_attempts=3)(fetch)`", "distractor_error_type": None},
                        {"key": "C", "text": "`fetch = retry(fetch)(max_attempts=3)`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`fetch = fetch(retry(max_attempts=3))`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Python thực thi biểu thức `retry(max_attempts=3)` trước để thu về một decorator thực sự, sau đó truyền hàm `fetch` vào decorator đó: `fetch = retry(max_attempts=3)(fetch)`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sử dụng Closure với `nonlocal` dưới đây in ra kết quả nào?",
                    "code_snippet": "def make_acc(init):\n    total = init\n    def add(v):\n        nonlocal total\n        total += v\n        return total\n    return add\n\na = make_acc(10)\nb = make_acc(100)\nprint(a(5), a(3), b(2))",
                    "options_json": [
                        {"key": "A", "text": "`15 18 102`", "distractor_error_type": None},
                        {"key": "B", "text": "`15 13 102`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`15 18 120`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`10 15 100`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Mỗi lần gọi `make_acc(...)` tạo một cell closure độc lập: `a` có `total` đi từ `10 -> 15 -> 18`, còn `b` giữ `total` riêng đi từ `100 -> 102`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn code muốn tạo 3 hàm cộng thêm `0, 1, 2` nhưng `adders[0](10)` lại trả về `12` thay vì `10`. Cách sửa chuẩn là gì?",
                    "code_snippet": "adders = []\nfor step in range(3):\n    adders.append(lambda x: x + step)\nprint(adders[0](10))",
                    "options_json": [
                        {"key": "A", "text": "Đổi thành `lambda x, s=step: x + s` để chốt giá trị `step` tại từng vòng lặp", "distractor_error_type": None},
                        {"key": "B", "text": "Thêm `nonlocal step` ngay trong `lambda` để khóa biến", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Tạo biến trung gian `cur = step` trong vòng lặp rồi viết `lambda x: x + cur`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Chuyển `adders` sang `tuple(adders)` sau vòng lặp để đóng băng các closure bên trong", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Giá trị mặc định của tham số hàm (`s=step`) được định giá ngay tại thời điểm định nghĩa `lambda`, giúp tránh bẫy late binding của vòng lặp.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền tên decorator chuẩn từ module `functools` vào chỗ `___` để giữ nguyên `__name__` và `__doc__` của hàm `func`:",
                    "code_snippet": "from functools import wraps\n\ndef trace(func):\n    @___(func)\n    def wrapper(*args, **kwargs):\n        return func(*args, **kwargs)\n    return wrapper",
                    "options_json": None,
                    "correct_answer": "wraps",
                    "explanation_md": "`@wraps(func)` sao chép metadata (`__name__`, `__doc__`, `__annotations__`, `__wrapped__`) từ `func` sang `wrapper`.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 4.1: Viết Decorator đếm số lần gọi & bảo toàn metadata (@wraps)",
                    "problem_md": """### Đề bài
Viết decorator `count_calls(func)` sử dụng `@functools.wraps(func)`:
- Khởi tạo thuộc tính `wrapper.calls = 0`.
- Mỗi lần hàm được trang trí chạy, tăng `wrapper.calls += 1` và trả về đúng kết quả của `func(*args, **kwargs)`.
- Giữ nguyên `func.__name__` và `func.__doc__` nhờ `@wraps(func)`.""",
                    "starter_code": """from functools import wraps

def count_calls(func):
    # Cài đặt decorator đếm số lần gọi vào thuộc tính wrapper.calls
    pass
""",
                    "solution_code": """from functools import wraps

def count_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Gán `wrapper.calls = 0` ngay trước `return wrapper`.",
                    "hint_level_2": "Trong `wrapper(*args, **kwargs)`, tăng `wrapper.calls += 1` rồi `return func(*args, **kwargs)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "@count_calls\ndef add(a, b):\n    '''Sum two'''\n    return a + b\nprint(add(2, 3), add(4, 5), add.calls, add.__name__)", "expected_output": "5 9 2 add", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đếm 2 lần gọi và giữ __name__"},
                        {"input_data": "@count_calls\ndef hi(name='AI'):\n    return f'Hi {name}'\nprint(hi.calls, hi(name='Py'), hi.calls)", "expected_output": "0 Hi Py 1", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: kwargs và đếm từ 0"},
                        {"input_data": "@count_calls\ndef f():\n    '''doc'''\n    return 42\nprint(f.__doc__)", "expected_output": "doc", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: bảo toàn docstring"},
                        {"input_data": "@count_calls\ndef mul(a, b=2):\n    return a * b\nprint(mul(3), mul(4, 5), mul(1, b=10), mul.calls)", "expected_output": "6 20 10 3", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: kết hợp args/kwargs và đếm 3 lần"},
                    ],
                },
                {
                    "title": "Bài tập 4.2: Decorator có tham số Retry tự động (retry_on_value_error)",
                    "problem_md": """### Đề bài
Viết decorator có tham số `retry_on_value_error(max_attempts: int)` sử dụng `@wraps(func)`:
- Thử gọi `func(*args, **kwargs)` tối đa `max_attempts` lần.
- Nếu hàm ném `ValueError`, tiếp tục thử lại cho đến hết `max_attempts` lần; nếu lần cuối vẫn lỗi thì ném lại chính `ValueError` đó.
- Nếu hàm thành công ở bất kỳ lần nào, trả về ngay kết quả.""",
                    "starter_code": """from functools import wraps

def retry_on_value_error(max_attempts: int):
    # Viết decorator 2 tầng nhận max_attempts
    pass
""",
                    "solution_code": """from functools import wraps

def retry_on_value_error(max_attempts: int):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_err = None
            for _ in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except ValueError as err:
                    last_err = err
            raise last_err
        return wrapper
    return decorator
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Decorator có tham số cần 3 tầng hàm: `retry_on_value_error(max_attempts)` -> `decorator(func)` -> `wrapper(*args, **kwargs)`.",
                    "hint_level_2": "Lưu `last_err = err` trong `except ValueError as err:`, hết vòng lặp thì `raise last_err`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "c={'n':0}\n@retry_on_value_error(3)\ndef job():\n    c['n']+=1\n    if c['n']<3: raise ValueError('fail')\n    return 'OK'\nprint(job(), c['n'])", "expected_output": "OK 3", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: thành công ở lần thử 3"},
                        {"input_data": "@retry_on_value_error(2)\ndef bad():\n    raise ValueError('boom')\ntry:\n    bad()\nexcept ValueError as e:\n    print(str(e))", "expected_output": "boom", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hết lượt vẫn ném lại lỗi"},
                        {"input_data": "c={'n':0}\n@retry_on_value_error(5)\ndef ok():\n    c['n']+=1\n    return 99\nprint(ok(), c['n'])", "expected_output": "99 1", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: thành công ngay lần 1 không lặp thừa"},
                        {"input_data": "@retry_on_value_error(3)\ndef type_err():\n    raise TypeError('wrong type')\ntry:\n    type_err()\nexcept TypeError as e:\n    print(type(e).__name__, str(e))", "expected_output": "TypeError wrong type", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: không nuốt ngoại lệ khác ValueError"},
                    ],
                },
                {
                    "title": "Bài tập 4.2c: Decorator kiểm tra kiểu đầu vào (enforce_types)",
                    "problem_md": """### Đề bài
Viết decorator có tham số `enforce_types(*expected_types)` sử dụng `@functools.wraps(func)` để kiểm tra kiểu dữ liệu của các **đối số vị trí (`args`)** trước khi gọi `func`:
1. Đối chiếu từng cặp `(arg, expected_type)` bằng `zip(args, expected_types)`.
2. Nếu `not isinstance(arg, expected_type)` → ném ngoại lệ `TypeError` với thông báo rõ ràng.
   - **Lưu ý bẫy `bool` là lớp con của `int` trong Python:** Nếu `expected_type is int` và `isinstance(arg, bool)` thì vẫn phải coi là **sai kiểu** và ném `TypeError`.
3. Nếu tất cả các đối số vị trí được khai báo kiểu đều hợp lệ, trả về `func(*args, **kwargs)`.
4. Bảo toàn `__name__` và `__doc__` của hàm gốc bằng `@wraps(func)`.

### Ràng buộc dữ liệu
- Chỉ kiểm tra các cặp tương ứng trong `zip(args, expected_types)`; các đối số dư hoặc `kwargs` được chuyển tiếp nguyên vẹn cho `func`.

### Ví dụ
```python
@enforce_types(int, int)
def multiply(a, b):
    return a * b

multiply(3, 4)      # -> 12
multiply(3, "4")    # -> TypeError
multiply(True, 4)   # -> TypeError
```""",
                    "starter_code": """from functools import wraps

def enforce_types(*expected_types):
    # Viết decorator 3 tầng kiểm tra kiểu args (chặn bool khi expected_type là int)
    pass
""",
                    "solution_code": """from functools import wraps

def enforce_types(*expected_types):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for idx, (arg, expected) in enumerate(zip(args, expected_types)):
                if expected is int and isinstance(arg, bool):
                    raise TypeError(f"Arg {idx} must be int, got bool")
                if not isinstance(arg, expected):
                    raise TypeError(
                        f"Arg {idx} must be {expected.__name__}, got {type(arg).__name__}"
                    )
            return func(*args, **kwargs)
        return wrapper
    return decorator
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng cấu trúc 3 tầng `enforce_types(*expected_types)` -> `decorator(func)` -> `wrapper(*args, **kwargs)` và gắn `@wraps(func)` lên `wrapper`.",
                    "hint_level_2": "Duyệt `for idx, (arg, expected) in enumerate(zip(args, expected_types)):` và nhớ kiểm tra riêng `if expected is int and isinstance(arg, bool): raise TypeError(...)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "@enforce_types(int, int)\ndef mul(a, b):\n    '''Multiply'''\n    return a * b\nprint(mul(3, 4), mul.__name__, mul.__doc__)", "expected_output": "12 mul Multiply", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đúng kiểu và bảo toàn metadata"},
                        {"input_data": "@enforce_types(int, str)\ndef repeat(n, text):\n    return text * n\ntry:\n    repeat('2', 'hi')\nexcept TypeError:\n    print('TYPE_ERR')", "expected_output": "TYPE_ERR", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: sai kiểu đối số đầu"},
                        {"input_data": "@enforce_types(int, int)\ndef add(a, b):\n    return a + b\ntry:\n    add(True, 5)\nexcept TypeError:\n    print('BOOL_REJECTED')", "expected_output": "BOOL_REJECTED", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chặn bẫy bool là lớp con của int"},
                        {"input_data": "@enforce_types(str)\ndef greet(name, greeting='Hi'):\n    return f'{greeting} {name}'\nprint(greet('An', greeting='Hello'))", "expected_output": "Hello An", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: chuyển tiếp nguyên vẹn kwargs"},
                        {"input_data": "@enforce_types(float, int)\ndef scale(val, k=2):\n    return val * k\nprint(scale(2.5))", "expected_output": "5.0", "is_hidden": True, "order_index": 5, "description": "Ẩn 3: ít đối số vị trí hơn expected_types (dùng giá trị mặc định)"},
                    ],
                },
                {
                    "title": "Bài tập 4.1b: Closure tạo bộ lọc khoảng giá trị (make_range_filter)",
                    "problem_md": """### Đề bài
Viết Higher-Order Function `make_range_filter(low: float, high: float)` trả về một hàm Closure `in_range(x: float) -> bool`:
- `in_range(x)` trả về `True` nếu `low <= x <= high`, ngược lại trả về `False`.
- Hàm trả về có thể dùng trực tiếp hoặc truyền vào `filter(f, numbers)`.""",
                    "starter_code": """def make_range_filter(low: float, high: float):
    # Trả về hàm closure kiểm tra low <= x <= high
    pass
""",
                    "solution_code": """def make_range_filter(low: float, high: float):
    def in_range(x: float) -> bool:
        return low <= x <= high
    return in_range
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Định nghĩa hàm lồng `def in_range(x):` bên trong `make_range_filter` rồi `return in_range` (không kèm ngoặc `()`).",
                    "hint_level_2": "Biểu thức so sánh chuỗi `low <= x <= high` trong Python ngắn gọn và đọc tự nhiên.",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "f = make_range_filter(0, 10)\nprint(f(0), f(5), f(10), f(11))", "expected_output": "True True True False", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: kiểm tra giá trị biên và ngoài khoảng"},
                        {"input_data": "f = make_range_filter(50, 100)\nprint(list(filter(f, [10, 50, 75, 100, 120])))", "expected_output": "[50, 75, 100]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: dùng làm callback cho filter()"},
                        {"input_data": "f1 = make_range_filter(-5, -1)\nf2 = make_range_filter(1, 5)\nprint(f1(-3), f2(-3), f2(3))", "expected_output": "True False True", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: 2 closure độc lập với số âm và dương"},
                        {"input_data": "f = make_range_filter(0.5, 1.5)\nprint([x for x in [0.49, 0.5, 1.0, 1.51] if f(x)])", "expected_output": "[0.5, 1.0]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: ngưỡng số thực"},
                    ],
                },
                {
                    "title": "Bài tập 4.2b: Decorator Memoization tự cài đặt (simple_cache) đo Hit/Miss",
                    "problem_md": """### Đề bài
Viết decorator `simple_cache(func)` sử dụng `@functools.wraps(func)` để lưu bộ nhớ đệm (memoization) theo tham số vị trí `args`:
- Duy trì một `dict` `cache` trong Closure, cùng 2 thuộc tính `wrapper.hits = 0` và `wrapper.misses = 0`.
- Khi gọi `wrapper(*args)`:
  - Nếu `args` đã có trong `cache`: tăng `wrapper.hits += 1` và trả về ngay `cache[args]` mà **không gọi lại** `func`.
  - Nếu chưa có: tăng `wrapper.misses += 1`, tính `res = func(*args)`, lưu vào `cache[args] = res` rồi trả về `res`.""",
                    "starter_code": """from functools import wraps

def simple_cache(func):
    # Lưu cache theo tuple args và đếm wrapper.hits / wrapper.misses
    pass
""",
                    "solution_code": """from functools import wraps

def simple_cache(func):
    cache = {}

    @wraps(func)
    def wrapper(*args):
        if args in cache:
            wrapper.hits += 1
            return cache[args]
        wrapper.misses += 1
        result = func(*args)
        cache[args] = result
        return result

    wrapper.hits = 0
    wrapper.misses = 0
    return wrapper
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Khởi tạo `cache = {}` bên ngoài `wrapper`, và gán `wrapper.hits = 0`, `wrapper.misses = 0` trước khi `return wrapper`.",
                    "hint_level_2": "Dùng `if args in cache:` (không dùng `if cache.get(args):`) để tránh sai khi kết quả hợp lệ của hàm là `0`, `False` hoặc `None`!",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "@simple_cache\ndef sq(n):\n    return n * n\nprint(sq(4), sq(4), sq(5), sq.hits, sq.misses)", "expected_output": "16 16 25 1 2", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 1 cache hit và 2 cache miss"},
                        {"input_data": "@simple_cache\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\nprint(fib(10), fib.__name__, fib.misses)", "expected_output": "55 fib 11", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: đệ quy Fibonacci chỉ tính 11 giá trị"},
                        {"input_data": "@simple_cache\ndef zero(x):\n    return 0\nprint(zero(1), zero(1), zero.hits, zero.misses)", "expected_output": "0 0 1 1", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: kết quả falsy (0) vẫn phải cache hit"},
                        {"input_data": "@simple_cache\ndef add(a, b):\n    return a + b\nprint(add(1, 2), add(2, 1), add(1, 2), add.hits, add.misses)", "expected_output": "3 3 3 1 2", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: phân biệt thứ tự tuple args (1,2) vs (2,1)"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G4-T2: Advanced OOP, Dunder Methods, Type Hinting & Dataclass
        # =====================================================================
        {
            "code": "G4-T2",
            "title": "Advanced OOP, Dunder Methods, Type Hinting (3.10+) & Dataclass",
            "description": "Mở rộng (Nâng cao): Nạp chồng toán tử bằng Dunder Methods (__repr__, __eq__, __add__, __len__), Type Hinting mới (int | None) và @dataclass. Không chặn lộ trình sang Data Science/ML.",
            "order_index": 4,
            "is_optional": True,
            "prerequisites": ["G4-T1"],
            "lessons": [
                {
                    "title": "Bài 4.3: Dunder (Magic) Methods & Advanced OOP (__repr__, __eq__, __add__, __len__)",
                    "order_index": 1,
                    "estimated_minutes": 32,
                    "content_md": """# Dunder Methods (Data Model của Python)

## 1. Giải thích bản chất
**Dunder Methods** (Double Underscore, ví dụ `__repr__`, `__add__`, `__len__`, `__eq__`) cho phép lớp do bạn tự định nghĩa hành xử **tự nhiên hệt như kiểu dữ liệu tích hợp của Python** (`+`, `==`, `len()`, `print()`, `for x in obj`).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
class Vector2D:
    def __init__(self, x: float, y: float) -> None:
        self.x = float(x)
        self.y = float(y)

    def __repr__(self) -> str:
        return f"Vector2D(x={self.x:g}, y={self.y:g})"

    def __add__(self, other: "Vector2D") -> "Vector2D":
        if not isinstance(other, Vector2D):
            return NotImplemented
        return Vector2D(self.x + other.x, self.y + other.y)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector2D):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __abs__(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5

v1 = Vector2D(3, 4)
v2 = Vector2D(1, 2)
print("Cộng vector:", v1 + v2)
print("Độ dài |v1|:", abs(v1))
print("So sánh bằng:", (v1 + v2) == Vector2D(4, 6))
```

**Output dự kiến:**
```text
Cộng vector: Vector2D(x=4, y=6)
Độ dài |v1|: 5.0
So sánh bằng: True
```

## 3. Ứng dụng thực tế (Backend / Data / AI)
- **Data / AI:** Mọi `numpy.ndarray`, `pandas.DataFrame` và `torch.Tensor` đều cài đặt hàng chục Dunder Methods (`__add__`, `__matmul__` cho `@`, `__getitem__` cho slicing `arr[0:5]`, `__len__`).
""",
                },
                {
                    "title": "Bài 4.4: Type Hinting chuẩn Python 3.10+ & @dataclass",
                    "order_index": 2,
                    "estimated_minutes": 30,
                    "content_md": """# Type Hinting (Python 3.10+) và `@dataclass`

## 1. Giải thích bản chất
- **Type Hinting:** Chú thích kiểu dữ liệu cho tham số và giá trị trả về giúp IDE gợi ý code chính xác, công cụ `mypy`/`pyright` bắt bug **trước khi chạy**, và tài liệu hóa code rõ ràng. Từ Python 3.10+, ta dùng thẳng `list[int]`, `dict[str, float]` và dấu gạch đứng `int | None` thay cho `Optional[int]`.
- **`@dataclass`:** Tự động sinh sẵn `__init__`, `__repr__`, `__eq__` (và hỗ trợ `frozen=True` để tạo object bất biến, `field(default_factory=list)` tránh lỗi mutable default!).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
from dataclasses import dataclass, field

@dataclass(frozen=False)
class ModelConfig:
    name: str
    learning_rate: float = 3e-4
    epochs: int = 20
    tags: list[str] = field(default_factory=list)  # An toàn, không dùng chung list!

    def summary(self) -> str:
        return f"{self.name} (lr={self.learning_rate}, epochs={self.epochs})"

c1 = ModelConfig(name="SmartLearn-MLP", tags=["v1"])
c2 = ModelConfig(name="SmartLearn-MLP", tags=["v1"])
print(c1)
print("c1 == c2 tự sinh nhờ @dataclass:", c1 == c2)
```

**Output dự kiến:**
```text
ModelConfig(name='SmartLearn-MLP', learning_rate=0.0003, epochs=20, tags=['v1'])
c1 == c2 tự sinh nhờ @dataclass: True
```

## 3. Lỗi thường gặp (Pitfalls)
- **Viết `tags: list[str] = []` trong `@dataclass`:** Python sẽ chặn ngay bằng `ValueError: mutable default <class 'list'> is not allowed` → phải dùng `field(default_factory=list)`.
- **Hiểu nhầm Type Hint ép kiểu lúc runtime:** Python KHÔNG tự ép kiểu hay chặn sai kiểu lúc chạy nhờ Type Hint; muốn kiểm tra runtime trong Backend cần dùng Pydantic (FastAPI).
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Decorator `@dataclass` mặc định tự động sinh ra những phương thức đặc biệt nào cho lớp?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`__init__`, `__repr__`, và `__eq__`", "distractor_error_type": None},
                        {"key": "B", "text": "`__init__`, `__repr__`, `__eq__`, và `__hash__`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`__init__`, `__str__`, `__eq__`, và `__lt__`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`__copy__` và `__deepcopy__`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`@dataclass` loại bỏ boilerplate bằng cách tự sinh `__init__`, `__repr__`, và `__eq__` dựa trên các trường khai báo kiểu.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Cú pháp Type Hinting nào được giới thiệu từ **Python 3.10+** để biểu thị giá trị có thể là `str` hoặc `None`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`str | None`", "distractor_error_type": None},
                        {"key": "B", "text": "`str?`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "`str || None`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`Nullable<str>`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "PEP 604 (Python 3.10+) cho phép viết toán tử union `X | Y` gọn gàng thay cho `typing.Union[X, Y]` / `Optional[X]`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Toán tử `a + b` trên 2 đối tượng `Box` sẽ gọi phương thức Dunder nào?",
                    "code_snippet": "class Box:\n    def __init__(self, w): self.w = w\n    def __add__(self, other): return Box(self.w + other.w)\nprint((Box(3) + Box(4)).w)",
                    "options_json": [
                        {"key": "A", "text": "`__add__` và in ra `7`", "distractor_error_type": None},
                        {"key": "B", "text": "`__plus__` và in ra `7`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "`__sum__` và in ra `7`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Báo lỗi `TypeError` vì không cộng được 2 object", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Biểu thức `Box(3) + Box(4)` gọi `Box(3).__add__(Box(4))` trả về `Box(7)` có `.w == 7`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn định nghĩa `@dataclass` dưới đây văng `ValueError: mutable default <class 'list'> for field items is not allowed`. Sửa thế nào?",
                    "code_snippet": "@dataclass\nclass Order:\n    code: str\n    items: list[str] = []",
                    "options_json": [
                        {"key": "A", "text": "Thay `= []` bằng `= field(default_factory=list)`", "distractor_error_type": None},
                        {"key": "B", "text": "Bỏ chú thích kiểu `: list[str]` vì dataclass chỉ cấm mutable với field có type hint", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Thêm `frozen=True` vào `@dataclass` để ngăn người dùng sửa danh sách `items`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Đổi giá trị mặc định thành `= list()` thay vì `= []` để mỗi object có list riêng", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trong `@dataclass`, giá trị mặc định dạng mutable (`list`, `dict`, `set`) phải khai báo qua `field(default_factory=list)`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Lớp `@dataclass(frozen=True)` được dùng cho `Point(x, y)`. Khi chạy `p.x = 10` bị `FrozenInstanceError`. Vì sao?",
                    "code_snippet": "@dataclass(frozen=True)\nclass Point:\n    x: int\n    y: int\np = Point(1, 2)\np.x = 10",
                    "options_json": [
                        {"key": "A", "text": "`frozen=True` làm đối tượng bất biến, không cho phép gán lại thuộc tính sau khi khởi tạo", "distractor_error_type": None},
                        {"key": "B", "text": "`Point` thiếu `__init__` tường minh nên bị khóa thuộc tính", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phải dùng `setattr(p, 'x', 10)` thay vì gán `p.x = 10`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Kiểu `int` là bất biến nên không thể gán đè lên field đã khai báo kiểu `int` trong dataclass", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`frozen=True` khóa mọi phép gán thuộc tính để đảm bảo tính bất biến và giúp instance trở nên hashable (dùng được làm key trong dict/set).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên phương thức Dunder vào chỗ `___` để `len(playlist)` trả về số bài hát trong `self.songs`:",
                    "code_snippet": "class Playlist:\n    def __init__(self, songs): self.songs = songs\n    def ___(self) -> int:\n        return len(self.songs)",
                    "options_json": None,
                    "correct_answer": "__len__",
                    "explanation_md": "Hàm tích hợp `len(obj)` gọi tới phương thức đặc biệt `obj.__len__()`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Sự khác biệt thiết kế giữa phương thức `__repr__` và `__str__` trong Python là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`__repr__` phục vụ lập trình viên (tường minh, debug); `__str__` phục vụ người dùng cuối (dễ đọc)", "distractor_error_type": None},
                        {"key": "B", "text": "`__repr__` chỉ được gọi trong REPL tương tác, còn `str(obj)` luôn báo lỗi nếu lớp chưa viết `__str__`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`__repr__` chỉ dùng để tạo chuỗi sao chép khởi tạo, còn `print(obj)` sẽ bỏ qua nó dù lớp chưa có `__str__`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`__repr__` bắt buộc phải trả về đối tượng `bytes` mã hóa UTF-8, còn `__str__` bắt buộc trả về `str`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Nếu lớp chỉ cài đặt `__repr__` mà không cài `__str__`, Python sẽ dùng `__repr__` làm phương án dự phòng cho cả `print()` và `str()`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Điều gì xảy ra lúc **chạy chương trình (runtime)** khi bạn gọi hàm có Type Hint `def add(a: int, b: int) -> int:` bằng đối số chuỗi `add('Py', '3')`?",
                    "code_snippet": "def add(a: int, b: int) -> int:\n    return a + b\nprint(add('Py', '3'))",
                    "options_json": [
                        {"key": "A", "text": "Python tự kiểm tra chữ ký hàm lúc gọi và ném `TypeError` ngay khi đối số không khớp kiểu `int`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Python tự động ép `'Py'` và `'3'` sang `int` rồi ném `ValueError` khi ép kiểu thất bại", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Chương trình vẫn chạy bình thường và in ra `'Py3'` vì Type Hint không bị cưỡng chế lúc runtime", "distractor_error_type": None},
                        {"key": "D", "text": "Trình thông dịch báo `SyntaxError` ở giai đoạn biên dịch bytecode do sai kiểu đã khai báo", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Type Hint trong Python chỉ phục vụ IDE, kiểm tra tĩnh (`mypy`/`pyright`) và thư viện đọc metadata như `Pydantic`/`FastAPI`; trình thông dịch không tự chặn sai kiểu lúc runtime.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dùng `@dataclass(order=True)` dưới đây in ra kết quả nào?",
                    "code_snippet": "from dataclasses import dataclass\n\n@dataclass(order=True)\nclass Job:\n    priority: int\n    name: str\n\njobs = [Job(2, 'B'), Job(1, 'C'), Job(1, 'A')]\nprint([j.name for j in sorted(jobs)])",
                    "options_json": [
                        {"key": "A", "text": "`['A', 'C', 'B']`", "distractor_error_type": None},
                        {"key": "B", "text": "`['C', 'A', 'B']`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`['B', 'C', 'A']`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Báo lỗi `TypeError` vì không so sánh được `Job`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`@dataclass(order=True)` tự sinh `__lt__`, `__le__`, `__gt__`, `__ge__` so sánh theo tuple các trường đúng thứ tự khai báo `(priority, name)`: `(1, 'A') < (1, 'C') < (2, 'B')`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Phương thức `__post_init__` trong `@dataclass` dưới đây khiến đoạn mã in ra gì?",
                    "code_snippet": "from dataclasses import dataclass\n\n@dataclass\nclass Account:\n    email: str\n    def __post_init__(self):\n        self.email = self.email.strip().lower()\n\na = Account('  AI@SmartLearn.VN ')\nprint(a.email)",
                    "options_json": [
                        {"key": "A", "text": "`ai@smartlearn.vn`", "distractor_error_type": None},
                        {"key": "B", "text": "`  AI@SmartLearn.VN `", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`None`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `AttributeError` vì chưa có `__init__`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`__init__` tự sinh của `@dataclass` sẽ tự động gọi `__post_init__(self)` ngay sau khi gán các trường, rất tiện để chuẩn hóa hoặc validate dữ liệu.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Định nghĩa `@dataclass` dưới đây báo `TypeError: non-default argument 'title' follows default argument`. Nguyên nhân và cách sửa là gì?",
                    "code_snippet": "from dataclasses import dataclass\n\n@dataclass\nclass Lesson:\n    minutes: int = 15\n    title: str",
                    "options_json": [
                        {"key": "A", "text": "Đưa `title: str` lên trước `minutes: int = 15` (hoặc bật `kw_only=True`)", "distractor_error_type": None},
                        {"key": "B", "text": "Thiếu `@property` phía trên `title: str` nên dataclass báo lỗi", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Trong Python 3, mọi field kiểu `int` luôn phải khai báo sau cùng dù có mặc định hay không", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Thiếu tham số `order=True` trong `@dataclass` nên Python không tự sắp xếp lại field", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Giống quy tắc tham số hàm trong `__init__`, mọi trường không có giá trị mặc định phải đứng trước các trường có giá trị mặc định (trừ khi bật `kw_only=True` ở Python 3.10+).",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền tên phương thức Dunder vào chỗ `___` để đối tượng `Shelf` hỗ trợ truy cập bằng chỉ số `shelf[0]`:",
                    "code_snippet": "class Shelf:\n    def __init__(self, books: list[str]):\n        self.books = books\n    def ___(self, index: int) -> str:\n        return self.books[index]",
                    "options_json": None,
                    "correct_answer": "__getitem__",
                    "explanation_md": "Toán tử truy cập chỉ số và cắt lát `obj[key]` trong Python gọi tới phương thức đặc biệt `obj.__getitem__(key)`.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 4.3: Lớp Vector2D với Dunder Methods (__add__, __eq__, __abs__, __repr__)",
                    "problem_md": """### Đề bài
Xây dựng lớp `Vector2D(x: float, y: float)` hỗ trợ đầy đủ Dunder Methods:
- `__add__(self, other)` → trả về `Vector2D(self.x + other.x, self.y + other.y)`
- `__sub__(self, other)` → trả về `Vector2D(self.x - other.x, self.y - other.y)`
- `__eq__(self, other)` → so sánh bằng theo `(x, y)`
- `__abs__(self)` → độ dài Euclid `round((x**2 + y**2) ** 0.5, 4)`
- `__repr__(self)` → `f"Vector2D({self.x:g}, {self.y:g})"`""",
                    "starter_code": """class Vector2D:
    def __init__(self, x: float, y: float):
        pass
""",
                    "solution_code": """class Vector2D:
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y)

    def __add__(self, other: "Vector2D") -> "Vector2D":
        if not isinstance(other, Vector2D):
            return NotImplemented
        return Vector2D(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vector2D") -> "Vector2D":
        if not isinstance(other, Vector2D):
            return NotImplemented
        return Vector2D(self.x - other.x, self.y - other.y)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector2D):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __abs__(self) -> float:
        return round((self.x ** 2 + self.y ** 2) ** 0.5, 4)

    def __repr__(self) -> str:
        return f"Vector2D({self.x:g}, {self.y:g})"
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Cài đặt lần lượt 5 phương thức `__add__`, `__sub__`, `__eq__`, `__abs__`, `__repr__`.",
                    "hint_level_2": "Định dạng `{self.x:g}` tự động hiển thị `3` thay vì `3.0` và giữ nguyên `3.5`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "v1=Vector2D(3, 4)\nv2=Vector2D(1, 2)\nprint(v1 + v2, v1 - v2, abs(v1))", "expected_output": "Vector2D(4, 6) Vector2D(2, 2) 5.0", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: cộng, trừ và độ dài vector"},
                        {"input_data": "print(Vector2D(1, 2) == Vector2D(1.0, 2.0))", "expected_output": "True", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: so sánh bằng"},
                        {"input_data": "print(abs(Vector2D(1, 1)))", "expected_output": "1.4142", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: căn bậc hai của 2 làm tròn 4 chữ số"},
                        {"input_data": "print(Vector2D(-2, 3.5), Vector2D(0, 0) == Vector2D(0, 1))", "expected_output": "Vector2D(-2, 3.5) False", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: số âm, số thập phân và so sánh khác nhau"},
                    ],
                },
                {
                    "title": "Bài tập 4.4: @dataclass cấu hình thí nghiệm AI an toàn",
                    "problem_md": """### Đề bài
Dùng `@dataclass` tạo lớp `ExperimentConfig`:
- Các trường:
  - `name: str`
  - `lr: float = 0.001`
  - `epochs: int = 10`
  - `metrics: list[str] = field(default_factory=list)`
- Thêm phương thức `add_metric(self, metric_name: str) -> None` thêm tên metric (chuẩn hóa `.strip().lower()`) nếu chưa tồn tại trong `self.metrics`.""",
                    "starter_code": """from dataclasses import dataclass, field

@dataclass
class ExperimentConfig:
    # Khai báo các trường và phương thức add_metric
    pass
""",
                    "solution_code": """from dataclasses import dataclass, field

@dataclass
class ExperimentConfig:
    name: str
    lr: float = 0.001
    epochs: int = 10
    metrics: list[str] = field(default_factory=list)

    def add_metric(self, metric_name: str) -> None:
        m = metric_name.strip().lower()
        if m and m not in self.metrics:
            self.metrics.append(m)
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Nhớ dùng `field(default_factory=list)` cho `metrics` để mỗi instance có danh sách riêng.",
                    "hint_level_2": "Trong `add_metric`, kiểm tra `if m and m not in self.metrics:` trước khi append.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "c1=ExperimentConfig('exp1')\nc2=ExperimentConfig('exp2')\nc1.add_metric('Accuracy')\nc1.add_metric('accuracy')\nprint(c1.metrics, c2.metrics)", "expected_output": "['accuracy'] []", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 2 config độc lập và không trùng metric"},
                        {"input_data": "print(ExperimentConfig('a', 0.01, 5) == ExperimentConfig('a', 0.01, 5))", "expected_output": "True", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: kiểm tra __eq__ tự sinh"},
                        {"input_data": "c=ExperimentConfig('x')\nc.add_metric('  F1 ')\nc.add_metric('  ')\nprint(c.metrics, c.lr, c.epochs)", "expected_output": "['f1'] 0.001 10", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: bỏ chuỗi rỗng và giữ mặc định"},
                        {"input_data": "c=ExperimentConfig('demo', lr=0.05, epochs=3)\nc.add_metric('auc')\nc.add_metric('f1')\nprint(c.metrics, c.lr, c.epochs)", "expected_output": "['auc', 'f1'] 0.05 3", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: giữ đúng thứ tự thêm nhiều metric"},
                    ],
                },
                {
                    "title": "Bài tập 4.3b: Dataclass bất biến CartItem (frozen=True) & tính tổng giỏ hàng",
                    "problem_md": """### Đề bài
Dùng `@dataclass(frozen=True)` định nghĩa lớp bất biến `CartItem`:
- Các trường: `sku: str`, `price: float`, `qty: int = 1`.
- Thêm phương thức `subtotal(self) -> float` trả về `round(self.price * self.qty, 2)`.
Sau đó viết hàm `cart_total(items: list[CartItem]) -> float` trả về tổng `subtotal()` của toàn bộ giỏ hàng (làm tròn 2 chữ số thập phân).""",
                    "starter_code": """from dataclasses import dataclass

@dataclass(frozen=True)
class CartItem:
    # Khai báo các trường sku, price, qty và phương thức subtotal()
    pass

def cart_total(items: list[CartItem]) -> float:
    pass
""",
                    "solution_code": """from dataclasses import dataclass

@dataclass(frozen=True)
class CartItem:
    sku: str
    price: float
    qty: int = 1

    def subtotal(self) -> float:
        return round(self.price * self.qty, 2)

def cart_total(items: list[CartItem]) -> float:
    return round(sum(item.subtotal() for item in items), 2)
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Giữ `@dataclass(frozen=True)` để đối tượng bất biến và dùng được trong `set`/`dict`.",
                    "hint_level_2": "Trong `cart_total`, dùng `round(sum(item.subtotal() for item in items), 2)`.",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "items=[CartItem('A', 12.5, 2), CartItem('B', 9.99)]\nprint(items[0].subtotal(), cart_total(items))", "expected_output": "25.0 34.99", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: tính subtotal và tổng giỏ hàng"},
                        {"input_data": "c=CartItem('X', 5.0)\ntry:\n    c.qty = 2\nexcept Exception as e:\n    print(type(e).__name__)", "expected_output": "FrozenInstanceError", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: xác minh frozen=True chặn gán lại"},
                        {"input_data": "print(cart_total([]))", "expected_output": "0", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: giỏ hàng rỗng"},
                        {"input_data": "s={CartItem('K', 1.5, 2), CartItem('K', 1.5, 2)}\nprint(len(s))", "expected_output": "1", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: frozen dataclass là hashable trong set"},
                    ],
                },
                {
                    "title": "Bài tập 4.4b: Lớp MiniDataset hỗ trợ Dunder (__len__, __getitem__, __contains__, __add__)",
                    "problem_md": """### Đề bài
Xây dựng lớp `MiniDataset(records: list[dict])` mô phỏng tập dữ liệu ML theo phong cách Pythonic `Dataset` với các Dunder Methods:
- `__init__(self, records: list[dict])`: lưu bản sao nông `list(records)` vào `self.records`.
- `__len__(self) -> int`: trả về số lượng bản ghi.
- `__getitem__(self, idx: int | slice)`: nếu `idx` là `slice`, trả về một `MiniDataset` mới chứa lát cắt đó; nếu là `int`, trả về đúng bản ghi `dict` tại chỉ số `idx`.
- `__contains__(self, record_id: object) -> bool`: trả về `True` nếu có bản ghi có `r.get("id") == record_id`.
- `__add__(self, other: "MiniDataset") -> "MiniDataset"`: trả về `MiniDataset` mới gộp `self.records + other.records` mà không làm thay đổi `self` hay `other`.""",
                    "starter_code": """class MiniDataset:
    def __init__(self, records: list[dict]):
        pass
""",
                    "solution_code": """class MiniDataset:
    def __init__(self, records: list[dict]):
        self.records = list(records)

    def __len__(self) -> int:
        return len(self.records)

    def __getitem__(self, idx: int | slice):
        if isinstance(idx, slice):
            return MiniDataset(self.records[idx])
        return self.records[idx]

    def __contains__(self, record_id: object) -> bool:
        return any(r.get("id") == record_id for r in self.records)

    def __add__(self, other: "MiniDataset") -> "MiniDataset":
        if not isinstance(other, MiniDataset):
            return NotImplemented
        return MiniDataset(self.records + other.records)
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Trong `__getitem__`, dùng `if isinstance(idx, slice): return MiniDataset(self.records[idx])`.",
                    "hint_level_2": "Trong `__contains__`, duyệt bằng `any(r.get('id') == record_id for r in self.records)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "ds=MiniDataset([{'id':1,'v':'a'},{'id':2,'v':'b'},{'id':3,'v':'c'}])\nsub=ds[1:]\nprint(len(ds), isinstance(sub, MiniDataset), len(sub), ds[0]['v'])", "expected_output": "3 True 2 a", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: len, indexing và slicing trả về MiniDataset"},
                        {"input_data": "ds=MiniDataset([{'id':10},{'id':20}])\nprint(10 in ds, 99 in ds)", "expected_output": "True False", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: toán tử in gọi __contains__"},
                        {"input_data": "d1=MiniDataset([{'id':1}])\nd2=MiniDataset([{'id':2},{'id':3}])\nd3=d1 + d2\nprint(len(d1), len(d2), len(d3), d3[2]['id'])", "expected_output": "1 2 3 3", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: cộng hai dataset không sửa bản gốc"},
                        {"input_data": "ds=MiniDataset([{'id':'u1'},{'id':'u2'}])\nprint(ds[-1]['id'], 'u2' in ds)", "expected_output": "u2 True", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: chỉ số âm và khóa id dạng chuỗi"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G4-T3: Regex, Logging, Testing & Memory (Shallow vs Deep Copy)
        # =====================================================================
        {
            "code": "G4-T3",
            "title": "Regular Expression, Logging, Testing (pytest/unittest) & Shallow vs Deep Copy",
            "description": "Bắt buộc: Trích xuất văn bản bằng re, ghi log chuyên nghiệp, viết test tự động với unittest/pytest và tránh bug tham chiếu bằng copy.deepcopy.",
            "order_index": 1,
            "is_optional": False,
            "prerequisites": ["PY-G3:G3-T5"],
            "lessons": [
                {
                    "title": "Bài 4.5: Regular Expression (re) & Logging chuyên nghiệp",
                    "order_index": 1,
                    "estimated_minutes": 32,
                    "content_md": """# Regular Expression (`re`) và Logging chuyên nghiệp

## 1. Giải thích bản chất
- **Regular Expression (Regex — module `re`):** Ngôn ngữ mô tả mẫu văn bản cực mạnh để trích xuất email, số điện thoại, mã đơn hàng, ngày tháng hoặc làm sạch dữ liệu NLP phức tạp. Luôn dùng **raw string `r"..."`** để dấu `\\` không bị hiểu nhầm thành ký tự thoát.
- **Logging (`import logging`):** Thay thế hoàn toàn `print()` trong môi trường sản xuất vì hỗ trợ **5 mức độ nghiêm trọng** (`DEBUG < INFO < WARNING < ERROR < CRITICAL`), tự gắn mốc thời gian và dễ đẩy ra file/hệ thống giám sát.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
import logging
import re

# 1. Regex trích xuất toàn bộ email và mã khóa học từ văn bản thô
text = "Liên hệ mentor@smartlearn.vn hoặc ai.team@company.org cho khóa PY-G4 và PY-G5."
emails = re.findall(r"[\\w.-]+@[\\w.-]+\\.[a-zA-Z]{2,}", text)
course_codes = re.findall(r"PY-G\\d+", text)
print("Emails:", emails)
print("Mã khóa học:", course_codes)

# 2. Logging chuẩn
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger("smartlearn")
logger.info("Đã trích xuất thành công %d email", len(emails))

# 3. Thay thế chuỗi với re.sub() & backreference (\\1) + Named Groups (?P<name>...)
masked = re.sub(r"\\b0\\d{6}(\\d{3})\\b", r"0******\\1", "Gọi 0912345678")
log_re = re.compile(r"^\\[(?P<level>INFO|ERROR)\\]\\s+(?P<msg>.+)$")
m = log_re.match("[ERROR] timeout")
print("Masked:", masked, "| Parsed:", m.group("level"), m.group("msg"))
```

**Output dự kiến:**
```text
Emails: ['mentor@smartlearn.vn', 'ai.team@company.org']
Mã khóa học: ['PY-G4', 'PY-G5']
[INFO] Đã trích xuất thành công 2 email
Masked: Gọi 0******678 | Parsed: ERROR timeout
```

## 3. Lỗi thường gặp (Pitfalls)
- **Dùng `re.match()` thay vì `re.search()`:** `re.match()` chỉ khớp ở **đầu chuỗi**, còn `re.search()` tìm ở bất kỳ vị trí nào trong chuỗi!
- **Quên tiền tố `r"..."`:** Viết `"\\d+"` thay vì `r"\\d+"` dễ sai với `\\b` (word boundary bị hiểu thành backspace!).
""",
                },
                {
                    "title": "Bài 4.6: Kiểm thử tự động (unittest / pytest) & Memory (Shallow vs Deep Copy)",
                    "order_index": 2,
                    "estimated_minutes": 35,
                    "content_md": """# Kiểm thử tự động (`unittest` / `pytest`) và Quản lý Bộ nhớ (Shallow vs Deep Copy)

## 1. Giải thích bản chất
- **Testing (`pytest` / `unittest`):** Viết code tự động kiểm chứng logic (happy path + edge cases + exception) theo mô hình **AAA (Arrange – Act – Assert)** để mỗi lần sửa code bạn biết chắc không làm hỏng tính năng cũ.
- **Shallow Copy (`copy.copy()` / `.copy()`):** Chỉ sao chép lớp vỏ ngoài; các đối tượng con lồng bên trong (list trong list, dict trong dict) **vẫn dùng chung vùng nhớ**!
- **Deep Copy (`copy.deepcopy()`):** Sao chép đệ quy **độc lập hoàn toàn** mọi tầng lồng nhau.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
import copy

# 1. So sánh Shallow Copy vs Deep Copy trên dữ liệu lồng nhau
original = {"model": "MLP", "layers": [64, 32]}
shallow = copy.copy(original)
deep = copy.deepcopy(original)

shallow["layers"].append(16)  # LÀM HỎNG LUÔN original["layers"]!
deep["layers"].append(999)    # KHÔNG ảnh hưởng original

print("Original:", original["layers"])
print("Deep copy:", deep["layers"])

# 2. Ví dụ viết test chuẩn pytest
def normalize_score(x: float) -> float:
    if not (0 <= x <= 10):
        raise ValueError("Out of range")
    return round(x / 10, 2)

# Trong file test_scoring.py:
def test_normalize_score():
    assert normalize_score(8.5) == 0.85
    assert normalize_score(0) == 0.0
```

**Output dự kiến:**
```text
Original: [64, 32, 16]
Deep copy: [64, 32, 999]
```

## 3. Bảng so sánh gán tham chiếu, Shallow Copy và Deep Copy

| Thao tác | Tạo đối tượng ngoài mới? | Tạo đối tượng con lồng nhau mới? | Rủi ro sửa chéo |
|---|---|---|---|
| `b = a` | Không | Không | Rất cao (cùng 1 object) |
| `b = a.copy()` (Shallow) | Có | **Không** | Cao nếu có list/dict lồng nhau |
| `b = copy.deepcopy(a)` | Có | **Có** | Không (độc lập tuyệt đối) |
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Sự khác biệt giữa `re.match(pattern, s)` và `re.search(pattern, s)` là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`re.match()` chỉ khớp từ đầu chuỗi, còn `re.search()` tìm khớp ở bất kỳ vị trí nào trong chuỗi", "distractor_error_type": None},
                        {"key": "B", "text": "`re.match()` trả về danh sách mọi kết quả khớp; `re.search()` chỉ trả về kết quả đầu tiên", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`re.search()` tự động bỏ qua phân biệt hoa/thường khi quét toàn bộ chuỗi", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`re.match()` chỉ dùng cho chuỗi đơn dòng, còn `re.search()` cho đa dòng", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`re.match` neo tại vị trí 0 của chuỗi; muốn tìm trong toàn chuỗi dùng `re.search` hoặc `re.findall`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra gì?",
                    "code_snippet": "import copy\na = [[1, 2], [3, 4]]\nb = copy.copy(a)\nb[0].append(99)\nprint(a[0])",
                    "options_json": [
                        {"key": "A", "text": "`[1, 2, 99]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[1, 2]`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`[99]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`copy.copy()` chỉ tạo shallow copy nên `b[0]` và `a[0]` vẫn trỏ chung 1 list con! Muốn tách rời phải dùng `copy.deepcopy(a)`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Thứ tự 5 cấp độ log tiêu chuẩn từ thấp đến cao trong module `logging` của Python là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`DEBUG < INFO < WARNING < ERROR < CRITICAL`", "distractor_error_type": None},
                        {"key": "B", "text": "`INFO < DEBUG < WARNING < ERROR < CRITICAL`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`TRACE < DEBUG < INFO < WARNING < ERROR < CRITICAL`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`WARNING < INFO < DEBUG < ERROR < CRITICAL`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Mức số tương ứng trong `logging`: DEBUG(10) < INFO(20) < WARNING(30) < ERROR(40) < CRITICAL(50).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm `clone_config` muốn trả về bản sao cấu hình độc lập, nhưng khi sửa `c2['params']['lr'] = 0.5` lại làm đổi luôn `c1`. Sửa thế nào?",
                    "code_snippet": "def clone_config(cfg: dict) -> dict:\n    return cfg.copy()",
                    "options_json": [
                        {"key": "A", "text": "Dùng `copy.deepcopy(cfg)` thay cho `cfg.copy()`", "distractor_error_type": None},
                        {"key": "B", "text": "Dùng `dict(cfg)` thay cho `cfg.copy()` để tạo một dictionary hoàn toàn độc lập ở mọi cấp", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Dùng cú pháp giải nén `{**cfg}` để sao chép đệ quy các dictionary lồng bên trong", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Duyệt từng key rồi gán `new[k] = v` vào một dict rỗng để ngắt tham chiếu tới dict con", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Cả `cfg.copy()`, `dict(cfg)` và `{**cfg}` đều chỉ là **shallow copy**. Chỉ `copy.deepcopy(cfg)` mới sao chép độc lập dict lồng nhau.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn Regex muốn tìm số điện thoại nằm **giữa** câu bằng `re.match`, nhưng luôn trả về `None`. Vì sao?",
                    "code_snippet": "import re\nm = re.match(r'\\d{10}', 'SĐT của tôi là 0912345678')",
                    "options_json": [
                        {"key": "A", "text": "`re.match` chỉ khớp từ đầu chuỗi; phải thay bằng `re.search` (hoặc `re.findall`)", "distractor_error_type": None},
                        {"key": "B", "text": "Quantifier `{10}` không áp dụng được cho `\\d`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Không nên dùng raw string `r'...'` khi truyền mẫu vào `re.match`, phải dùng chuỗi thường", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`\\d` chỉ khớp chữ số `1–9`, bỏ sót số `0` ở đầu", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Vì chuỗi bắt đầu bằng `'SĐT...'` chứ không phải chữ số, `re.match` trả `None`. Đổi thành `re.search` sẽ khớp `'0912345678'`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền hàm chuẩn trong module `re` vào chỗ `___` để trả về **danh sách tất cả** các số nguyên dương tìm thấy trong `text`:",
                    "code_snippet": "import re\nnumbers = re.___(r'\\d+', text)",
                    "options_json": None,
                    "correct_answer": "findall",
                    "explanation_md": "`re.findall(pattern, text)` trả về `list[str]` chứa mọi chuỗi con khớp mẫu.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong kiểm thử đơn vị (`pytest` / `unittest`), mô hình **AAA** đại diện cho 3 bước nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Analyze (phân tích yêu cầu) – Apply (triển khai hàm) – Archive (lưu trữ mã nguồn sau kiểm thử)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Arrange (chuẩn bị dữ liệu) – Act (gọi hàm cần kiểm thử) – Assert (đối chiếu kết quả)", "distractor_error_type": None},
                        {"key": "C", "text": "Allocate (cấp phát bộ nhớ) – Access (truy cập tài nguyên) – Abort (dừng test ngay khi hoàn tất)", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Attach (gắn debugger vào hàm) – Assert (so sánh đầu ra) – Audit (xuất báo cáo độ phủ kiểm thử)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Mô hình AAA (Arrange – Act – Assert) giúp mỗi test case có cấu trúc rõ ràng: thiết lập đầu vào, thực thi hành vi cần test và kiểm chứng kết quả mong đợi.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Vì sao luôn khuyến nghị dùng **raw string** `r\"...\"` khi viết mẫu Regex trong Python?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Để Python biên dịch trước mẫu Regex vào bộ nhớ đệm giống `re.compile()`, giúp tìm kiếm nhanh hơn trong vòng lặp lớn", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Để giữ nguyên ký tự `\\` truyền thẳng cho engine Regex, tránh Python diễn giải nhầm ký tự thoát như `\\b`, `\\n`", "distractor_error_type": None},
                        {"key": "C", "text": "Vì trong Python 3, truyền chuỗi không có tiền tố `r` vào `re.findall` hoặc `re.match` sẽ lập tức báo lỗi `SyntaxError`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Để engine Regex tự động bật chế độ đa dòng và không phân biệt hoa/thường thay cho cờ `re.IGNORECASE` và `re.MULTILINE`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Trong chuỗi thường, `\"\\b\"` là ký tự Backspace (ASCII 8), còn trong raw string `r\"\\b\"` là 2 ký tự `\\` và `b` đại diện cho ranh giới từ (word boundary) của Regex.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi mẫu Regex chứa 2 nhóm bắt `(group)`, đoạn mã `re.findall` dưới đây in ra kết quả nào?",
                    "code_snippet": "import re\ns = 'ID: PY-10, AI-25'\nprint(re.findall(r'([A-Z]+)-(\\d+)', s))",
                    "options_json": [
                        {"key": "A", "text": "`['PY-10', 'AI-25']`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[('PY', '10'), ('AI', '25')]`", "distractor_error_type": None},
                        {"key": "C", "text": "`['PY', '10', 'AI', '25']`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`[('PY', 10), ('AI', 25)]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Khi pattern có từ 2 capturing groups `(...)` trở lên, `re.findall` trả về danh sách các tuple chuỗi tương ứng với từng nhóm: `[('PY', '10'), ('AI', '25')]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dùng `copy.deepcopy` dưới đây in ra kết quả nào?",
                    "code_snippet": "import copy\ncfg = {'layers': [64, 32]}\ncopy_cfg = copy.deepcopy(cfg)\ncopy_cfg['layers'].append(16)\nprint(cfg['layers'], copy_cfg['layers'])",
                    "options_json": [
                        {"key": "A", "text": "`[64, 32] [64, 32, 16]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[64, 32, 16] [64, 32, 16]`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`[64, 32] [16]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`copy.deepcopy` sao chép đệ quy cả list `[64, 32]` bên trong nên thay đổi `copy_cfg['layers']` hoàn toàn không tác động tới `cfg['layers']`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm test dưới đây muốn kiểm tra `divide(10, 0)` có ném `ZeroDivisionError` không, nhưng khi chạy `pytest` lại bị fail vì ngoại lệ không được bắt. Cần sửa thế nào?",
                    "code_snippet": "import pytest\n\ndef test_divide_zero():\n    assert divide(10, 0) == ZeroDivisionError",
                    "options_json": [
                        {"key": "A", "text": "Dùng context manager `with pytest.raises(ZeroDivisionError): divide(10, 0)`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `==` thành `is` để so sánh trực tiếp đối tượng ngoại lệ", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Đổi `ZeroDivisionError` thành chuỗi `'ZeroDivisionError'` để so sánh", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Dùng `return pytest.raises(ZeroDivisionError)` thay cho `assert`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khi `divide(10, 0)` ném ngoại lệ trước khi toán tử `==` kịp chạy, test sẽ lỗi ngay. Phải dùng `with pytest.raises(ZeroDivisionError):` (hoặc `self.assertRaises` trong `unittest`).",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền tên hàm trong module `re` vào chỗ `___` để thay thế mọi chữ số trong `text` bằng ký tự `'*'`:",
                    "code_snippet": "import re\nmasked = re.___(r'\\d', '*', text)",
                    "options_json": None,
                    "correct_answer": "sub",
                    "explanation_md": "`re.sub(pattern, repl, string)` tìm mọi đoạn khớp `pattern` và thay thế bằng `repl`.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 4.5: Trích xuất Email & Mã đơn hàng bằng Regular Expression",
                    "problem_md": """### Đề bài
Viết hàm `extract_orders_and_emails(text: str) -> dict[str, list[str]]` dùng module `re`:
- Trích xuất tất cả **mã đơn hàng** có định dạng `ORD-XXXX` (đúng 4 chữ số sau `ORD-`).
- Trích xuất tất cả **email** hợp lệ cơ bản theo mẫu `[\\w.-]+@[\\w.-]+\\.[a-zA-Z]{2,}` (đưa về chữ thường).
- Trả về `{"orders": [...], "emails": [...]}` giữ đúng thứ tự xuất hiện (loại bỏ trùng lặp nếu có).""",
                    "starter_code": """import re

def extract_orders_and_emails(text: str) -> dict[str, list[str]]:
    # Dùng re.findall trích xuất orders và emails không trùng lặp
    pass
""",
                    "solution_code": """import re

def extract_orders_and_emails(text: str) -> dict[str, list[str]]:
    raw_orders = re.findall(r"\\bORD-\\d{4}\\b", text)
    raw_emails = [e.lower() for e in re.findall(r"[\\w.-]+@[\\w.-]+\\.[a-zA-Z]{2,}", text)]
    orders = list(dict.fromkeys(raw_orders))
    emails = list(dict.fromkeys(raw_emails))
    return {"orders": orders, "emails": emails}
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng `r\"\\bORD-\\d{4}\\b\"` để tránh khớp nhầm `ORD-12345` (5 chữ số).",
                    "hint_level_2": "`list(dict.fromkeys(seq))` là mẹo Pythonic loại trùng mà vẫn giữ đúng thứ tự xuất hiện.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "s='Đơn ORD-1024 của User@Shop.VN và ORD-2048 gửi tới user@shop.vn'\nprint(extract_orders_and_emails(s))", "expected_output": "{'orders': ['ORD-1024', 'ORD-2048'], 'emails': ['user@shop.vn']}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: trích xuất và khử trùng email"},
                        {"input_data": "print(extract_orders_and_emails('Không có mã nào, chỉ có ORD-12345'))", "expected_output": "{'orders': [], 'emails': []}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: từ chối mã 5 chữ số"},
                        {"input_data": "s='ORD-0001 ORD-0001 a.b@ai.edu.vn'\nprint(extract_orders_and_emails(s))", "expected_output": "{'orders': ['ORD-0001'], 'emails': ['a.b@ai.edu.vn']}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: trùng mã đơn và email có dấu chấm"},
                        {"input_data": "s='Liên hệ SUPPORT@TECH.IO và admin-1@tech.io cho ORD-9999'\nprint(extract_orders_and_emails(s))", "expected_output": "{'orders': ['ORD-9999'], 'emails': ['support@tech.io', 'admin-1@tech.io']}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: chuẩn hóa email hoa và giữ thứ tự"},
                    ],
                },
                {
                    "title": "Bài tập 4.6: Cập nhật cấu hình lồng nhau an toàn (Deep Copy Immutability)",
                    "problem_md": """### Đề bài
Viết hàm `with_updated_hyperparams(base_cfg: dict, **updates) -> dict` tạo ra **bản sao độc lập hoàn toàn** của `base_cfg` (dùng `copy.deepcopy`), cập nhật các khóa truyền qua `**updates` vào trong nhánh `cfg["hyperparams"]` rồi trả về cấu hình mới.
- **Yêu cầu cốt lõi:** Tuyệt đối **không làm thay đổi** `base_cfg` ban đầu kể cả ở tầng lồng nhau `base_cfg["hyperparams"]`.""",
                    "starter_code": """import copy

def with_updated_hyperparams(base_cfg: dict, **updates) -> dict:
    # Tạo deep copy, cập nhật nhánh 'hyperparams' và trả về dict mới
    pass
""",
                    "solution_code": """import copy

def with_updated_hyperparams(base_cfg: dict, **updates) -> dict:
    cloned = copy.deepcopy(base_cfg)
    cloned.setdefault("hyperparams", {}).update(updates)
    return cloned
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng `cloned = copy.deepcopy(base_cfg)` ngay dòng đầu tiên.",
                    "hint_level_2": "Gọi `cloned.setdefault('hyperparams', {}).update(updates)` để xử lý cả trường hợp chưa có khóa `'hyperparams'`.",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "base={'model':'CNN','hyperparams':{'lr':0.01,'epochs':10}}\nnew=with_updated_hyperparams(base, lr=0.001, batch=32)\nprint(base['hyperparams']['lr'], new['hyperparams']['lr'], new['hyperparams']['batch'])", "expected_output": "0.01 0.001 32", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: base không bị ảnh hưởng"},
                        {"input_data": "base={'model':'RNN'}\nnew=with_updated_hyperparams(base, epochs=5)\nprint('hyperparams' in base, new['hyperparams'])", "expected_output": "False {'epochs': 5}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chưa có khóa hyperparams sẵn"},
                        {"input_data": "base={'hyperparams':{'layers':[32]}}\nnew=with_updated_hyperparams(base, lr=0.1)\nnew['hyperparams']['layers'].append(64)\nprint(base['hyperparams']['layers'], new['hyperparams']['layers'])", "expected_output": "[32] [32, 64]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: list lồng sâu tầng 3 vẫn độc lập"},
                        {"input_data": "base={'model':'MLP','hyperparams':{'lr':0.01}}\nnew=with_updated_hyperparams(base)\nprint(base == new, base is not new)", "expected_output": "True True", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: không truyền updates vẫn trả về bản sao mới"},
                    ],
                },
                {
                    "title": "Bài tập 4.5b: Ẩn số điện thoại nhạy cảm & chuẩn hóa khoảng trắng với re.sub",
                    "problem_md": """### Đề bài
Viết hàm `mask_sensitive_text(text: str) -> str` sử dụng module `re`:
- Mọi số điện thoại gồm đúng 10 chữ số bắt đầu bằng `0` (dạng `\\b0\\d{9}\\b`) phải được che phần giữa thành `0******` + 3 chữ số cuối (ví dụ `0912345678` -> `0******678`).
- Gộp mọi chuỗi khoảng trắng liên tiếp (`\\s+`) thành một dấu cách duy nhất và loại bỏ khoảng trắng đầu/cuối chuỗi.""",
                    "starter_code": """import re

def mask_sensitive_text(text: str) -> str:
    # Che SĐT 10 chữ số bắt đầu bằng 0 và chuẩn hóa khoảng trắng
    pass
""",
                    "solution_code": """import re

def mask_sensitive_text(text: str) -> str:
    masked = re.sub(r"\\b0\\d{6}(\\d{3})\\b", r"0******\\1", text)
    return re.sub(r"\\s+", " ", masked).strip()
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng nhóm bắt `(\\d{3})` cho 3 chữ số cuối của số điện thoại và tham chiếu lại bằng `\\1` trong `re.sub`.",
                    "hint_level_2": "Sau khi che SĐT, gọi `re.sub(r'\\s+', ' ', masked).strip()` để chuẩn hóa khoảng trắng.",
                    "primary_error_type": "syntax",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(mask_sensitive_text('  Gọi   0912345678  ngay! '))", "expected_output": "Gọi 0******678 ngay!", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: che 1 SĐT và gộp khoảng trắng"},
                        {"input_data": "print(mask_sensitive_text('SĐT1: 0987654321\\nSĐT2: 0345678901'))", "expected_output": "SĐT1: 0******321 SĐT2: 0******901", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: nhiều SĐT kèm ký tự xuống dòng"},
                        {"input_data": "print(mask_sensitive_text('Mã 01234567890 và 1234567890 giữ nguyên'))", "expected_output": "Mã 01234567890 và 1234567890 giữ nguyên", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: không che nhầm số 11 chữ số hoặc không bắt đầu bằng 0"},
                        {"input_data": "print(mask_sensitive_text('   '))", "expected_output": "", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: chuỗi chỉ toàn khoảng trắng"},
                    ],
                },
                {
                    "title": "Bài tập 4.6b: Phân tích Log hệ thống bằng Regex Named Groups (?P<...>)",
                    "problem_md": """### Đề bài
Viết hàm `parse_log_lines(lines: list[str]) -> dict` dùng `re.match` với Named Groups để phân tích các dòng log có định dạng chuẩn:
`[LEVEL] service_name: message`
Trong đó:
- `LEVEL` thuộc một trong 5 cấp chuẩn: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
- `service_name` gồm chữ, số, `_` hoặc `-`.
- Bỏ qua các dòng rỗng hoặc không khớp định dạng.
- Trả về dictionary:
  - `"counts"`: dict đếm số lượng từng `LEVEL` đã xuất hiện (chỉ gồm các level có mặt).
  - `"errors"`: danh sách `{"service": ..., "message": ...}` cho các dòng có level là `ERROR` hoặc `CRITICAL` theo đúng thứ tự xuất hiện.""",
                    "starter_code": """import re

def parse_log_lines(lines: list[str]) -> dict:
    # Dùng named groups (?P<level>...), (?P<service>...), (?P<message>...)
    pass
""",
                    "solution_code": """import re

LOG_PATTERN = re.compile(
    r"^\\[(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\\]\\s+(?P<service>[a-zA-Z0-9_-]+):\\s+(?P<message>.+)$"
)

def parse_log_lines(lines: list[str]) -> dict:
    counts: dict[str, int] = {}
    errors: list[dict[str, str]] = []
    for raw in lines:
        m = LOG_PATTERN.match(raw.strip())
        if not m:
            continue
        level = m.group("level")
        service = m.group("service")
        message = m.group("message").strip()
        counts[level] = counts.get(level, 0) + 1
        if level in {"ERROR", "CRITICAL"}:
            errors.append({"service": service, "message": message})
    return {"counts": counts, "errors": errors}
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Biên dịch mẫu bằng `re.compile(r'^\\[(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\\]\\s+(?P<service>[a-zA-Z0-9_-]+):\\s+(?P<message>.+)$')`.",
                    "hint_level_2": "Truy xuất nhóm bằng `m.group('level')`, `m.group('service')`, `m.group('message')` và gom các mức `ERROR`/`CRITICAL` vào `errors`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "logs=['[INFO] auth: login ok', '[ERROR] db-1: timeout', 'invalid line']\nprint(parse_log_lines(logs))", "expected_output": "{'counts': {'INFO': 1, 'ERROR': 1}, 'errors': [{'service': 'db-1', 'message': 'timeout'}]}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đếm level, gom lỗi và bỏ qua dòng sai định dạng"},
                        {"input_data": "logs=['[CRITICAL] worker_a: OOM', '[WARNING] cache: miss', '[ERROR] api: 500']\nprint(parse_log_lines(logs))", "expected_output": "{'counts': {'CRITICAL': 1, 'WARNING': 1, 'ERROR': 1}, 'errors': [{'service': 'worker_a', 'message': 'OOM'}, {'service': 'api', 'message': '500'}]}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: gom cả CRITICAL và ERROR đúng thứ tự"},
                        {"input_data": "print(parse_log_lines(['', '[TRACE] svc: unknown level']))", "expected_output": "{'counts': {}, 'errors': []}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: bỏ qua dòng rỗng và level ngoài chuẩn"},
                        {"input_data": "logs=['  [DEBUG] ml: epoch 1: loss=0.2  ', '[INFO] ml: done']\nprint(parse_log_lines(logs))", "expected_output": "{'counts': {'DEBUG': 1, 'INFO': 1}, 'errors': []}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: thông điệp chứa thêm dấu hai chấm"},
                    ],
                },
                {
                    "title": "Bài tập 4.8 (Dự án G4): Pipeline kiểm thử tự động & Đánh giá kết quả nhiều Test",
                    "problem_md": """### Đề bài
Xây dựng bộ chạy kiểm thử thu nhỏ (Mini Test Runner) bằng hàm `run_test_suite(func, cases: list[tuple]) -> dict`:
- Mỗi phần tử trong `cases` là một tuple `(args_tuple, expected_value)`.
- Gọi `func(*args_tuple)` trong `try / except Exception as exc:` để không làm sập toàn bộ suite khi 1 case lỗi.
- Trả về dictionary gồm 3 khóa:
  - `"passed"`: số case trả đúng `expected_value`
  - `"failed"`: số case sai kết quả hoặc văng exception
  - `"errors"`: danh sách tên loại ngoại lệ (`type(exc).__name__`) của những case bị văng lỗi.

### Ràng buộc dữ liệu
- `cases` là danh sách (có thể rỗng) các cặp `(args_tuple, expected_value)`.

### Ví dụ
- `run_test_suite(lambda a, b: a / b, [((10, 2), 5.0), ((5, 0), 0)])` → `{'passed': 1, 'failed': 1, 'errors': ['ZeroDivisionError']}`""",
                    "starter_code": """def run_test_suite(func, cases: list[tuple]) -> dict:
    # Chạy từng case, bắt ngoại lệ và tổng hợp passed, failed, errors
    pass
""",
                    "solution_code": """def run_test_suite(func, cases: list[tuple]) -> dict:
    passed = 0
    failed = 0
    errors: list[str] = []
    for args, expected in cases:
        try:
            actual = func(*args)
        except Exception as exc:
            failed += 1
            errors.append(type(exc).__name__)
        else:
            if actual == expected:
                passed += 1
            else:
                failed += 1
    return {"passed": passed, "failed": failed, "errors": errors}
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Giải nén đối số khi gọi hàm bằng `func(*args)` bên trong `try:`.",
                    "hint_level_2": "Nếu có ngoại lệ, tăng `failed += 1` và thêm `type(exc).__name__` vào `errors`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "div=lambda a,b: a/b\nprint(run_test_suite(div, [((10,2),5.0), ((9,3),4.0), ((5,0),0)]))", "expected_output": "{'passed': 1, 'failed': 2, 'errors': ['ZeroDivisionError']}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 1 pass, 1 sai logic, 1 exception"},
                        {"input_data": "add=lambda a,b: a+b\nprint(run_test_suite(add, [((1,2),3), ((5,5),10)]))", "expected_output": "{'passed': 2, 'failed': 0, 'errors': []}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: pass 100%"},
                        {"input_data": "print(run_test_suite(int, [(('12',),12), (('abc',),0)]))", "expected_output": "{'passed': 1, 'failed': 1, 'errors': ['ValueError']}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: hàm 1 tham số và ValueError"},
                        {"input_data": "print(run_test_suite(len, [(([1,2],),2), ((None,),0)]))", "expected_output": "{'passed': 1, 'failed': 1, 'errors': ['TypeError']}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: bắt TypeError khi gọi len(None)"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G4-T4: Multithreading, Multiprocessing & Async/Await
        # =====================================================================
        {
            "code": "G4-T4",
            "title": "Concurrency: Multithreading, Multiprocessing & Async/Await",
            "description": "Mở rộng (Có thể học sau): Hiểu GIL, chọn đúng Thread vs Process vs AsyncIO theo I/O-bound / CPU-bound và lập trình bất đồng bộ async/await. Tách nhánh song song để không chặn đường sang Data Science/ML.",
            "order_index": 5,
            "is_optional": True,
            "prerequisites": ["G4-T3"],
            "lessons": [
                {
                    "title": "Bài 4.7: GIL, Multithreading (I/O-bound) vs Multiprocessing (CPU-bound)",
                    "order_index": 1,
                    "estimated_minutes": 35,
                    "content_md": """# Multithreading vs Multiprocessing & Bản chất của GIL

## 1. Giải thích bản chất
- **GIL (Global Interpreter Lock):** Trong CPython chuẩn, tại một thời điểm chỉ có **1 luồng (thread)** thực thi bytecode Python trên 1 tiến trình (process).
- **Quy tắc chọn công cụ đồng thời chuẩn kỹ sư:**

| Loại tác vụ | Đặc điểm | Công cụ tối ưu | Ví dụ thực tế |
|---|---|---|---|
| **I/O-bound** (chờ mạng/đĩa) | CPU rảnh khi chờ response | **`asyncio`** hoặc **`ThreadPoolExecutor`** | Gọi 100 API LLM, crawl web, truy vấn DB |
| **CPU-bound** (tính toán nặng) | CPU chạy 100% liên tục | **`ProcessPoolExecutor`** (nhiều tiến trình vượt qua GIL) | Xử lý ảnh, nén video, huấn luyện mô hình |

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
from concurrent.futures import ThreadPoolExecutor

def fetch_price(symbol: str) -> tuple[str, int]:
    # Giả lập tác vụ I/O tra cứu dữ liệu
    return symbol, len(symbol) * 100

symbols = ["BTC", "ETH", "SOL", "ADA"]
with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(fetch_price, symbols))

print("Kết quả chạy đồng thời:", results)
```

**Output dự kiến:**
```text
Kết quả chạy đồng thời: [('BTC', 300), ('ETH', 300), ('SOL', 300), ('ADA', 300)]
```

## 3. Ví dụ chạy từng bước: So sánh thời gian I/O tuần tự vs `ThreadPoolExecutor`

```python
import time
from concurrent.futures import ThreadPoolExecutor

def simulate_io(task_id: int) -> str:
    time.sleep(0.05)  # Giả lập chờ API 50ms (trong thời gian chờ, Python nhả GIL!)
    return f"task-{task_id}-ok"

task_ids = [1, 2, 3, 4]

t0 = time.perf_counter()
seq_results = [simulate_io(i) for i in task_ids]
seq_ms = (time.perf_counter() - t0) * 1000

t1 = time.perf_counter()
with ThreadPoolExecutor(max_workers=4) as executor:
    par_results = list(executor.map(simulate_io, task_ids))
par_ms = (time.perf_counter() - t1) * 1000

print("Kết quả giống nhau:", seq_results == par_results)
print(f"Tuần tự: ~{seq_ms:.0f} ms | 4 threads: ~{par_ms:.0f} ms")
```

**Output dự kiến (số ms có thể lệch nhẹ theo máy):**
```text
Kết quả giống nhau: True
Tuần tự: ~200 ms | 4 threads: ~55 ms
```

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Dùng `Multithreading` cho tác vụ tính toán CPU nặng bằng Python thuần:** Không nhanh hơn (thậm chí chậm hơn do chi phí chuyển ngữ cảnh vì GIL). Hãy dùng `ProcessPoolExecutor` hoặc NumPy/C-extension (nhả GIL).
- **Quên bảo vệ điểm vào `if __name__ == "__main__":` trên Windows khi dùng `multiprocessing`:** Gây vòng lặp sinh tiến trình vô hạn (`RuntimeError`)!
- **Dùng `executor.map` nhưng không bọc `list(...)` hoặc bỏ qua lỗi từng tác vụ:** `map()` trả về iterator *lazy* — lỗi bên trong chỉ nổ ra khi bạn duyệt tới phần tử đó. Với tác vụ cần xử lý lỗi riêng lẻ, dùng `executor.submit()` kết hợp `as_completed()` và `try/except future.result()`.
- **Ghi đè chung 1 biến/list từ nhiều thread mà không dùng `threading.Lock()`:** Có thể sinh lỗi *race condition* khó tái hiện (dữ liệu bị mất hoặc sai ngẫu nhiên).
""",
                },
                {
                    "title": "Bài 4.8: Lập trình Bất đồng bộ (async / await, asyncio.gather)",
                    "order_index": 2,
                    "estimated_minutes": 35,
                    "content_md": """# Lập trình Bất đồng bộ (`async` / `await` & `asyncio`)

## 1. Giải thích bản chất
- Thay vì tạo hàng nghìn Thread tốn RAM, **`asyncio`** chạy trên **1 vòng lặp sự kiện duy nhất (Event Loop)**: khi tác vụ A gặp `await` (đang chờ API/DB trả lời), nó **chủ động nhường quyền kiểm soát** để Event Loop chạy ngay tác vụ B, C, D...
- **Ví dụ thực tế:** Gọi 5 API LLM, mỗi API mất 2 giây:
  - Chạy tuần tự: `5 × 2 = 10 giây`.
  - Chạy đồng thời bằng `asyncio.gather(...)`: chỉ mất **~2 giây**!

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
import asyncio

async def call_llm_api(prompt_id: int, delay: float) -> str:
    await asyncio.sleep(delay)  # Nhường Event Loop (KHÔNG dùng time.sleep!)
    return f"Response#{prompt_id}"

async def main() -> None:
    # Chạy 3 coroutine đồng thời và thu kết quả theo đúng thứ tự đầu vào
    results = await asyncio.gather(
        call_llm_api(1, 0.05),
        call_llm_api(2, 0.02),
        call_llm_api(3, 0.01),
    )
    print("Tất cả kết quả:", results)

asyncio.run(main())
```

**Output dự kiến:**
```text
Tất cả kết quả: ['Response#1', 'Response#2', 'Response#3']
```

## 3. Ví dụ chạy từng bước: So sánh `gather(..., return_exceptions=True)` và thứ tự hoàn thành

```python
import asyncio

async def fetch_item(name: str, delay: float, should_fail: bool = False) -> str:
    print(f"Bắt đầu {name}")
    await asyncio.sleep(delay)
    if should_fail:
        raise RuntimeError(f"Lỗi tại {name}")
    print(f"Xong {name}")
    return f"OK:{name}"

async def main() -> None:
    # return_exceptions=True giúp 1 tác vụ lỗi không làm sập toàn bộ batch!
    results = await asyncio.gather(
        fetch_item("A", 0.04),
        fetch_item("B", 0.01),
        fetch_item("C", 0.02, should_fail=True),
        return_exceptions=True,
    )
    print("Kết quả theo đúng thứ tự đầu vào:")
    for item in results:
        print(" ", repr(item))

asyncio.run(main())
```

**Output dự kiến:**
```text
Bắt đầu A
Bắt đầu B
Bắt đầu C
Xong B
Xong A
Kết quả theo đúng thứ tự đầu vào:
  'OK:A'
  'OK:B'
  RuntimeError('Lỗi tại C')
```

> **Chú ý:** `B` xong trước `A` vì ngủ ít hơn, nhưng `results` vẫn giữ đúng thứ tự `[A, B, C]` theo lời gọi `gather(...)`!

## 4. Kiểm soát tải (`asyncio.Semaphore`) & Giới hạn thời gian (`asyncio.wait_for`)
- **`asyncio.Semaphore(k)`:** Giới hạn tối đa `k` coroutine cùng truy cập tài nguyên (ví dụ gọi API không vượt rate-limit HTTP 429):
```python
sem = asyncio.Semaphore(2)
async def guarded_job(coro):
    async with sem:
        return await coro
```
- **`asyncio.wait_for(coro, timeout=...)`:** Tự hủy coroutine và ném `asyncio.TimeoutError` (`TimeoutError` trên Python 3.11+) nếu chạy quá thời hạn.

## 5. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Gọi `time.sleep()` hoặc `requests.get()` bên trong `async def`:** Làm **đóng băng toàn bộ Event Loop**! Trong code async phải dùng `await asyncio.sleep()` và `httpx.AsyncClient` / `aiohttp`.
- **Quên `await` trước coroutine:** `res = call_llm_api(1, 0.1)` chỉ trả về `<coroutine object>` chứ chưa hề chạy!
- **Dùng `await` tuần tự trong vòng lặp `for` khi lẽ ra có thể chạy song song:** `for x in items: await fetch(x)` vẫn chạy chậm như code đồng bộ; hãy gom task bằng `asyncio.gather(*(fetch(x) for x in items))`.

## 6. Ứng dụng thực tế (Backend / Data / AI)
- **Backend (FastAPI):** Chính SmartLearn sử dụng FastAPI chạy trên ASGI/asyncio để phục vụ hàng nghìn request đồng thời.
- **AI Engineer:** Gọi song song hàng chục prompt đánh giá mô hình (LLM Eval), truy vấn đồng thời Vector DB + SQL trong kiến trúc RAG.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Với bài toán **nén ảnh / tính toán số học nặng (CPU-bound)** bằng Python thuần, công cụ nào vượt qua giới hạn GIL để tận dụng nhiều nhân CPU?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`multiprocessing` / `ProcessPoolExecutor`", "distractor_error_type": None},
                        {"key": "B", "text": "`threading` / `ThreadPoolExecutor`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`asyncio` kết hợp `asyncio.gather()`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`queue.Queue` dùng chung 1 tiến trình", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Mỗi process có trình thông dịch Python và GIL riêng nên chạy song song thực sự trên nhiều nhân CPU.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm `asyncio.gather(coro1, coro2, coro3)` trả về kết quả theo thứ tự nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Chạy đồng thời nhưng trả về `list` theo đúng thứ tự truyền vào `(coro1, coro2, coro3)`", "distractor_error_type": None},
                        {"key": "B", "text": "Chạy đồng thời và sắp xếp kết quả trong `list` theo thứ tự coroutine nào hoàn thành trước sẽ đứng trước", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Chạy tuần tự từng coroutine theo thứ tự từ trái sang phải rồi gom toàn bộ kết quả trả về thành một `tuple`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Chỉ trả về kết quả của coroutine xong đầu tiên rồi tự hủy các tác vụ còn lại", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`asyncio.gather` chạy song hành trên Event Loop nhưng đảm bảo danh sách kết quả khớp đúng vị trí đối số đầu vào.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi chạy đoạn mã `asyncio` sau, thứ tự in ra của `print` là gì?",
                    "code_snippet": "import asyncio\nasync def task(name, sec):\n    await asyncio.sleep(sec)\n    print(name)\nasync def main():\n    await asyncio.gather(task('A', 0.05), task('B', 0.01))\nasyncio.run(main())",
                    "options_json": [
                        {"key": "A", "text": "`B` trước rồi `A`", "distractor_error_type": None},
                        {"key": "B", "text": "`A` trước rồi `B`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "Chỉ in `A` rồi kết thúc", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Không in gì cả", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Cả `A` và `B` cùng bắt đầu; `B` ngủ ít hơn (`0.01s < 0.05s`) nên thức dậy và in `B` trước, sau đó mới in `A`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm `async def fetch_all()` dưới đây chạy mất tận 6 giây thay vì 2 giây dù đã dùng `asyncio.gather`. Lỗi nằm ở đâu?",
                    "code_snippet": "import asyncio, time\nasync def job():\n    time.sleep(2)\n    return 'OK'\nasync def fetch_all():\n    return await asyncio.gather(job(), job(), job())",
                    "options_json": [
                        {"key": "A", "text": "Dùng `time.sleep(2)` đồng bộ làm block cứng Event Loop; phải đổi thành `await asyncio.sleep(2)`", "distractor_error_type": None},
                        {"key": "B", "text": "`asyncio.gather` chỉ chạy song song tối đa 2 coroutine, tác vụ thứ 3 luôn phải xếp hàng chờ tuần tự", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Thiếu từ khóa `await` trước từng lời gọi `job()` bên trong `asyncio.gather(await job(), ...)`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Phải bọc `asyncio.gather` bên trong `ThreadPoolExecutor` để các hàm `async` chạy song song thật sự", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`time.sleep()` khóa cả luồng Event Loop nên các coroutine khác không thể chạy xen kẽ. Luôn dùng `await asyncio.sleep()` trong hàm `async`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dưới đây không trả về `42` mà in ra `<coroutine object compute at 0x...>` kèm `RuntimeWarning: coroutine 'compute' was never awaited`. Vì sao?",
                    "code_snippet": "async def compute():\n    return 42\nasync def main():\n    res = compute()\n    print(res)",
                    "options_json": [
                        {"key": "A", "text": "Quên từ khóa `await` trước lời gọi `compute()` (`res = await compute()`)", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm `async def` chỉ dùng `yield`, không hỗ trợ lệnh `return`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phải gọi `asyncio.run(compute())` bên trong hàm `main()` thay vì gọi trực tiếp `compute()`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Thiếu `import asyncio` ở đầu file nên Python không biết cách thực thi hàm `compute()`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Gọi hàm `async def` chỉ tạo ra đối tượng coroutine; phải `await` nó để thực thi và lấy giá trị trả về.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền hàm chuẩn trong `asyncio` vào chỗ `___` để chạy đồng thời toàn bộ danh sách coroutine `tasks`:",
                    "code_snippet": "results = await asyncio.___(*tasks)",
                    "options_json": None,
                    "correct_answer": "gather",
                    "explanation_md": "`await asyncio.gather(*tasks)` thực thi đồng thời tất cả coroutine được giải nén từ `tasks`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Bản chất của **GIL (Global Interpreter Lock)** trong trình thông dịch CPython chuẩn là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Khóa đảm bảo tại mỗi thời điểm chỉ có 1 luồng (thread) thực thi Python bytecode trong cùng 1 tiến trình (process)", "distractor_error_type": None},
                        {"key": "B", "text": "Khóa toàn cục của hệ điều hành ngăn không cho mở nhiều hơn 1 tiến trình Python (`multiprocessing`) trên cùng máy chủ", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Cơ chế tự động khóa các biến dùng chung để lập trình viên không bao giờ gặp race condition khi dùng `threading`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Trình quản lý bộ nhớ ngăn việc gọi song song các tác vụ I/O mạng như đọc ghi file hay gửi yêu cầu HTTP đồng thời", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "GIL bảo vệ quản lý bộ nhớ nội bộ của CPython trong 1 process, nên Multithreading hiệu quả cho I/O-bound (nhả GIL khi chờ I/O) còn CPU-bound Python thuần cần Multiprocessing.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi cần gọi đồng thời 500 API bằng `asyncio`, vì sao kỹ sư thường kết hợp thêm `asyncio.Semaphore(10)`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Để giới hạn tối đa 10 coroutine thực thi đồng thời, tránh quá tải server hoặc bị chặn rate-limit (HTTP 429)", "distractor_error_type": None},
                        {"key": "B", "text": "Để tạo ra 10 luồng hệ điều hành riêng biệt nhằm chạy song song tác vụ CPU-bound vượt qua giới hạn GIL", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Để chia 500 tác vụ thành từng lô cố định 10 yêu cầu và chờ cả lô hoàn tất hoàn toàn rồi mới khởi chạy lô kế tiếp", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì `asyncio.gather` mặc định bị giới hạn chỉ nhận tối đa 10 coroutine mỗi lần gọi nên cần chia bằng `Semaphore`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`asyncio.Semaphore(k)` đóng vai trò van điều tiết (concurrency limiter), cho phép tối đa `k` coroutine vào vùng `async with sem:` cùng lúc.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dùng `asyncio.gather(..., return_exceptions=True)` dưới đây in ra kết quả nào?",
                    "code_snippet": "import asyncio\nasync def ok(): return 'OK'\nasync def bad(): raise ValueError('err')\nasync def main():\n    res = await asyncio.gather(ok(), bad(), return_exceptions=True)\n    print(res[0], type(res[1]).__name__)\nasyncio.run(main())",
                    "options_json": [
                        {"key": "A", "text": "`OK ValueError`", "distractor_error_type": None},
                        {"key": "B", "text": "Chương trình dừng đột ngột và không in gì", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`OK None`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`None ValueError`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Tham số `return_exceptions=True` giúp `asyncio.gather` không hủy các tác vụ còn lại mà trả đối tượng ngoại lệ `ValueError('err')` vào đúng vị trí tương ứng trong danh sách kết quả.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Thứ tự phần tử trong `log` sau khi chạy đoạn mã bất đồng bộ xen kẽ dưới đây là gì?",
                    "code_snippet": "import asyncio\nlog = []\nasync def worker(tag):\n    log.append(tag + '1')\n    await asyncio.sleep(0)\n    log.append(tag + '2')\nasync def main():\n    await asyncio.gather(worker('A'), worker('B'))\n    print(log)\nasyncio.run(main())",
                    "options_json": [
                        {"key": "A", "text": "`['A1', 'A2', 'B1', 'B2']`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`['A1', 'B1', 'A2', 'B2']`", "distractor_error_type": None},
                        {"key": "C", "text": "`['B1', 'B2', 'A1', 'A2']`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`['A2', 'B2', 'A1', 'B1']`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`worker('A')` ghi `'A1'` rồi gặp `await asyncio.sleep(0)` nên nhường Event Loop cho `worker('B')` ghi `'B1'`; sau đó lần lượt tiếp tục `'A2'` rồi `'B2'`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau văng `SyntaxError: 'await' outside async function`. Cần sửa thế nào?",
                    "code_snippet": "import asyncio\n\ndef load_data():\n    await asyncio.sleep(0.1)\n    return 'done'",
                    "options_json": [
                        {"key": "A", "text": "Đổi khai báo `def load_data():` thành `async def load_data():`", "distractor_error_type": None},
                        {"key": "B", "text": "Thêm `async` trước `return 'done'` để bật chế độ coroutine", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Bỏ `import asyncio` vì `await` đã là từ khóa có sẵn", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Đổi `await` thành `yield` để hàm chờ bất đồng bộ", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Từ khóa `await` chỉ hợp lệ bên trong hàm coroutine được khai báo bằng `async def`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền tên hàm trong module `asyncio` vào chỗ `___` để giới hạn thời gian chờ tối đa 2 giây cho coroutine `fetch()` (quá hạn sẽ ném `TimeoutError`):",
                    "code_snippet": "result = await asyncio.___(fetch(), timeout=2.0)",
                    "options_json": None,
                    "correct_answer": "wait_for",
                    "explanation_md": "`await asyncio.wait_for(coro, timeout=2.0)` hủy coroutine và ném `TimeoutError` nếu tác vụ vượt quá giới hạn thời gian.",
                    "primary_error_type": "application",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 4.7: Xử lý đồng thời danh sách tác vụ với asyncio.gather",
                    "problem_md": """### Đề bài
Viết hàm bất đồng bộ `async def process_task(task_id: int, value: int) -> tuple[int, int]` dùng `await asyncio.sleep(0)` và trả về `(task_id, value * value)`.
Sau đó viết hàm đồng bộ `run_batch_async(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]`:
- Dùng `asyncio.gather` chạy đồng thời `process_task` cho mọi cặp `(task_id, value)` trong `pairs`.
- Chạy qua `asyncio.run(...)` (hoặc tương thích nếu đang có event loop) và trả về danh sách kết quả theo đúng thứ tự đầu vào.""",
                    "starter_code": """import asyncio

async def process_task(task_id: int, value: int) -> tuple[int, int]:
    pass

async def _run_all(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    pass

def run_batch_async(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    return asyncio.run(_run_all(pairs))
""",
                    "solution_code": """import asyncio

async def process_task(task_id: int, value: int) -> tuple[int, int]:
    await asyncio.sleep(0)
    return (task_id, value * value)

async def _run_all(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    coros = [process_task(tid, val) for tid, val in pairs]
    return list(await asyncio.gather(*coros))

def run_batch_async(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    return asyncio.run(_run_all(pairs))
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Tạo danh sách coroutine `[process_task(tid, val) for tid, val in pairs]`.",
                    "hint_level_2": "Gọi `list(await asyncio.gather(*coros))` bên trong `_run_all`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(run_batch_async([(1, 3), (2, 5), (3, -4)]))", "expected_output": "[(1, 9), (2, 25), (3, 16)]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 3 tác vụ đồng thời"},
                        {"input_data": "print(run_batch_async([]))", "expected_output": "[]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "print(run_batch_async([(10, 0), (20, 12)]))", "expected_output": "[(10, 0), (20, 144)]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: biên 0 và số lớn"},
                        {"input_data": "print(run_batch_async([(7, -1), (8, 9), (9, 2)]))", "expected_output": "[(7, 1), (8, 81), (9, 4)]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: giữ đúng thứ tự id với số âm và dương"},
                    ],
                },
                {
                    "title": "Bài tập 4.8c: Chạy tác vụ bất đồng bộ có giới hạn Timeout (asyncio.wait_for)",
                    "problem_md": """### Đề bài
Trong hệ thống Backend/AI thực tế, khi gọi đồng thời nhiều dịch vụ bên ngoài, một tác vụ bị treo không được phép làm kẹt toàn bộ batch.

Hãy viết 2 hàm sử dụng `asyncio`:
1. `async def execute_with_timeout(name: str, delay: float, value: int, timeout: float) -> dict`:
   - Bọc coroutine giả lập `async def _work()` (`await asyncio.sleep(delay); return value * 2`) bằng **`asyncio.wait_for(..., timeout=timeout)`**.
   - Nếu `delay` không hợp lệ (`delay < 0`) → trả về `{"name": name, "status": "error", "error": "negative_delay"}` mà không cần chờ.
   - Nếu hoàn thành trong giới hạn `timeout` → trả về `{"name": name, "status": "ok", "result": value * 2}`.
   - Nếu vượt quá `timeout` (bắt `asyncio.TimeoutError`) → trả về `{"name": name, "status": "timeout"}`.
2. `run_jobs_with_timeout(jobs: list[tuple[str, float, int]], timeout: float) -> list[dict]`:
   - Chạy đồng thời toàn bộ `jobs` (mỗi phần tử là `(name, delay, value)`) bằng `asyncio.gather` và `asyncio.run(...)`.
   - Trả về danh sách kết quả giữ nguyên thứ tự đầu vào.

### Ràng buộc dữ liệu
- `timeout > 0`; dùng giá trị `delay` nhỏ (ví dụ `0.0` đến `0.1` giây) trong các test case.
- Nếu `jobs` rỗng → trả về `[]`.

### Ví dụ
- `run_jobs_with_timeout([("fast", 0.0, 5), ("slow", 0.2, 3)], timeout=0.05)`
  → `[{'name': 'fast', 'status': 'ok', 'result': 10}, {'name': 'slow', 'status': 'timeout'}]`""",
                    "starter_code": """import asyncio

async def execute_with_timeout(name: str, delay: float, value: int, timeout: float) -> dict:
    # Dùng asyncio.wait_for để bắt timeout và xử lý delay < 0
    pass

def run_jobs_with_timeout(jobs: list[tuple[str, float, int]], timeout: float) -> list[dict]:
    # Chạy đồng thời danh sách jobs bằng asyncio.gather và asyncio.run
    pass
""",
                    "solution_code": """import asyncio

async def execute_with_timeout(name: str, delay: float, value: int, timeout: float) -> dict:
    if delay < 0:
        return {"name": name, "status": "error", "error": "negative_delay"}

    async def _work() -> int:
        await asyncio.sleep(delay)
        return value * 2

    try:
        res = await asyncio.wait_for(_work(), timeout=timeout)
    except asyncio.TimeoutError:
        return {"name": name, "status": "timeout"}
    return {"name": name, "status": "ok", "result": res}

async def _run_all(jobs: list[tuple[str, float, int]], timeout: float) -> list[dict]:
    coros = [execute_with_timeout(name, delay, val, timeout) for name, delay, val in jobs]
    return list(await asyncio.gather(*coros))

def run_jobs_with_timeout(jobs: list[tuple[str, float, int]], timeout: float) -> list[dict]:
    return asyncio.run(_run_all(jobs, timeout))
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Kiểm tra `if delay < 0:` trước tiên. Bên trong `try:`, gọi `res = await asyncio.wait_for(_work(), timeout=timeout)` và bắt `except asyncio.TimeoutError:`.",
                    "hint_level_2": "Viết coroutine điều phối `_run_all` dùng `await asyncio.gather(*coros)` rồi gọi `asyncio.run(_run_all(jobs, timeout))`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(run_jobs_with_timeout([('fast', 0.0, 5), ('slow', 0.3, 3)], timeout=0.05))", "expected_output": "[{'name': 'fast', 'status': 'ok', 'result': 10}, {'name': 'slow', 'status': 'timeout'}]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 1 tác vụ hoàn thành và 1 tác vụ timeout"},
                        {"input_data": "print(run_jobs_with_timeout([], timeout=0.05))", "expected_output": "[]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách tác vụ rỗng"},
                        {"input_data": "print(run_jobs_with_timeout([('bad', -0.1, 4), ('ok', 0.0, 7)], timeout=0.05))", "expected_output": "[{'name': 'bad', 'status': 'error', 'error': 'negative_delay'}, {'name': 'ok', 'status': 'ok', 'result': 14}]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: xử lý delay âm không ảnh hưởng tác vụ khác"},
                        {"input_data": "print(run_jobs_with_timeout([('t1', 0.3, 1), ('t2', 0.3, 2)], timeout=0.03))", "expected_output": "[{'name': 't1', 'status': 'timeout'}, {'name': 't2', 'status': 'timeout'}]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tất cả tác vụ đều quá hạn timeout"},
                    ],
                },
                {
                    "title": "Bài tập 4.7b: Chọn chiến lược Concurrency & Ước lượng thời gian chạy",
                    "problem_md": """### Đề bài
Viết hàm `plan_concurrency(tasks: list[dict]) -> dict` nhận danh sách tác vụ, mỗi tác vụ có dạng `{"name": str, "kind": "io" | "cpu", "duration": float}`:
- `"recommended"`:
  - `"none"` nếu danh sách rỗng
  - `"asyncio"` nếu tất cả đều có `kind == "io"`
  - `"multiprocessing"` nếu tất cả đều có `kind == "cpu"`
  - `"hybrid"` nếu có cả `"io"` và `"cpu"`
- `"sequential_sec"`: tổng `duration` của mọi tác vụ (làm tròn 2 chữ số).
- `"optimized_io_sec"`: nếu chạy đồng thời toàn bộ tác vụ `"io"` (mất `max` thời gian của nhóm `"io"`, hoặc `0.0` nếu không có `"io"`) cộng với tổng thời gian nhóm `"cpu"` (làm tròn 2 chữ số).""",
                    "starter_code": """def plan_concurrency(tasks: list[dict]) -> dict:
    # Phân loại chiến lược và ước lượng sequential_sec vs optimized_io_sec
    pass
""",
                    "solution_code": """def plan_concurrency(tasks: list[dict]) -> dict:
    if not tasks:
        return {"recommended": "none", "sequential_sec": 0.0, "optimized_io_sec": 0.0}
    io_durs = [float(t["duration"]) for t in tasks if t["kind"] == "io"]
    cpu_durs = [float(t["duration"]) for t in tasks if t["kind"] == "cpu"]
    if io_durs and cpu_durs:
        rec = "hybrid"
    elif io_durs:
        rec = "asyncio"
    else:
        rec = "multiprocessing"
    seq = round(sum(io_durs) + sum(cpu_durs), 2)
    opt = round((max(io_durs) if io_durs else 0.0) + sum(cpu_durs), 2)
    return {"recommended": rec, "sequential_sec": seq, "optimized_io_sec": opt}
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Tách riêng danh sách thời lượng của nhóm `'io'` và nhóm `'cpu'`.",
                    "hint_level_2": "Khi chạy đồng thời bằng `asyncio`, nhóm `'io'` tốn `max(io_durs)` thay vì `sum(io_durs)`.",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "t=[{'name':'a','kind':'io','duration':1.5},{'name':'b','kind':'io','duration':2.0}]\nprint(plan_concurrency(t))", "expected_output": "{'recommended': 'asyncio', 'sequential_sec': 3.5, 'optimized_io_sec': 2.0}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: thuần I/O-bound chọn asyncio"},
                        {"input_data": "t=[{'name':'a','kind':'io','duration':1.0},{'name':'b','kind':'cpu','duration':3.0},{'name':'c','kind':'io','duration':2.5}]\nprint(plan_concurrency(t))", "expected_output": "{'recommended': 'hybrid', 'sequential_sec': 6.5, 'optimized_io_sec': 5.5}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hỗn hợp I/O và CPU chọn hybrid"},
                        {"input_data": "t=[{'name':'x','kind':'cpu','duration':4.0},{'name':'y','kind':'cpu','duration':2.0}]\nprint(plan_concurrency(t))", "expected_output": "{'recommended': 'multiprocessing', 'sequential_sec': 6.0, 'optimized_io_sec': 6.0}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: thuần CPU-bound chọn multiprocessing"},
                        {"input_data": "print(plan_concurrency([]))", "expected_output": "{'recommended': 'none', 'sequential_sec': 0.0, 'optimized_io_sec': 0.0}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: danh sách tác vụ rỗng"},
                    ],
                },
                {
                    "title": "Bài tập 4.8b: Giới hạn đồng thời với asyncio.Semaphore & xử lý lỗi từng tác vụ",
                    "problem_md": """### Đề bài
Viết 2 hàm sử dụng `asyncio`:
1. `async def safe_double(key: str, value: int, sem: asyncio.Semaphore) -> dict`:
   - Đi vào `async with sem:` và nhường Event Loop bằng `await asyncio.sleep(0)`.
   - Nếu `value < 0`, trả về `{"key": key, "ok": False, "error": "negative"}`.
   - Ngược lại trả về `{"key": key, "ok": True, "result": value * 2}`.
2. `run_limited_batch(items: list[tuple[str, int]], max_concurrency: int = 2) -> list[dict]`:
   - Tạo `asyncio.Semaphore(max_concurrency)` bên trong coroutine điều phối, chạy toàn bộ `items` qua `asyncio.gather` và trả về danh sách kết quả đúng thứ tự đầu vào.""",
                    "starter_code": """import asyncio

async def safe_double(key: str, value: int, sem: asyncio.Semaphore) -> dict:
    pass

def run_limited_batch(items: list[tuple[str, int]], max_concurrency: int = 2) -> list[dict]:
    pass
""",
                    "solution_code": """import asyncio

async def safe_double(key: str, value: int, sem: asyncio.Semaphore) -> dict:
    async with sem:
        await asyncio.sleep(0)
        if value < 0:
            return {"key": key, "ok": False, "error": "negative"}
        return {"key": key, "ok": True, "result": value * 2}

async def _orchestrate(items: list[tuple[str, int]], max_concurrency: int) -> list[dict]:
    sem = asyncio.Semaphore(max_concurrency)
    coros = [safe_double(k, v, sem) for k, v in items]
    return list(await asyncio.gather(*coros))

def run_limited_batch(items: list[tuple[str, int]], max_concurrency: int = 2) -> list[dict]:
    return asyncio.run(_orchestrate(items, max_concurrency))
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Khởi tạo `sem = asyncio.Semaphore(max_concurrency)` bên trong hàm `async def` được truyền vào `asyncio.run(...)`.",
                    "hint_level_2": "Trong `safe_double`, bọc thân hàm bằng `async with sem:` rồi kiểm tra `if value < 0:`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(run_limited_batch([('a', 3), ('b', -1), ('c', 0)], max_concurrency=2))", "expected_output": "[{'key': 'a', 'ok': True, 'result': 6}, {'key': 'b', 'ok': False, 'error': 'negative'}, {'key': 'c', 'ok': True, 'result': 0}]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: xen kẽ giá trị hợp lệ, âm và 0"},
                        {"input_data": "print(run_limited_batch([], max_concurrency=3))", "expected_output": "[]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "print(run_limited_batch([('x', 10), ('y', 20)], max_concurrency=1))", "expected_output": "[{'key': 'x', 'ok': True, 'result': 20}, {'key': 'y', 'ok': True, 'result': 40}]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: max_concurrency=1 vẫn giữ đúng thứ tự"},
                        {"input_data": "print(run_limited_batch([('e1', -5), ('e2', -2)], max_concurrency=2))", "expected_output": "[{'key': 'e1', 'ok': False, 'error': 'negative'}, {'key': 'e2', 'ok': False, 'error': 'negative'}]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tất cả phần tử đều âm"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G4-T5: Gọi API (HTTP, requests, JSON) & Cơ sở dữ liệu SQL cơ bản
        # =====================================================================
        {
            "code": "G4-T5",
            "title": "Gọi API (HTTP, requests, JSON) & Cơ sở dữ liệu SQL cơ bản",
            "description": "Bắt buộc: Hiểu giao thức HTTP, REST API, mã trạng thái, gọi API an toàn với requests, xử lý dữ liệu JSON lồng nhau và truy vấn SQL an toàn bằng sqlite3.",
            "order_index": 2,
            "is_optional": False,
            "prerequisites": ["G4-T3"],
            "lessons": [
                {
                    "title": "Bài 4.9: Giao thức HTTP, REST API, Status Codes & Gọi API an toàn với requests/JSON",
                    "order_index": 1,
                    "estimated_minutes": 35,
                    "content_md": """# Giao thức HTTP, REST API, Status Codes & Gọi API an toàn với `requests` / `JSON`

## 1. Giải thích bản chất
Mọi ứng dụng hiện đại — từ web app, mobile app đến hệ thống AI gọi Gemini/OpenAI hay pipeline lấy dữ liệu tài chính — đều giao tiếp qua **HTTP (HyperText Transfer Protocol)** theo kiến trúc **REST API**:
- **Client gửi HTTP Request** gồm:
  1. **Method (Phương thức):** `GET` (đọc dữ liệu), `POST` (tạo mới / gửi tác vụ), `PUT`/`PATCH` (cập nhật toàn phần / từng phần), `DELETE` (xóa).
  2. **URL & Query Parameters:** Ví dụ `https://api.example.com/v1/courses?level=4&page=2`.
  3. **Headers:** Thông tin ngữ cảnh như `Authorization: Bearer <token>`, `Content-Type: application/json`, `User-Agent`.
  4. **Body (Payload):** Thường mã hóa dạng **JSON** cho `POST`/`PUT`/`PATCH`.
- **Server trả về HTTP Response** gồm **Status Code**, **Headers**, và **Response Body** (thường là JSON lồng nhau).

## 2. Bảng Mã trạng thái HTTP (Status Codes) bắt buộc phải nhớ

| Mã trạng thái | Ý nghĩa chuẩn | Cách kỹ sư Python xử lý |
|---|---|---|
| **`200 OK`** | Thành công, trả dữ liệu trong body | Parse JSON bằng `resp.json()` |
| **`201 Created`** | Tạo mới tài nguyên thành công (sau `POST`) | Lấy `id` tài nguyên vừa tạo |
| **`400 Bad Request`** | Client gửi thiếu/sai định dạng tham số | Kiểm tra lại payload / query params (KHÔNG retry mù quáng) |
| **`401 Unauthorized`** | Chưa xác thực hoặc token/API key hết hạn | Làm mới token hoặc kiểm tra header `Authorization` |
| **`403 Forbidden`** | Đã xác thực nhưng không đủ quyền truy cập | Kiểm tra phân quyền (role/scope), KHÔNG retry |
| **`404 Not Found`** | Sai đường dẫn endpoint hoặc tài nguyên không tồn tại | Kiểm tra URL / ID |
| **`429 Too Many Requests`** | Vượt giới hạn tần suất (Rate Limit) | Đọc header `Retry-After` và áp dụng **Retry + Exponential Backoff** |
| **`500` / `502` / `503`** | Lỗi phía máy chủ (tạm thời hoặc sập dịch vụ) | Retry có giới hạn với thời gian nghỉ tăng dần (`1s -> 2s -> 4s`) |

## 3. Cú pháp & Code mẫu gọi API an toàn (Python 3.10+)

```python
import json
import time
from urllib.parse import urlencode

# 1. Mẫu chuẩn gọi API bằng thư viện `requests` trong dự án thực tế
def fetch_courses_safe(base_url: str, api_key: str, page: int = 1, max_retries: int = 3) -> dict:
    import requests

    url = f"{base_url.rstrip('/')}/v1/courses"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }
    params = {"page": page, "limit": 20}

    for attempt in range(max_retries):
        try:
            # LUÔN truyền timeout=(connect_timeout, read_timeout)!
            resp = requests.get(url, headers=headers, params=params, timeout=(3.0, 10.0))
            if resp.status_code in {429, 500, 502, 503, 504} and attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential Backoff: 1s, 2s, 4s...
                continue
            resp.raise_for_status()  # Ném HTTPError nếu là 4xx/5xx
            return resp.json()
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("Không thể hoàn tất yêu cầu API")

# 2. Minh họa chạy offline: dựng URL chuẩn và bóc tách JSON lồng nhau an toàn
query = urlencode({"level": 4, "tag": "python ai"})
print("URL mẫu:", f"https://api.smartlearn.vn/courses?{query}")

raw_response = '''
{
  "status": "ok",
  "data": {
    "items": [
      {"id": 101, "title": "Python API", "meta": {"minutes": 22}},
      {"id": 102, "title": "SQL cơ bản"}
    ]
  },
  "pagination": {"page": 1, "next_page": 2}
}
'''
payload = json.loads(raw_response)
items = payload.get("data", {}).get("items", [])
summary = [(it["title"], it.get("meta", {}).get("minutes", 0)) for it in items]
print("Dữ liệu trích xuất:", summary)
```

**Output dự kiến:**
```text
URL mẫu: https://api.smartlearn.vn/courses?level=4&tag=python+ai
Dữ liệu trích xuất: [('Python API', 22), ('SQL cơ bản', 0)]
```

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên truyền `timeout=...` trong `requests.get/post`:** Mặc định `requests` chờ **vô thời hạn** (`timeout=None`), khiến worker/server bị treo chết nếu đối tác mạng gặp sự cố!
- **Quên kiểm tra `resp.raise_for_status()`:** Nếu server trả trang HTML lỗi `500`, gọi thẳng `resp.json()` sẽ văng `JSONDecodeError` mơ hồ thay vì `HTTPError` rõ nguyên nhân.
- **Nối chuỗi URL thủ công với tham số có dấu cách/tiếng Việt:** Dễ hỏng URL; hãy truyền `params={...}` vào `requests` hoặc dùng `urllib.parse.urlencode`.
- **Dùng `requests.Session()`** khi gọi nhiều request tới cùng một host để tái sử dụng kết nối TCP (Keep-Alive) và gom chung `headers` xác thực.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Data Engineering:** Kéo dữ liệu theo phân trang (pagination) từ REST API thương mại điện tử, chứng khoán, thời tiết rồi chuẩn hóa thành bảng CSV/SQL.
- **AI Engineer:** Tích hợp API mô hình ngôn ngữ lớn (Gemini, OpenAI) với `timeout`, `raise_for_status()` và cơ chế retry/backoff khi gặp `429 Rate Limit`.
""",
                },
                {
                    "title": "Bài 4.10: Cơ sở dữ liệu quan hệ & SQL cơ bản trong Python với sqlite3",
                    "order_index": 2,
                    "estimated_minutes": 38,
                    "content_md": """# Cơ sở dữ liệu quan hệ & SQL cơ bản trong Python (`sqlite3`)

## 1. Giải thích bản chất
**Cơ sở dữ liệu quan hệ (RDBMS)** như PostgreSQL, MySQL và **SQLite** lưu dữ liệu theo các **bảng (Table)** gồm hàng (**Row/Record**) và cột (**Column/Field**), liên kết chặt chẽ với nhau qua **Khóa chính (`PRIMARY KEY`)** và **Khóa ngoại (`FOREIGN KEY`)**.
- **SQL (Structured Query Language)** là ngôn ngữ khai báo chuẩn để tạo bảng, ghi dữ liệu và phân tích dữ liệu tốc độ cao mà không cần nạp toàn bộ dữ liệu vào RAM như file CSV/JSON.
- Python tích hợp sẵn module **`sqlite3`** trong thư viện chuẩn (chạy được cả với file `.db` trên đĩa lẫn `:memory:` ngay trong RAM để test và học SQL không cần cài server!).

## 2. Nhóm lệnh SQL cốt lõi kỹ sư Python cần nắm vững
1. **Tạo bảng & chèn dữ liệu:** `CREATE TABLE`, `INSERT INTO ... VALUES (?, ?)`.
2. **Truy vấn, lọc & sắp xếp:** `SELECT ... FROM ... WHERE ... ORDER BY ... LIMIT ...`.
3. **Tổng hợp nhóm:** `COUNT(*)`, `SUM()`, `AVG()`, `MIN()`, `MAX()` đi cùng `GROUP BY` và `HAVING`.
4. **Kết nối nhiều bảng (`JOIN`):**
   - **`INNER JOIN`:** Chỉ giữ các dòng khớp ở **cả hai bảng**.
   - **`LEFT JOIN`:** Giữ **toàn bộ dòng bảng bên trái**, nếu bảng phải không có bản ghi khớp thì cột bên phải là `NULL`.

| Mệnh đề | Thời điểm thực thi | Dùng để làm gì? | Ví dụ |
|---|---|---|---|
| **`WHERE`** | **Trước** `GROUP BY` | Lọc từng dòng thô | `WHERE o.status = 'paid'` |
| **`HAVING`** | **Sau** `GROUP BY` | Lọc từng nhóm sau khi tổng hợp | `HAVING SUM(o.amount) >= 500` |

## 3. Bảo mật tối quan trọng: Parameterized Query (`?`) chống SQL Injection
**TUYỆT ĐỐI KHÔNG** ghép đầu vào người dùng vào chuỗi SQL bằng f-string hoặc `+`!
- **Nguy hiểm (lỗ hổng SQL Injection):**
  `f"SELECT * FROM users WHERE username = '{user_input}'"`
  Nếu kẻ tấn công nhập `admin' OR '1'='1`, điều kiện `WHERE` luôn đúng và rò rỉ toàn bộ bảng!
- **An toàn tuyệt đối (Parameterized Query):**
  `cursor.execute("SELECT * FROM users WHERE username = ?", (user_input,))`
  Driver SQLite tách biệt hoàn toàn cấu trúc câu lệnh SQL với dữ liệu tham số, khiến mọi ký tự `'`, `--`, `OR` chỉ được coi là chuỗi văn bản thuần túy!

## 4. Cú pháp & Code mẫu chạy thực tế với `sqlite3` (Python 3.10+)

```python
import sqlite3

# Mở CSDL trong RAM (:memory:) — chạy siêu nhanh và tự giải phóng khi đóng
with sqlite3.connect(":memory:") as conn:
    cur = conn.cursor()

    # 1. Tạo 2 bảng có liên kết khóa ngoại
    cur.execute('''
        CREATE TABLE students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            track TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            score REAL NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    ''')

    # 2. Chèn dữ liệu an toàn bằng executemany và placeholder ?
    cur.executemany(
        "INSERT INTO students (id, name, track) VALUES (?, ?, ?)",
        [(1, "An", "AI"), (2, "Bình", "Backend"), (3, "Chi", "AI")],
    )
    cur.executemany(
        "INSERT INTO scores (student_id, topic, score) VALUES (?, ?, ?)",
        [(1, "G4-T1", 9.0), (1, "G4-T5", 8.5), (2, "G4-T1", 7.0), (3, "G4-T1", 9.5)],
    )

    # 3. INNER JOIN + GROUP BY + HAVING + ORDER BY với Parameterized Query
    min_avg = 8.0
    cur.execute(
        '''
        SELECT s.name, COUNT(sc.id) AS total_tests, ROUND(AVG(sc.score), 2) AS avg_score
        FROM students s
        INNER JOIN scores sc ON s.id = sc.student_id
        GROUP BY s.id, s.name
        HAVING AVG(sc.score) >= ?
        ORDER BY avg_score DESC, s.name ASC
        ''',
        (min_avg,),  # Lưu ý dấu phẩy (min_avg,) để tạo tuple 1 phần tử!
    )
    print("Học viên đạt trung bình >= 8.0:", cur.fetchall())
```

**Output dự kiến:**
```text
Học viên đạt trung bình >= 8.0: [('Chi', 1, 9.5), ('An', 2, 8.75)]
```

## 5. Lỗi thường gặp (Pitfalls) & Ứng dụng thực tế
- **Quên dấu phẩy trong tuple 1 phần tử:** Viết `(email)` thay vì `(email,)` làm Python coi đó là chuỗi ký tự rời rạc và văng `sqlite3.ProgrammingError: Incorrect number of bindings supplied`.
- **Quên `conn.commit()` khi không dùng `with conn:`:** Dữ liệu vừa `INSERT`/`UPDATE` sẽ không được ghi xuống file `.db`.
- **Dùng `WHERE` cho hàm tổng hợp (`WHERE SUM(amount) > 100`):** SQL báo lỗi ngay; mọi điều kiện trên `SUM`/`COUNT`/`AVG` phải đặt trong **`HAVING`**.
- **Ứng dụng thực tế:** Mọi hệ thống Backend (FastAPI + SQLAlchemy/MySQL) và Data Analyst/Data Scientist đều dùng SQL hằng ngày để nối bảng, lọc, gom nhóm báo cáo và rút trích đặc trưng (feature extraction) trước khi đưa vào Pandas/Machine Learning.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Mã trạng thái HTTP **`429 Too Many Requests`** biểu thị điều gì và client nên xử lý thế nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Server tạm thời quá tải hoặc đang bảo trì nên đã hủy kết nối; client cần gửi lại ngay lập tức liên tục", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Vượt giới hạn tần suất (rate limit); nên chờ theo `Retry-After` hoặc retry với exponential backoff", "distractor_error_type": None},
                        {"key": "C", "text": "API key không hợp lệ hoặc đã hết hạn xác thực; client cần cấp lại token mới rồi gọi lại endpoint ngay", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Gói tin gửi lên vượt quá kích thước 429 MB cho phép; client cần chia nhỏ payload JSON thành nhiều request", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "HTTP 429 báo hiệu vượt ngưỡng rate limit; không nên gửi dồn dập ngay lập tức mà cần chờ theo header `Retry-After` hoặc tăng dần thời gian nghỉ (exponential backoff).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong chuẩn REST API, cặp HTTP Method và Status Code nào thường dùng khi **tạo mới** một tài nguyên thành công?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`POST` và `201 Created`", "distractor_error_type": None},
                        {"key": "B", "text": "`GET` và `404 Not Found`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`DELETE` và `201 Created`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`POST` và `403 Forbidden`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`POST` được dùng để tạo mới tài nguyên trên server, và server trả về `201 Created` khi tạo thành công.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Sự khác biệt cốt lõi giữa mệnh đề **`WHERE`** và **`HAVING`** trong SQL là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`WHERE` lọc từng dòng **trước** `GROUP BY`; `HAVING` lọc nhóm **sau** `GROUP BY` (với `COUNT`, `SUM`, `AVG`)", "distractor_error_type": None},
                        {"key": "B", "text": "`HAVING` lọc từng dòng **trước** khi gom nhóm, còn `WHERE` chỉ áp dụng cho kết quả sau khi chạy `GROUP BY`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`WHERE` lọc trên cột gốc có sẵn, còn `HAVING` bắt buộc dùng khi câu truy vấn có `JOIN`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`WHERE` và `HAVING` có cùng thứ tự thực thi và thay thế được cho nhau trong hầu hết câu truy vấn", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "SQL lọc dòng thô bằng `WHERE`, sau đó gom nhóm bằng `GROUP BY`, tính hàm tổng hợp rồi mới lọc nhóm bằng `HAVING`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Khi nối bảng `customers` (trái) với `orders` (phải), khác biệt giữa **`INNER JOIN`** và **`LEFT JOIN`** là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`INNER JOIN` giữ mọi khách ở `customers` kèm `NULL` nếu chưa có đơn; `LEFT JOIN` chỉ giữ khách có đơn khớp", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`INNER JOIN` chỉ giữ khách có đơn khớp; `LEFT JOIN` giữ mọi khách ở `customers` (cột `orders` là `NULL` nếu chưa có đơn)", "distractor_error_type": None},
                        {"key": "C", "text": "`INNER JOIN` chỉ giữ khách có đơn khớp ở cả 2 bảng; `LEFT JOIN` giữ mọi dòng không khớp của cả `customers` lẫn `orders` (như `FULL OUTER JOIN`)", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`LEFT JOIN` bảo toàn toàn bộ bảng bên phải (`orders`), còn `INNER JOIN` chỉ trả về dòng khớp từ `customers`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`LEFT JOIN` bảo toàn toàn bộ bản ghi của bảng bên trái bất kể bảng bên phải có bản ghi khớp hay không.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Vì sao **Parameterized Query** (`cur.execute('SELECT * FROM users WHERE email = ?', (email,))`) ngăn chặn được tấn công **SQL Injection**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Vì dấu `?` yêu cầu SQLite tự động mã hóa một chiều cột `email` bằng hàm băm SHA-256 trước khi so sánh với bảng `users`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Vì driver CSDL tách riêng cấu trúc lệnh SQL khỏi dữ liệu tham số, nên đầu vào không bị diễn giải thành mã SQL", "distractor_error_type": None},
                        {"key": "C", "text": "Vì driver tự động lọc bỏ mọi ký tự đặc biệt như dấu nháy đơn `'` và dấu `--` trước khi nối chuỗi `email` vào câu SQL", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì mọi câu truy vấn sử dụng placeholder `?` đều tự động chạy trong giao dịch chỉ đọc (`READ ONLY`) nên không thể sửa xóa dữ liệu", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Với Parameterized Query, câu lệnh SQL được biên dịch cố định cấu trúc trước, còn giá trị truyền vào `?` chỉ được gắn như dữ liệu thuần túy.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Bảng `orders(customer, amount)` có 4 dòng: `('An', 100), ('An', 250), ('Bình', 150), ('Chi', 400)`. Truy vấn SQL dưới đây trả về danh sách nào?",
                    "code_snippet": "SELECT customer, SUM(amount) AS total\nFROM orders\nGROUP BY customer\nHAVING SUM(amount) >= 300\nORDER BY total DESC;",
                    "options_json": [
                        {"key": "A", "text": "`[('Chi', 400), ('An', 350)]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[('An', 350), ('Chi', 400)]`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`[('Chi', 400)]`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "`[('Chi', 400), ('An', 350), ('Bình', 150)]`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Tổng theo khách hàng: `An = 350`, `Bình = 150`, `Chi = 400`. `HAVING SUM(amount) >= 300` loại `Bình`, và `ORDER BY total DESC` xếp `Chi (400)` trước `An (350)`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã đọc dữ liệu JSON lồng nhau dưới đây in ra kết quả nào?",
                    "code_snippet": "import json\npayload = json.loads('{\"data\": {\"user\": {\"name\": \"Lan\"}}}')\nprint(payload.get('data', {}).get('user', {}).get('role', 'student'))",
                    "options_json": [
                        {"key": "A", "text": "`student`", "distractor_error_type": None},
                        {"key": "B", "text": "`None`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`Lan`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Văng `KeyError: 'role'`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chuỗi `.get(..., {})` đi vào `data -> user`, khóa `'role'` không tồn tại nên trả về giá trị mặc định `'student'` mà không văng `KeyError`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm gọi API bằng `requests` dưới đây thường làm treo worker khi mạng chậm hoặc văng `JSONDecodeError` khó hiểu khi server trả lỗi 502 HTML. Cần cải thiện gì?",
                    "code_snippet": "import requests\n\ndef get_profile(url: str) -> dict:\n    resp = requests.get(url)\n    return resp.json()",
                    "options_json": [
                        {"key": "A", "text": "Thêm `timeout=...` vào `requests.get(...)` và gọi `resp.raise_for_status()` trước `resp.json()`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi `requests.get` sang `requests.post` để nhận JSON ổn định hơn", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Kiểm tra `if resp is not None:` trước khi gọi `resp.json()`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Gọi `resp.close()` ngay trước `resp.json()` để giải phóng socket cũ rồi mới giải mã nội dung trả về", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Đặt `timeout` ngăn chương trình treo vô hạn, còn `resp.raise_for_status()` phát hiện ngay mã lỗi 4xx/5xx trước khi cố parse JSON.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn truy vấn `sqlite3` dưới đây tồn tại lỗ hổng bảo mật nghiêm trọng nào và cách khắc phục chuẩn là gì?",
                    "code_snippet": "def find_user(cur, username: str):\n    sql = f\"SELECT id, role FROM users WHERE username = '{username}'\"\n    return cur.execute(sql).fetchone()",
                    "options_json": [
                        {"key": "A", "text": "Lỗi SQL Injection do f-string; sửa thành `cur.execute('SELECT id, role FROM users WHERE username = ?', (username,))`", "distractor_error_type": None},
                        {"key": "B", "text": "Câu SQL thiếu dấu chấm phẩy `;` ở cuối chuỗi nên `sqlite3` có thể đọc nhầm phần tham số kế tiếp", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Gọi `.fetchone()` nối tiếp ngay sau `cur.execute(sql)` khiến SQLite chưa kịp thoát ký tự đặc biệt", "distractor_error_type": "concept"},
                        {"key": "D", "text": "SQL Injection chỉ xảy ra với f-string; đổi sang `\"...\".format(username)` hoặc dấu `+` là an toàn", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Cả f-string, `+` lẫn `.format()` đều nối chuỗi trực tiếp và dính SQL Injection. Phải dùng placeholder `?` kèm tuple `(username,)`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Câu lệnh `sqlite3` dưới đây văng `sqlite3.ProgrammingError: Incorrect number of bindings supplied` khi `code = 'PY-G4'`. Nguyên nhân ở đâu?",
                    "code_snippet": "cur.execute('SELECT title FROM courses WHERE code = ?', (code))",
                    "options_json": [
                        {"key": "A", "text": "`(code)` không phải tuple 1 phần tử mà là chuỗi 5 ký tự; phải thêm dấu phẩy thành `(code,)`", "distractor_error_type": None},
                        {"key": "B", "text": "Trình điều khiển `sqlite3` không hỗ trợ placeholder `?`, phải đổi thành `%s` theo chuẩn DB-API của Python", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Biến `code` chứa dấu gạch ngang `'-'` nên bị SQLite tách đôi thành 2 tham số riêng biệt khi bind vào `WHERE`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Phải bọc tên cột `code` trong cặp dấu nháy kép và thêm `LIMIT 1` ở cuối câu lệnh để khớp đúng 1 tham số", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trong Python, `('PY-G4')` chỉ là `str` có độ dài 5, nên `sqlite3` hiểu nhầm có 5 tham số! Phải viết `('PY-G4',)` (có dấu phẩy) hoặc `['PY-G4']`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên phương thức chuẩn của đối tượng `response` trong thư viện `requests` vào chỗ `___` để tự động ném ngoại lệ `HTTPError` khi mã trạng thái là 4xx hoặc 5xx:",
                    "code_snippet": "resp = requests.get(url, timeout=5)\nresp.___()\ndata = resp.json()",
                    "options_json": None,
                    "correct_answer": "raise_for_status",
                    "explanation_md": "`resp.raise_for_status()` không làm gì khi mã là 2xx và ném `requests.HTTPError` nếu mã là 4xx/5xx.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền từ khóa SQL (VIẾT HOA) vào chỗ `___` để chỉ giữ lại các khách hàng có tổng chi tiêu lớn hơn 1000 sau khi `GROUP BY`:",
                    "code_snippet": "SELECT customer_id, SUM(amount) FROM orders GROUP BY customer_id ___ SUM(amount) > 1000;",
                    "options_json": None,
                    "correct_answer": "HAVING",
                    "explanation_md": "Điều kiện lọc dựa trên hàm tổng hợp (`SUM`, `COUNT`, `AVG`) sau `GROUP BY` luôn sử dụng mệnh đề `HAVING`.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 4.9: Xây dựng URL API chuẩn & trích xuất dữ liệu từ JSON response",
                    "problem_md": """### Đề bài
Viết 2 hàm sử dụng thư viện chuẩn `json` và `urllib.parse.urlencode` (chạy offline, không gọi mạng thật):
1. `build_api_url(base_url: str, endpoint: str, params: dict | None = None) -> str`:
   - Ghép `base_url` và `endpoint` sạch dấu `/` thừa (`base_url.rstrip("/") + "/" + endpoint.lstrip("/")`).
   - Nếu `params` khác `None`: loại bỏ các khóa có giá trị `None`, sắp xếp các cặp `(key, value)` theo thứ tự chữ cái của `key` rồi nối chuỗi truy vấn `?` bằng `urlencode(...)` (nếu sau khi lọc không còn tham số nào thì không thêm `?`).
2. `extract_active_names(json_text: str) -> list[str]`:
   - Phân tích chuỗi JSON có dạng `{"data": {"users": [{"name": ..., "active": ...}, ...]}}`.
   - Trả về danh sách `name` của các user có `"active"` bằng `True` (nếu thiếu nhánh `"data"` hoặc `"users"` thì trả về `[]`).""",
                    "starter_code": """import json
from urllib.parse import urlencode

def build_api_url(base_url: str, endpoint: str, params: dict | None = None) -> str:
    pass

def extract_active_names(json_text: str) -> list[str]:
    pass
""",
                    "solution_code": """import json
from urllib.parse import urlencode

def build_api_url(base_url: str, endpoint: str, params: dict | None = None) -> str:
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    if params:
        cleaned = sorted((k, v) for k, v in params.items() if v is not None)
        if cleaned:
            url = f"{url}?{urlencode(cleaned)}"
    return url

def extract_active_names(json_text: str) -> list[str]:
    payload = json.loads(json_text)
    users = payload.get("data", {}).get("users", [])
    if not isinstance(users, list):
        return []
    return [u["name"] for u in users if isinstance(u, dict) and u.get("active") is True and "name" in u]
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng `sorted((k, v) for k, v in params.items() if v is not None)` trước khi truyền vào `urlencode(...)`.",
                    "hint_level_2": "Trong `extract_active_names`, truy cập an toàn bằng `payload.get('data', {}).get('users', [])` và kiểm tra `u.get('active') is True`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(build_api_url('https://api.demo.vn/', '/v1/users', {'page': 2, 'q': 'ai python', 'tag': None}))", "expected_output": "https://api.demo.vn/v1/users?page=2&q=ai+python", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: dựng URL sạch dấu / và bỏ param None"},
                        {"input_data": "raw='{\"data\":{\"users\":[{\"name\":\"An\",\"active\":true},{\"name\":\"Binh\",\"active\":false},{\"name\":\"Chi\",\"active\":true}]}}'\nprint(extract_active_names(raw))", "expected_output": "['An', 'Chi']", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: lọc user active từ JSON lồng nhau"},
                        {"input_data": "print(build_api_url('https://api.demo.vn', 'items', {'a': None}))", "expected_output": "https://api.demo.vn/items", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: mọi param đều None thì không gắn dấu ?"},
                        {"input_data": "print(extract_active_names('{\"status\":\"ok\"}'))", "expected_output": "[]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: JSON thiếu nhánh data/users trả về []"},
                    ],
                },
                {
                    "title": "Bài tập 4.10: Gom dữ liệu phân trang & chuẩn hóa phản hồi HTTP/JSON",
                    "problem_md": """### Đề bài
Viết hàm `collect_paginated_items(responses: list[dict]) -> dict` mô phỏng client xử lý nhiều trang phản hồi HTTP/JSON:
- Mỗi phần tử trong `responses` có dạng `{"status": int, "body": str}`.
- Nếu `status` **không** thuộc nhóm thành công `2xx` (`200 <= status < 300`), ghi `status` vào danh sách `"failed_statuses"` và bỏ qua trang đó.
- Nếu `status` thuộc `2xx`, thử parse `body` bằng `json.loads`:
  - Nếu JSON không hợp lệ (`json.JSONDecodeError`), ghi `status` vào `"failed_statuses"` và bỏ qua.
  - Nếu hợp lệ, tăng `"ok_pages"` thêm 1, đọc danh sách `data.get("items", [])` và gom các bản ghi (mỗi bản ghi là dict có khóa `"id"`) vào `"items"` tổng, **loại trùng theo `"id"`** (giữ bản ghi xuất hiện đầu tiên).
- Trả về `{"ok_pages": int, "failed_statuses": list[int], "items": list[dict]}`.""",
                    "starter_code": """import json

def collect_paginated_items(responses: list[dict]) -> dict:
    # Lọc status 2xx, parse JSON an toàn, gom items khử trùng theo 'id'
    pass
""",
                    "solution_code": """import json

def collect_paginated_items(responses: list[dict]) -> dict:
    ok_pages = 0
    failed_statuses: list[int] = []
    items: list[dict] = []
    seen_ids: set = set()

    for resp in responses:
        status = int(resp.get("status", 0))
        if not (200 <= status < 300):
            failed_statuses.append(status)
            continue
        try:
            body = json.loads(resp.get("body", ""))
        except (json.JSONDecodeError, TypeError):
            failed_statuses.append(status)
            continue
        ok_pages += 1
        page_items = body.get("items", []) if isinstance(body, dict) else []
        for item in page_items:
            if isinstance(item, dict) and "id" in item and item["id"] not in seen_ids:
                seen_ids.add(item["id"])
                items.append(item)

    return {
        "ok_pages": ok_pages,
        "failed_statuses": failed_statuses,
        "items": items,
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Kiểm tra `200 <= status < 300` trước khi gọi `json.loads`, và bọc `json.loads` trong `try / except json.JSONDecodeError:`.",
                    "hint_level_2": "Dùng một `set` `seen_ids` để khử trùng `O(1)` theo `item['id']` mà vẫn giữ đúng thứ tự.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "resps=[{'status':200,'body':'{\"items\":[{\"id\":1,\"n\":\"A\"},{\"id\":2,\"n\":\"B\"}]}'},{'status':429,'body':'rate limit'},{'status':200,'body':'{\"items\":[{\"id\":2,\"n\":\"B2\"},{\"id\":3,\"n\":\"C\"}]}'}]\nprint(collect_paginated_items(resps))", "expected_output": "{'ok_pages': 2, 'failed_statuses': [429], 'items': [{'id': 1, 'n': 'A'}, {'id': 2, 'n': 'B'}, {'id': 3, 'n': 'C'}]}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: bỏ trang 429 và khử trùng id=2"},
                        {"input_data": "resps=[{'status':500,'body':'err'},{'status':200,'body':'not-json'}]\nprint(collect_paginated_items(resps))", "expected_output": "{'ok_pages': 0, 'failed_statuses': [500, 200], 'items': []}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: xử lý cả lỗi 500 lẫn body không phải JSON"},
                        {"input_data": "resps=[{'status':201,'body':'{\"items\":[{\"id\":\"x\"}]}'},{'status':404,'body':'{}'}]\nprint(collect_paginated_items(resps))", "expected_output": "{'ok_pages': 1, 'failed_statuses': [404], 'items': [{'id': 'x'}]}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: hỗ trợ mã 201 trong nhóm 2xx"},
                        {"input_data": "print(collect_paginated_items([]))", "expected_output": "{'ok_pages': 0, 'failed_statuses': [], 'items': []}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: danh sách phản hồi rỗng"},
                    ],
                },
                {
                    "title": "Bài tập 4.11: Truy vấn SQL thực tế với sqlite3 (:memory:) & Parameterized Query",
                    "problem_md": """### Đề bài
Viết hàm `query_products(records: list[tuple[str, str, float, int]], category: str, min_price: float) -> list[tuple[str, float]]` sử dụng thư viện chuẩn **`sqlite3`**:
1. Mở CSDL trong bộ nhớ `sqlite3.connect(":memory:")`.
2. Tạo bảng `products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, category TEXT, price REAL, stock INTEGER)`.
3. Chèn toàn bộ `records` dạng `(name, category, price, stock)` bằng `executemany` với placeholder `?`.
4. Dùng **Parameterized Query (`?`)** truy vấn `(name, price)` của các sản phẩm thỏa đồng thời:
   - `category = ?`
   - `price >= ?`
   - `stock > 0`
   - Sắp xếp theo `price DESC, name ASC`.
5. Đóng kết nối và trả về danh sách tuple `(name, price)`.""",
                    "starter_code": """import sqlite3

def query_products(
    records: list[tuple[str, str, float, int]],
    category: str,
    min_price: float,
) -> list[tuple[str, float]]:
    # Tạo bảng products trong :memory:, chèn dữ liệu và SELECT với placeholder ?
    pass
""",
                    "solution_code": """import sqlite3

def query_products(
    records: list[tuple[str, str, float, int]],
    category: str,
    min_price: float,
) -> list[tuple[str, float]]:
    conn = sqlite3.connect(":memory:")
    try:
        cur = conn.cursor()
        cur.execute(
            '''
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL
            )
            '''
        )
        cur.executemany(
            "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
            records,
        )
        cur.execute(
            '''
            SELECT name, price
            FROM products
            WHERE category = ? AND price >= ? AND stock > 0
            ORDER BY price DESC, name ASC
            ''',
            (category, min_price),
        )
        return cur.fetchall()
    finally:
        conn.close()
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Sử dụng `cur.executemany('INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)', records)`.",
                    "hint_level_2": "Truyền tham số `(category, min_price)` cho `WHERE category = ? AND price >= ? AND stock > 0 ORDER BY price DESC, name ASC` để chống SQL Injection.",
                    "primary_error_type": "application",
                    "time_limit_sec": 5,
                    "test_cases": [
                        {"input_data": "recs=[('Mouse','tech',25.0,5),('Keyboard','tech',80.0,3),('Monitor','tech',200.0,0),('Pen','office',2.0,10)]\nprint(query_products(recs, 'tech', 20.0))", "expected_output": "[('Keyboard', 80.0), ('Mouse', 25.0)]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: lọc theo category, min_price và stock > 0"},
                        {"input_data": "recs=[('B','book',50.0,2),('A','book',50.0,1),('C','book',30.0,4)]\nprint(query_products(recs, 'book', 40.0))", "expected_output": "[('A', 50.0), ('B', 50.0)]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: đồng giá thì xếp theo tên tăng dần"},
                        {"input_data": "recs=[('Book1','book',10.0,5),('Laptop','tech',999.0,2)]\nprint(query_products(recs, \"book' OR '1'='1\", 0.0))", "expected_output": "[]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chặn SQL Injection nhờ Parameterized Query"},
                        {"input_data": "print(query_products([], 'tech', 0.0))", "expected_output": "[]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: bảng rỗng trả về danh sách rỗng"},
                    ],
                },
                {
                    "title": "Bài tập 4.12 (Dự án G4): Phân tích khách hàng VIP bằng SQL JOIN, GROUP BY & HAVING",
                    "problem_md": """### Đề bài
Viết hàm `vip_customer_report(customers: list[tuple[int, str, str]], orders: list[tuple[int, int, float, str]], min_total: float) -> list[dict]` sử dụng **`sqlite3`** (`:memory:`):
- Bảng `customers (id INTEGER PRIMARY KEY, name TEXT, city TEXT)` nạp từ `customers` dạng `(id, name, city)`.
- Bảng `orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL, status TEXT)` nạp từ `orders` dạng `(id, customer_id, amount, status)`.
- Viết truy vấn SQL dùng **`INNER JOIN`**, **`WHERE o.status = 'paid'`**, **`GROUP BY c.id, c.name, c.city`**, **`HAVING SUM(o.amount) >= ?`** (với tham số `min_total`), và sắp xếp theo tổng chi tiêu giảm dần, sau đó theo `c.name ASC`.
- Trả về danh sách dict có cấu trúc:
  `{"name": str, "city": str, "order_count": int, "total_spent": float, "avg_order": float}`
  (trong đó `total_spent` và `avg_order` làm tròn 2 chữ số thập phân).""",
                    "starter_code": """import sqlite3

def vip_customer_report(
    customers: list[tuple[int, str, str]],
    orders: list[tuple[int, int, float, str]],
    min_total: float,
) -> list[dict]:
    # Tạo 2 bảng customers & orders trong :memory:, JOIN + GROUP BY + HAVING
    pass
""",
                    "solution_code": """import sqlite3

def vip_customer_report(
    customers: list[tuple[int, str, str]],
    orders: list[tuple[int, int, float, str]],
    min_total: float,
) -> list[dict]:
    conn = sqlite3.connect(":memory:")
    try:
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL)"
        )
        cur.execute(
            "CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, amount REAL NOT NULL, status TEXT NOT NULL)"
        )
        cur.executemany("INSERT INTO customers (id, name, city) VALUES (?, ?, ?)", customers)
        cur.executemany(
            "INSERT INTO orders (id, customer_id, amount, status) VALUES (?, ?, ?, ?)",
            orders,
        )
        cur.execute(
            '''
            SELECT
                c.name,
                c.city,
                COUNT(o.id) AS order_count,
                ROUND(SUM(o.amount), 2) AS total_spent,
                ROUND(AVG(o.amount), 2) AS avg_order
            FROM customers c
            INNER JOIN orders o ON c.id = o.customer_id
            WHERE o.status = 'paid'
            GROUP BY c.id, c.name, c.city
            HAVING SUM(o.amount) >= ?
            ORDER BY total_spent DESC, c.name ASC
            ''',
            (min_total,),
        )
        return [
            {
                "name": name,
                "city": city,
                "order_count": int(cnt),
                "total_spent": float(total),
                "avg_order": float(avg),
            }
            for name, city, cnt, total, avg in cur.fetchall()
        ]
    finally:
        conn.close()
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Nhớ lọc `WHERE o.status = 'paid'` trước khi gom nhóm `GROUP BY c.id, c.name, c.city`, rồi mới lọc nhóm bằng `HAVING SUM(o.amount) >= ?`.",
                    "hint_level_2": "Tham số đơn cho `cur.execute` phải viết dưới dạng tuple có dấu phẩy: `(min_total,)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 5,
                    "test_cases": [
                        {"input_data": "c=[(1,'An','HN'),(2,'Binh','HCM'),(3,'Chi','DN')]\no=[(10,1,300.0,'paid'),(11,1,250.0,'paid'),(12,2,900.0,'cancelled'),(13,2,400.0,'paid'),(14,3,600.0,'paid')]\nprint(vip_customer_report(c, o, 500.0))", "expected_output": "[{'name': 'Chi', 'city': 'DN', 'order_count': 1, 'total_spent': 600.0, 'avg_order': 600.0}, {'name': 'An', 'city': 'HN', 'order_count': 2, 'total_spent': 550.0, 'avg_order': 275.0}]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: bỏ đơn cancelled, lọc HAVING >= 500 và xếp giảm dần"},
                        {"input_data": "c=[(1,'Zed','HN'),(2,'Ana','HCM')]\no=[(1,1,100.0,'paid'),(2,2,100.0,'paid')]\nprint(vip_customer_report(c, o, 100.0))", "expected_output": "[{'name': 'Ana', 'city': 'HCM', 'order_count': 1, 'total_spent': 100.0, 'avg_order': 100.0}, {'name': 'Zed', 'city': 'HN', 'order_count': 1, 'total_spent': 100.0, 'avg_order': 100.0}]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: đồng tổng chi tiêu thì xếp theo tên tăng dần"},
                        {"input_data": "c=[(1,'An','HN')]\no=[(1,1,100.0,'paid'),(2,1,200.0,'paid'),(3,1,50.0,'paid')]\nprint(vip_customer_report(c, o, 300.0))", "expected_output": "[{'name': 'An', 'city': 'HN', 'order_count': 3, 'total_spent': 350.0, 'avg_order': 116.67}]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: làm tròn avg_order 2 chữ số thập phân"},
                        {"input_data": "c=[(1,'An','HN')]\no=[(1,1,500.0,'pending')]\nprint(vip_customer_report(c, o, 100.0))", "expected_output": "[]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: không có đơn paid nào trả về []"},
                    ],
                },
            ],
        },
    ],
}
