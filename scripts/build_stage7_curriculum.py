"""
Script Chặng 7: Hoàn thiện bộ học liệu mẫu `database/sample_curriculum.json`
và tự động kiểm chứng toàn diện:
- 2 khóa học (`PY-BASIC`, `PY-OOP`), 8 chủ đề (`T1..T4`, `O1..O4`), giữ nguyên DAG liên môn `PY-BASIC:T4 -> PY-OOP:O1`
- 16 bài giảng lý thuyết (2 bài/chủ đề)
- 72 câu hỏi trắc nghiệm (9 câu/chủ đề), phân bổ đều 4 dạng (18 mỗi dạng), đủ 3 mức độ khó (1, 2, 3), gắn đầy đủ 5 nhóm lỗi
- 18 bài tập gõ code (2–3 bài/chủ đề), có starter_code, solution_code, gợi ý 2 cấp và 3–4 Test Cases (mẫu & ẩn)
- Tự động import thử qua `load_curriculum_file` và chạy 100% `solution_code` qua `coding_grader`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import CodingExercise, Course, Lesson, Question, Topic, User
from app.services.coding_grader import grade_coding_submission, simulate_worker_execution
from app.services.json_importer import load_curriculum_file

CURRICULUM_PATH = ROOT_DIR / "database" / "sample_curriculum.json"


# ---------------------------------------------------------------------------
# 1. Bổ sung 4 bài giảng lý thuyết cho PY-OOP (O1..O4) -> tổng 16 bài
# ---------------------------------------------------------------------------
EXTRA_LESSONS: dict[str, list[dict]] = {
    "O1": [
        {
            "title": "Bài O1.2: Thuộc tính Lớp (Class Attribute) vs Thuộc tính Thực thể (Instance Attribute)",
            "order_index": 2,
            "estimated_minutes": 12,
            "content_md": (
                "# Thuộc tính Lớp và Thuộc tính Thực thể trong Python\n\n"
                "Khi định nghĩa một lớp `class`, cần phân biệt rõ dữ liệu dùng chung cho mọi đối tượng "
                "và dữ liệu riêng của từng đối tượng.\n\n"
                "```python\n"
                "class Course:\n"
                "    platform = 'SmartLearn'  # Class attribute (dùng chung)\n\n"
                "    def __init__(self, code: str):\n"
                "        self.code = code     # Instance attribute (riêng từng object)\n\n"
                "c1 = Course('PY-BASIC')\n"
                "c2 = Course('PY-OOP')\n"
                "print(c1.platform, c1.code)  # SmartLearn PY-BASIC\n"
                "print(c2.platform, c2.code)  # SmartLearn PY-OOP\n"
                "```\n\n"
                "## Cẩn thận với Class Attribute kiểu Mutable (`list`, `dict`)\n"
                "Nếu khai báo `items = []` ở mức lớp, mọi thực thể sẽ cùng trỏ tới **một danh sách duy nhất** "
                "và vô tình ghi đè dữ liệu của nhau. Hãy luôn khởi tạo danh sách riêng bên trong `__init__` bằng `self.items = []`."
            ),
        }
    ],
    "O2": [
        {
            "title": "Bài O2.2: Phương thức đặc biệt __str__, __repr__ và Tham số Mặc định trong __init__",
            "order_index": 2,
            "estimated_minutes": 12,
            "content_md": (
                "# Biểu diễn Đối tượng với `__str__` và Khởi tạo Linh hoạt\n\n"
                "Phương thức `__str__(self)` quyết định chuỗi hiển thị thân thiện khi gọi `print(obj)` hoặc `str(obj)`.\n\n"
                "```python\n"
                "class Student:\n"
                "    def __init__(self, name: str, gpa: float = 0.0):\n"
                "        self.name = name\n"
                "        self.gpa = gpa\n\n"
                "    def __str__(self) -> str:\n"
                "        return f'Student({self.name}, GPA={self.gpa:.2f})'\n\n"
                "sv = Student('An', 3.5)\n"
                "print(sv)  # Student(An, GPA=3.50)\n"
                "```\n\n"
                "> **Lưu ý lỗi thường gặp (Syntax & Concept Error):** `__init__` luôn có 2 dấu gạch dưới mỗi bên "
                "và **không được** trả về giá trị khác `None` (`TypeError`)."
            ),
        }
    ],
    "O3": [
        {
            "title": "Bài O3.2: Kiểm soát Hợp lệ Dữ liệu với @property và Setter",
            "order_index": 2,
            "estimated_minutes": 14,
            "content_md": (
                "# Bảo vệ Trạng thái Đối tượng bằng `@property` và `@<attr>.setter`\n\n"
                "Thay vì cho phép gán tự do `acc.balance = -500`, Python khuyến khích dùng `@property` "
                "để giữ cú pháp truy cập tự nhiên nhưng vẫn kiểm tra bất biến (invariant).\n\n"
                "```python\n"
                "class Temperature:\n"
                "    def __init__(self, celsius: float):\n"
                "        self.celsius = celsius  # Gọi qua setter để kiểm tra ngay\n\n"
                "    @property\n"
                "    def celsius(self) -> float:\n"
                "        return self._celsius\n\n"
                "    @celsius.setter\n"
                "    def celsius(self, value: float) -> None:\n"
                "        if value < -273.15:\n"
                "            raise ValueError('Nhiệt độ không thể dưới độ không tuyệt đối')\n"
                "        self._celsius = float(value)\n"
                "```\n\n"
                "- Quy ước `_attr` (1 gạch dưới): nội bộ (protected).\n"
                "- Quy ước `__attr` (2 gạch dưới): name mangling thành `_ClassName__attr` để tránh đụng tên khi kế thừa."
            ),
        }
    ],
    "O4": [
        {
            "title": "Bài O4.2: Đa hình (Polymorphism), Ghi đè Phương thức & Kiểm tra kiểu isinstance()",
            "order_index": 2,
            "estimated_minutes": 14,
            "content_md": (
                "# Đa hình (Polymorphism) và Ghi đè Phương thức (Method Overriding)\n\n"
                "Đa hình cho phép các lớp con cài đặt hành vi riêng cho cùng một tên phương thức, "
                "giúp hàm xử lý chung hoạt động mà không cần `if/elif` kiểm tra từng lớp cụ thể.\n\n"
                "```python\n"
                "class Shape:\n"
                "    def area(self) -> float:\n"
                "        return 0.0\n\n"
                "class Rectangle(Shape):\n"
                "    def __init__(self, w: float, h: float):\n"
                "        self.w = w\n"
                "        self.h = h\n"
                "    def area(self) -> float:\n"
                "        return self.w * self.h\n\n"
                "class Square(Rectangle):\n"
                "    def __init__(self, side: float):\n"
                "        super().__init__(side, side)\n\n"
                "shapes = [Rectangle(3, 4), Square(5)]\n"
                "print([s.area() for s in shapes])  # [12, 25]\n"
                "```\n\n"
                "- Dùng `super().__init__(...)` để tái sử dụng logic khởi tạo của lớp cha.\n"
                "- `isinstance(Square(5), Rectangle)` trả về `True`, còn `type(Square(5)) is Rectangle` trả về `False`."
            ),
        }
    ],
}


# ---------------------------------------------------------------------------
# 2. Bổ sung 5 câu hỏi/chủ đề (40 câu mới -> tổng 72 câu, 18 câu mỗi dạng)
#    T1, O1: +2 concept_mcq, +1 code_tracing, +1 find_bug, +1 fill_in_code
#    T2, O2: +1 concept_mcq, +2 code_tracing, +1 find_bug, +1 fill_in_code
#    T3, O3: +1 concept_mcq, +1 code_tracing, +2 find_bug, +1 fill_in_code
#    T4, O4: +1 concept_mcq, +1 code_tracing, +1 find_bug, +2 fill_in_code
# ---------------------------------------------------------------------------
EXTRA_QUESTIONS: dict[str, list[dict]] = {
    "T1": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 1,
            "prompt_md": "Trong Python 3, tên biến nào sau đây là **HỢP LỆ** theo quy tắc đặt tên định danh?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "`student_score_1`", "distractor_error_type": None},
                {"key": "B", "text": "`1st_score`", "distractor_error_type": "syntax"},
                {"key": "C", "text": "`class`", "distractor_error_type": "syntax"},
                {"key": "D", "text": "`student-score`", "distractor_error_type": "syntax"},
            ],
            "correct_answer": "A",
            "explanation_md": "Tên biến chỉ chứa chữ cái, chữ số và dấu gạch dưới `_`, không bắt đầu bằng chữ số và không trùng từ khóa (`class`).",
            "primary_error_type": "syntax",
        },
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Giá trị của biểu thức `bool('0')` và `int(float('7.9'))` trong Python lần lượt là gì?",
            "code_snippet": "print(bool('0'), int(float('7.9')))",
            "options_json": [
                {"key": "A", "text": "`False` và `8`", "distractor_error_type": "concept"},
                {"key": "B", "text": "`True` và `7`", "distractor_error_type": None},
                {"key": "C", "text": "`False` và `7`", "distractor_error_type": "concept"},
                {"key": "D", "text": "`True` và `8`", "distractor_error_type": "logic"},
            ],
            "correct_answer": "B",
            "explanation_md": "Mọi chuỗi khác rỗng (kể cả `'0'`) đều có giá trị chân lý `True`; hàm `int()` cắt bỏ phần thập phân nên `int(7.9) == 7`.",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã sau in ra giá trị nào trên màn hình?",
            "code_snippet": "a = 5\nb = 12\nif a > 3 and not (b < 10 or a == 5):\n    print('X')\nelif b % a == 2:\n    print('Y')\nelse:\n    print('Z')",
            "options_json": [
                {"key": "A", "text": "X", "distractor_error_type": "code_tracing"},
                {"key": "B", "text": "Y", "distractor_error_type": None},
                {"key": "C", "text": "Z", "distractor_error_type": "logic"},
                {"key": "D", "text": "X rồi Y", "distractor_error_type": "code_tracing"},
            ],
            "correct_answer": "B",
            "explanation_md": "Vì `a == 5` đúng nên `(b < 10 or a == 5)` là `True`, suy ra `not (...)` là `False`. Chuyển sang `elif`: `12 % 5 == 2` đúng nên in `'Y'`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 3,
            "prompt_md": "Hàm `ticket_price(age)` cần tính vé miễn phí cho trẻ `< 6` tuổi, nửa giá cho `< 18` tuổi, còn lại nguyên giá. Vì sao hàm luôn trả về `50000` cho trẻ 4 tuổi?",
            "code_snippet": "def ticket_price(age):\n    if age < 18:\n        return 50000\n    elif age < 6:\n        return 0\n    return 100000",
            "options_json": [
                {"key": "A", "text": "Thứ tự nhánh sai: `age < 18` bao trùm `age < 6` nên nhánh `elif age < 6` không bao giờ chạy", "distractor_error_type": None},
                {"key": "B", "text": "Thiếu từ khóa `else:` trước dòng `return 100000`", "distractor_error_type": "syntax"},
                {"key": "C", "text": "Phải dùng toán tử `<=` thay cho `<` ở cả hai nhánh", "distractor_error_type": "logic"},
                {"key": "D", "text": "Python không cho phép nhiều lệnh `return` trong một hàm", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Với `age = 4`, điều kiện `age < 18` đúng ngay ở nhánh đầu nên hàm trả về `50000` mà không kiểm tra `elif age < 6`. Cần đặt nhánh hẹp hơn `age < 6` lên trước.",
            "primary_error_type": "logic",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 1,
            "prompt_md": "Điền biểu thức vào chỗ `___` để kiểm tra số nguyên `n` là **số chẵn và lớn hơn 0**:",
            "code_snippet": "def is_positive_even(n: int) -> bool:\n    return ___",
            "options_json": None,
            "correct_answer": "n > 0 and n % 2 == 0 || n % 2 == 0 and n > 0",
            "explanation_md": "Một số nguyên dương chẵn cần đồng thời thỏa mãn `n > 0` và `n % 2 == 0`.",
            "primary_error_type": "application",
        },
    ],
    "T2": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 2,
            "prompt_md": "Khi nào nhánh `else:` gắn với vòng lặp `for ... else:` trong Python được thực thi?",
            "code_snippet": "for x in items:\n    if x == target:\n        break\nelse:\n    print('NOT FOUND')",
            "options_json": [
                {"key": "A", "text": "Khi vòng lặp kết thúc bình thường mà KHÔNG gặp lệnh `break`", "distractor_error_type": None},
                {"key": "B", "text": "Khi vòng lặp bị ngắt sớm bởi lệnh `break`", "distractor_error_type": "concept"},
                {"key": "C", "text": "Luôn luôn chạy sau vòng lặp `for` bất kể có `break` hay không", "distractor_error_type": "concept"},
                {"key": "D", "text": "Cú pháp sai vì `else:` chỉ đi kèm với `if`", "distractor_error_type": "syntax"},
            ],
            "correct_answer": "A",
            "explanation_md": "Trong Python, khối `else` của vòng lặp `for`/`while` chỉ chạy khi vòng lặp hoàn tất tự nhiên mà không thoát bằng `break`.",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 1,
            "prompt_md": "Đoạn mã sau in ra giá trị bao nhiêu?",
            "code_snippet": "count = 0\nfor i in range(1, 10, 2):\n    if i == 7:\n        break\n    count += 1\nprint(count)",
            "options_json": [
                {"key": "A", "text": "3", "distractor_error_type": None},
                {"key": "B", "text": "4", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "5", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "7", "distractor_error_type": "logic"},
            ],
            "correct_answer": "A",
            "explanation_md": "Dãy `range(1, 10, 2)` sinh `1, 3, 5, 7, 9`. Tại `1, 3, 5`, `count` tăng lên 3; đến `i == 7` thì `break` ngay nên in `3`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Giá trị của `s` được in ra sau vòng lặp lồng nhau dưới đây là gì?",
            "code_snippet": "s = 0\nfor i in range(3):\n    for j in range(i + 1):\n        s += j\nprint(s)",
            "options_json": [
                {"key": "A", "text": "3", "distractor_error_type": "code_tracing"},
                {"key": "B", "text": "4", "distractor_error_type": None},
                {"key": "C", "text": "6", "distractor_error_type": "logic"},
                {"key": "D", "text": "9", "distractor_error_type": "code_tracing"},
            ],
            "correct_answer": "B",
            "explanation_md": "`i=0 -> j in [0] (+0)`; `i=1 -> j in [0,1] (+1)`; `i=2 -> j in [0,1,2] (+3)`. Tổng `s = 0 + 1 + 3 = 4`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã sau nhằm tính tổng các số chẵn từ `2` đến `n` nhưng gặp lỗi khi chạy. Nguyên nhân chính xác là gì?",
            "code_snippet": "def sum_even(n):\n    i = 2\n    total = 0\n    while i <= n:\n        if i % 2 == 0:\n            total += i\n            i += 2\n    return total",
            "options_json": [
                {"key": "A", "text": "Không có lỗi với `i = 2`, nhưng nếu `i` bắt đầu lẻ thì vòng lặp vô hạn do `i += 2` nằm bên trong khối `if`", "distractor_error_type": None},
                {"key": "B", "text": "Vòng lặp luôn vô hạn ngay cả khi `n = 6` vì `i <= n` sai", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "Lỗi cú pháp `SyntaxError` ở dòng `while i <= n:`", "distractor_error_type": "syntax"},
                {"key": "D", "text": "Biến `total` chưa được khai báo kiểu `int`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Cập nhật biến đếm `i` bên trong nhánh `if` là mẫu lỗi logic nguy hiểm; với bước nhảy bất kỳ không thỏa `if`, vòng lặp `while` sẽ treo vô hạn.",
            "primary_error_type": "logic",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Điền lệnh gọi `range(...)` vào chỗ `___` để duyệt ngược các số nguyên từ `n` về `1` (bao gồm cả `n` và `1`):",
            "code_snippet": "def countdown(n: int) -> list[int]:\n    return [i for i in ___]",
            "options_json": None,
            "correct_answer": "range(n, 0, -1)",
            "explanation_md": "Để đếm ngược từ `n` xuống `1`, cận dừng phải là `0` (không bao gồm) với bước nhảy `-1`: `range(n, 0, -1)`.",
            "primary_error_type": "logic",
        },
    ],
    "T3": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 1,
            "prompt_md": "Sự khác biệt cốt lõi giữa `list` và `tuple` trong Python là gì?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "`list` có thể thay đổi phần tử (mutable), còn `tuple` là bất biến (immutable)", "distractor_error_type": None},
                {"key": "B", "text": "`tuple` chỉ chứa được số nguyên, còn `list` chứa được mọi kiểu", "distractor_error_type": "concept"},
                {"key": "C", "text": "`tuple` không hỗ trợ truy cập chỉ số `t[0]`", "distractor_error_type": "concept"},
                {"key": "D", "text": "`list` không thể chứa phần tử trùng lặp", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "`list` là cấu trúc mutable (thêm/xóa/sửa được), trong khi `tuple` là immutable nên có thể làm khóa (key) của `dict`.",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã sau in ra kết quả nào?",
            "code_snippet": "a = [1, 2, 3]\nb = a\nb.append(4)\nc = a[:]\nc.append(5)\nprint(len(a), len(c))",
            "options_json": [
                {"key": "A", "text": "3 4", "distractor_error_type": "code_tracing"},
                {"key": "B", "text": "4 5", "distractor_error_type": None},
                {"key": "C", "text": "5 5", "distractor_error_type": "concept"},
                {"key": "D", "text": "4 4", "distractor_error_type": "code_tracing"},
            ],
            "correct_answer": "B",
            "explanation_md": "`b = a` tạo tham chiếu cùng trỏ tới danh sách `[1, 2, 3]`, nên `b.append(4)` làm `a` có độ dài 4. `c = a[:]` tạo bản sao nông mới nên `c.append(5)` không ảnh hưởng `a`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Đoạn mã đếm tần suất ký tự trong chuỗi dưới đây phát sinh `KeyError` ngay ở ký tự đầu tiên. Lỗi nằm ở đâu?",
            "code_snippet": "def char_freq(text):\n    freq = {}\n    for ch in text:\n        freq[ch] += 1\n    return freq",
            "options_json": [
                {"key": "A", "text": "Dòng 4: `freq[ch] += 1` đọc khóa `ch` khi chưa tồn tại; cần dùng `freq[ch] = freq.get(ch, 0) + 1`", "distractor_error_type": None},
                {"key": "B", "text": "Dòng 2: phải khởi tạo `freq = []` thay vì `{}`", "distractor_error_type": "concept"},
                {"key": "C", "text": "Dòng 3: không thể dùng vòng `for` duyệt trực tiếp chuỗi `text`", "distractor_error_type": "syntax"},
                {"key": "D", "text": "Dòng 5: không thể trả về kiểu `dict` từ hàm", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Truy cập `freq[ch]` khi khóa `ch` chưa có trong `dict` sẽ văng `KeyError`. Dùng `freq.get(ch, 0) + 1` giúp khởi tạo an toàn.",
            "primary_error_type": "application",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 3,
            "prompt_md": "Hàm `remove_evens(nums)` muốn xóa mọi số chẵn trong danh sách, nhưng với `[2, 4, 6]` lại trả về `[4]`. Vì sao?",
            "code_snippet": "def remove_evens(nums):\n    for x in nums:\n        if x % 2 == 0:\n            nums.remove(x)\n    return nums",
            "options_json": [
                {"key": "A", "text": "Xóa phần tử ngay trên danh sách đang duyệt làm dịch chỉ số và bỏ sót phần tử kế tiếp", "distractor_error_type": None},
                {"key": "B", "text": "`nums.remove(x)` xóa theo chỉ số chứ không xóa theo giá trị", "distractor_error_type": "concept"},
                {"key": "C", "text": "Điều kiện `x % 2 == 0` chỉ đúng với số `2`", "distractor_error_type": "logic"},
                {"key": "D", "text": "Danh sách `nums` là bất biến nên không gọi được `remove()`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Thay đổi kích thước `list` trong lúc đang lặp trực tiếp trên nó gây trượt chỉ số. Cách đúng là dùng list comprehension `[x for x in nums if x % 2 != 0]`.",
            "primary_error_type": "logic",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 1,
            "prompt_md": "Điền biểu thức vào chỗ `___` để truy xuất giá trị khóa `'score'` trong `data`, trả về `0` nếu khóa không tồn tại:",
            "code_snippet": "def get_score(data: dict) -> int:\n    return ___",
            "options_json": None,
            "correct_answer": "data.get('score', 0) || data.get(\"score\", 0)",
            "explanation_md": "Phương thức `dict.get(key, default)` giúp tra cứu an toàn mà không ném `KeyError`.",
            "primary_error_type": "application",
        },
    ],
    "T4": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 2,
            "prompt_md": "Theo quy tắc tìm kiếm phạm vi biến **LEGB** trong Python, thứ tự tra cứu tên biến từ trong ra ngoài là gì?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "Local → Enclosing → Global → Built-in", "distractor_error_type": None},
                {"key": "B", "text": "Global → Local → Enclosing → Built-in", "distractor_error_type": "concept"},
                {"key": "C", "text": "Built-in → Global → Local → Enclosing", "distractor_error_type": "concept"},
                {"key": "D", "text": "Local → Global → Built-in → Enclosing", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Python luôn tìm biến theo thứ tự LEGB: Local (trong hàm) → Enclosing (hàm bao ngoài) → Global (mô-đun) → Built-in (tích hợp sẵn).",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã sau in ra kết quả nào?",
            "code_snippet": "x = 10\ndef update(v):\n    x = v + 5\n    return x\n\nres = update(x)\nprint(x, res)",
            "options_json": [
                {"key": "A", "text": "10 15", "distractor_error_type": None},
                {"key": "B", "text": "15 15", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "10 10", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "UnboundLocalError", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Phép gán `x = v + 5` tạo biến cục bộ `x` mới trong `update`, hoàn toàn không thay đổi biến toàn cục `x = 10` bên ngoài.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 3,
            "prompt_md": "Hàm `add_tag(tag, tags=[])` bị lỗi: gọi lần 1 `add_tag('py')` trả về `['py']`, nhưng gọi lần 2 `add_tag('oop')` lại trả về `['py', 'oop']`. Nguyên nhân là gì?",
            "code_snippet": "def add_tag(tag, tags=[]):\n    tags.append(tag)\n    return tags",
            "options_json": [
                {"key": "A", "text": "Tham số mặc định kiểu mutable `[]` chỉ được tạo 1 lần khi định nghĩa hàm nên bị dùng chung giữa các lần gọi", "distractor_error_type": None},
                {"key": "B", "text": "Phương thức `append()` luôn ghi vào bộ nhớ toàn cục", "distractor_error_type": "concept"},
                {"key": "C", "text": "Thiếu từ khóa `global tags` trong thân hàm", "distractor_error_type": "concept"},
                {"key": "D", "text": "Cú pháp gán giá trị mặc định `tags=[]` sai quy tắc Python", "distractor_error_type": "syntax"},
            ],
            "correct_answer": "A",
            "explanation_md": "Không bao giờ dùng `[]` hay `{}` làm giá trị mặc định cho tham số. Hãy dùng `tags=None` rồi kiểm tra `if tags is None: tags = []`.",
            "primary_error_type": "application",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 1,
            "prompt_md": "Điền phần khai báo tham số vào chỗ `___` để hàm `sum_all` nhận số lượng đối số vị trí tùy ý:",
            "code_snippet": "def sum_all(___):\n    return sum(args)",
            "options_json": None,
            "correct_answer": "*args",
            "explanation_md": "Dấu `*args` gom toàn bộ đối số vị trí truyền vào thành một `tuple` tên `args`.",
            "primary_error_type": "syntax",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Điền biểu thức đệ quy vào chỗ `___` để hoàn thiện hàm tính giai thừa `n!` (với `n >= 0`):",
            "code_snippet": "def factorial(n: int) -> int:\n    if n <= 1:\n        return 1\n    return ___",
            "options_json": None,
            "correct_answer": "n * factorial(n - 1) || factorial(n - 1) * n",
            "explanation_md": "Với điểm neo `n <= 1` trả về `1`, bước đệ quy tính `n * factorial(n - 1)`.",
            "primary_error_type": "logic",
        },
    ],
    "O1": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 1,
            "prompt_md": "Trong lập trình hướng đối tượng Python, mối quan hệ giữa `Class` (Lớp) và `Object` (Đối tượng) được mô tả chính xác nhất như thế nào?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "Class là bản thiết kế (blueprint), còn Object là thực thể (instance) cụ thể tạo ra từ Class đó", "distractor_error_type": None},
                {"key": "B", "text": "Object là bản thiết kế, còn Class là dữ liệu lưu trên đĩa", "distractor_error_type": "concept"},
                {"key": "C", "text": "Mỗi Class chỉ có thể tạo duy nhất 1 Object trong chương trình", "distractor_error_type": "concept"},
                {"key": "D", "text": "Class chỉ chứa hàm, không thể chứa dữ liệu", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Một `Class` định nghĩa cấu trúc thuộc tính và hành vi, từ đó có thể khởi tạo nhiều `Object` (instance) độc lập.",
            "primary_error_type": "concept",
        },
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Điều gì xảy ra nếu khai báo `members = []` làm thuộc tính lớp (class attribute) rồi gọi `g1.members.append('An')`?",
            "code_snippet": "class Group:\n    members = []\n\ng1 = Group()\ng2 = Group()\ng1.members.append('An')",
            "options_json": [
                {"key": "A", "text": "`g2.members` cũng chứa `'An'` vì `g1` và `g2` dùng chung cùng một đối tượng list của lớp", "distractor_error_type": None},
                {"key": "B", "text": "`g2.members` vẫn là `[]` vì mỗi đối tượng tự sao chép list", "distractor_error_type": "concept"},
                {"key": "C", "text": "Phát sinh `AttributeError` vì thuộc tính lớp là chỉ đọc", "distractor_error_type": "syntax"},
                {"key": "D", "text": "Phát sinh `TypeError` vì thiếu hàm `__init__`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Thuộc tính lớp kiểu mutable (`list`, `dict`) được chia sẻ giữa tất cả các instance nếu bị sửa tại chỗ (`append`).",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 2,
            "prompt_md": "Đoạn mã sau in ra giá trị nào?",
            "code_snippet": "class Counter:\n    step = 2\n    def __init__(self, val):\n        self.val = val\n    def inc(self):\n        self.val += self.step\n\nc = Counter(3)\nc.inc()\nc.inc()\nprint(c.val)",
            "options_json": [
                {"key": "A", "text": "5", "distractor_error_type": "code_tracing"},
                {"key": "B", "text": "7", "distractor_error_type": None},
                {"key": "C", "text": "3", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "AttributeError", "distractor_error_type": "concept"},
            ],
            "correct_answer": "B",
            "explanation_md": "Ban đầu `c.val = 3`. Mỗi lần `c.inc()` cộng thêm `self.step` (tra cứu từ class attribute `step = 2`): `3 -> 5 -> 7`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Gọi `b.info()` trong đoạn mã sau văng `TypeError: info() takes 0 positional arguments but 1 was given`. Lỗi nằm ở đâu?",
            "code_snippet": "class Book:\n    title = 'Python'\n    def info():\n        return Book.title\n\nb = Book()\nprint(b.info())",
            "options_json": [
                {"key": "A", "text": "Dòng 3: phương thức thực thể `info` thiếu tham số đầu tiên `self`", "distractor_error_type": None},
                {"key": "B", "text": "Dòng 2: không được gán chuỗi cho thuộc tính lớp", "distractor_error_type": "syntax"},
                {"key": "C", "text": "Dòng 6: khởi tạo `Book()` bắt buộc phải truyền đối số", "distractor_error_type": "concept"},
                {"key": "D", "text": "Dòng 4: phải dùng `print` thay cho `return`", "distractor_error_type": "application"},
            ],
            "correct_answer": "A",
            "explanation_md": "Khi gọi `b.info()`, Python tự động truyền thực thể `b` làm đối số thứ nhất (`self`), nên định nghĩa `def info():` không nhận đối số sẽ báo `TypeError`.",
            "primary_error_type": "syntax",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 1,
            "prompt_md": "Điền biểu thức vào chỗ `___` để kiểm tra đối tượng `obj` có phải là thực thể của lớp `Student` hay không:",
            "code_snippet": "def is_student(obj) -> bool:\n    return ___",
            "options_json": None,
            "correct_answer": "isinstance(obj, Student)",
            "explanation_md": "Hàm tích hợp `isinstance(obj, Student)` kiểm tra `obj` thuộc lớp `Student` (hoặc lớp con của `Student`).",
            "primary_error_type": "application",
        },
    ],
    "O2": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 1,
            "prompt_md": "Phương thức `__init__(self, ...)` trong Python có vai trò gì và nên trả về giá trị nào?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "Khởi tạo thuộc tính ban đầu cho đối tượng vừa tạo và mặc định trả về `None`", "distractor_error_type": None},
                {"key": "B", "text": "Bắt buộc phải có lệnh `return self` ở cuối hàm", "distractor_error_type": "concept"},
                {"key": "C", "text": "Chỉ chạy khi gọi `del obj` để giải phóng bộ nhớ", "distractor_error_type": "concept"},
                {"key": "D", "text": "Trả về chuỗi mô tả khi dùng hàm `print(obj)`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "`__init__` khởi tạo trạng thái ban đầu cho instance và không được trả về giá trị khác `None` (nếu trả về sẽ gây `TypeError`).",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 2,
            "prompt_md": "Đoạn mã sau in ra kết quả nào?",
            "code_snippet": "class Box:\n    def __init__(self, w, h=2):\n        self.w = w\n        self.h = h\n    def area(self):\n        return self.w * self.h\n\nb1 = Box(5)\nb2 = Box(3, 4)\nprint(b1.area() + b2.area())",
            "options_json": [
                {"key": "A", "text": "22", "distractor_error_type": None},
                {"key": "B", "text": "17", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "12", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "TypeError do `Box(5)` thiếu tham số `h`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "`b1` dùng giá trị mặc định `h=2` nên `b1.area() = 5*2 = 10`; `b2.area() = 3*4 = 12`. Tổng là `22`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã sau in ra gì?",
            "code_snippet": "class Wallet:\n    def __init__(self, amount):\n        self.amount = amount\n    def transfer(self, other, money):\n        self.amount -= money\n        other.amount += money\n\nw1 = Wallet(100)\nw2 = Wallet(40)\nw1.transfer(w2, 25)\nprint(w1.amount, w2.amount)",
            "options_json": [
                {"key": "A", "text": "75 65", "distractor_error_type": None},
                {"key": "B", "text": "100 65", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "75 40", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "125 15", "distractor_error_type": "logic"},
            ],
            "correct_answer": "A",
            "explanation_md": "`self` là `w1` (giảm 25 còn 75) và `other` là `w2` (tăng 25 lên 65), nên in `75 65`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Sau khi tạo `p = Point(3, 4)`, lệnh `print(p.x)` báo `AttributeError: 'Point' object has no attribute 'x'`. Nguyên nhân là gì?",
            "code_snippet": "class Point:\n    def __init__(self, x, y):\n        x = x\n        y = y",
            "options_json": [
                {"key": "A", "text": "Thiếu `self.` trước thuộc tính (`self.x = x`, `self.y = y`); viết `x = x` chỉ gán lại biến cục bộ", "distractor_error_type": None},
                {"key": "B", "text": "Tên tham số `x, y` không được trùng nhau", "distractor_error_type": "syntax"},
                {"key": "C", "text": "Thiếu lệnh `return self` cuối `__init__`", "distractor_error_type": "concept"},
                {"key": "D", "text": "Phải khai báo `global x, y` trong `__init__`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Để lưu thuộc tính gắn với đối tượng, bắt buộc phải gán vào `self.x = x` và `self.y = y`.",
            "primary_error_type": "application",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Điền dòng lệnh vào chỗ `___` để phương thức `__str__` trả về chuỗi dạng `'Item: <name>'`:",
            "code_snippet": "class Item:\n    def __init__(self, name: str):\n        self.name = name\n    def __str__(self) -> str:\n        return ___",
            "options_json": None,
            "correct_answer": "f'Item: {self.name}' || f\"Item: {self.name}\" || 'Item: ' + self.name || \"Item: \" + self.name",
            "explanation_md": "Dùng f-string `f'Item: {self.name}'` (hoặc nối chuỗi `'Item: ' + self.name`) để định dạng chuỗi biểu diễn đối tượng.",
            "primary_error_type": "application",
        },
    ],
    "O3": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 2,
            "prompt_md": "Trong Python, khi một thuộc tính được đặt tên với 2 dấu gạch dưới ở đầu (`self.__pin`) bên trong lớp `Card`, cơ chế **name mangling** đổi tên nội bộ thành gì?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "`_Card__pin`", "distractor_error_type": None},
                {"key": "B", "text": "`__Card_pin`", "distractor_error_type": "syntax"},
                {"key": "C", "text": "`Card__pin`", "distractor_error_type": "concept"},
                {"key": "D", "text": "Không đổi tên mà khóa cứng ở mức trình biên dịch", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Python áp dụng name mangling đổi `__attr` trong lớp `ClassName` thành `_ClassName__attr` nhằm giảm xung đột tên khi kế thừa.",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã sau in ra giá trị nào?",
            "code_snippet": "class Score:\n    def __init__(self, val):\n        self._val = 0\n        self.val = val\n    @property\n    def val(self):\n        return self._val\n    @val.setter\n    def val(self, v):\n        if 0 <= v <= 10:\n            self._val = v\n\ns = Score(8)\ns.val = 15\nprint(s.val)",
            "options_json": [
                {"key": "A", "text": "8", "distractor_error_type": None},
                {"key": "B", "text": "15", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "0", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "ValueError", "distractor_error_type": "logic"},
            ],
            "correct_answer": "A",
            "explanation_md": "Khi tạo `Score(8)`, setter gán `_val = 8`. Khi gán `s.val = 15`, điều kiện `0 <= 15 <= 10` sai nên setter bỏ qua và giữ nguyên `8`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 3,
            "prompt_md": "Lớp `Product` dưới đây gây lỗi `RecursionError: maximum recursion depth exceeded` ngay khi khởi tạo `Product(100)`. Vì sao?",
            "code_snippet": "class Product:\n    def __init__(self, price):\n        self.price = price\n    @property\n    def price(self):\n        return self.price\n    @price.setter\n    def price(self, val):\n        self.price = val",
            "options_json": [
                {"key": "A", "text": "Getter và setter cùng truy cập `self.price` thay vì thuộc tính nội bộ `self._price` nên tự gọi đệ quy vô hạn", "distractor_error_type": None},
                {"key": "B", "text": "Không được dùng `@property` cùng tên với tham số `price` của `__init__`", "distractor_error_type": "syntax"},
                {"key": "C", "text": "Decorator `@price.setter` phải đặt trước `@property`", "distractor_error_type": "syntax"},
                {"key": "D", "text": "Thiếu `return val` trong hàm setter", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Bên trong getter/setter của property `price`, phải đọc/ghi vào thuộc tính lưu trữ riêng `self._price` để tránh gọi lại chính property gây đệ quy vô hạn.",
            "primary_error_type": "logic",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 1,
            "prompt_md": "Đoạn mã sau phát sinh `AttributeError: property 'radius' has no setter` khi gán `c.radius = 10`. Cần sửa thế nào?",
            "code_snippet": "class Circle:\n    def __init__(self, r):\n        self._radius = r\n    @property\n    def radius(self):\n        return self._radius\n\nc = Circle(5)\nc.radius = 10",
            "options_json": [
                {"key": "A", "text": "Bổ sung phương thức `@radius.setter` để cho phép gán giá trị mới cho `radius`", "distractor_error_type": None},
                {"key": "B", "text": "Xóa từ khóa `self` khỏi phương thức `radius`", "distractor_error_type": "syntax"},
                {"key": "C", "text": "Đổi `@property` thành `@staticmethod`", "distractor_error_type": "concept"},
                {"key": "D", "text": "Gọi `c.radius(10)` thay vì `c.radius = 10`", "distractor_error_type": "application"},
            ],
            "correct_answer": "A",
            "explanation_md": "Một `@property` chưa có `@<name>.setter` là thuộc tính chỉ đọc (read-only). Cần định nghĩa thêm `@radius.setter` để hỗ trợ phép gán.",
            "primary_error_type": "application",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Điền decorator còn thiếu vào chỗ `___` để định nghĩa setter kiểm soát giá trị cho thuộc tính `age`:",
            "code_snippet": "class Person:\n    @property\n    def age(self):\n        return self._age\n    ___\n    def age(self, value):\n        if value < 0:\n            raise ValueError('Tuổi không âm')\n        self._age = value",
            "options_json": None,
            "correct_answer": "@age.setter",
            "explanation_md": "Setter của property `age` được khai báo bằng decorator `@age.setter`.",
            "primary_error_type": "syntax",
        },
    ],
    "O4": [
        {
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 2,
            "prompt_md": "Trong kế thừa đơn/đa kế thừa của Python, hàm `super()` thực hiện chức năng chính nào?",
            "code_snippet": None,
            "options_json": [
                {"key": "A", "text": "Trả về đối tượng proxy ủy quyền gọi phương thức của lớp cha theo thứ tự MRO (Method Resolution Order)", "distractor_error_type": None},
                {"key": "B", "text": "Xóa toàn bộ phương thức của lớp cha để lớp con viết lại từ đầu", "distractor_error_type": "concept"},
                {"key": "C", "text": "Biến mọi thuộc tính của lớp con thành private", "distractor_error_type": "concept"},
                {"key": "D", "text": "Chỉ dùng được cho phương thức `__str__`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "`super()` tìm kiếm và gọi phương thức kế tiếp trong chuỗi MRO, giúp tái sử dụng logic lớp cha sạch và an toàn.",
            "primary_error_type": "concept",
        },
        {
            "question_type": "code_tracing",
            "skill_dimension": "theory",
            "difficulty_weight": 3,
            "prompt_md": "Đoạn mã minh họa đa hình sau đây in ra kết quả nào?",
            "code_snippet": "class Animal:\n    def speak(self):\n        return '...'\n\nclass Dog(Animal):\n    def speak(self):\n        return 'Woof'\n\nclass Cat(Animal):\n    pass\n\npets = [Dog(), Cat()]\nprint(','.join(p.speak() for p in pets))",
            "options_json": [
                {"key": "A", "text": "Woof,...", "distractor_error_type": None},
                {"key": "B", "text": "...,...", "distractor_error_type": "code_tracing"},
                {"key": "C", "text": "Woof,Woof", "distractor_error_type": "code_tracing"},
                {"key": "D", "text": "AttributeError do `Cat` không có hàm `speak`", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "`Dog` ghi đè `speak()` trả về `'Woof'`, còn `Cat` không ghi đè nên kế thừa `Animal.speak()` trả về `'...'`.",
            "primary_error_type": "code_tracing",
        },
        {
            "question_type": "find_bug",
            "skill_dimension": "code",
            "difficulty_weight": 2,
            "prompt_md": "Khi chạy `m = Manager('Lan', 'IT'); print(m.name)`, chương trình báo `AttributeError: 'Manager' object has no attribute 'name'`. Vì sao?",
            "code_snippet": "class Employee:\n    def __init__(self, name):\n        self.name = name\n\nclass Manager(Employee):\n    def __init__(self, name, dept):\n        self.dept = dept",
            "options_json": [
                {"key": "A", "text": "`Manager.__init__` ghi đè `__init__` của lớp cha nhưng quên gọi `super().__init__(name)`", "distractor_error_type": None},
                {"key": "B", "text": "Lớp `Manager` không thể nhận 2 tham số vì `Employee` chỉ có 1 tham số", "distractor_error_type": "concept"},
                {"key": "C", "text": "Sai cú pháp kế thừa `class Manager(Employee):`", "distractor_error_type": "syntax"},
                {"key": "D", "text": "Thuộc tính `self.name` ở lớp cha là private nên lớp con không đọc được", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "Khi lớp con định nghĩa `__init__` riêng, `__init__` của lớp cha không tự chạy trừ khi gọi tường minh `super().__init__(name)`.",
            "primary_error_type": "application",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 1,
            "prompt_md": "Điền câu lệnh vào chỗ `___` để `ElectricCar.__init__` gọi hàm khởi tạo của lớp cha `Car` với tham số `brand`:",
            "code_snippet": "class Car:\n    def __init__(self, brand):\n        self.brand = brand\n\nclass ElectricCar(Car):\n    def __init__(self, brand, battery_kwh):\n        ___\n        self.battery_kwh = battery_kwh",
            "options_json": None,
            "correct_answer": "super().__init__(brand)",
            "explanation_md": "Dùng `super().__init__(brand)` để ủy quyền khởi tạo thuộc tính `brand` cho lớp cha `Car`.",
            "primary_error_type": "application",
        },
        {
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": 3,
            "prompt_md": "Điền biểu thức vào chỗ `___` để hàm `total_area` cộng diện tích mọi hình trong danh sách `shapes` theo tính đa hình:",
            "code_snippet": "def total_area(shapes) -> float:\n    return ___",
            "options_json": None,
            "correct_answer": "sum(s.area() for s in shapes) || sum([s.area() for s in shapes])",
            "explanation_md": "Dùng generator expression `sum(s.area() for s in shapes)` để gọi đa hình phương thức `area()` của từng đối tượng.",
            "primary_error_type": "application",
        },
    ],
}


# ---------------------------------------------------------------------------
# 3. Bổ sung 10 bài tập gõ code -> tổng 18 bài (2–3 bài/chủ đề)
#    T1..T3, O1..O3: +1 bài (tổng 2 bài/chủ đề)
#    T4, O4:         +2 bài (tổng 3 bài/chủ đề)
# ---------------------------------------------------------------------------
EXTRA_EXERCISES: dict[str, list[dict]] = {
    "T1": [
        {
            "title": "Tính tiền điện bậc thang rút gọn",
            "problem_md": (
                "Viết hàm `calc_electricity_bill(kwh: int) -> int` tính tiền điện theo 2 bậc:\n"
                "- 50 kWh đầu tiên: `1800` đ/kWh.\n"
                "- Phần vượt trên 50 kWh: `2500` đ/kWh.\n"
                "- Nếu `kwh <= 0` trả về `0`."
            ),
            "starter_code": "def calc_electricity_bill(kwh: int) -> int:\n    # Viết mã của bạn tại đây\n    pass\n",
            "solution_code": (
                "def calc_electricity_bill(kwh: int) -> int:\n"
                "    if kwh <= 0:\n"
                "        return 0\n"
                "    if kwh <= 50:\n"
                "        return kwh * 1800\n"
                "    return 50 * 1800 + (kwh - 50) * 2500\n"
            ),
            "difficulty_weight": 2,
            "hint_level_1": "Chia làm 3 nhánh rẽ: `kwh <= 0`, `kwh <= 50` và `kwh > 50`.",
            "hint_level_2": "Với `kwh > 50`, phần vượt bậc 2 chỉ là `(kwh - 50)`, cộng thêm cố định `50 * 1800`.",
            "primary_error_type": "logic",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "print(calc_electricity_bill(30))", "expected_output": "54000", "is_hidden": False, "order_index": 1, "description": "Trong bậc 1 (30 kWh)"},
                {"input_data": "print(calc_electricity_bill(70))", "expected_output": "140000", "is_hidden": False, "order_index": 2, "description": "Vượt bậc 2 (70 kWh)"},
                {"input_data": "print(calc_electricity_bill(50))", "expected_output": "90000", "is_hidden": True, "order_index": 3, "description": "Đúng biên 50 kWh"},
                {"input_data": "print(calc_electricity_bill(-5))", "expected_output": "0", "is_hidden": True, "order_index": 4, "description": "Giá trị âm trả về 0"},
            ],
        }
    ],
    "T2": [
        {
            "title": "Đếm số nguyên tố trong đoạn [a, b]",
            "problem_md": (
                "Viết hàm `count_primes(a: int, b: int) -> int` đếm số lượng số nguyên tố nằm trong đoạn `[a, b]` "
                "(bao gồm cả `a` và `b`). Biết số nguyên tố là số nguyên `>= 2` chỉ chia hết cho 1 và chính nó."
            ),
            "starter_code": "def count_primes(a: int, b: int) -> int:\n    # Viết mã của bạn tại đây\n    pass\n",
            "solution_code": (
                "def count_primes(a: int, b: int) -> int:\n"
                "    count = 0\n"
                "    for n in range(max(2, a), b + 1):\n"
                "        is_prime = True\n"
                "        d = 2\n"
                "        while d * d <= n:\n"
                "            if n % d == 0:\n"
                "                is_prime = False\n"
                "                break\n"
                "            d += 1\n"
                "        if is_prime:\n"
                "            count += 1\n"
                "    return count\n"
            ),
            "difficulty_weight": 3,
            "hint_level_1": "Dùng `range(max(2, a), b + 1)` để không bỏ sót cận `b` và loại các số `< 2`.",
            "hint_level_2": "Để kiểm tra `n` nguyên tố, chỉ cần thử ước `d` từ `2` tới `d * d <= n` rồi `break` sớm khi chia hết.",
            "primary_error_type": "logic",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "print(count_primes(1, 10))", "expected_output": "4", "is_hidden": False, "order_index": 1, "description": "Đoạn [1, 10] có 2, 3, 5, 7"},
                {"input_data": "print(count_primes(10, 20))", "expected_output": "4", "is_hidden": False, "order_index": 2, "description": "Đoạn [10, 20] có 11, 13, 17, 19"},
                {"input_data": "print(count_primes(-5, 2))", "expected_output": "1", "is_hidden": True, "order_index": 3, "description": "Có số âm và biên 2"},
                {"input_data": "print(count_primes(14, 16))", "expected_output": "0", "is_hidden": True, "order_index": 4, "description": "Đoạn không có số nguyên tố"},
            ],
        }
    ],
    "T3": [
        {
            "title": "Thống kê tần suất từ trong câu",
            "problem_md": (
                "Viết hàm `word_frequency(sentence: str) -> dict[str, int]` chuyển câu về chữ thường, "
                "tách các từ theo khoảng trắng và trả về `dict` ánh xạ từng từ sang số lần xuất hiện."
            ),
            "starter_code": "def word_frequency(sentence: str) -> dict[str, int]:\n    # Viết mã của bạn tại đây\n    pass\n",
            "solution_code": (
                "def word_frequency(sentence: str) -> dict[str, int]:\n"
                "    counts: dict[str, int] = {}\n"
                "    for word in sentence.lower().split():\n"
                "        counts[word] = counts.get(word, 0) + 1\n"
                "    return counts\n"
            ),
            "difficulty_weight": 2,
            "hint_level_1": "Chuẩn hóa chữ thường bằng `.lower()` và tách từ bằng `.split()` (tự bỏ khoảng trắng thừa).",
            "hint_level_2": "Cập nhật bộ đếm an toàn bằng `counts[word] = counts.get(word, 0) + 1` để tránh `KeyError`.",
            "primary_error_type": "application",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "print(word_frequency('Python is fun and python is easy'))", "expected_output": "{'python': 2, 'is': 2, 'fun': 1, 'and': 1, 'easy': 1}", "is_hidden": False, "order_index": 1, "description": "Câu có từ lặp khác hoa/thường"},
                {"input_data": "print(word_frequency('  AI   ai  '))", "expected_output": "{'ai': 2}", "is_hidden": False, "order_index": 2, "description": "Khoảng trắng thừa hai đầu và giữa"},
                {"input_data": "print(word_frequency(''))", "expected_output": "{}", "is_hidden": True, "order_index": 3, "description": "Chuỗi rỗng"},
                {"input_data": "print(word_frequency('Code code CODE'))", "expected_output": "{'code': 3}", "is_hidden": True, "order_index": 4, "description": "Một từ lặp 3 kiểu hoa thường"},
            ],
        }
    ],
    "T4": [
        {
            "title": "Hàm tính điểm trung bình có trọng số an toàn",
            "problem_md": (
                "Viết hàm `weighted_average(scores: list[float], weights: list[float] | None = None) -> float`:\n"
                "- Nếu `scores` rỗng trả về `0.0`.\n"
                "- Nếu `weights` là `None`, mặc định mọi phần tử có trọng số `1.0`.\n"
                "- Trả về điểm trung bình có trọng số làm tròn 2 chữ số thập phân (`round(..., 2)`)."
            ),
            "starter_code": "def weighted_average(scores: list[float], weights: list[float] | None = None) -> float:\n    # Viết mã của bạn tại đây\n    pass\n",
            "solution_code": (
                "def weighted_average(scores: list[float], weights: list[float] | None = None) -> float:\n"
                "    if not scores:\n"
                "        return 0.0\n"
                "    if weights is None:\n"
                "        weights = [1.0] * len(scores)\n"
                "    total_w = sum(weights)\n"
                "    if total_w == 0:\n"
                "        return 0.0\n"
                "    total = sum(s * w for s, w in zip(scores, weights))\n"
                "    return round(total / total_w, 2)\n"
            ),
            "difficulty_weight": 2,
            "hint_level_1": "Kiểm tra `if not scores: return 0.0` trước khi chia để tránh `ZeroDivisionError`.",
            "hint_level_2": "Dùng `zip(scores, weights)` để nhân từng cặp điểm và trọng số, sau đó gọi `round(total / total_w, 2)`.",
            "primary_error_type": "application",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "print(weighted_average([8.0, 9.0, 10.0]))", "expected_output": "9.0", "is_hidden": False, "order_index": 1, "description": "Không truyền weights"},
                {"input_data": "print(weighted_average([6.0, 9.0], [1, 2]))", "expected_output": "8.0", "is_hidden": False, "order_index": 2, "description": "Có trọng số [1, 2]"},
                {"input_data": "print(weighted_average([]))", "expected_output": "0.0", "is_hidden": True, "order_index": 3, "description": "Danh sách rỗng"},
                {"input_data": "print(weighted_average([7.0, 8.0, 9.0], [1, 2, 4]))", "expected_output": "8.43", "is_hidden": True, "order_index": 4, "description": "Làm tròn 2 chữ số thập phân"},
            ],
        },
        {
            "title": "Đệ quy tính tổng chữ số tới khi còn 1 chữ số (Digital Root)",
            "problem_md": (
                "Viết hàm đệ quy `digital_root(n: int) -> int` nhận số nguyên không âm `n`. "
                "Nếu `n < 10` trả về `n`; ngược lại tính tổng các chữ số của `n` rồi tiếp tục gọi đệ quy cho tới khi kết quả chỉ còn 1 chữ số."
            ),
            "starter_code": "def digital_root(n: int) -> int:\n    # Viết mã của bạn tại đây\n    pass\n",
            "solution_code": (
                "def digital_root(n: int) -> int:\n"
                "    if n < 10:\n"
                "        return n\n"
                "    digit_sum = sum(int(ch) for ch in str(n))\n"
                "    return digital_root(digit_sum)\n"
            ),
            "difficulty_weight": 3,
            "hint_level_1": "Điểm neo đệ quy (base case) là `if n < 10: return n`.",
            "hint_level_2": "Tính `digit_sum = sum(int(ch) for ch in str(n))` rồi trả về `digital_root(digit_sum)`.",
            "primary_error_type": "logic",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "print(digital_root(9875))", "expected_output": "2", "is_hidden": False, "order_index": 1, "description": "9875 -> 29 -> 11 -> 2"},
                {"input_data": "print(digital_root(7))", "expected_output": "7", "is_hidden": False, "order_index": 2, "description": "Đã có 1 chữ số"},
                {"input_data": "print(digital_root(0))", "expected_output": "0", "is_hidden": True, "order_index": 3, "description": "Biên 0"},
                {"input_data": "print(digital_root(99999))", "expected_output": "9", "is_hidden": True, "order_index": 4, "description": "Số lớn toàn chữ số 9"},
            ],
        },
    ],
    "O1": [
        {
            "title": "Lớp Counter theo dõi số lượng thực thể đã tạo",
            "problem_md": (
                "Xây dựng lớp `TaskCounter` có thuộc tính lớp `total_created = 0`.\n"
                "- Mỗi khi khởi tạo một đối tượng `TaskCounter(name)`, lưu `self.name = name` và tăng `TaskCounter.total_created` lên 1.\n"
                "- Phương thức `label(self) -> str` trả về chuỗi `f'{self.name} (#{TaskCounter.total_created})'`."
            ),
            "starter_code": "class TaskCounter:\n    total_created = 0\n\n    def __init__(self, name: str):\n        pass\n\n    def label(self) -> str:\n        pass\n",
            "solution_code": (
                "class TaskCounter:\n"
                "    total_created = 0\n\n"
                "    def __init__(self, name: str):\n"
                "        self.name = name\n"
                "        TaskCounter.total_created += 1\n\n"
                "    def label(self) -> str:\n"
                "        return f'{self.name} (#{TaskCounter.total_created})'\n"
            ),
            "difficulty_weight": 2,
            "hint_level_1": "Tăng thuộc tính lớp bằng `TaskCounter.total_created += 1` (không dùng `self.total_created += 1` vì sẽ tạo thuộc tính thực thể riêng).",
            "hint_level_2": "Trong `label(self)`, dùng f-string ghép `self.name` và `TaskCounter.total_created`.",
            "primary_error_type": "concept",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "TaskCounter.total_created = 0\nt1 = TaskCounter('Alpha')\nprint(t1.label())", "expected_output": "Alpha (#1)", "is_hidden": False, "order_index": 1, "description": "Tạo đối tượng đầu tiên"},
                {"input_data": "TaskCounter.total_created = 0\nt1 = TaskCounter('A')\nt2 = TaskCounter('B')\nprint(TaskCounter.total_created, t2.label())", "expected_output": "2 B (#2)", "is_hidden": False, "order_index": 2, "description": "Tạo 2 đối tượng liên tiếp"},
                {"input_data": "TaskCounter.total_created = 0\nfor i in range(4):\n    last = TaskCounter(f'T{i}')\nprint(TaskCounter.total_created, last.name)", "expected_output": "4 T3", "is_hidden": True, "order_index": 3, "description": "Tạo nhiều đối tượng trong vòng lặp"},
            ],
        }
    ],
    "O2": [
        {
            "title": "Lớp Vector2D với độ dài và cộng vector",
            "problem_md": (
                "Xây dựng lớp `Vector2D` nhận `(x: float = 0.0, y: float = 0.0)` trong `__init__`:\n"
                "- Phương thức `add(self, other: 'Vector2D') -> 'Vector2D'` trả về một `Vector2D` mới có tọa độ `(self.x + other.x, self.y + other.y)`.\n"
                "- Phương thức `__str__(self) -> str` trả về chuỗi dạng `'Vector2D(x, y)'`."
            ),
            "starter_code": "class Vector2D:\n    def __init__(self, x: float = 0.0, y: float = 0.0):\n        pass\n\n    def add(self, other: 'Vector2D') -> 'Vector2D':\n        pass\n\n    def __str__(self) -> str:\n        pass\n",
            "solution_code": (
                "class Vector2D:\n"
                "    def __init__(self, x: float = 0.0, y: float = 0.0):\n"
                "        self.x = x\n"
                "        self.y = y\n\n"
                "    def add(self, other: 'Vector2D') -> 'Vector2D':\n"
                "        return Vector2D(self.x + other.x, self.y + other.y)\n\n"
                "    def __str__(self) -> str:\n"
                "        return f'Vector2D({self.x}, {self.y})'\n"
            ),
            "difficulty_weight": 2,
            "hint_level_1": "Trong `__init__`, gán `self.x = x` và `self.y = y`.",
            "hint_level_2": "Trong `add`, trả về đối tượng mới `Vector2D(self.x + other.x, self.y + other.y)` mà không làm thay đổi `self`.",
            "primary_error_type": "application",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "v = Vector2D(3, 4)\nprint(v)", "expected_output": "Vector2D(3, 4)", "is_hidden": False, "order_index": 1, "description": "Khởi tạo và in __str__"},
                {"input_data": "v1 = Vector2D(1, 2)\nv2 = Vector2D(4, -1)\nprint(v1.add(v2))", "expected_output": "Vector2D(5, 1)", "is_hidden": False, "order_index": 2, "description": "Cộng 2 vector"},
                {"input_data": "v0 = Vector2D()\nprint(v0)", "expected_output": "Vector2D(0.0, 0.0)", "is_hidden": True, "order_index": 3, "description": "Giá trị mặc định"},
                {"input_data": "v1 = Vector2D(2, 3)\nv2 = Vector2D(1, 1)\n_ = v1.add(v2)\nprint(v1)", "expected_output": "Vector2D(2, 3)", "is_hidden": True, "order_index": 4, "description": "Không biến đổi vector gốc"},
            ],
        }
    ],
    "O3": [
        {
            "title": "Lớp StudentGrade đóng gói điểm số trong [0, 10]",
            "problem_md": (
                "Xây dựng lớp `StudentGrade` lưu trữ điểm số nội bộ `_score`:\n"
                "- `__init__(self, name: str, score: float)` gán `self.name = name` và dùng property setter `self.score = score`.\n"
                "- `@property def score(self) -> float` trả về `self._score`.\n"
                "- `@score.setter` chỉ chấp nhận `0.0 <= value <= 10.0`; nếu ngoài đoạn này phải ném `ValueError`."
            ),
            "starter_code": "class StudentGrade:\n    def __init__(self, name: str, score: float):\n        pass\n\n    @property\n    def score(self) -> float:\n        pass\n\n    @score.setter\n    def score(self, value: float) -> None:\n        pass\n",
            "solution_code": (
                "class StudentGrade:\n"
                "    def __init__(self, name: str, score: float):\n"
                "        self.name = name\n"
                "        self.score = score\n\n"
                "    @property\n"
                "    def score(self) -> float:\n"
                "        return self._score\n\n"
                "    @score.setter\n"
                "    def score(self, value: float) -> None:\n"
                "        if not (0.0 <= value <= 10.0):\n"
                "            raise ValueError('Score must be between 0 and 10')\n"
                "        self._score = float(value)\n"
            ),
            "difficulty_weight": 3,
            "hint_level_1": "Lưu trữ vào `self._score` bên trong getter/setter để tránh đệ quy vô hạn.",
            "hint_level_2": "Kiểm tra `if not (0.0 <= value <= 10.0): raise ValueError(...)` trong `@score.setter`.",
            "primary_error_type": "logic",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "sg = StudentGrade('An', 8.5)\nprint(sg.name, sg.score)", "expected_output": "An 8.5", "is_hidden": False, "order_index": 1, "description": "Khởi tạo hợp lệ"},
                {"input_data": "sg = StudentGrade('Binh', 6)\nsg.score = 10\nprint(sg.score)", "expected_output": "10.0", "is_hidden": False, "order_index": 2, "description": "Cập nhật điểm biên 10"},
                {"input_data": "sg = StudentGrade('Chi', 7)\ntry:\n    sg.score = 11\n    print('NO_ERR')\nexcept ValueError:\n    print('VALUE_ERROR')", "expected_output": "VALUE_ERROR", "is_hidden": True, "order_index": 3, "description": "Chặn điểm > 10"},
                {"input_data": "try:\n    StudentGrade('Dung', -1)\n    print('NO_ERR')\nexcept ValueError:\n    print('VALUE_ERROR')", "expected_output": "VALUE_ERROR", "is_hidden": True, "order_index": 4, "description": "Chặn điểm âm ngay khi khởi tạo"},
            ],
        }
    ],
    "O4": [
        {
            "title": "Hệ thống tính lương đa hình Employee & Manager",
            "problem_md": (
                "Xây dựng 2 lớp:\n"
                "- `Employee(name: str, base_salary: float)` có phương thức `monthly_pay(self) -> float` trả về `self.base_salary`.\n"
                "- `Manager(Employee)` nhận `(name: str, base_salary: float, bonus: float)`, gọi `super().__init__(name, base_salary)` "
                "và ghi đè `monthly_pay(self)` trả về `self.base_salary + self.bonus`.\n"
                "- Viết hàm `total_payroll(staff: list[Employee]) -> float` tính tổng lương cả nhóm."
            ),
            "starter_code": (
                "class Employee:\n    def __init__(self, name: str, base_salary: float):\n        pass\n\n    def monthly_pay(self) -> float:\n        pass\n\n"
                "class Manager(Employee):\n    def __init__(self, name: str, base_salary: float, bonus: float):\n        pass\n\n    def monthly_pay(self) -> float:\n        pass\n\n"
                "def total_payroll(staff: list[Employee]) -> float:\n    pass\n"
            ),
            "solution_code": (
                "class Employee:\n"
                "    def __init__(self, name: str, base_salary: float):\n"
                "        self.name = name\n"
                "        self.base_salary = float(base_salary)\n\n"
                "    def monthly_pay(self) -> float:\n"
                "        return self.base_salary\n\n"
                "class Manager(Employee):\n"
                "    def __init__(self, name: str, base_salary: float, bonus: float):\n"
                "        super().__init__(name, base_salary)\n"
                "        self.bonus = float(bonus)\n\n"
                "    def monthly_pay(self) -> float:\n"
                "        return self.base_salary + self.bonus\n\n"
                "def total_payroll(staff: list[Employee]) -> float:\n"
                "    return sum(person.monthly_pay() for person in staff)\n"
            ),
            "difficulty_weight": 2,
            "hint_level_1": "Trong `Manager.__init__`, gọi `super().__init__(name, base_salary)` rồi lưu `self.bonus`.",
            "hint_level_2": "Hàm `total_payroll` chỉ cần cộng `person.monthly_pay()` cho mọi phần tử nhờ tính đa hình.",
            "primary_error_type": "application",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "e = Employee('An', 1000)\nm = Manager('Binh', 1500, 500)\nprint(e.monthly_pay(), m.monthly_pay())", "expected_output": "1000.0 2000.0", "is_hidden": False, "order_index": 1, "description": "Tính lương cá nhân"},
                {"input_data": "staff = [Employee('A', 1000), Manager('B', 1500, 500)]\nprint(total_payroll(staff))", "expected_output": "3000.0", "is_hidden": False, "order_index": 2, "description": "Tổng lương đa hình"},
                {"input_data": "print(isinstance(Manager('C', 1000, 200), Employee))", "expected_output": "True", "is_hidden": True, "order_index": 3, "description": "Kiểm tra quan hệ kế thừa"},
                {"input_data": "print(total_payroll([]))", "expected_output": "0", "is_hidden": True, "order_index": 4, "description": "Danh sách nhân sự rỗng"},
            ],
        },
        {
            "title": "Kế thừa lớp Hình chữ nhật (Rectangle) và Hình vuông (Square)",
            "problem_md": (
                "Xây dựng lớp `Rectangle(width: float, height: float)` với phương thức `area()` và `perimeter()`.\n"
                "Xây dựng lớp con `Square(Rectangle)` nhận duy nhất `(side: float)` và gọi `super().__init__(side, side)` để kế thừa cả `area()` và `perimeter()`."
            ),
            "starter_code": (
                "class Rectangle:\n    def __init__(self, width: float, height: float):\n        pass\n\n"
                "    def area(self) -> float:\n        pass\n\n"
                "    def perimeter(self) -> float:\n        pass\n\n"
                "class Square(Rectangle):\n    def __init__(self, side: float):\n        pass\n"
            ),
            "solution_code": (
                "class Rectangle:\n"
                "    def __init__(self, width: float, height: float):\n"
                "        self.width = width\n"
                "        self.height = height\n\n"
                "    def area(self) -> float:\n"
                "        return self.width * self.height\n\n"
                "    def perimeter(self) -> float:\n"
                "        return 2 * (self.width + self.height)\n\n"
                "class Square(Rectangle):\n"
                "    def __init__(self, side: float):\n"
                "        super().__init__(side, side)\n"
            ),
            "difficulty_weight": 3,
            "hint_level_1": "`area()` trả về `self.width * self.height`, `perimeter()` trả về `2 * (self.width + self.height)`.",
            "hint_level_2": "`Square.__init__(self, side)` chỉ cần một dòng `super().__init__(side, side)`.",
            "primary_error_type": "application",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "r = Rectangle(3, 5)\nprint(r.area(), r.perimeter())", "expected_output": "15 16", "is_hidden": False, "order_index": 1, "description": "Hình chữ nhật 3x5"},
                {"input_data": "s = Square(4)\nprint(s.area(), s.perimeter())", "expected_output": "16 16", "is_hidden": False, "order_index": 2, "description": "Hình vuông cạnh 4"},
                {"input_data": "s = Square(6)\nprint(isinstance(s, Rectangle), s.width == s.height)", "expected_output": "True True", "is_hidden": True, "order_index": 3, "description": "Kế thừa thuộc tính từ Rectangle"},
            ],
        },
    ],
}


EXTRA_EXISTING_TEST_CASES: dict[str, list[dict]] = {
    "Xây dựng lớp Hình chữ nhật Rectangle cơ bản": [
        {
            "input_data": "r = Rectangle()\nprint(r.shape_type, r.area(10, 2), r.perimeter(10, 2))",
            "expected_output": "RECTANGLE 20 24",
            "is_hidden": True,
            "order_index": 3,
            "description": "Test ẩn kích thước 10x2",
        }
    ],
    "Kế thừa & Đa hình tính điểm Học phần": [
        {
            "input_data": "lab = LabItem('FinalLab', 50, 4, 3)\nprint(lab.title, lab.total_points())",
            "expected_output": "FinalLab 62",
            "is_hidden": True,
            "order_index": 3,
            "description": "Test ẩn tính điểm cộng thưởng 50 + 4*3 = 62",
        }
    ],
}


def merge_curriculum() -> dict:
    data = json.loads(CURRICULUM_PATH.read_text(encoding="utf-8"))

    for course in data["courses"]:
        for topic in course["topics"]:
            t_code = topic["code"]

            # 1. Bổ sung bài giảng (idempotent theo title)
            existing_lesson_titles = {l["title"] for l in topic.get("lessons", [])}
            for new_l in EXTRA_LESSONS.get(t_code, []):
                if new_l["title"] not in existing_lesson_titles:
                    topic.setdefault("lessons", []).append(new_l)
                    existing_lesson_titles.add(new_l["title"])

            # 2. Bổ sung câu hỏi (idempotent theo prompt_md)
            existing_q_prompts = {q["prompt_md"] for q in topic.get("questions", [])}
            for new_q in EXTRA_QUESTIONS.get(t_code, []):
                if new_q["prompt_md"] not in existing_q_prompts:
                    topic.setdefault("questions", []).append(new_q)
                    existing_q_prompts.add(new_q["prompt_md"])

            # 3. Bổ sung hoặc cập nhật bài tập code (idempotent theo title)
            ex_list = topic.setdefault("coding_exercises", [])
            ex_by_title = {e["title"]: i for i, e in enumerate(ex_list)}
            for ex in ex_list:
                extra_tcs = EXTRA_EXISTING_TEST_CASES.get(ex["title"], [])
                if extra_tcs:
                    existing_inputs = {tc["input_data"] for tc in ex.get("test_cases", [])}
                    for new_tc in extra_tcs:
                        if new_tc["input_data"] not in existing_inputs:
                            ex.setdefault("test_cases", []).append(new_tc)
                            existing_inputs.add(new_tc["input_data"])
            for new_ex in EXTRA_EXERCISES.get(t_code, []):
                if new_ex["title"] in ex_by_title:
                    ex_list[ex_by_title[new_ex["title"]]] = new_ex
                else:
                    ex_list.append(new_ex)
                    ex_by_title[new_ex["title"]] = len(ex_list) - 1

    CURRICULUM_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return data


def verify_curriculum() -> None:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    try:
        instructor = User(
            username="stage7_inst",
            email="stage7_inst@smartlearn.edu.vn",
            password_hash="x",
            full_name="Stage 7 Verifier",
            role="instructor",
        )
        student = User(
            username="stage7_stu",
            email="stage7_stu@smartlearn.edu.vn",
            password_hash="x",
            full_name="Stage 7 Student",
            role="student",
        )
        db.add_all([instructor, student])
        db.commit()

        stats = load_curriculum_file(db, CURRICULUM_PATH, instructor_id=instructor.id)
        courses = db.query(Course).all()
        topics = db.query(Topic).all()
        lessons = db.query(Lesson).all()
        questions = db.query(Question).all()
        exercises = db.query(CodingExercise).order_by(CodingExercise.id.asc()).all()

        print(f"Import stats: {stats}")
        print(
            f"Counts -> courses={len(courses)}, topics={len(topics)}, "
            f"lessons={len(lessons)}, questions={len(questions)}, exercises={len(exercises)}"
        )
        assert len(courses) == 2
        assert len(topics) == 8
        assert len(lessons) == 16
        assert len(questions) == 72
        assert len(exercises) == 18

        q_type_counts: dict[str, int] = {}
        for q in questions:
            q_type_counts[q.question_type] = q_type_counts.get(q.question_type, 0) + 1
        print(f"Question type distribution: {q_type_counts}")
        assert all(v == 18 for v in q_type_counts.values()), f"Expected 18 per type, got {q_type_counts}"

        # Kiểm chứng 100% solution_code pass coding_grader
        passed_exercises = 0
        for ex in exercises:
            topic = db.get(Topic, ex.topic_id)
            assert ex.solution_code and ex.starter_code
            assert ex.hint_level_1 and ex.hint_level_2
            assert len(ex.test_cases) >= 3
            assert any(not tc.is_hidden for tc in ex.test_cases)
            assert any(tc.is_hidden for tc in ex.test_cases)

            exec_results = simulate_worker_execution(
                code=ex.solution_code,
                test_cases=ex.test_cases,
                time_limit_sec=float(ex.time_limit_sec or 3),
            )
            grade = grade_coding_submission(
                db=db,
                student_id=student.id,
                course_id=topic.course_id,
                exercise=ex,
                submitted_code=ex.solution_code,
                execution_results=exec_results,
                record_attempt=True,
            )
            if not grade["all_passed"]:
                raise AssertionError(
                    f"FAIL exercise '{ex.title}' ({topic.code}): "
                    f"{grade['passed_count']}/{grade['total_count']} -> {grade['test_results']}"
                )
            passed_exercises += 1

        print(f"ALL {passed_exercises}/{len(exercises)} coding exercises PASSED 100% test cases!")
    finally:
        db.close()
        engine.dispose()


if __name__ == "__main__":
    merge_curriculum()
    verify_curriculum()
