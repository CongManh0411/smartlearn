"""Giai đoạn 3 (PY-G3): Python Trung cấp — Viết code thực tế & OOP (Phương án B chuyên sâu)."""

from __future__ import annotations

STAGE3_COURSE: dict = {
    "code": "PY-G3",
    "title": "Lớp 3: Python Trung cấp — File, OOP, Exception & Generator",
    "description": (
        "Giai đoạn 3 trong lộ trình Python đến Data Science/AI: phân tầng rõ 4 chương Bắt buộc "
        "(File TXT/CSV/JSON & with, Exception & venv/pip, OOP đầy đủ, Git & GitHub cơ bản) đi thẳng lên lớp sau, "
        "kèm 1 chương Mở rộng chuyên sâu (Iterator & Generator yield tối ưu RAM) tách nhánh song song trên DAG."
    ),
    "is_published": True,
    "topics": [
        # =====================================================================
        # TOPIC G3-T1: Xử lý File (TXT, CSV, JSON) & Context Manager (with)
        # =====================================================================
        {
            "code": "G3-T1",
            "title": "Xử lý File (TXT, CSV, JSON) & Context Manager (with)",
            "description": "Bắt buộc: Đọc ghi văn bản UTF-8, phân tích CSV bằng DictReader, tuần tự hóa JSON và dùng câu lệnh with an toàn (phần tự viết __enter__/__exit__ là nội dung mở rộng).",
            "order_index": 1,
            "is_optional": False,
            "prerequisites": ["PY-G2:G2-T5"],
            "lessons": [
                {
                    "title": "Bài 3.1: Đọc ghi File TXT, CSV và JSON chuẩn thực chiến",
                    "order_index": 1,
                    "estimated_minutes": 30,
                    "content_md": """# Xử lý File TXT, CSV và JSON trong Python 3.10+

## 1. Giải thích bản chất
Dữ liệu trong RAM sẽ mất ngay khi tắt chương trình. Để lưu trữ bền vững và trao đổi dữ liệu giữa các hệ thống, Python hỗ trợ sẵn 3 định dạng phổ biến nhất:
- **TXT:** Văn bản thuần (file log, cấu hình, ghi chú).
- **CSV (Comma-Separated Values):** Dữ liệu dạng bảng phẳng (Excel, dataset Machine Learning). Nên dùng `csv.DictReader` / `csv.DictWriter` để truy cập cột theo tên thay vì chỉ số dễ nhầm.
- **JSON (JavaScript Object Notation):** Chuẩn trao đổi dữ liệu của REST API và LLM. `json.dumps` / `json.loads` làm việc với **chuỗi**, còn `json.dump` / `json.load` làm việc trực tiếp với **file**.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
import csv
import io
import json

# 1. Đọc CSV bằng DictReader (minh họa qua io.StringIO tương tự file thật)
csv_raw = "sku,name,price,qty\\nSP01,Chuột không dây,350000,12\\nSP02,Bàn phím cơ,1200000,5\\n"
reader = csv.DictReader(io.StringIO(csv_raw))
products = [
    {"sku": row["sku"], "name": row["name"], "price": int(row["price"]), "qty": int(row["qty"])}
    for row in reader
]
print("Đã đọc từ CSV:", len(products), "sản phẩm")

# 2. Chuyển sang JSON giữ nguyên tiếng Việt (ensure_ascii=False)
json_text = json.dumps(products, ensure_ascii=False, indent=2)
print(json_text)

# 3. Đọc ngược từ JSON về Python object
restored = json.loads(json_text)
print("Tên SP đầu tiên sau khi load JSON:", restored[0]["name"])
```

**Output dự kiến:**
```text
Đã đọc từ CSV: 2 sản phẩm
[
  {
    "sku": "SP01",
    "name": "Chuột không dây",
    "price": 350000,
    "qty": 12
  },
  {
    "sku": "SP02",
    "name": "Bàn phím cơ",
    "price": 1200000,
    "qty": 5
  }
]
Tên SP đầu tiên sau khi load JSON: Chuột không dây
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên `encoding="utf-8"` trên Windows:** Khi đọc file tiếng Việt bằng `open("data.txt")`, Windows mặc định dùng mã hóa `cp1252` gây lỗi `UnicodeDecodeError`! Luôn viết `open(path, "r", encoding="utf-8")`.
- **Quên `newline=""` khi ghi CSV trên Windows:** Tạo ra dòng trống xen kẽ giữa các hàng dữ liệu. Luôn dùng `open("out.csv", "w", newline="", encoding="utf-8")`.
- **Quên `ensure_ascii=False` trong `json.dumps`:** Tiếng Việt bị biến thành chuỗi thoát `\u1ecdc` rất khó đọc.
- **Đọc toàn bộ file 5GB bằng `.read()`:** Tràn RAM ngay lập tức! Hãy duyệt từng dòng `for line in f:` (streaming).

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Đọc cấu hình `.json`, xuất báo cáo doanh thu `.csv` cho người dùng tải xuống, ghi file log.
- **Data / AI:** Đọc dataset `.csv` / `.jsonl` (JSON Lines — định dạng chuẩn fine-tune LLM như Gemini/GPT).
""",
                },
                {
                    "title": "Bài 3.2: Context Manager (with) & Giao thức __enter__ / __exit__",
                    "order_index": 2,
                    "estimated_minutes": 25,
                    "content_md": """# Context Manager (`with`) — Quản lý Tài nguyên An toàn

> **Phân loại kiến thức:** Sử dụng `with open(...)` là **Bắt buộc** cho mọi lập trình viên Python. Phần tự định nghĩa class `__enter__` / `__exit__` và `@contextmanager` là kiến thức **Mở rộng nâng cao** — bạn có thể nắm ý tưởng trước và đào sâu khi xây dựng thư viện/backend.

## 1. Giải thích bản chất
- Khi bạn mở file, kết nối Database hay khóa luồng (Lock), bạn **phải đóng lại** sau khi dùng xong, kể cả khi code ở giữa bị lỗi (exception). Nếu không, hệ thống bị rò rỉ tài nguyên (resource leak).
- Câu lệnh **`with`** bảo đảm phương thức dọn dẹp **`__exit__`** **LUÔN ĐƯỢC GỌI TỰ ĐỘNG** khi thoát khỏi khối lệnh (dù thành công hay văng lỗi).
- Bạn có thể tự viết Context Manager bằng lớp có `__enter__` / `__exit__` hoặc ngắn gọn hơn với `@contextlib.contextmanager`.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
from contextlib import contextmanager
import time

# 1. Context Manager chuẩn bằng Class (__enter__ / __exit__)
class ManagedSession:
    def __init__(self, name: str) -> None:
        self.name = name

    def __enter__(self) -> "ManagedSession":
        print(f"[OPEN] Kết nối {self.name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        print(f"[CLOSE] Đã đóng an toàn {self.name} (lỗi={exc_type})")
        return False  # False = không nuốt lỗi, để lỗi truyền ra ngoài đúng chuẩn

with ManagedSession("SmartLearn-DB") as conn:
    print("Đang truy vấn dữ liệu trên:", conn.name)

# 2. Context Manager gọn bằng @contextmanager (đo thời gian chạy)
@contextmanager
def timer(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        ms = (time.perf_counter() - start) * 1000
        print(f"[{label}] Hoàn tất trong {ms:.2f} ms")

with timer("Tính tổng 100k số"):
    _ = sum(range(100_000))
```

**Output dự kiến:**
```text
[OPEN] Kết nối SmartLearn-DB
Đang truy vấn dữ liệu trên: SmartLearn-DB
[CLOSE] Đã đóng an toàn SmartLearn-DB (lỗi=None)
[Tính tổng 100k số] Hoàn tất trong 1.85 ms
```

## 3. Bảng Trace vòng đời của câu lệnh `with`

| Bước | Phương thức gọi | Vai trò |
|---|---|---|
| 1 | `__enter__(self)` | Mở tài nguyên (file/DB/timer) và trả về đối tượng gán sau `as` |
| 2 | Thân khối `with` | Thực thi nghiệp vụ chính |
| 3 | `__exit__(self, exc_type, exc_val, exc_tb)` | **Luôn chạy** kể cả khi bước 2 văng exception → dọn dẹp / rollback / đóng file |

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Mở file (`with open(...)`), quản lý transaction SQLAlchemy (`with SessionLocal() as db:`), khóa mutex (`with lock:`).
- **Data / AI:** Tắt tính toán gradient khi đánh giá mô hình PyTorch (`with torch.no_grad():`) để giảm một nửa VRAM và tăng tốc suy luận!
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Lợi ích quan trọng nhất của việc mở file bằng `with open(...) as f:` so với `f = open(...)` là gì?",
                    "code_snippet": "with open('data.txt', 'r', encoding='utf-8') as f:\n    content = f.read()",
                    "options_json": [
                        {"key": "A", "text": "Tự động đóng file ngay khi thoát khối `with`, kể cả khi có ngoại lệ xảy ra", "distractor_error_type": None},
                        {"key": "B", "text": "Tự động tạo bộ đệm song song trong RAM để đọc và ghi file lớn nhanh hơn nhiều lần", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Tự động khởi tạo file trống mới nếu đường dẫn chưa tồn tại, kể cả khi mở ở chế độ `'r'`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Giữ khóa độc quyền trên hệ điều hành để ngăn tiến trình khác đọc file khi đang mở", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Context Manager gọi `__exit__` để đóng file tự động bất kể thân `with` hoàn tất bình thường hay văng lỗi.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Sự khác biệt giữa `json.dumps()` và `json.dump()` trong thư viện `json` của Python là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`json.dumps()` trả về chuỗi JSON (`str`); `json.dump()` ghi trực tiếp vào đối tượng file", "distractor_error_type": None},
                        {"key": "B", "text": "`json.dumps()` ghi tuần tự nhiều đối tượng JSON vào file; `json.dump()` chỉ ghi được một đối tượng", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`json.dumps()` dùng để giải mã chuỗi JSON sang `dict`; `json.dump()` dùng để mã hóa `dict` sang file", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`json.dumps()` chỉ nhận `dict`, còn `json.dump()` nhận thêm cả `list` và `tuple`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chữ `s` cuối trong `dumps` / `loads` là viết tắt của **string** (`dump string` / `load string`).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã Context Manager sau in ra thứ tự các chữ nào?",
                    "code_snippet": "class Demo:\n    def __enter__(self):\n        print('A')\n        return self\n    def __exit__(self, *args):\n        print('C')\n        return False\n\nwith Demo():\n    print('B')",
                    "options_json": [
                        {"key": "A", "text": "`A`, `B`, `C`", "distractor_error_type": None},
                        {"key": "B", "text": "`B`, `A`, `C`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`A`, `C`, `B`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`A`, `B` (không in `C` vì không có lỗi)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`__enter__` chạy trước thân `with` (in `A`), sau đó thân `with` chạy (in `B`), cuối cùng `__exit__` luôn chạy (in `C`).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã đọc giá tiền từ `csv.DictReader` bị văng lỗi `TypeError: can't multiply sequence by non-int of type 'float'` khi tính thuế. Nguyên nhân là gì?",
                    "code_snippet": "for row in csv.DictReader(f):\n    tax = row['price'] * 0.1",
                    "options_json": [
                        {"key": "A", "text": "`csv.DictReader` đọc mọi ô thành kiểu `str`, cần ép kiểu `float(row['price'])` trước khi nhân", "distractor_error_type": None},
                        {"key": "B", "text": "Truy cập cột của `csv.DictReader` phải dùng cú pháp thuộc tính `row.price` thay vì chỉ số `row['price']`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "`csv.DictReader` đọc cả dòng tiêu đề làm giá trị `row['price']` đầu tiên", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`csv.DictReader` trả về `list` các cột chứ không phải `dict`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "CSV là định dạng văn bản thuần nên mọi giá trị đọc ra đều là `str`. Phải ép `int()` hoặc `float()` trước khi tính toán.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã mở file ở chế độ `'w'` để **thêm dòng mới** vào cuối file log cũ, nhưng toàn bộ log cũ lại bị xóa sạch. Vì sao?",
                    "code_snippet": "with open('app.log', 'w', encoding='utf-8') as f:\n    f.write('New event\\n')",
                    "options_json": [
                        {"key": "A", "text": "Chế độ `'w'` ghi đè (truncate) toàn bộ file cũ; muốn ghi nối tiếp phải dùng chế độ `'a'` (append)", "distractor_error_type": None},
                        {"key": "B", "text": "Phương thức `f.write()` luôn xóa dữ liệu cũ rồi ghi mới; phải gọi `f.writelines()` để nối thêm dòng", "distractor_error_type": "application"},
                        {"key": "C", "text": "Không gọi `f.seek(0, 2)` sau khi mở file khiến con trỏ ghi đặt tại byte 0 và ghi đè lên nội dung cũ", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Tùy chọn `encoding='utf-8'` làm Python tạo lại file mới", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Mode `'w'` luôn xóa trắng file nếu đã tồn tại; dùng `'a'` để mở file ghi nối thêm vào cuối.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tham số vào chỗ `___` để `json.dumps` giữ nguyên ký tự tiếng Việt có dấu thay vì chuyển thành mã `\\uXXXX`:",
                    "code_snippet": "text = json.dumps(data, ___)",
                    "options_json": None,
                    "correct_answer": "ensure_ascii=False",
                    "explanation_md": "Mặc định `ensure_ascii=True` sẽ escape toàn bộ ký tự ngoài ASCII. Đặt `ensure_ascii=False` để giữ tiếng Việt đẹp.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Tại sao khi mở file văn bản chứa tiếng Việt bằng `open()` trên Windows, ta nên luôn chỉ định `encoding='utf-8'`?",
                    "code_snippet": "with open('notes.txt', 'r', encoding='utf-8') as f:\n    text = f.read()",
                    "options_json": [
                        {"key": "A", "text": "Vì `encoding='utf-8'` giúp tự động chuẩn hóa kiểu xuống dòng `\\r\\n` của Windows thành `\\n` khi đọc file", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Vì Windows mặc định dùng bảng mã cục bộ (như `cp1252`), dễ gây lỗi dấu hoặc `UnicodeDecodeError`", "distractor_error_type": None},
                        {"key": "C", "text": "Vì Python 3 bắt buộc truyền `encoding` khi mở văn bản, nếu bỏ trống sẽ báo lỗi `TypeError`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì mặc định `open()` trên Windows đọc dữ liệu dạng nhị phân `bytes`, không trả về chuỗi `str`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Chỉ định tường minh `encoding='utf-8'` bảo đảm đọc/ghi nhất quán tiếng Việt trên Windows, macOS và Linux.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Trong một Context Manager tự định nghĩa, nếu phương thức `__exit__(self, exc_type, exc_val, exc_tb)` trả về `True` khi thân khối `with` ném ngoại lệ thì điều gì xảy ra?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Ngoại lệ bị chặn lại (suppressed) và chương trình tiếp tục chạy bình thường sau khối `with`", "distractor_error_type": None},
                        {"key": "B", "text": "Ngoại lệ được giữ nguyên và tiếp tục lan truyền ra ngoài khối `with` để nhánh `except` phía trên xử lý", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Python tự động hoàn tác các biến cục bộ và chạy lại toàn bộ thân khối `with` từ đầu thêm một lần", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Python bỏ qua mọi khối `finally` bên ngoài và dừng chương trình ngay bằng mã thoát `SystemExit`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Giá trị trả về truthy từ `__exit__` báo cho Python biết ngoại lệ đã được xử lý và không truyền tiếp ra ngoài; thông thường nên trả `False`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dùng `@contextmanager` sau in ra kết quả nào?",
                    "code_snippet": "from contextlib import contextmanager\n\n@contextmanager\ndef guard():\n    print('1')\n    try:\n        yield 'OK'\n    finally:\n        print('3')\n\ntry:\n    with guard() as v:\n        print(v)\n        raise RuntimeError()\nexcept RuntimeError:\n    print('4')",
                    "options_json": [
                        {"key": "A", "text": "`1`, `OK`, `4` (bỏ qua `3` vì có lỗi)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`1`, `OK`, `4`, `3`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`1`, `OK`, `3`, `4`", "distractor_error_type": None},
                        {"key": "D", "text": "`1`, `3`, `OK`, `4`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Trước `yield` in `1`, thân `with` in `OK` rồi ném `RuntimeError`, khối `finally` trong `guard()` chạy ngay để in `3`, sau đó `except` ngoài bắt lỗi và in `4`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tham số vào chỗ `___` khi mở file ghi CSV bằng `csv.writer`/`csv.DictWriter` để tránh tạo dòng trống thừa xen kẽ trên Windows:",
                    "code_snippet": "with open('report.csv', 'w', ___, encoding='utf-8') as f:\n    writer = csv.writer(f)",
                    "options_json": None,
                    "correct_answer": 'newline="" || newline=\'\'',
                    "explanation_md": "Module `csv` tự quản lý ký tự xuống dòng nên tài liệu chuẩn Python khuyến nghị luôn mở file CSV với `newline=\"\"`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã tuần tự hóa rồi giải tuần tự hóa JSON dưới đây in ra gì?",
                    "code_snippet": "import json\ndata = {1: 'A', 2: 'B'}\nrestored = json.loads(json.dumps(data))\nprint(1 in restored, '1' in restored)",
                    "options_json": [
                        {"key": "A", "text": "`True False`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`True True`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`False True`", "distractor_error_type": None},
                        {"key": "D", "text": "Báo lỗi `TypeError` khi gọi `json.dumps`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Trong chuẩn JSON, mọi khóa của object đều bắt buộc là chuỗi (`str`), nên khóa nguyên `1` được chuyển thành `'1'` sau `dumps`/`loads`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã muốn chuyển chuỗi JSON `raw` thành `dict` nhưng bị văng `AttributeError: 'str' object has no attribute 'read'`. Lỗi ở đâu?",
                    "code_snippet": "import json\nraw = '{\"sku\": \"SP01\", \"qty\": 5}'\nitem = json.load(raw)",
                    "options_json": [
                        {"key": "A", "text": "Chuỗi JSON phải dùng nháy đơn cho tên khóa thay vì nháy kép", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "`json.load()` chỉ nhận đối tượng file (có `.read()`); để phân tích chuỗi `str` phải dùng `json.loads(raw)`", "distractor_error_type": None},
                        {"key": "C", "text": "Phải gọi `open(raw, 'r', encoding='utf-8')` để tạo đối tượng file rồi mới truyền vào `json.load()`", "distractor_error_type": "application"},
                        {"key": "D", "text": "Hàm `json.load()` chỉ đọc được `bytes`, nên phải gọi `raw.encode('utf-8')` trước khi truyền vào", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`json.load(file_obj)` đọc từ file, còn `json.loads(string)` (load string) phân tích chuỗi JSON trong bộ nhớ.",
                    "primary_error_type": "application",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 3.1 (Dự án G3): Đọc và Tổng hợp Doanh thu từ dữ liệu CSV",
                    "problem_md": """### Đề bài
Viết hàm `summarize_sales_csv(csv_text: str) -> dict[str, int]` nhận vào nội dung một file CSV có tiêu đề `category,price,qty` (phân cách bằng dấu phẩy).
- Tính **tổng doanh thu (`int(price) * int(qty)`) theo từng `category`**.
- Bỏ qua các dòng trống nếu có.
- Trả về `dict` có khóa `category` được sắp xếp theo bảng chữ cái A → Z.

### Ví dụ
Input:
```text
category,price,qty
Book,100,2
Pen,10,5
Book,50,1
```
Output: `{'Book': 250, 'Pen': 50}`""",
                    "starter_code": """import csv
import io

def summarize_sales_csv(csv_text: str) -> dict[str, int]:
    # Dùng csv.DictReader(io.StringIO(csv_text.strip())) để đọc và tổng hợp doanh thu
    pass
""",
                    "solution_code": """import csv
import io

def summarize_sales_csv(csv_text: str) -> dict[str, int]:
    totals: dict[str, int] = {}
    cleaned = csv_text.strip()
    if not cleaned:
        return totals
    reader = csv.DictReader(io.StringIO(cleaned))
    for row in reader:
        cat = (row.get("category") or "").strip()
        if not cat:
            continue
        revenue = int(row["price"]) * int(row["qty"])
        totals[cat] = totals.get(cat, 0) + revenue
    return {k: totals[k] for k in sorted(totals)}
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Sử dụng `csv.DictReader(io.StringIO(csv_text.strip()))` để đọc từng dòng thành dictionary.",
                    "hint_level_2": "Ép kiểu `int(row['price']) * int(row['qty'])` và cộng dồn bằng `totals.get(cat, 0) + revenue`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "s='category,price,qty\\nBook,100,2\\nPen,10,5\\nBook,50,1'\nprint(summarize_sales_csv(s))", "expected_output": "{'Book': 250, 'Pen': 50}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 2 danh mục"},
                        {"input_data": "s='category,price,qty\\nTech,500,1'\nprint(summarize_sales_csv(s))", "expected_output": "{'Tech': 500}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: 1 dòng dữ liệu"},
                        {"input_data": "print(summarize_sales_csv(''))", "expected_output": "{}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: CSV rỗng"},
                        {"input_data": "s='category,price,qty\\nC,20,3\\nA,10,4\\nB,15,2\\nA,5,2'\nprint(summarize_sales_csv(s))", "expected_output": "{'A': 50, 'B': 30, 'C': 60}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: sắp xếp khóa A-Z"},
                    ],
                },
                {
                    "title": "Bài tập 3.2: Xây dựng Context Manager bắt & ghi nhật ký thực thi",
                    "problem_md": """### Đề bài
Xây dựng lớp Context Manager `AuditLog`:
- `__init__(self, events: list[str], task_name: str)`: lưu tham chiếu danh sách `events` và `task_name`.
- `__enter__(self)`: thêm `f"START:{self.task_name}"` vào `events` và trả về `self`.
- `__exit__(self, exc_type, exc_val, exc_tb)`:
  - Nếu `exc_type is None`: thêm `f"END:{self.task_name}:OK"` vào `events`.
  - Nếu có lỗi (`exc_type is not None`): thêm `f"END:{self.task_name}:{exc_type.__name__}"` vào `events`.
  - Trả về `False` (không nuốt ngoại lệ).""",
                    "starter_code": """class AuditLog:
    def __init__(self, events: list[str], task_name: str):
        pass

    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
""",
                    "solution_code": """class AuditLog:
    def __init__(self, events: list[str], task_name: str):
        self.events = events
        self.task_name = task_name

    def __enter__(self):
        self.events.append(f"START:{self.task_name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        status = "OK" if exc_type is None else exc_type.__name__
        self.events.append(f"END:{self.task_name}:{status}")
        return False
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Trong `__exit__`, `exc_type` là `None` khi khối `with` chạy không lỗi, và là class ngoại lệ (có `. __name__`) khi có lỗi.",
                    "hint_level_2": "Nhớ `return False` trong `__exit__` để ngoại lệ vẫn được ném ra ngoài bình thường.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "ev=[]\nwith AuditLog(ev, 'sync'):\n    ev.append('WORK')\nprint(ev)", "expected_output": "['START:sync', 'WORK', 'END:sync:OK']", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: chạy thành công"},
                        {"input_data": "ev=[]\ntry:\n    with AuditLog(ev, 'pay'):\n        raise ValueError('bad')\nexcept ValueError:\n    pass\nprint(ev)", "expected_output": "['START:pay', 'END:pay:ValueError']", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chạy gặp ValueError"},
                        {"input_data": "ev=[]\ntry:\n    with AuditLog(ev, 'div'):\n        _ = 1 / 0\nexcept ZeroDivisionError:\n    ev.append('CAUGHT')\nprint(ev)", "expected_output": "['START:div', 'END:div:ZeroDivisionError', 'CAUGHT']", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: xác nhận không nuốt exception"},
                        {"input_data": "ev=[]\nwith AuditLog(ev, 'outer'):\n    with AuditLog(ev, 'inner'):\n        ev.append('RUN')\nprint(ev)", "expected_output": "['START:outer', 'START:inner', 'RUN', 'END:inner:OK', 'END:outer:OK']", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: Context Manager lồng nhau"},
                    ],
                },
                {
                    "title": "Bài tập 3.1b: Lọc dòng nhật ký văn bản (TXT Log Filtering)",
                    "problem_md": """### Đề bài
Viết hàm `filter_log_lines(log_text: str, level: str) -> list[str]` đọc chuỗi nội dung nhiều dòng của file log có dạng `[LEVEL] nội dung`:
- Bỏ qua các dòng trống hoặc chỉ chứa khoảng trắng.
- Chuẩn hóa `level` về chữ in hoa (ví dụ `'error'` → `'ERROR'`).
- Lọc các dòng (sau khi `.strip()`) bắt đầu bằng tiền tố `f"[{level.upper()}]"`, sau đó cắt bỏ tiền tố này và `.strip()` phần thông điệp còn lại.
- Trả về danh sách các thông điệp theo đúng thứ tự xuất hiện.

### Ví dụ
Input:
```text
[INFO] Server started
[ERROR] DB timeout
[WARN] High memory
[ERROR] Disk full
```
Với `level="error"` → `['DB timeout', 'Disk full']`""",
                    "starter_code": """def filter_log_lines(log_text: str, level: str) -> list[str]:
    # Duyệt từng dòng của log_text, lọc theo tiền tố [LEVEL] và trích thông điệp
    pass
""",
                    "solution_code": """def filter_log_lines(log_text: str, level: str) -> list[str]:
    prefix = f"[{level.strip().upper()}]"
    results: list[str] = []
    for raw_line in log_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(prefix):
            results.append(line[len(prefix):].strip())
    return results
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Tạo tiền tố `prefix = f'[{level.strip().upper()}]'` và duyệt từng dòng bằng `log_text.splitlines()`.",
                    "hint_level_2": "Khi `line.startswith(prefix)`, lấy phần thông điệp bằng `line[len(prefix):].strip()`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "txt='[INFO] Started\\n[ERROR] DB timeout\\n[ERROR] Disk full'\nprint(filter_log_lines(txt, 'error'))", "expected_output": "['DB timeout', 'Disk full']", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: lọc mức ERROR không phân biệt hoa thường"},
                        {"input_data": "txt='  [INFO] Ready  \\n\\n[WARN] Slow'\nprint(filter_log_lines(txt, 'INFO'))", "expected_output": "['Ready']", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: bỏ qua dòng trống và khoảng trắng thừa"},
                        {"input_data": "print(filter_log_lines('', 'ERROR'))", "expected_output": "[]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: log rỗng"},
                        {"input_data": "txt='[INFO] A\\n[DEBUG] B\\n[INFO] C'\nprint(filter_log_lines(txt, 'WARN'))", "expected_output": "[]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: không có dòng nào khớp"},
                    ],
                },
                {
                    "title": "Bài tập 3.2b: Chuyển đổi danh sách bản ghi JSON sang định dạng CSV",
                    "problem_md": """### Đề bài
Viết hàm `json_records_to_csv(json_text: str, fieldnames: list[str]) -> str`:
- Phân tích chuỗi JSON `json_text` (chứa danh sách các `dict`) bằng `json.loads`.
- Ghi sang định dạng CSV trong bộ nhớ bằng `io.StringIO` và `csv.DictWriter` với:
  - `fieldnames=fieldnames`
  - `extrasaction="ignore"` (bỏ qua cột thừa không nằm trong `fieldnames`)
  - `restval=""` (điền chuỗi rỗng cho cột bị thiếu)
  - `lineterminator="\\n"`
- Ghi dòng tiêu đề (`writeheader()`) và toàn bộ bản ghi (`writerows(records)`), trả về chuỗi CSV đã xóa ký tự xuống dòng thừa ở cuối (`.rstrip("\\n")`).""",
                    "starter_code": """import csv
import io
import json

def json_records_to_csv(json_text: str, fieldnames: list[str]) -> str:
    # Dùng json.loads, io.StringIO và csv.DictWriter để chuyển đổi JSON -> CSV
    pass
""",
                    "solution_code": """import csv
import io
import json

def json_records_to_csv(json_text: str, fieldnames: list[str]) -> str:
    records = json.loads(json_text)
    buf = io.StringIO()
    writer = csv.DictWriter(
        buf,
        fieldnames=fieldnames,
        extrasaction="ignore",
        restval="",
        lineterminator="\\n",
    )
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue().rstrip("\\n")
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Parse đầu vào bằng `records = json.loads(json_text)` và tạo bộ đệm `buf = io.StringIO()`.",
                    "hint_level_2": "Khởi tạo `csv.DictWriter(buf, fieldnames=fieldnames, extrasaction='ignore', restval='', lineterminator='\\n')`, gọi `writeheader()` và `writerows(records)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "j='[{\"id\":1,\"name\":\"An\"},{\"id\":2,\"name\":\"Binh\"}]'\nprint(json_records_to_csv(j, ['id','name']))", "expected_output": "id,name\n1,An\n2,Binh", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 2 bản ghi đầy đủ cột"},
                        {"input_data": "j='[{\"id\":1,\"name\":\"An\",\"extra\":99},{\"id\":2}]'\nprint(json_records_to_csv(j, ['id','name']))", "expected_output": "id,name\n1,An\n2,", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: bỏ cột thừa và điền rỗng cột thiếu"},
                        {"input_data": "print(json_records_to_csv('[]', ['sku','price']))", "expected_output": "sku,price", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: danh sách JSON rỗng chỉ xuất header"},
                        {"input_data": "j='[{\"name\":\"A, B\",\"qty\":3}]'\nprint(json_records_to_csv(j, ['name','qty']))", "expected_output": "name,qty\n\"A, B\",3", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tự động bọc ngoặc kép giá trị có dấu phẩy"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G3-T2: Exception Handling, Module, Package, venv & pip
        # =====================================================================
        {
            "code": "G3-T2",
            "title": "Exception Handling (try/except/finally), Module, Package & venv/pip",
            "description": "Bắt buộc: Bắt lỗi chính xác theo phân cấp ngoại lệ, tạo Custom Exception, tổ chức dự án đa module và quản lý môi trường ảo venv/pip.",
            "order_index": 2,
            "is_optional": False,
            "prerequisites": ["G3-T1"],
            "lessons": [
                {
                    "title": "Bài 3.3: Exception Handling — try / except / else / finally & Custom Exception",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# Xử lý Ngoại lệ (Exception Handling) chuẩn Production

## 1. Giải thích bản chất
- Trong hệ thống thực tế, dữ liệu từ người dùng/mạng/file luôn có thể lỗi. `try / except / else / finally` giúp chương trình **phản ứng có kiểm soát** thay vì sập (crash).
- **4 khối chức năng rõ ràng:**
  - `try:` Đoạn code có rủi ro phát sinh lỗi.
  - `except SpecificError as e:` Chỉ bắt **đúng loại lỗi dự kiến** để xử lý phù hợp.
  - `else:` Chỉ chạy khi khối `try` **không có bất kỳ lỗi nào**.
  - `finally:` **Luôn luôn chạy** ở cuối cùng (dù có lỗi hay không, kể cả có `return`) để dọn dẹp tài nguyên.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
class InsufficientStockError(Exception):
    \"\"\"Ngoại lệ nghiệp vụ khi tồn kho không đủ để xuất bán.\"\"\"

def safe_parse_positive_int(raw: str) -> int:
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"'{raw}' không phải số nguyên hợp lệ") from exc
    else:
        if value <= 0:
            raise ValueError("Giá trị phải lớn hơn 0")
        return value
    finally:
        pass  # Nơi giải phóng tài nguyên nếu cần

for sample in ["25", "-3", "abc"]:
    try:
        print(f"Input '{sample}' -> OK:", safe_parse_positive_int(sample))
    except ValueError as err:
        print(f"Input '{sample}' -> Lỗi:", err)
```

**Output dự kiến:**
```text
Input '25' -> OK: 25
Input '-3' -> Lỗi: Giá trị phải lớn hơn 0
Input 'abc' -> Lỗi: 'abc' không phải số nguyên hợp lệ
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **KHÔNG BAO GIỜ viết `except: pass` (bare except):** Nó nuốt cả lỗi gõ sai tên biến (`NameError`) lẫn `Ctrl+C` (`KeyboardInterrupt`), biến bug thành "bóng ma" không thể debug!
- **Đặt `except Exception:` lên trước `except ValueError:`:** Nhánh `ValueError` phía sau sẽ không bao giờ chạy vì `ValueError` kế thừa từ `Exception`. Luôn bắt lỗi **cụ thể trước, tổng quát sau**.
- **Best Practice:** Tạo **Custom Exception** (`class OrderNotFoundError(Exception):`) để tầng API/UI phân biệt rõ lỗi nghiệp vụ và trả đúng mã HTTP 400/404.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend (FastAPI/Django):** Bắt lỗi kết nối DB, validation đầu vào, ném HTTPException rõ nghĩa cho frontend.
- **Data / AI:** Khi gọi API LLM bị rate-limit hoặc timeout, bắt riêng `TimeoutError` để retry tự động (exponential backoff).
""",
                },
                {
                    "title": "Bài 3.4: Module, Package, Virtual Environment (venv) và Quản lý thư viện pip",
                    "order_index": 2,
                    "estimated_minutes": 26,
                    "content_md": """# Tổ chức Dự án: Module, Package, `venv` và `pip`

## 1. Giải thích bản chất
- **Module:** Một file `.py` đơn lẻ (ví dụ `pricing.py`) chứa các hàm/lớp liên quan.
- **Package:** Một thư mục chứa nhiều module và file `__init__.py` (ví dụ thư mục `app/services/` của chính SmartLearn!).
- **`if __name__ == "__main__":`:** Cổng bảo vệ giúp code chạy thử nghiệm chỉ thực thi khi chạy trực tiếp file đó, **không chạy ngoài ý muốn** khi file bị `import` từ module khác.
- **Virtual Environment (`venv`) & `pip`:** Cô lập toàn bộ thư viện của từng dự án để dự án A (dùng PyTorch 2.2) không xung đột phiên bản với dự án B (dùng TensorFlow).

## 2. Quy trình chuẩn khởi tạo dự án Python thực tế

```python
# --- Cấu trúc thư mục chuẩn của một dự án Python ---
# my_project/
# ├── .venv/                 # Môi trường ảo (KHÔNG commit lên Git!)
# ├── requirements.txt       # Khóa danh sách thư viện cần cài
# ├── app/
# │   ├── __init__.py
# │   ├── models.py
# │   └── services/
# │       ├── __init__.py
# │       └── inventory.py
# └── main.py

# Trong app/services/inventory.py:
def calc_stock_value(price: int, qty: int) -> int:
    return price * qty

if __name__ == "__main__":
    # Chỉ chạy khi gọi trực tiếp: python app/services/inventory.py
    print("Self-test:", calc_stock_value(50_000, 4))
```

**Lệnh terminal tạo môi trường ảo & cài thư viện:**
```bash
# 1. Tạo môi trường ảo
python -m venv .venv

# 2. Kích hoạt (Windows PowerShell / Linux-macOS)
.venv\\Scripts\\Activate.ps1
# source .venv/bin/activate

# 3. Cài đặt và lưu danh sách thư viện
pip install fastapi sqlalchemy pytest
pip freeze > requirements.txt
pip install -r requirements.txt
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Đặt tên file trùng thư viện chuẩn:** Đặt tên file là `random.py` hoặc `json.py` khiến `import random` import nhầm chính file của bạn → `AttributeError`!
- **Dùng `from math import *`:** Làm ô nhiễm namespace, không biết hàm đang gọi đến từ đâu. Hãy import tường minh: `from math import sqrt, isclose`.
- **Commit thư mục `.venv/` lên Git:** Làm repo phình hàng trăm MB; luôn thêm `.venv/` vào `.gitignore`.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong khối `try / except / else / finally`, khối lệnh nào **LUÔN LUÔN** được thực thi bất kể có lỗi hay không?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`finally`", "distractor_error_type": None},
                        {"key": "B", "text": "`else`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`except`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Không có khối nào nếu xảy ra `return` trong `try`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`finally` luôn được chạy trước khi rời khối `try`, kể cả khi có exception hoặc lệnh `return`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Mục đích chính của đoạn kiểm tra `if __name__ == '__main__':` trong một file Python là gì?",
                    "code_snippet": "if __name__ == '__main__':\n    run_demo()",
                    "options_json": [
                        {"key": "A", "text": "Chỉ chạy `run_demo()` khi thực thi trực tiếp file đó, không chạy khi file bị `import` từ nơi khác", "distractor_error_type": None},
                        {"key": "B", "text": "Bắt buộc khai báo để Python nhận diện điểm bắt đầu chương trình giống như hàm `main()`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Giới hạn phạm vi để các module ngoài không thể gọi `run_demo()` sau khi đã `import` file", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Ngăn Python biên dịch lại file thành bytecode `.pyc` trong thư mục `__pycache__` khi chạy", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khi chạy trực tiếp, `__name__ == '__main__'`. Khi được import như module, `__name__` mang tên module đó.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra chuỗi ký tự nào?",
                    "code_snippet": "log = []\ntry:\n    x = int('10')\n    log.append('T')\nexcept ValueError:\n    log.append('E')\nelse:\n    log.append('L')\nfinally:\n    log.append('F')\nprint(''.join(log))",
                    "options_json": [
                        {"key": "A", "text": "`TLF`", "distractor_error_type": None},
                        {"key": "B", "text": "`TF`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`TEF`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`TL`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`int('10')` không lỗi -> chạy `T` -> bỏ qua `except` -> chạy `else` (`L`) -> luôn chạy `finally` (`F`) -> `TLF`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã muốn xử lý riêng lỗi chia cho 0 bằng thông báo `'DIV0'`, nhưng khi chạy `1 / 0` nó lại in ra `'OTHER'`. Tại sao?",
                    "code_snippet": "try:\n    _ = 1 / 0\nexcept Exception:\n    print('OTHER')\nexcept ZeroDivisionError:\n    print('DIV0')",
                    "options_json": [
                        {"key": "A", "text": "`except Exception:` quá rộng bị đặt lên trước `ZeroDivisionError`, nên đã bắt mất ngoại lệ trước", "distractor_error_type": None},
                        {"key": "B", "text": "`ZeroDivisionError` không kế thừa từ `Exception` mà nằm cùng cấp với `BaseException`, nên luôn bị bỏ qua", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Trong Python, một khối `try` chỉ được phép có duy nhất một nhánh `except`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Mỗi nhánh `except` bắt buộc có `as err` để Python phân biệt loại lỗi", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Luôn đặt lớp ngoại lệ **cụ thể (`ZeroDivisionError`) lên trên** lớp cha tổng quát (`Exception`).",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Lập trình viên tạo file tên là `json.py` trong thư mục dự án rồi viết `import json; json.loads('{}')`, lập tức gặp `AttributeError: partially initialized module 'json'`. Nguyên nhân là gì?",
                    "code_snippet": "# File: json.py\nimport json\nprint(json.loads('{}'))",
                    "options_json": [
                        {"key": "A", "text": "Tên file `json.py` trùng với thư viện chuẩn nên Python import nhầm chính nó (module shadowing)", "distractor_error_type": None},
                        {"key": "B", "text": "Thư viện `json` cần cài đặt thêm bằng lệnh `pip install json`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Tên hàm đúng để đọc chuỗi JSON là `json.parse('{}')` chứ không phải `json.loads('{}')`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Thiếu khối bảo vệ `if __name__ == '__main__':` khiến file tự chạy lại mã nguồn và báo lỗi vòng lặp import", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Python tìm module trong thư mục hiện tại trước thư viện chuẩn. Không bao giờ đặt tên file trùng module chuẩn như `json.py`, `random.py`, `csv.py`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền từ khóa vào chỗ `___` để chủ động ném ra ngoại lệ `ValueError` khi `amount <= 0`:",
                    "code_snippet": "if amount <= 0:\n    ___ ValueError('Số tiền phải dương')",
                    "options_json": None,
                    "correct_answer": "raise",
                    "explanation_md": "Python dùng từ khóa `raise` (khác với `throw` trong Java/JS) để phát sinh ngoại lệ.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Khi chia sẻ mã nguồn Python lên Git, cách làm chuẩn để đồng đội cài đúng thư viện của dự án là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Nén và commit toàn bộ thư mục `.venv/` lên GitHub để đồng đội dùng ngay không cần cài gói", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Loại `.venv/` khỏi Git và lưu danh sách gói vào `requirements.txt` để cài qua `pip install -r requirements.txt`", "distractor_error_type": None},
                        {"key": "C", "text": "Xuất danh sách gói từ môi trường Python toàn cục của máy rồi commit cùng mã nguồn trong thư mục `src/`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Gọi `subprocess.run(['pip', 'install', ...])` ở đầu `main.py` để tự cài gói mỗi lần khởi chạy", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Thư mục `.venv/` rất nặng và phụ thuộc hệ điều hành; chỉ cần chia sẻ `requirements.txt` để mỗi máy tự tái tạo môi trường ảo sạch.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Vì sao viết khối `except: pass` (bare except) bị coi là thói quen xấu nghiêm trọng trong phần mềm thực tế?",
                    "code_snippet": "try:\n    process_order(order)\nexcept:\n    pass",
                    "options_json": [
                        {"key": "A", "text": "Vì cú pháp Python 3 cấm dùng `pass` đứng riêng trong nhánh `except`, bắt buộc phải có lệnh ghi log hoặc dùng `raise` lại", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "Vì bare `except:` ép Python quét ngược toàn bộ ngăn xếp ở mọi lượt lặp, ngay cả khi không hề phát sinh ngoại lệ nào", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Vì nó nuốt cả lỗi lập trình (`NameError`, `TypeError`) và tín hiệu hệ thống (`KeyboardInterrupt`), làm mất dấu vết lỗi", "distractor_error_type": None},
                        {"key": "D", "text": "Vì bare `except:` chỉ bắt được lỗi kế thừa từ `ValueError` và bỏ qua lỗi hệ thống hay lỗi đọc/ghi file", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Bare `except:` bắt mọi `BaseException` (gồm cả `Ctrl+C` và lỗi chính tả tên biến). Luôn bắt đúng loại ngoại lệ cụ thể và ghi log rõ ràng.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã `try / except / else / finally` dưới đây in ra chuỗi nào khi gọi `int('abc')`?",
                    "code_snippet": "trace = []\ntry:\n    val = int('abc')\n    trace.append('A')\nexcept ValueError:\n    trace.append('B')\nelse:\n    trace.append('C')\nfinally:\n    trace.append('D')\nprint('-'.join(trace))",
                    "options_json": [
                        {"key": "A", "text": "`A-B-D`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`B-C-D`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`B-D`", "distractor_error_type": None},
                        {"key": "D", "text": "`A-C-D`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`int('abc')` ném `ValueError` ngay lập tức nên bỏ qua `'A'` và nhảy vào `except` (`'B'`), không chạy `else` (`'C'`), rồi luôn chạy `finally` (`'D'`) → `B-D`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền cú pháp vào chỗ `___` để bắt đồng thời hai ngoại lệ `ValueError` và `KeyError` trong cùng một nhánh `except`:",
                    "code_snippet": "try:\n    total = int(record['amount'])\nexcept ___ as err:\n    print('Dữ liệu lỗi:', err)",
                    "options_json": None,
                    "correct_answer": "(ValueError, KeyError) || (KeyError, ValueError)",
                    "explanation_md": "Trong Python 3, khi bắt nhiều loại ngoại lệ trong cùng nhánh `except`, ta gom chúng vào một `tuple`: `except (ValueError, KeyError) as err:`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã định nghĩa Custom Exception dưới đây in ra gì?",
                    "code_snippet": "class QuotaError(Exception):\n    pass\n\ndef check(n):\n    if n > 5:\n        raise QuotaError(f'LIMIT:{n}')\n    return 'OK'\n\ntry:\n    print(check(8))\nexcept QuotaError as e:\n    print('CAUGHT', e)",
                    "options_json": [
                        {"key": "A", "text": "`OK`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`CAUGHT LIMIT:8`", "distractor_error_type": None},
                        {"key": "C", "text": "`LIMIT:8`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError` vì `QuotaError` không định nghĩa `__init__`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`QuotaError` kế thừa đầy đủ `__init__` và `__str__` từ `Exception`, nên `check(8)` ném `QuotaError('LIMIT:8')` và nhánh `except` in `CAUGHT LIMIT:8`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã bắt 2 ngoại lệ trong Python 3 dưới đây bị lỗi `SyntaxError` ngay khi phân tích cú pháp. Lỗi ở đâu?",
                    "code_snippet": "try:\n    x = int(data['qty'])\nexcept ValueError, KeyError:\n    x = 0",
                    "options_json": [
                        {"key": "A", "text": "Trong Python 3, khi liệt kê nhiều ngoại lệ cùng lúc bắt buộc phải khai báo biến nhận lỗi `as e` ở cuối dòng `except`", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "Thiếu dấu ngoặc tròn bao quanh nhiều ngoại lệ; phải viết `except (ValueError, KeyError):`", "distractor_error_type": None},
                        {"key": "C", "text": "`ValueError` và `KeyError` khác nhánh kế thừa nên không thể xử lý chung trong cùng một khối `except`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Không được phép gán lại biến `x = 0` trong nhánh `except`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Python 3 yêu cầu gói nhiều lớp ngoại lệ thành `tuple` trong ngoặc tròn: `except (ValueError, KeyError):`.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 3.3: Chuyển đổi & phân loại dữ liệu giá an toàn với try/except/else",
                    "problem_md": """### Đề bài
Viết hàm `parse_positive_prices(raw_items: list[str]) -> tuple[list[float], list[str]]` xử lý danh sách giá sản phẩm nhập thô từ nhiều nguồn:
- Duyệt từng chuỗi `s` trong `raw_items`:
  - Thử chuyển sang `float(s.strip())`.
  - Nếu chuyển thất bại (`ValueError`) hoặc giá `<= 0`, đưa `s` vào danh sách `invalid`.
  - Nếu hợp lệ (`> 0`), đưa giá `float` đã làm tròn 2 chữ số vào danh sách `valid`.
- Trả về cặp `(valid, invalid)`.

### Ví dụ
- `parse_positive_prices(["10.5", "abc", "-5", "20"])` → `([10.5, 20.0], ['abc', '-5'])`""",
                    "starter_code": """def parse_positive_prices(raw_items: list[str]) -> tuple[list[float], list[str]]:
    # Dùng try/except ValueError để tách danh sách hợp lệ và không hợp lệ
    pass
""",
                    "solution_code": """def parse_positive_prices(raw_items: list[str]) -> tuple[list[float], list[str]]:
    valid: list[float] = []
    invalid: list[str] = []
    for raw in raw_items:
        try:
            val = float(raw.strip())
            if val <= 0:
                raise ValueError("Non-positive")
        except (ValueError, AttributeError):
            invalid.append(raw)
        else:
            valid.append(round(val, 2))
    return valid, invalid
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Bọc `float(raw.strip())` trong `try ... except ValueError:`.",
                    "hint_level_2": "Kiểm tra thêm điều kiện `val <= 0` để đẩy các số âm hoặc 0 vào `invalid`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(parse_positive_prices(['10.5', 'abc', '-5', '20']))", "expected_output": "([10.5, 20.0], ['abc', '-5'])", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: hỗn hợp hợp lệ và lỗi"},
                        {"input_data": "print(parse_positive_prices(['0', '  3.456 ']))", "expected_output": "([3.46], ['0'])", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: biên 0 và làm tròn"},
                        {"input_data": "print(parse_positive_prices([]))", "expected_output": "([], [])", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: danh sách rỗng"},
                        {"input_data": "print(parse_positive_prices(['x', 'y']))", "expected_output": "([], ['x', 'y'])", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: toàn bộ không hợp lệ"},
                    ],
                },
                {
                    "title": "Bài tập 3.4: Áp dụng giảm giá an toàn với Custom Exception (InvalidDiscountError)",
                    "problem_md": """### Đề bài
1. Tạo ngoại lệ tùy chỉnh `InvalidDiscountError(Exception)`.
2. Viết hàm `apply_discount(price: float, percent: float) -> float`:
   - Nếu `price < 0` hoặc không thỏa `0 <= percent <= 100`, ném ra `InvalidDiscountError`.
   - Ngược lại trả về giá sau giảm làm tròn 2 chữ số thập phân.

### Ràng buộc dữ liệu
- `price >= 0` và `0 <= percent <= 100` là các giá trị hợp lệ.

### Ví dụ
- `apply_discount(200, 15)` → `170.0`
- `apply_discount(100, 120)` → ném `InvalidDiscountError`""",
                    "starter_code": """class InvalidDiscountError(Exception):
    pass

def apply_discount(price: float, percent: float) -> float:
    # Kiểm tra hợp lệ, raise InvalidDiscountError nếu sai, ngược lại trả giá sau giảm
    pass
""",
                    "solution_code": """class InvalidDiscountError(Exception):
    pass

def apply_discount(price: float, percent: float) -> float:
    if price < 0 or not (0 <= percent <= 100):
        raise InvalidDiscountError("Giá hoặc phần trăm giảm giá không hợp lệ")
    return round(price * (1 - percent / 100), 2)
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Kiểm tra `price < 0 or not (0 <= percent <= 100)` rồi gọi `raise InvalidDiscountError(...)`.",
                    "hint_level_2": "Công thức giá sau giảm: `round(price * (1 - percent / 100), 2)`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(apply_discount(200, 15))", "expected_output": "170.0", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: giảm 15%"},
                        {"input_data": "try:\n    apply_discount(100, 120)\nexcept InvalidDiscountError:\n    print('CAUGHT')", "expected_output": "CAUGHT", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: percent > 100"},
                        {"input_data": "try:\n    apply_discount(-10, 10)\nexcept InvalidDiscountError:\n    print('NEG_PRICE')", "expected_output": "NEG_PRICE", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: giá âm"},
                        {"input_data": "print(apply_discount(99.99, 0), apply_discount(99.99, 100))", "expected_output": "99.99 0.0", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: biên 0% và 100%"},
                    ],
                },
                {
                    "title": "Bài tập 3.3b: Phép chia an toàn từ từ điển (Multi-Exception Handling)",
                    "problem_md": """### Đề bài
Viết hàm `safe_divide_mapping(data: dict, key_a: str, key_b: str) -> str` thực hiện phép chia `data[key_a] / data[key_b]` có xử lý ngoại lệ rõ ràng:
- Nếu thành công: trả về chuỗi kết quả định dạng 2 chữ số thập phân `f"{val:.2f}"`.
- Nếu thiếu khóa `key_a` hoặc `key_b` (`KeyError`): trả về `"MISSING_KEY"`.
- Nếu chia cho 0 (`ZeroDivisionError`): trả về `"DIV_ZERO"`.
- Nếu giá trị không phải kiểu số chia được (`TypeError`): trả về `"TYPE_ERROR"`.""",
                    "starter_code": """def safe_divide_mapping(data: dict, key_a: str, key_b: str) -> str:
    # Dùng try với các nhánh except cụ thể cho KeyError, ZeroDivisionError, TypeError
    pass
""",
                    "solution_code": """def safe_divide_mapping(data: dict, key_a: str, key_b: str) -> str:
    try:
        result = data[key_a] / data[key_b]
    except KeyError:
        return "MISSING_KEY"
    except ZeroDivisionError:
        return "DIV_ZERO"
    except TypeError:
        return "TYPE_ERROR"
    else:
        return f"{result:.2f}"
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Đặt `result = data[key_a] / data[key_b]` trong khối `try:` và tách 3 nhánh `except` riêng biệt.",
                    "hint_level_2": "Trong nhánh `else:`, định dạng kết quả bằng `f\"{result:.2f}\"`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(safe_divide_mapping({'a': 10, 'b': 4}, 'a', 'b'))", "expected_output": "2.50", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: phép chia hợp lệ"},
                        {"input_data": "print(safe_divide_mapping({'a': 10, 'b': 0}, 'a', 'b'))", "expected_output": "DIV_ZERO", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chia cho 0"},
                        {"input_data": "print(safe_divide_mapping({'a': 10}, 'a', 'b'))", "expected_output": "MISSING_KEY", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: thiếu khóa"},
                        {"input_data": "print(safe_divide_mapping({'a': '10', 'b': 2}, 'a', 'b'))", "expected_output": "TYPE_ERROR", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: sai kiểu dữ liệu"},
                    ],
                },
                {
                    "title": "Bài tập 3.4b: Phân tích tệp requirements.txt với Custom Exception",
                    "problem_md": """### Đề bài
1. Tạo ngoại lệ tùy chỉnh `RequirementFormatError(Exception)`.
2. Viết hàm `parse_requirements(req_text: str) -> dict[str, str]` phân tích nội dung file `requirements.txt`:
   - Duyệt từng dòng: cắt bỏ phần ghi chú bắt đầu từ `#` (nếu có) và `.strip()`. Bỏ qua dòng rỗng sau khi cắt.
   - Nếu dòng có `==`: tách thành `(pkg, ver)` theo `==` đầu tiên; cả `pkg` và `ver` (sau `.strip()`) đều phải khác rỗng và không chứa khoảng trắng, ngược lại `raise RequirementFormatError`.
   - Nếu dòng không có `==`: coi `pkg = line`, `ver = "latest"`; nếu `pkg` chứa khoảng trắng hoặc ký tự `=` thì `raise RequirementFormatError`.
   - Chuẩn hóa tên gói `pkg` về chữ thường (`lower()`).
   - Trả về `dict` có các khóa `pkg` được sắp xếp theo bảng chữ cái A → Z.""",
                    "starter_code": """class RequirementFormatError(Exception):
    pass


def parse_requirements(req_text: str) -> dict[str, str]:
    # Bỏ comment '#', kiểm tra cú pháp pkg==ver hoặc pkg, raise RequirementFormatError nếu sai
    pass
""",
                    "solution_code": """class RequirementFormatError(Exception):
    pass


def parse_requirements(req_text: str) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for raw_line in req_text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if "==" in line:
            pkg, ver = line.split("==", 1)
            pkg = pkg.strip().lower()
            ver = ver.strip()
            if not pkg or not ver or (" " in pkg) or (" " in ver) or ("=" in ver):
                raise RequirementFormatError(f"Dòng không hợp lệ: {raw_line}")
        else:
            if (" " in line) or ("=" in line):
                raise RequirementFormatError(f"Dòng không hợp lệ: {raw_line}")
            pkg = line.lower()
            ver = "latest"
        parsed[pkg] = ver
    return {k: parsed[k] for k in sorted(parsed)}
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Loại bỏ comment bằng `raw_line.split('#', 1)[0].strip()` trước khi kiểm tra `'==' in line`.",
                    "hint_level_2": "Kiểm tra rỗng, khoảng trắng và dấu `=` thừa để ném `RequirementFormatError`, cuối cùng sắp xếp dict bằng `sorted(parsed)`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "txt='# core\\nFastAPI==0.115.0\\npytest # test runner'\nprint(parse_requirements(txt))", "expected_output": "{'fastapi': '0.115.0', 'pytest': 'latest'}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: có comment, khóa phiên bản và latest"},
                        {"input_data": "try:\n    parse_requirements('fastapi==')\nexcept RequirementFormatError:\n    print('BAD_FMT')", "expected_output": "BAD_FMT", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: thiếu số phiên bản sau =="},
                        {"input_data": "try:\n    parse_requirements('bad pkg name')\nexcept RequirementFormatError:\n    print('SPACE_ERR')", "expected_output": "SPACE_ERR", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: tên gói chứa khoảng trắng"},
                        {"input_data": "txt='uvicorn==0.30.0\\nalembic==1.13.0\\n\\n# end'\nprint(parse_requirements(txt))", "expected_output": "{'alembic': '1.13.0', 'uvicorn': '0.30.0'}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: sắp xếp khóa A-Z và bỏ dòng trống"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G3-T3: OOP (Class, Object, __init__, Encapsulation, Inheritance, Polymorphism)
        # =====================================================================
        {
            "code": "G3-T3",
            "title": "Lập trình Hướng đối tượng (OOP): Class, __init__, Đóng gói, Kế thừa & Đa hình",
            "description": "Bắt buộc: Thiết kế mô hình hướng đối tượng chuẩn Python: Class, Object, self, @property đóng gói, super() kế thừa và đa hình.",
            "order_index": 3,
            "is_optional": False,
            "prerequisites": ["G3-T2"],
            "lessons": [
                {
                    "title": "Bài 3.5: Class, Object, Constructor __init__ và Tham chiếu self",
                    "order_index": 1,
                    "estimated_minutes": 30,
                    "content_md": """# Class, Object, `__init__` và `self` trong Python

## 1. Giải thích bản chất
- **Class (Lớp):** Bản thiết kế định nghĩa **dữ liệu (thuộc tính)** và **hành vi (phương thức)** của một thực thể.
- **Object (Đối tượng / Instance):** Thực thể cụ thể được tạo ra từ bản thiết kế đó (mỗi đối tượng có vùng dữ liệu riêng trong RAM).
- **`__init__(self, ...)`:** Hàm khởi tạo tự động chạy khi tạo object mới.
- **`self`:** Tham chiếu tới **chính đối tượng hiện tại** đang gọi phương thức.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
class Product:
    currency = "VNĐ"  # Class attribute: dùng chung cho mọi sản phẩm

    def __init__(self, sku: str, name: str, price: int, stock: int = 0) -> None:
        # Instance attributes: riêng từng sản phẩm
        self.sku = sku
        self.name = name
        self.price = price
        self.stock = stock

    def restock(self, qty: int) -> None:
        if qty <= 0:
            raise ValueError("Số lượng nhập kho phải dương")
        self.stock += qty

    def summary(self) -> str:
        return f"[{self.sku}] {self.name} - {self.price:,} {self.currency} (Tồn: {self.stock})"

p1 = Product("PY01", "Sách Python AI", 180_000, 10)
p1.restock(5)
print(p1.summary())
```

**Output dự kiến:**
```text
[PY01] Sách Python AI - 180,000 VNĐ (Tồn: 15)
```

## 3. Ví dụ chạy từng bước: Theo dõi trạng thái nhiều Object độc lập

```python
class BankWallet:
    def __init__(self, owner: str, balance: int = 0) -> None:
        self.owner = owner
        self.balance = balance
        self.history: list[str] = []  # Khởi tạo trong __init__ để mỗi ví có list riêng!

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải > 0")
        self.balance += amount
        self.history.append(f"+{amount}")

    def withdraw(self, amount: int) -> bool:
        if amount <= 0 or amount > self.balance:
            self.history.append(f"FAILED:{amount}")
            return False
        self.balance -= amount
        self.history.append(f"-{amount}")
        return True

w1 = BankWallet("An", 100)
w2 = BankWallet("Bình", 50)
w1.deposit(40)
ok_w1 = w1.withdraw(90)
ok_w2 = w2.withdraw(80)

print(w1.owner, w1.balance, ok_w1, w1.history)
print(w2.owner, w2.balance, ok_w2, w2.history)
```

**Output dự kiến:**
```text
An 50 True ['+40', '-90']
Bình 50 False ['FAILED:80']
```

**Bảng Trace từng bước (tách biệt bộ nhớ `self`):**

| Bước lệnh | `w1.balance` / `w1.history` | `w2.balance` / `w2.history` | Giải thích |
|---|---|---|---|
| `w1 = BankWallet("An", 100)` | `100` / `[]` | *(chưa tạo)* | Python tự truyền `w1` vào `self` |
| `w2 = BankWallet("Bình", 50)` | `100` / `[]` | `50` / `[]` | `w2` có vùng nhớ & `history` riêng biệt |
| `w1.deposit(40)` | `140` / `['+40']` | `50` / `[]` | Chỉ `w1` thay đổi; `w2` không ảnh hưởng |
| `w1.withdraw(90)` | `50` / `['+40', '-90']` | `50` / `[]` | Đủ số dư → trừ tiền, trả về `True` |
| `w2.withdraw(80)` | `50` / `['+40', '-90']` | `50` / `['FAILED:80']` | Vượt số dư → giữ nguyên `50`, trả `False` |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên tham số `self`** ở đầu phương thức instance → `TypeError: takes 0 positional arguments but 1 was given`.
- **Viết nhầm `_init_` (1 gạch dưới)** thay vì `__init__` (2 gạch dưới mỗi bên) → hàm khởi tạo không hề chạy!
- **Khai báo `items = []` hoặc `history = []` ở mức Class Attribute:** Mọi object sẽ dùng CHUNG một danh sách! Luôn khởi tạo danh sách/từ điển bên trong `__init__` bằng `self.history = []`.
- **Gán `self.currency = "USD"` tưởng rằng đổi cho mọi object:** Thực tế lệnh đó chỉ tạo một *instance attribute* mới che khuất class attribute trên riêng object đó; muốn đổi chung phải ghi `Product.currency = "USD"`.
- **Best Practice:** Khi chỉ cần lớp chứa dữ liệu thuần không nhiều logic phức tạp, ở Lớp 4 bạn sẽ dùng `@dataclass` để khỏi viết lặp `__init__` và `__repr__`.
""",
                },
                {
                    "title": "Bài 3.6: 3 Trụ cột OOP — Encapsulation (@property), Inheritance & Polymorphism",
                    "order_index": 2,
                    "estimated_minutes": 32,
                    "content_md": """# Đóng gói (Encapsulation), Kế thừa (Inheritance) & Đa hình (Polymorphism)

## 1. Giải thích bản chất
- **Đóng gói (Encapsulation):** Bảo vệ dữ liệu nội bộ (`_balance`, `_price`) và kiểm soát tính hợp lệ khi đọc/ghi qua **`@property`** và **`@<attr>.setter`**.
- **Kế thừa (Inheritance):** Lớp con tái sử dụng và mở rộng thuộc tính/phương thức từ lớp cha bằng **`super()`**.
- **Đa hình (Polymorphism):** Nhiều lớp con cài đặt chung một tên phương thức (ví dụ `.calculate_fee()`), giúp hàm xử lý tổng quát không cần chuỗi `if/elif` rườm rà.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
class PaymentMethod:
    def __init__(self, amount: float) -> None:
        self.amount = amount  # Gọi qua setter để kiểm tra hợp lệ ngay

    @property
    def amount(self) -> float:
        return self._amount

    @amount.setter
    def amount(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Số tiền thanh toán phải lớn hơn 0")
        self._amount = float(value)

    def fee(self) -> float:
        return 0.0

class CardPayment(PaymentMethod):
    def __init__(self, amount: float, rate: float = 0.02) -> None:
        super().__init__(amount)
        self.rate = rate

    def fee(self) -> float:  # Ghi đè (Override) -> Đa hình
        return round(self.amount * self.rate, 2)

class BankTransfer(PaymentMethod):
    def fee(self) -> float:
        return 5.0  # Phí cố định

payments: list[PaymentMethod] = [CardPayment(1000), BankTransfer(1000)]
for p in payments:
    print(f"{type(p).__name__}: tiền={p.amount}, phí={p.fee()}")
```

**Output dự kiến:**
```text
CardPayment: tiền=1000.0, phí=20.0
BankTransfer: tiền=1000.0, phí=5.0
```

## 3. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Mọi ORM Model trong SQLAlchemy (`class Course(Base):`) đều là OOP kế thừa.
- **Data / AI:** Mọi mô hình PyTorch (`class MyNet(nn.Module):`) và Estimator của scikit-learn đều kế thừa lớp cha và ghi đè `.forward()` / `.fit()` / `.predict()` (Đa hình)!
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Hàm `super().__init__(...)` trong lớp con dùng để làm gì?",
                    "code_snippet": "class Dog(Animal):\n    def __init__(self, name, breed):\n        super().__init__(name)\n        self.breed = breed",
                    "options_json": [
                        {"key": "A", "text": "Gọi hàm khởi tạo của lớp cha (`Animal`) để tái sử dụng logic khởi tạo thuộc tính", "distractor_error_type": None},
                        {"key": "B", "text": "Tạo một bản sao độc lập của đối tượng lớp con để không làm thay đổi trạng thái lớp cha", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Ngăn không cho lớp con kế thừa các thuộc tính mặc định đã khai báo sẵn trong lớp cha", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Chuyển đổi hàm `__init__` của lớp cha thành `@staticmethod` để gọi trực tiếp không cần `self`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`super()` trả về đối tượng ủy quyền tới lớp cha theo MRO, giúp gọi `Animal.__init__` sạch sẽ không lặp code.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dưới đây (dùng Class Attribute kiểu `list`) in ra gì?",
                    "code_snippet": "class Cart:\n    items = []\n\nc1 = Cart()\nc2 = Cart()\nc1.items.append('Book')\nprint(c2.items)",
                    "options_json": [
                        {"key": "A", "text": "`['Book']`", "distractor_error_type": None},
                        {"key": "B", "text": "`[]`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Báo lỗi `AttributeError`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`None`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`items = []` là Class Attribute nên `c1` và `c2` trỏ chung 1 danh sách! Phải khởi tạo `self.items = []` trong `__init__`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Decorator `@property` kết hợp `@<name>.setter` trong Python phục vụ trực tiếp cho trụ cột OOP nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Đóng gói (Encapsulation) — kiểm soát và kiểm tra hợp lệ khi đọc/ghi thuộc tính", "distractor_error_type": None},
                        {"key": "B", "text": "Kế thừa (Inheritance) — tự động chia sẻ toàn bộ thuộc tính từ lớp cha xuống các lớp con", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Đa hình (Polymorphism) — cho phép nhiều lớp khác nhau định nghĩa cùng một tên phương thức", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Trừu tượng hóa (Abstraction) — ép lớp con phải cài đặt phương thức chưa có phần thân", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`@property` cho phép giữ cú pháp truy cập tự nhiên `obj.price = 100` trong khi vẫn ẩn và kiểm tra bất biến qua setter.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Khi gọi `acc.info()`, Python báo `TypeError: Account.info() takes 0 positional arguments but 1 was given`. Lỗi ở đâu?",
                    "code_snippet": "class Account:\n    def __init__(self, owner):\n        self.owner = owner\n    def info():\n        return self.owner",
                    "options_json": [
                        {"key": "A", "text": "Phương thức `info()` thiếu tham số `self` ở đầu (`def info(self):`)", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm `__init__` phải kết thúc bằng `return self` để đối tượng giữ được tham chiếu khi gọi `info()`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Thiếu decorator `@staticmethod` phía trên `def info():` nên Python vẫn truyền đối tượng `acc` vào hàm", "distractor_error_type": "application"},
                        {"key": "D", "text": "Tên phương thức `info` trùng với hàm tích hợp", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khi gọi `acc.info()`, Python tự truyền `acc` làm đối số thứ nhất (`self`). Định nghĩa `def info():` không nhận đối số nào nên văng `TypeError`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Setter dưới đây bị lỗi `RecursionError` ngay khi gán `p.price = 50`. Vì sao?",
                    "code_snippet": "class Product:\n    @property\n    def price(self):\n        return self._price\n    @price.setter\n    def price(self, val):\n        self.price = val",
                    "options_json": [
                        {"key": "A", "text": "Gán `self.price = val` trong setter gọi đệ quy chính nó; phải lưu vào `self._price = val`", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm setter thiếu lệnh `return val` ở cuối nên Python không biết điểm dừng và tiếp tục gọi lại hàm cũ", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Không được đặt trùng tên `price` cho `@property` và `@price.setter`; cần đổi tên thành `set_price`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Thiếu hàm `__init__` để khởi tạo sẵn thuộc tính `_price` cho lớp", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trong `@price.setter`, gán `self.price = val` sẽ lại kích hoạt chính setter `price` lặp vô tận. Phải lưu vào thuộc tính nội bộ `self._price = val`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền lệnh gọi vào chỗ `___` để lớp con `Manager` khởi tạo thuộc tính `name` thông qua lớp cha `Employee`:",
                    "code_snippet": "class Manager(Employee):\n    def __init__(self, name: str, level: int):\n        ___\n        self.level = level",
                    "options_json": None,
                    "correct_answer": "super().__init__(name)",
                    "explanation_md": "`super().__init__(name)` gọi hàm khởi tạo của lớp cha `Employee`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Sự khác biệt cơ bản giữa **Class Attribute** và **Instance Attribute** trong Python là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Class Attribute dùng chung cho mọi đối tượng thuộc lớp; Instance Attribute (gán qua `self.x`) thuộc riêng từng đối tượng", "distractor_error_type": None},
                        {"key": "B", "text": "Class Attribute chỉ truy cập được thông qua tên lớp (`Cls.x`), không đọc được qua đối tượng cụ thể (`obj.x`)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Class Attribute luôn bị khóa ở chế độ chỉ đọc (immutable), còn Instance Attribute có thể gán lại giá trị mới", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Instance Attribute được cấp phát khi khai báo lớp và lưu trên lớp, còn Class Attribute sinh ra khi gọi `__init__`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Class Attribute khai báo trực tiếp trong thân `class` và chia sẻ chung; Instance Attribute gắn vào từng `self` trong `__init__`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Tính **Đa hình (Polymorphism)** giúp mã nguồn dễ bảo trì hơn như thế nào khi bổ sung loại đối tượng mới (ví dụ thêm `EWalletPayment(PaymentMethod)`)?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Tự động thay thế và vô hiệu hóa mọi lớp con cũ cùng kế thừa `PaymentMethod` để tránh trùng lặp trong mã nguồn", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Hàm xử lý tổng quát chỉ cần gọi chung `p.fee()` mà không phải sửa hay thêm nhánh `if isinstance(...)` mới", "distractor_error_type": None},
                        {"key": "C", "text": "Cho phép lớp con bỏ qua hàm `__init__` và tự sao chép toàn bộ trạng thái nội bộ từ các lớp anh em khác", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Tự động chuyển đổi mọi thuộc tính công khai của lớp con thành riêng tư để tránh xung đột khi gọi phương thức", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Nhờ Đa hình, code gọi chỉ phụ thuộc vào giao diện chung (`fee()`), tuân thủ nguyên lý Mở-Đóng (Open/Closed Principle).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã kế thừa có gọi `super()` dưới đây in ra kết quả nào?",
                    "code_snippet": "class Base:\n    def greet(self):\n        return 'Hi'\n\nclass Child(Base):\n    def greet(self):\n        return super().greet() + ' Python'\n\nprint(Child().greet())",
                    "options_json": [
                        {"key": "A", "text": "`Hi`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "` Python`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`Hi Python`", "distractor_error_type": None},
                        {"key": "D", "text": "Báo lỗi `RecursionError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`Child.greet()` gọi `super().greet()` nhận `'Hi'` từ `Base`, rồi nối thêm `' Python'` thành `'Hi Python'`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dùng `@property` sau in ra kết quả nào?",
                    "code_snippet": "class Box:\n    def __init__(self, w):\n        self.w = w\n    @property\n    def w(self):\n        return self._w\n    @w.setter\n    def w(self, val):\n        self._w = max(1, val)\n\nb = Box(-5)\nprint(b.w)",
                    "options_json": [
                        {"key": "A", "text": "`-5`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`1`", "distractor_error_type": None},
                        {"key": "C", "text": "`0`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `AttributeError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`self.w = w` trong `__init__` đi qua `@w.setter`, nên `max(1, -5)` gán `self._w = 1` và `b.w` trả về `1`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Khởi tạo `s = Student('An')` và truy cập `s.name` lại bị lỗi `TypeError: Student() takes no arguments`. Nguyên nhân nằm ở đâu?",
                    "code_snippet": "class Student:\n    def _init_(self, name):\n        self.name = name",
                    "options_json": [
                        {"key": "A", "text": "Tên hàm khởi tạo viết thiếu dấu gạch dưới (`_init_`), phải là `__init__` (2 dấu gạch dưới mỗi bên)", "distractor_error_type": None},
                        {"key": "B", "text": "Thiếu chú thích kiểu trả về `-> None` ngay sau khai báo `def _init_(self, name)`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Thứ tự tham số bị ngược; dữ liệu `name` phải đặt trước `self` vì Python truyền đối số người dùng từ trái sang", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Cần khai báo sẵn thuộc tính lớp `name = ''` trước `__init__` thì hàm khởi tạo mới nhận được đối số `name`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Python chỉ tự gọi phương thức dunder đúng tên `__init__` khi tạo đối tượng; `_init_` chỉ bị xem là một phương thức thường.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền decorator vào chỗ `___` để có thể truy cập `rect.area` như một thuộc tính thay vì phải gọi hàm `rect.area()`:",
                    "code_snippet": "class Rect:\n    def __init__(self, w, h):\n        self.w, self.h = w, h\n    ___\n    def area(self):\n        return self.w * self.h",
                    "options_json": None,
                    "correct_answer": "@property",
                    "explanation_md": "Decorator `@property` biến phương thức thành thuộc tính chỉ đọc được tính tự động khi truy cập.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 3.5 (Dự án G3): Xây dựng Hệ thống Quản lý Kho & Bán hàng (OOP)",
                    "problem_md": """### Đề bài chi tiết
Xây dựng 2 lớp cho hệ thống **Quản lý Kho & Bán hàng**:
1. Lớp `Product(sku: str, name: str, price: int, stock: int)`:
   - Lưu `sku`, `name`, `price`, `stock`. Nếu `price < 0` hoặc `stock < 0` → `raise ValueError`.
2. Lớp `Inventory`:
   - `__init__(self)`: khởi tạo kho rỗng (dùng `dict[str, Product]` theo `sku`).
   - `add_product(self, product: Product) -> None`: thêm sản phẩm vào kho (nếu `sku` đã có thì cộng dồn `stock` và cập nhật `price`).
   - `sell(self, sku: str, qty: int) -> int`:
     - Nếu `sku` không có trong kho → `raise KeyError("NOT_FOUND")`.
     - Nếu `qty <= 0` hoặc `qty > product.stock` → `raise ValueError("INVALID_QTY")`.
     - Trừ `stock` đi `qty` và trả về thành tiền `product.price * qty`.
   - `total_inventory_value(self) -> int`: trả về tổng giá trị toàn kho (`sum(p.price * p.stock)`).""",
                    "starter_code": """class Product:
    def __init__(self, sku: str, name: str, price: int, stock: int):
        pass


class Inventory:
    def __init__(self):
        pass

    def add_product(self, product: Product) -> None:
        pass

    def sell(self, sku: str, qty: int) -> int:
        pass

    def total_inventory_value(self) -> int:
        pass
""",
                    "solution_code": """class Product:
    def __init__(self, sku: str, name: str, price: int, stock: int):
        if price < 0 or stock < 0:
            raise ValueError("Giá và tồn kho phải không âm")
        self.sku = sku
        self.name = name
        self.price = price
        self.stock = stock


class Inventory:
    def __init__(self):
        self._products: dict[str, Product] = {}

    def add_product(self, product: Product) -> None:
        if product.sku in self._products:
            existing = self._products[product.sku]
            existing.stock += product.stock
            existing.price = product.price
        else:
            self._products[product.sku] = product

    def sell(self, sku: str, qty: int) -> int:
        if sku not in self._products:
            raise KeyError("NOT_FOUND")
        product = self._products[sku]
        if qty <= 0 or qty > product.stock:
            raise ValueError("INVALID_QTY")
        product.stock -= qty
        return product.price * qty

    def total_inventory_value(self) -> int:
        return sum(p.price * p.stock for p in self._products.values())
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Lưu sản phẩm trong `self._products = {}` với khóa là `product.sku` để tra cứu O(1).",
                    "hint_level_2": "Trong `sell()`, kiểm tra tồn tại `sku` trước (`KeyError`), rồi kiểm tra `qty <= 0 or qty > product.stock` (`ValueError`).",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": "inv=Inventory()\ninv.add_product(Product('P1','Mouse',200,10))\nrev=inv.sell('P1',3)\nprint(rev, inv.total_inventory_value())",
                            "expected_output": "600 1400",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: nhập kho, bán hàng và tính giá trị tồn",
                        },
                        {
                            "input_data": "inv=Inventory()\ninv.add_product(Product('P1','Key',100,2))\ntry:\n    inv.sell('P1',5)\nexcept ValueError:\n    print('OUT_OF_STOCK')",
                            "expected_output": "OUT_OF_STOCK",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: bán quá tồn kho",
                        },
                        {
                            "input_data": "inv=Inventory()\ninv.add_product(Product('P1','A',100,2))\ninv.add_product(Product('P1','A',150,3))\nprint(inv.total_inventory_value())",
                            "expected_output": "750",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: cộng dồn tồn kho và cập nhật giá mới",
                        },
                        {
                            "input_data": "inv=Inventory()\ntry:\n    inv.sell('UNKNOWN',1)\nexcept KeyError:\n    print('MISSING_SKU')",
                            "expected_output": "MISSING_SKU",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: bán SKU không tồn tại",
                        },
                    ],
                },
                {
                    "title": "Bài tập 3.6: Đa hình tính Lương Nhân sự (Inheritance & Override)",
                    "problem_md": """### Đề bài
1. Lớp cha `Employee(name: str, base_salary: float)` có phương thức `monthly_pay(self) -> float` trả về `self.base_salary`.
2. Lớp con `SalesEmployee(name: str, base_salary: float, sales: float, commission_rate: float = 0.05)` kế thừa `Employee` (dùng `super().__init__`), ghi đè `monthly_pay()` trả về `base_salary + sales * commission_rate`.
3. Viết hàm `total_payroll(staff: list[Employee]) -> float` tính tổng lương cả công ty (làm tròn 2 chữ số thập phân) nhờ tính đa hình.""",
                    "starter_code": """class Employee:
    def __init__(self, name: str, base_salary: float):
        pass

    def monthly_pay(self) -> float:
        pass


class SalesEmployee(Employee):
    def __init__(self, name: str, base_salary: float, sales: float, commission_rate: float = 0.05):
        pass

    def monthly_pay(self) -> float:
        pass


def total_payroll(staff: list[Employee]) -> float:
    pass
""",
                    "solution_code": """class Employee:
    def __init__(self, name: str, base_salary: float):
        self.name = name
        self.base_salary = float(base_salary)

    def monthly_pay(self) -> float:
        return self.base_salary


class SalesEmployee(Employee):
    def __init__(self, name: str, base_salary: float, sales: float, commission_rate: float = 0.05):
        super().__init__(name, base_salary)
        self.sales = float(sales)
        self.commission_rate = float(commission_rate)

    def monthly_pay(self) -> float:
        return self.base_salary + self.sales * self.commission_rate


def total_payroll(staff: list[Employee]) -> float:
    return round(float(sum(emp.monthly_pay() for emp in staff)), 2)
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Gọi `super().__init__(name, base_salary)` trong `SalesEmployee.__init__`.",
                    "hint_level_2": "Hàm `total_payroll` chỉ cần cộng `emp.monthly_pay()` mà không cần kiểm tra `isinstance`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "staff=[Employee('An', 1000), SalesEmployee('Bình', 800, 10000, 0.1)]\nprint(total_payroll(staff))", "expected_output": "2800.0", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: kết hợp Employee và SalesEmployee"},
                        {"input_data": "print(total_payroll([]))", "expected_output": "0.0", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "s=SalesEmployee('Chi', 500, 2000)\nprint(isinstance(s, Employee), s.monthly_pay())", "expected_output": "True 600.0", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: kiểm tra kế thừa và hoa hồng mặc định 5%"},
                        {"input_data": "staff=[SalesEmployee('A', 400, 1500, 0.05), SalesEmployee('B', 600, 2500, 0.08)]\nprint(total_payroll(staff))", "expected_output": "1275.0", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: nhiều nhân viên bán hàng với tỷ lệ hoa hồng khác nhau"},
                    ],
                },
                {
                    "title": "Bài tập 3.5b: Đóng gói Tài khoản Ngân hàng với @property",
                    "problem_md": """### Đề bài
Xây dựng lớp `BankAccount` áp dụng tính Đóng gói (Encapsulation):
- `__init__(self, owner: str, balance: float = 0.0)`: lưu `self.owner = owner` và thuộc tính nội bộ `self._balance = float(balance)`. Nếu `balance < 0` → `raise ValueError("Số dư ban đầu không âm")`.
- `@property def balance(self) -> float`: trả về số dư hiện tại làm tròn 2 chữ số thập phân (chỉ đọc, không cung cấp setter gán trực tiếp).
- `deposit(self, amount: float) -> float`: nếu `amount <= 0` → `raise ValueError`; cộng `amount` vào `self._balance` và trả về `self.balance`.
- `withdraw(self, amount: float) -> float`: nếu `amount <= 0` hoặc `amount > self._balance` → `raise ValueError`; trừ `amount` khỏi `self._balance` và trả về `self.balance`.""",
                    "starter_code": """class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0):
        pass

    @property
    def balance(self) -> float:
        pass

    def deposit(self, amount: float) -> float:
        pass

    def withdraw(self, amount: float) -> float:
        pass
""",
                    "solution_code": """class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0):
        if balance < 0:
            raise ValueError("Số dư ban đầu không được âm")
        self.owner = owner
        self._balance = float(balance)

    @property
    def balance(self) -> float:
        return round(self._balance, 2)

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải dương")
        self._balance += float(amount)
        return self.balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0 or amount > self._balance:
            raise ValueError("Số tiền rút không hợp lệ hoặc vượt số dư")
        self._balance -= float(amount)
        return self.balance
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Lưu số dư ở `self._balance` và chỉ tạo `@property def balance(self)` để ngăn gán trực tiếp từ bên ngoài.",
                    "hint_level_2": "Kiểm tra `amount <= 0` ở cả `deposit` và `withdraw`, thêm kiểm tra `amount > self._balance` trong `withdraw`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "acc=BankAccount('An', 100)\nacc.deposit(50.5)\nacc.withdraw(30)\nprint(acc.owner, acc.balance)", "expected_output": "An 120.5", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: nạp và rút hợp lệ"},
                        {"input_data": "acc=BankAccount('Binh', 20)\ntry:\n    acc.withdraw(50)\nexcept ValueError:\n    print('INSUFFICIENT')", "expected_output": "INSUFFICIENT", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: rút vượt số dư"},
                        {"input_data": "acc=BankAccount('Chi', 10)\ntry:\n    acc.balance = 999\nexcept AttributeError:\n    print('READ_ONLY')", "expected_output": "READ_ONLY", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: xác nhận balance là thuộc tính chỉ đọc"},
                        {"input_data": "try:\n    BankAccount('Dung', -1)\nexcept ValueError:\n    print('NEG_INIT')", "expected_output": "NEG_INIT", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: số dư khởi tạo âm"},
                    ],
                },
                {
                    "title": "Bài tập 3.6b: Đa hình tính Diện tích Hình học (Shape Hierarchy)",
                    "problem_md": """### Đề bài
Xây dựng hệ phân cấp lớp hình học minh họa Kế thừa & Đa hình:
1. Lớp cha `Shape` có phương thức `area(self) -> float` ném `NotImplementedError`.
2. Lớp con `Rectangle(Shape)` nhận `(width: float, height: float)`: nếu `width <= 0` hoặc `height <= 0` → `raise ValueError`; `area()` trả về `width * height`.
3. Lớp con `Circle(Shape)` nhận `(radius: float)`: nếu `radius <= 0` → `raise ValueError`; `area()` trả về `math.pi * radius * radius`.
4. Viết hàm `total_area(shapes: list[Shape]) -> float` tính tổng diện tích mọi hình trong `shapes`, làm tròn 2 chữ số thập phân.""",
                    "starter_code": """import math


class Shape:
    def area(self) -> float:
        raise NotImplementedError


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        pass

    def area(self) -> float:
        pass


class Circle(Shape):
    def __init__(self, radius: float):
        pass

    def area(self) -> float:
        pass


def total_area(shapes: list[Shape]) -> float:
    pass
""",
                    "solution_code": """import math


class Shape:
    def area(self) -> float:
        raise NotImplementedError


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        if width <= 0 or height <= 0:
            raise ValueError("Chiều rộng và chiều cao phải dương")
        self.width = float(width)
        self.height = float(height)

    def area(self) -> float:
        return self.width * self.height


class Circle(Shape):
    def __init__(self, radius: float):
        if radius <= 0:
            raise ValueError("Bán kính phải dương")
        self.radius = float(radius)

    def area(self) -> float:
        return math.pi * self.radius * self.radius


def total_area(shapes: list[Shape]) -> float:
    return round(float(sum(s.area() for s in shapes)), 2)
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Ghi đè phương thức `area(self)` ở cả `Rectangle` và `Circle`, kiểm tra kích thước `<= 0` trong `__init__`.",
                    "hint_level_2": "Hàm `total_area` gọi `sum(s.area() for s in shapes)` và làm tròn bằng `round(..., 2)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(total_area([Rectangle(3, 4), Circle(1)]))", "expected_output": "15.14", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: hình chữ nhật và hình tròn"},
                        {"input_data": "print(total_area([]))", "expected_output": "0.0", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "r=Rectangle(2, 5)\nc=Circle(2)\nprint(isinstance(r, Shape), isinstance(c, Shape), total_area([r, c]))", "expected_output": "True True 22.57", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: kiểm tra kế thừa từ Shape"},
                        {"input_data": "try:\n    Circle(0)\nexcept ValueError:\n    print('BAD_RADIUS')", "expected_output": "BAD_RADIUS", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: bán kính không dương"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G3-T4: Iterator & Generator (yield)
        # =====================================================================
        {
            "code": "G3-T4",
            "title": "Iterator, Generator (yield) & Xử lý luồng dữ liệu lớn (Streaming)",
            "description": "Mở rộng (Nâng cao): Hiểu giao thức __iter__/__next__, viết Generator với yield, Generator Expression và tối ưu RAM cho Big Data / AI DataLoader. Nhánh mở rộng song song, không chặn đường sang Git và Lớp 4–5.",
            "order_index": 5,
            "is_optional": True,
            "prerequisites": ["G3-T3"],
            "lessons": [
                {
                    "title": "Bài 3.7: Iterator Protocol & Generator (yield) — Tối ưu bộ nhớ RAM",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# Iterator và Generator (`yield`) trong Python

## 1. Giải thích bản chất
- Một `list` chứa 10 triệu số nguyên tốn hàng trăm MB RAM vì nó **tạo sẵn toàn bộ dữ liệu ngay lập tức** (Eager Evaluation).
- **Generator** (hàm có từ khóa **`yield`**) áp dụng cơ chế **Lazy Evaluation (tính toán lười)**: mỗi lần gọi `next()`, hàm chạy tới `yield`, trả về 1 giá trị rồi **tạm dừng (giữ nguyên trạng thái biến cục bộ)** cho tới lần gọi tiếp theo — tốn **chỉ vài trăm byte RAM** bất kể tập dữ liệu có 10 triệu hay 1 tỷ phần tử!

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
import sys

# 1. Generator function sinh từng batch dữ liệu (chuẩn DataLoader AI)
def batch_generator(items: list[int], batch_size: int):
    for start in range(0, len(items), batch_size):
        yield items[start : start + batch_size]

for idx, batch in enumerate(batch_generator([1, 2, 3, 4, 5, 6, 7], 3), start=1):
    print(f"Batch {idx}: {batch}")

# 2. So sánh RAM: List Comprehension vs Generator Expression (...)
big_list = [x * x for x in range(100_000)]
big_gen = (x * x for x in range(100_000))
print("RAM List:", sys.getsizeof(big_list), "bytes")
print("RAM Generator:", sys.getsizeof(big_gen), "bytes")
```

**Output dự kiến:**
```text
Batch 1: [1, 2, 3]
Batch 2: [4, 5, 6]
Batch 3: [7]
RAM List: 800984 bytes
RAM Generator: 200 bytes
```

## 3. Bảng Trace trạng thái tạm dừng của Generator `batch_generator([1..5], 2)`

| Lệnh gọi | `start` | Giá trị `yield` ra | Trạng thái Generator |
|---|---|---|---|
| `next(g)` lần 1 | `0` | `[1, 2]` | Tạm dừng ngay sau `yield` |
| `next(g)` lần 2 | `2` | `[3, 4]` | Tạm dừng ngay sau `yield` |
| `next(g)` lần 3 | `4` | `[5]` | Tạm dừng ngay sau `yield` |
| `next(g)` lần 4 | Hết vòng lặp | Ném `StopIteration` | Kết thúc (cạn hoàn toàn) |

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Data / AI:** Mọi `DataLoader` trong PyTorch / TensorFlow đọc tập ảnh hàng trăm GB đều là Generator nạp từng mini-batch vào RAM/GPU!
- **Backend:** Stream file tải xuống dung lượng lớn (FastAPI `StreamingResponse`) hoặc đọc log hàng GB theo từng dòng.
""",
                },
                {
                    "title": "Bài 3.8: Kiến trúc Pipeline Generator & Tổng kết Dự án Lớp 3",
                    "order_index": 2,
                    "estimated_minutes": 26,
                    "content_md": """# Xâu chuỗi Generator (Data Pipeline) trong Thực tế

## 1. Giải thích bản chất
Thay vì tạo 3 danh sách trung gian khổng lồ cho 3 bước xử lý dữ liệu (`Đọc dòng` → `Lọc lỗi` → `Biến đổi`), ta nối 3 Generator lại thành một **Pipeline dòng chảy**: mỗi bản ghi đi xuyên qua cả 3 bước rồi mới đọc bản ghi tiếp theo — bộ nhớ RAM giữ ở mức hằng số `O(1)`!

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
def read_non_empty(lines: list[str]):
    for line in lines:
        cleaned = line.strip()
        if cleaned:
            yield cleaned

def parse_amounts(lines):
    for line in lines:
        _, amount_str = line.split(",")
        yield int(amount_str)

def filter_large(amounts, threshold: int):
    for amt in amounts:
        if amt >= threshold:
            yield amt

raw_logs = ["ORD1,500", "   ", "ORD2,1200", "ORD3,3000"]
# Xây dựng đường ống xử lý lười — chưa hề tốn RAM chạy trước!
pipeline = filter_large(parse_amounts(read_non_empty(raw_logs)), threshold=1000)
print("Tổng các đơn hàng >= 1000:", sum(pipeline))
```

**Output dự kiến:**
```text
Tổng các đơn hàng >= 1000: 4200
```

## 3. Lỗi thường gặp (Pitfalls)
- **Duyệt lại Generator đã cạn:** Sau lệnh `sum(pipeline)`, nếu bạn tiếp tục gọi `list(pipeline)` sẽ nhận về `[]`. Nếu cần dùng nhiều lần, phải khởi tạo lại generator hoặc chuyển sang `list` khi dữ liệu đủ nhỏ.
- **Không dùng được `len(gen)` hay `gen[0]`:** Generator không lưu sẵn tất cả phần tử nên không có độ dài cố định hay chỉ số ngẫu nhiên.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Từ khóa nào biến một hàm Python thông thường thành một **Generator Function**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`yield`", "distractor_error_type": None},
                        {"key": "B", "text": "`generate`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "`return`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`lazy`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chỉ cần xuất hiện từ khóa `yield` trong thân hàm, lời gọi hàm sẽ trả về một Generator object.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra gì?",
                    "code_snippet": "def gen():\n    yield 10\n    yield 20\n\ng = gen()\nprint(next(g), sum(g))",
                    "options_json": [
                        {"key": "A", "text": "`10 20`", "distractor_error_type": None},
                        {"key": "B", "text": "`10 30`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`20 30`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `StopIteration`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`next(g)` lấy ra phần tử đầu tiên là `10`, nên `g` chỉ còn lại phần tử `20`; `sum(g)` cộng phần còn lại cho ra `20`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Lý do chính khiến AI Engineer dùng Generator cho `DataLoader` khi huấn luyện Deep Learning là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Đọc và cấp từng mini-batch theo nhu cầu (Lazy), tránh nạp toàn bộ tập dữ liệu hàng trăm GB làm tràn RAM", "distractor_error_type": None},
                        {"key": "B", "text": "Generator hỗ trợ đánh chỉ số ngẫu nhiên `gen[i]` nhanh hơn `list`, giúp xáo trộn (shuffle) dữ liệu tức thì", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Generator tự động giải nén và chuyển đổi dữ liệu trực tiếp trên GPU mà không cần qua bộ nhớ CPU", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Generator cho phép duyệt lặp lại toàn bộ dữ liệu qua nhiều epoch mà không cần tạo lại vòng lặp", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Lazy evaluation giúp bộ nhớ RAM chỉ cần chứa đúng 1 mini-batch tại một thời điểm.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dưới đây tính tổng rồi tính trung bình trên Generator `g`, nhưng `avg` lại gây `ZeroDivisionError` (hoặc `TypeError`). Nguyên nhân là gì?",
                    "code_snippet": "g = (x * 2 for x in range(5))\ntotal = sum(g)\navg = total / len(list(g))",
                    "options_json": [
                        {"key": "A", "text": "`sum(g)` đã tiêu thụ cạn generator `g`, nên `list(g)` sau đó rỗng `[]` (độ dài `0`) -> chia cho 0", "distractor_error_type": None},
                        {"key": "B", "text": "Cú pháp `(x * 2 for x in range(5))` tạo ra một `tuple` rỗng do thiếu từ khóa `yield` bên trong biểu thức", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Hàm `sum()` chỉ nhận `list` hoặc `tuple`, không chạy được với generator", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Phép chia trung bình phải dùng toán tử chia nguyên `//` thay vì `/`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Generator chỉ duyệt được **một lần duy nhất**. Sau `sum(g)`, `g` đã cạn hoàn toàn nên `len(list(g)) == 0`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm `even_gen(n)` muốn sinh lần lượt các số chẵn từ `0` đến `n`, nhưng chỉ trả về đúng số `0` rồi dừng. Lỗi nằm ở đâu?",
                    "code_snippet": "def even_gen(n):\n    for i in range(0, n + 1, 2):\n        return i",
                    "options_json": [
                        {"key": "A", "text": "Dùng `return i` làm hàm kết thúc ngay vòng lặp đầu; phải thay bằng `yield i`", "distractor_error_type": None},
                        {"key": "B", "text": "Tham số bước nhảy `2` trong `range(0, n + 1, 2)` đặt sai vị trí nên vòng lặp thoát sau `0`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Thiếu từ khóa `continue` ngay sau `return i` để Python quay lại tiếp tục vòng lặp", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Generator chỉ dùng được với vòng lặp `while` chứ không hoạt động bên trong vòng `for`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`return` thoát hẳn hàm ngay lượt đầu tiên (`i = 0`), còn `yield` tạm dừng và tiếp tục sinh các số tiếp theo.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền Generator Expression vào chỗ `___` để tính tổng bình phương các số từ `1` đến `n` mà không tạo list trung gian:",
                    "code_snippet": "total = sum(___)",
                    "options_json": None,
                    "correct_answer": "x * x for x in range(1, n + 1) || x ** 2 for x in range(1, n + 1) || (x * x for x in range(1, n + 1)) || (x ** 2 for x in range(1, n + 1))",
                    "explanation_md": "Khi truyền trực tiếp Generator Expression vào `sum(...)`, có thể bỏ cặp ngoặc tròn phụ bên trong.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Ngoại lệ nào được Python phát sinh khi gọi `next(gen)` trên một Generator đã sinh hết toàn bộ phần tử?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`IndexError`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`StopIteration`", "distractor_error_type": None},
                        {"key": "C", "text": "`EOFError`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`GeneratorExit`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Giao thức Iterator quy định khi không còn phần tử tiếp theo, `__next__()` sẽ ném `StopIteration` để vòng lặp `for` biết điểm dừng.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Một lớp tự định nghĩa muốn tuân thủ **Iterator Protocol** (có thể dùng trực tiếp với `next()` và `for`) cần cài đặt cặp phương thức dunder nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`__enter__` và `__exit__`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`__len__` và `__getitem__`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`__iter__` và `__next__`", "distractor_error_type": None},
                        {"key": "D", "text": "`__start__` và `__yield__`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Một Iterator trong Python phải có `__iter__(self)` (thường trả về `self`) và `__next__(self)` (trả về phần tử kế hoặc ném `StopIteration`).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã Pipeline Generator 2 tầng dưới đây in ra kết quả nào?",
                    "code_snippet": "def nums():\n    for i in [1, 2, 3, 4]:\n        yield i\n\ndef doubled_even(seq):\n    for x in seq:\n        if x % 2 == 0:\n            yield x * 2\n\np = doubled_even(nums())\nprint(next(p), list(p))",
                    "options_json": [
                        {"key": "A", "text": "`4 [8]`", "distractor_error_type": None},
                        {"key": "B", "text": "`2 [4, 6, 8]`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`4 [4, 8]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`2 [8]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Pipeline chỉ giữ số chẵn (`2`, `4`) rồi nhân đôi (`4`, `8`). `next(p)` lấy `4`, phần còn lại trong `list(p)` là `[8]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dùng `yield from` sau in ra gì?",
                    "code_snippet": "def chain_two(a, b):\n    yield from a\n    yield from b\n\nprint(list(chain_two([1, 2], (3, 4))))",
                    "options_json": [
                        {"key": "A", "text": "`[[1, 2], (3, 4)]`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[1, 2, 3, 4]`", "distractor_error_type": None},
                        {"key": "C", "text": "`(1, 2, 3, 4)`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError` vì `a` là `list` còn `b` là `tuple`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`yield from iterable` ủy quyền sinh từng phần tử bên trong `iterable`, hoạt động với mọi đối tượng khả duyệt (`list`, `tuple`, generator...).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã truy cập phần tử đầu tiên và độ dài của Generator Expression bị văng lỗi `TypeError`. Nguyên nhân là gì?",
                    "code_snippet": "squares = (x * x for x in range(1, 6))\nprint(len(squares), squares[0])",
                    "options_json": [
                        {"key": "A", "text": "Generator sinh phần tử lười theo luồng, không lưu sẵn mảng nên không hỗ trợ `len()` hay chỉ số `[0]`", "distractor_error_type": None},
                        {"key": "B", "text": "Không thể gọi `range(1, 6)` trực tiếp bên trong Generator Expression; phải gán thành `list` trước", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Chỉ số phần tử trong Generator dùng ngoặc tròn `squares(0)` thay cho ngoặc vuông `squares[0]`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Biểu thức `x * x` gây lỗi kiểu; phải đổi thành `x ** 2`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Generator không có chiều dài cố định hay truy cập ngẫu nhiên; dùng `next(squares)` để lấy phần tử đầu hoặc chuyển sang `list` khi dữ liệu nhỏ.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên hàm tích hợp vào chỗ `___` để lấy phần tử kế tiếp từ generator `g` và trả về `None` nếu `g` đã cạn (không văng `StopIteration`):",
                    "code_snippet": "item = ___(g, None)",
                    "options_json": None,
                    "correct_answer": "next",
                    "explanation_md": "Hàm `next(iterator, default)` trả về `default` thay vì ném `StopIteration` khi iterator đã kết thúc.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 3.7: Viết Generator chia Mini-Batch (AI DataLoader)",
                    "problem_md": """### Đề bài
Viết hàm Generator `iter_batches(data: list, batch_size: int)` sinh lần lượt từng mini-batch có tối đa `batch_size` phần tử từ `data`.
- Nếu `batch_size <= 0`: ném `ValueError`.
- Phải sử dụng `yield` (trả về Generator, không trả trực tiếp `list[list]`).

### Ví dụ
- `list(iter_batches([1, 2, 3, 4, 5], 2))` → `[[1, 2], [3, 4], [5]]`""",
                    "starter_code": """def iter_batches(data: list, batch_size: int):
    # Kiểm tra batch_size <= 0 và dùng yield sinh từng batch
    pass
""",
                    "solution_code": """def iter_batches(data: list, batch_size: int):
    if batch_size <= 0:
        raise ValueError("batch_size phải lớn hơn 0")
    for start in range(0, len(data), batch_size):
        yield data[start : start + batch_size]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Dùng `range(0, len(data), batch_size)` để nhảy từng bước kích thước batch.",
                    "hint_level_2": "Trong vòng lặp, dùng `yield data[start : start + batch_size]`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "import types\ng=iter_batches([1,2,3,4,5],2)\nprint(isinstance(g, types.GeneratorType), list(g))", "expected_output": "True [[1, 2], [3, 4], [5]]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: kiểm tra GeneratorType và kết quả chia batch"},
                        {"input_data": "print(list(iter_batches([], 3)))", "expected_output": "[]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "try:\n    list(iter_batches([1,2], 0))\nexcept ValueError:\n    print('ERR_ZERO')", "expected_output": "ERR_ZERO", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: batch_size <= 0"},
                        {"input_data": "print(list(iter_batches([10,20,30], 5)))", "expected_output": "[[10, 20, 30]]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: batch_size lớn hơn độ dài data"},
                    ],
                },
                {
                    "title": "Bài tập 3.8: Generator sinh dãy Fibonacci vô hạn & Lấy k số đầu",
                    "problem_md": """### Đề bài
Viết hàm Generator `fibonacci_stream()` sinh vô hạn các số Fibonacci bắt đầu từ `0, 1, 1, 2, 3, 5, 8, ...` bằng `yield`.
Sau đó viết hàm `first_k_fibs(k: int) -> list[int]` dùng `next()` trên `fibonacci_stream()` để lấy đúng `k` số Fibonacci đầu tiên (`[]` nếu `k <= 0`).""",
                    "starter_code": """def fibonacci_stream():
    # Sinh vô hạn 0, 1, 1, 2, 3, 5... bằng while True và yield
    pass


def first_k_fibs(k: int) -> list[int]:
    # Gọi fibonacci_stream() và lấy đúng k số đầu tiên
    pass
""",
                    "solution_code": """def fibonacci_stream():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def first_k_fibs(k: int) -> list[int]:
    if k <= 0:
        return []
    gen = fibonacci_stream()
    return [next(gen) for _ in range(k)]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Khởi tạo `a, b = 0, 1`, trong `while True:` gọi `yield a` rồi cập nhật `a, b = b, a + b`.",
                    "hint_level_2": "Trong `first_k_fibs(k)`, lấy `k` giá trị bằng `[next(gen) for _ in range(k)]`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(first_k_fibs(7))", "expected_output": "[0, 1, 1, 2, 3, 5, 8]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 7 số đầu"},
                        {"input_data": "print(first_k_fibs(1))", "expected_output": "[0]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: 1 số đầu"},
                        {"input_data": "print(first_k_fibs(0), first_k_fibs(-3))", "expected_output": "[] []", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: k <= 0"},
                        {"input_data": "print(first_k_fibs(10)[-1])", "expected_output": "34", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: phần tử thứ 10 là 34"},
                    ],
                },
                {
                    "title": "Bài tập 3.7b: Generator Đếm ngược theo bước nhảy",
                    "problem_md": """### Đề bài
Viết hàm Generator `countdown_gen(start: int, step: int = 1)` dùng từ khóa `yield`:
- Nếu `step <= 0`: ném `ValueError("step phải dương")`.
- Sinh lần lượt các số nguyên bắt đầu từ `start`, mỗi bước giảm đi `step`, dừng lại ngay khi giá trị nhỏ hơn `0` (tức chỉ sinh các giá trị `>= 0`).
- Nếu `start < 0`: generator không sinh phần tử nào (`list(...) == []`).""",
                    "starter_code": """def countdown_gen(start: int, step: int = 1):
    # Kiểm tra step <= 0 và dùng yield sinh chuỗi đếm ngược >= 0
    pass
""",
                    "solution_code": """def countdown_gen(start: int, step: int = 1):
    if step <= 0:
        raise ValueError("step phải lớn hơn 0")
    current = start
    while current >= 0:
        yield current
        current -= step
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Kiểm tra `if step <= 0: raise ValueError(...)`, sau đó dùng vòng lặp `while current >= 0:`.",
                    "hint_level_2": "Trong vòng lặp, gọi `yield current` rồi giảm `current -= step`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "import types\ng=countdown_gen(5, 2)\nprint(isinstance(g, types.GeneratorType), list(g))", "expected_output": "True [5, 3, 1]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: kiểm tra GeneratorType và bước nhảy 2"},
                        {"input_data": "print(list(countdown_gen(3)))", "expected_output": "[3, 2, 1, 0]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: bước mặc định 1 đến 0"},
                        {"input_data": "print(list(countdown_gen(-2, 1)))", "expected_output": "[]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: start âm"},
                        {"input_data": "try:\n    list(countdown_gen(5, 0))\nexcept ValueError:\n    print('BAD_STEP')", "expected_output": "BAD_STEP", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: step <= 0"},
                    ],
                },
                {
                    "title": "Bài tập 3.8b: Custom Iterator Cửa sổ trượt (WindowSlider) & Trung bình động",
                    "problem_md": """### Đề bài
1. Xây dựng lớp Iterator `WindowSlider(data: list[float], window: int)` tuân thủ giao thức Iterator (`__iter__` và `__next__`):
   - Nếu `window <= 0`: ném `ValueError("window phải dương")`.
   - Mỗi lần gọi `next()` trả về lát cắt `data[i : i + window]` có đủ đúng `window` phần tử.
   - Khi không còn đủ `window` phần tử (hoặc `len(data) < window`), ném `StopIteration`.
2. Viết hàm Generator `rolling_averages(data: list[float], window: int)` duyệt qua `WindowSlider(data, window)` và `yield` trung bình cộng (làm tròn 2 chữ số thập phân) của từng cửa sổ.""",
                    "starter_code": """class WindowSlider:
    def __init__(self, data: list[float], window: int):
        pass

    def __iter__(self):
        pass

    def __next__(self) -> list[float]:
        pass


def rolling_averages(data: list[float], window: int):
    # Duyệt WindowSlider(data, window) và yield trung bình làm tròn 2 chữ số
    pass
""",
                    "solution_code": """class WindowSlider:
    def __init__(self, data: list[float], window: int):
        if window <= 0:
            raise ValueError("window phải lớn hơn 0")
        self._data = data
        self._window = window
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self) -> list[float]:
        if self._index + self._window > len(self._data):
            raise StopIteration
        chunk = self._data[self._index : self._index + self._window]
        self._index += 1
        return chunk


def rolling_averages(data: list[float], window: int):
    for chunk in WindowSlider(data, window):
        yield round(sum(chunk) / len(chunk), 2)
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Trong `WindowSlider`, giữ `self._index = 0`; trong `__next__`, nếu `self._index + self._window > len(self._data)` thì `raise StopIteration`.",
                    "hint_level_2": "Hàm `rolling_averages` duyệt `for chunk in WindowSlider(data, window): yield round(sum(chunk) / len(chunk), 2)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "w=WindowSlider([10, 20, 30, 40], 2)\nprint(next(w), list(w))", "expected_output": "[10, 20] [[20, 30], [30, 40]]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: kiểm tra next() và phần còn lại của WindowSlider"},
                        {"input_data": "import types\ng=rolling_averages([2, 4, 6, 9], 3)\nprint(isinstance(g, types.GeneratorType), list(g))", "expected_output": "True [4.0, 6.33]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: Generator trung bình trượt"},
                        {"input_data": "print(list(rolling_averages([1, 2], 4)))", "expected_output": "[]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: dữ liệu ngắn hơn kích thước cửa sổ"},
                        {"input_data": "try:\n    WindowSlider([1, 2, 3], 0)\nexcept ValueError:\n    print('BAD_WINDOW')", "expected_output": "BAD_WINDOW", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: window <= 0"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G3-T5: Git & GitHub cơ bản cho Lập trình viên
        # =====================================================================
        {
            "code": "G3-T5",
            "title": "Git & GitHub cơ bản cho Lập trình viên",
            "description": "Bắt buộc: Làm chủ quy trình Git cục bộ (3 vùng trạng thái, commit, log, diff, .gitignore, Conventional Commits) và cộng tác trên GitHub (Branching, Merge Conflict, Remote, Pull Request & Code Review).",
            "order_index": 4,
            "is_optional": False,
            "prerequisites": ["G3-T3"],
            "lessons": [
                {
                    "title": "Bài 3.9: Làm chủ Git cục bộ — 3 Vùng trạng thái, Commit, .gitignore & Conventional Commits",
                    "order_index": 1,
                    "estimated_minutes": 30,
                    "content_md": """# Làm chủ Git cục bộ cho Lập trình viên Python

## 1. Giải thích bản chất — Mô hình 3 vùng trạng thái của Git
Trong phát triển phần mềm thực tế, lưu mã nguồn theo kiểu `main_v1.py`, `main_final.py`, `main_final_2.py` rất nhanh dẫn tới mất code và không thể làm việc nhóm. **Git** là hệ thống quản lý phiên bản phân tán (DVCS) ghi lại từng bức ảnh chụp (snapshot) lịch sử thay đổi của dự án thông qua **3 vùng cốt lõi**:

1. **Working Tree (Working Directory):** Thư mục dự án trên ổ đĩa nơi bạn trực tiếp gõ code, tạo hoặc sửa file.
2. **Staging Area (Index):** "Khu vực tập kết" chọn lọc chính xác những thay đổi nào sẽ được đóng gói vào lần lưu tiếp theo (nhờ `git add`). Bạn có thể sửa 5 file nhưng chỉ đưa 2 file liên quan vào một commit gọn gàng.
3. **Local Repository (`.git/`):** Kho lưu trữ lịch sử vĩnh viễn nằm ngay trên máy bạn; mỗi lần chạy `git commit`, Git tạo một bản ghi bất biến có mã băm SHA-1 duy nhất.

| Trạng thái file | Ý nghĩa | Lệnh chuyển tiếp |
|---|---|---|
| `Untracked (??)` | File mới tạo, Git chưa theo dõi | `git add <file>` → Staged |
| `Modified ( M)` | File đã sửa ở Working Tree nhưng chưa stage | `git add <file>` → Staged |
| `Staged (A / M )` | Đã nằm trong Staging Area, sẵn sàng lưu | `git commit -m "..."` → Committed |
| `Committed` | Đã lưu an toàn vào lịch sử `.git` | Sửa file → quay lại Modified |

## 2. Bộ lệnh Git cục bộ thiết yếu & Tệp `.gitignore`

```bash
# 1. Khởi tạo kho Git mới & khai báo danh tính lần đầu
git init
git config user.name "Nguyen Van A"
git config user.email "vana@smartlearn.edu.vn"

# 2. Kiểm tra trạng thái gọn và xem chi tiết khác biệt (diff)
git status --short
git diff                  # Xem thay đổi chưa stage (Working Tree vs Staging)
git diff --staged         # Xem thay đổi đã stage (Staging vs Commit gần nhất)

# 3. Đưa vào Staging Area và đóng gói Commit theo chuẩn Conventional Commits
git add app/services/inventory.py tests/test_inventory.py
git commit -m "feat(inventory): thêm kiểm tra tồn kho âm khi nhập hàng"

# 4. Xem lịch sử commit trực quan
git log --oneline --graph -n 10
```

**Mẫu tệp `.gitignore` chuẩn cho dự án Python (đặt ở thư mục gốc):**
```text
# Môi trường ảo và bytecode biên dịch tự động
.venv/
__pycache__/
*.pyc

# Bí mật cấu hình (KHÔNG BAO GIỜ commit lên Git!)
.env
*.log
```

**Quy ước Conventional Commits** giúp đồng đội đọc lịch sử nhanh và sinh Changelog tự động:
- `feat:` Thêm tính năng mới (`feat(auth): hỗ trợ đăng nhập bằng JWT`)
- `fix:` Sửa lỗi (`fix(csv): xử lý dòng trống khi đọc file doanh thu`)
- `docs:` Cập nhật tài liệu, README (`docs: bổ sung hướng dẫn cài đặt venv`)
- `refactor:` Tái cấu trúc code không đổi hành vi; `test:` Bổ sung kiểm thử; `chore:` Cấu hình phụ trợ.

## 3. Tự động hóa kiểm tra Git Hook bằng Python (Code mẫu thực chiến)
Trong các dự án chuyên nghiệp, kỹ sư thường viết script Python (chạy ở Git hook `commit-msg` hoặc CI) để tự động kiểm tra định dạng Conventional Commits và chặn lộ file bị cấm trong `.gitignore`:

```python
import fnmatch
import re

CONVENTIONAL_PATTERN = re.compile(
    r"^(feat|fix|docs|refactor|test|chore)(\\([a-z0-9_-]+\\))?: .+"
)

def validate_commit_message(message: str) -> bool:
    first_line = message.strip().splitlines()[0] if message.strip() else ""
    return bool(CONVENTIONAL_PATTERN.match(first_line))

def find_disallowed_staged_files(staged_files: list[str], ignore_patterns: list[str]) -> list[str]:
    flagged: list[str] = []
    for path in staged_files:
        parts = path.split("/")
        for pat in ignore_patterns:
            clean_pat = pat.rstrip("/")
            if fnmatch.fnmatch(path, clean_pat) or any(fnmatch.fnmatch(p, clean_pat) for p in parts):
                flagged.append(path)
                break
    return flagged

samples = [
    "feat(api): thêm endpoint xuất báo cáo CSV",
    "update code",
    "fix: chặn lỗi chia cho 0 khi tính trung bình",
]
for msg in samples:
    print(f"{validate_commit_message(msg)!s:5} | {msg}")

staged = ["app/main.py", ".env", "app/__pycache__/main.cpython-311.pyc"]
print("File bị cảnh báo:", find_disallowed_staged_files(staged, [".env", "__pycache__/", "*.pyc"]))
```

**Output dự kiến:**
```text
True  | feat(api): thêm endpoint xuất báo cáo CSV
False | update code
True  | fix: chặn lỗi chia cho 0 khi tính trung bình
File bị cảnh báo: ['.env', 'app/__pycache__/main.cpython-311.pyc']
```

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Lỡ tay `git add .` khi chưa tạo `.gitignore`:** Khiến `.env` chứa mật khẩu DB/API Key và hàng ngàn file trong `.venv/` bị đẩy vào lịch sử Git. Luôn tạo `.gitignore` **ngay trước commit đầu tiên** và chạy `git status` kiểm tra trước khi `commit`.
- **Viết thông điệp commit mơ hồ (`"fix"`, `"abc"`, `"update"`):** Sau 2 tuần chính bạn cũng không biết commit đó sửa gì. Hãy giữ mỗi commit nhỏ, tập trung 1 mục đích (atomic commit) với thông điệp Conventional Commits rõ nghĩa.
- **Nhầm lẫn giữa `git diff` và `git diff --staged`:** Nếu bạn đã chạy `git add`, lệnh `git diff` sẽ trống trơn; hãy dùng `git diff --staged` để rà soát lại thay đổi sắp commit.
""",
                },
                {
                    "title": "Bài 3.10: Làm việc nhóm với GitHub — Branching, Merge Conflict, Remote & Pull Request",
                    "order_index": 2,
                    "estimated_minutes": 32,
                    "content_md": """# Làm việc nhóm trên GitHub: Branch, Merge Conflict & Pull Request

## 1. Giải thích bản chất — Branching & Quy trình Feature Branch
Trong nhóm từ 2 lập trình viên trở lên, nếu mọi người cùng commit trực tiếp vào nhánh chính `main`, mã nguồn sẽ liên tục xung đột và hỏng bản chạy thật (production).
- **Branch (Nhánh)** trong Git thực chất chỉ là một **con trỏ siêu nhẹ** trỏ tới một commit cụ thể (tốn vài chục byte, tạo trong mili-giây).
- **Quy trình chuẩn (GitHub Flow):** Nhánh `main` luôn ở trạng thái chạy ổn định. Mỗi tính năng hoặc lỗi cần sửa được tách ra một nhánh riêng (ví dụ `feat/export-json`, `fix/discount-check`), đẩy lên GitHub, mở **Pull Request (PR)** để đồng đội **Code Review** và chạy kiểm thử tự động (CI) trước khi trộn (merge) về `main`.

## 2. Bộ lệnh Branch, Remote (`origin`) và Merge Conflict

```bash
# 1. Sao chép kho từ GitHub và kiểm tra kết nối Remote
git clone https://github.com/team/smartlearn-python.git
git remote -v

# 2. Đồng bộ nhánh main trước khi tách nhánh mới
git switch main
git fetch origin           # Tải lịch sử mới từ GitHub về (CHƯA đụng vào code đang làm)
git pull origin main       # Tải về và tích hợp ngay vào nhánh main cục bộ

# 3. Tạo và chuyển sang nhánh tính năng mới (cú pháp hiện đại git switch -c)
git switch -c feat/csv-export
# ... viết code, chạy pytest, git add & git commit ...

# 4. Đẩy nhánh lên GitHub để mở Pull Request
git push -u origin feat/csv-export

# 5. Trộn nhánh khi làm cục bộ (hoặc bấm Merge Pull Request trên GitHub)
git switch main
git merge feat/csv-export
git branch -d feat/csv-export   # Xóa nhánh đã trộn xong cho gọn
```

### Cách đọc & giải quyết **Merge Conflict**
Xung đột xảy ra khi **hai nhánh cùng sửa đổi trên cùng một đoạn dòng của cùng một file**. Git không tự đoán được phiên bản nào đúng, nên nó tạm dừng lệnh merge và chèn 3 dấu phân cách trực tiếp vào file:

```text
<<<<<<< HEAD
TAX_RATE = 0.08
=======
TAX_RATE = 0.10
>>>>>>> feat/new-tax-policy
```
- Đoạn giữa `<<<<<<< HEAD` và `=======` là phiên bản của nhánh hiện tại (**ours**).
- Đoạn giữa `=======` và `>>>>>>> feat/...` là phiên bản từ nhánh đang trộn vào (**theirs**).
- **3 bước xử lý chuẩn:** (1) Mở file, chọn/kết hợp đoạn code đúng và **xóa sạch cả 3 dòng dấu `<<<`, `===`, `>>>`**; (2) Chạy lại unit test xác nhận code chạy đúng; (3) Chạy `git add <file>` rồi `git commit` để hoàn tất merge.

## 3. Code mẫu Python: Kiểm tra tự động dấu vết Merge Conflict trước khi mở PR
Trong CI/CD (GitHub Actions), ta có thể dùng một script Python nhỏ để quét toàn bộ mã nguồn, phát hiện các khối xung đột bị quên xóa và báo số lượng xung đột kèm số dòng:

```python
def scan_merge_conflicts(source_text: str) -> list[dict[str, int | str]]:
    conflicts: list[dict[str, int | str]] = []
    lines = source_text.splitlines()
    start_line = -1
    ours_label = ""

    for idx, line in enumerate(lines, start=1):
        if line.startswith("<<<<<<<"):
            start_line = idx
            ours_label = line[7:].strip() or "HEAD"
        elif line.startswith(">>>>>>>") and start_line != -1:
            theirs_label = line[7:].strip() or "incoming"
            conflicts.append(
                {
                    "start_line": start_line,
                    "end_line": idx,
                    "ours": ours_label,
                    "theirs": theirs_label,
                }
            )
            start_line = -1
    return conflicts

sample_file = \"\"\"def get_tax():
<<<<<<< HEAD
    return 0.08
=======
    return 0.10
>>>>>>> feat/new-tax
\"\"\"

found = scan_merge_conflicts(sample_file)
print(f"Phát hiện {len(found)} khối xung đột:", found)
```

**Output dự kiến:**
```text
Phát hiện 1 khối xung đột: [{'start_line': 2, 'end_line': 6, 'ours': 'HEAD', 'theirs': 'feat/new-tax'}]
```

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Nhầm `git fetch` với `git pull`:** `git fetch` an toàn tuyệt đối vì chỉ cập nhật tham chiếu `origin/*` để bạn xem trước (`git log HEAD..origin/main`), còn `git pull` tự động trộn ngay có thể phát sinh xung đột bất ngờ nếu Working Tree đang bẩn.
- **Lạm dụng `git push --force` trên nhánh dùng chung (`main`):** Sẽ ghi đè và phá hủy lịch sử commit của đồng đội! Chỉ dùng `--force-with-lease` trên nhánh cá nhân khi thực sự cần.
- **Quên xóa dấu `<<<<<<<` sau khi sửa conflict:** File Python sẽ lập tức bị `SyntaxError` khi chạy. Luôn chạy kiểm thử `pytest` sau mỗi lần giải quyết conflict và trước khi đẩy PR lên GitHub.
- **Mẹo Code Review chuyên nghiệp:** Giữ mỗi Pull Request gọn (dưới ~300 dòng thay đổi), viết mô tả rõ *mục tiêu*, *cách kiểm thử* và đính kèm kết quả test pass để người review phản hồi nhanh.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong mô hình 3 vùng của Git (Working Tree, Staging Area, Repository), vai trò chính của **Staging Area (Index)** là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Vùng đệm tự động đồng bộ mã nguồn lên nhánh tương ứng trên máy chủ GitHub ngay sau khi lưu file", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Khu vực trung gian để chọn lọc chính xác các thay đổi sẽ được đóng gói vào lần `git commit` kế tiếp", "distractor_error_type": None},
                        {"key": "C", "text": "Nơi lưu tạm toàn bộ các thay đổi vừa hoàn tác bằng `git restore` để có thể khôi phục lại bất cứ lúc nào", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Kho chứa lịch sử các commit đã hoàn tất trước khi đẩy lên remote bằng `git push`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Staging Area cho phép bạn chọn lọc từng file/thay đổi bằng `git add` để tạo ra các commit sạch sẽ, đúng chủ đề.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Tệp `.gitignore` trong một dự án Python được dùng để làm gì?",
                    "code_snippet": "# .gitignore\n.venv/\n__pycache__/\n.env",
                    "options_json": [
                        {"key": "A", "text": "Khai báo danh sách file/thư mục nhạy cảm hoặc sinh tự động mà Git không nên theo dõi (track)", "distractor_error_type": None},
                        {"key": "B", "text": "Tự động xóa khỏi lịch sử mọi commit cũ trước đó nếu lỡ chứa các file nhạy cảm như `.env`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Liệt kê các gói thư viện không cần thiết để `pip install` bỏ qua khi dựng môi trường ảo", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Ẩn các thư mục nhạy cảm khỏi giao diện kho mã nguồn GitHub nhưng vẫn sao lưu đầy đủ trong Git", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`.gitignore` giúp tránh đẩy nhầm mật khẩu (`.env`), môi trường ảo (`.venv/`) và file rác (`__pycache__/`) vào kho Git.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Sự khác biệt cốt lõi giữa `git fetch` và `git pull` là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`git fetch` tải commit mới về kho cục bộ nhưng **không** trộn vào nhánh hiện tại; `git pull` tải về rồi tự tích hợp ngay", "distractor_error_type": None},
                        {"key": "B", "text": "`git fetch` chỉ tải thông điệp commit về để xem trước, còn `git pull` mới tải nội dung thay đổi của từng tệp", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`git fetch` ghi đè file ở Working Tree theo remote, còn `git pull` yêu cầu tạo nhánh mới trước khi trộn", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`git fetch` đẩy các thay đổi từ máy lên GitHub, còn `git pull` kéo mã nguồn mới nhất từ GitHub về", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`git pull` về bản chất tương đương `git fetch` cộng thêm bước tích hợp (`git merge` hoặc `rebase`) vào nhánh hiện tại.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Theo quy chuẩn **Conventional Commits**, thông điệp commit nào dưới đây mô tả đúng chuẩn việc **thêm một tính năng mới** cho module xuất báo cáo?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`chore(report): thêm chức năng xuất doanh thu ra file CSV`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`fix(report): bổ sung chức năng xuất file CSV doanh thu mới`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`feat(report): thêm chức năng xuất doanh thu ra CSV`", "distractor_error_type": None},
                        {"key": "D", "text": "`docs(report): thêm nút xuất báo cáo doanh thu`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Tiền tố `feat` (feature) dành cho tính năng mới, `fix` cho sửa lỗi, và `docs` cho cập nhật tài liệu.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi xảy ra **Merge Conflict**, Git chèn các dấu `<<<<<<< HEAD`, `=======`, `>>>>>>> feat/x` vào file. Ba dấu này biểu diễn điều gì?",
                    "code_snippet": "<<<<<<< HEAD\nrate = 0.08\n=======\nrate = 0.10\n>>>>>>> feat/x",
                    "options_json": [
                        {"key": "A", "text": "Giữa `<<<` và `===` là code của nhánh hiện tại (`ours`); giữa `===` và `>>>` là code của nhánh đang trộn vào (`theirs`)", "distractor_error_type": None},
                        {"key": "B", "text": "Giữa `<<<` và `===` là phần code được Git tự động giữ lại; giữa `===` và `>>>` là phần code cũ sắp bị loại bỏ", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Đây là cú pháp đánh dấu đặc biệt để trình thông dịch Python tạm bỏ qua xung đột và chạy tiếp phần còn lại", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Giữa `<<<` và `===` là phần code của nhánh đang trộn vào (`feat/x`); giữa `===` và `>>>` là phần code của nhánh hiện tại (`HEAD`)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khối phía trên `=======` luôn thuộc về `HEAD` (nhánh đang đứng - ours), khối phía dưới thuộc về nhánh đang merge vào (theirs).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Giả sử trên nhánh `main`, tệp `ver.txt` chứa `v1`. Sau chuỗi lệnh Git dưới đây, nội dung tệp `ver.txt` khi quay về `main` là gì?",
                    "code_snippet": "git switch -c feat/v2\n# Sửa nội dung ver.txt thành 'v2'\ngit add ver.txt\ngit commit -m \"feat: bump to v2\"\ngit switch main",
                    "options_json": [
                        {"key": "A", "text": "`v2` vì mọi commit đều tự động cập nhật `main`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`v1` vì commit mới chỉ nằm trên nhánh `feat/v2` và chưa được merge vào `main`", "distractor_error_type": None},
                        {"key": "C", "text": "Tệp `ver.txt` bị xóa trống", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Xảy ra Merge Conflict ngay tại lệnh `git switch main`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Các nhánh trong Git độc lập với nhau; commit trên `feat/v2` không làm thay đổi lịch sử `main` cho tới khi bạn chạy `git merge feat/v2`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền lệnh phụ của Git vào chỗ `___` để vừa tạo nhánh mới `feat/export-csv` vừa chuyển ngay sang nhánh đó (theo cú pháp Git hiện đại):",
                    "code_snippet": "git ___ -c feat/export-csv",
                    "options_json": None,
                    "correct_answer": "switch",
                    "explanation_md": "`git switch -c <branch>` (tương đương cách cũ `git checkout -b <branch>`) tạo và chuyển sang nhánh mới ngay lập tức.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền tên hàm trong module `fnmatch` vào chỗ `___` để kiểm tra đường dẫn `path` có khớp mẫu wildcard `.gitignore` hay không:",
                    "code_snippet": "import fnmatch\nis_ignored = fnmatch.___(path, '*.pyc')",
                    "options_json": None,
                    "correct_answer": "fnmatch || fnmatchcase",
                    "explanation_md": "`fnmatch.fnmatch(name, pattern)` (hoặc `fnmatchcase` phân biệt hoa/thường tuyệt đối) so khớp chuỗi theo mẫu wildcard Unix như `*` và `?`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã Python phân tích đầu ra `git status --short` sau in ra kết quả nào?",
                    "code_snippet": "lines = [' M app.py', '?? temp.log', 'A  utils.py']\nuntracked = [ln[3:] for ln in lines if ln.startswith('??')]\nprint(untracked)",
                    "options_json": [
                        {"key": "A", "text": "`['app.py']`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`['temp.log']`", "distractor_error_type": None},
                        {"key": "C", "text": "`['?? temp.log']`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`['temp.log', 'utils.py']`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Chỉ dòng `'?? temp.log'` bắt đầu bằng `'??'`, và lát cắt `ln[3:]` lấy từ ký tự thứ 3 trở đi cho ra `'temp.log'`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã đếm số commit theo loại Conventional Commits dưới đây in ra gì?",
                    "code_snippet": "msgs = ['feat: login', 'fix(db): pool', 'chore: lint', 'feat(ui): chart']\ncounts = {}\nfor m in msgs:\n    kind = m.split(':', 1)[0].split('(', 1)[0]\n    counts[kind] = counts.get(kind, 0) + 1\nprint(counts['feat'], counts.get('docs', 0))",
                    "options_json": [
                        {"key": "A", "text": "`1 0`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`2 0`", "distractor_error_type": None},
                        {"key": "C", "text": "`2 1`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `KeyError` với `'docs'`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Cả `'feat: login'` và `'feat(ui): chart'` đều tách ra `kind == 'feat'` nên `counts['feat'] == 2`; `counts.get('docs', 0)` trả về `0`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm Python dưới đây muốn phát hiện file có chứa dấu hiệu Merge Conflict hay không, nhưng lại trả về `False` với dòng `<<<<<<< HEAD`. Lỗi ở đâu?",
                    "code_snippet": "def has_conflict(text: str) -> bool:\n    return any(line.strip() == '<<<<<<<' for line in text.splitlines())",
                    "options_json": [
                        {"key": "A", "text": "Dòng conflict có kèm tên nhánh (như `<<<<<<< HEAD`), nên phải dùng `line.startswith('<<<<<<<')`", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm `any()` chỉ nhận đối tượng `list` hoàn chỉnh chứ không chạy trực tiếp được với generator expression", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Chuẩn Merge Conflict của Git dùng 5 dấu `<` ở đầu dòng chứ không phải 7 dấu `<`, nên `==` không khớp", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Phải dùng `text.split('\\n')` thay cho `splitlines()`, vì `splitlines()` cắt bỏ các dấu `<` ở đầu dòng", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Git ghi kèm nhãn nhánh sau 7 dấu `<` (như `<<<<<<< HEAD`), nên so sánh bằng tuyệt đối `== '<<<<<<<'` sẽ luôn sai.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã tách tiêu đề Conventional Commit thành `(prefix, desc)` bị lỗi `ValueError: too many values to unpack` khi gặp thông điệp có URL chứa dấu `:`. Cách sửa đúng là gì?",
                    "code_snippet": "msg = 'docs: xem hướng dẫn tại https://docs.python.org'\nprefix, desc = msg.split(':')",
                    "options_json": [
                        {"key": "A", "text": "Dùng `msg.split(':', 1)` để chỉ tách tại dấu `:` đầu tiên", "distractor_error_type": None},
                        {"key": "B", "text": "Không được chứa URL có dấu `:` trong tiêu đề commit", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Đổi thành `msg.rsplit(':')` để tách từ phải sang", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Thay dấu `:` bằng khoảng trắng trong `split(' ')`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`msg.split(':')` tách thành 3 phần vì `https:` cũng có dấu `:`. Tham số `maxsplit=1` (`msg.split(':', 1)`) đảm bảo luôn tách đúng 2 phần.",
                    "primary_error_type": "application",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 3.9: Phân loại tập tin từ đầu ra `git status --short`",
                    "problem_md": """### Đề bài
Viết hàm `classify_git_status(status_text: str) -> dict[str, list[str]]` phân tích chuỗi đầu ra nhiều dòng của lệnh `git status --short`:
- Mỗi dòng không rỗng có 2 ký tự mã trạng thái ở đầu, theo sau là dấu cách và đường dẫn file (ví dụ: `"?? temp.log"`, `"A  app.py"`, `" M utils.py"`, `"M  main.py"`).
- Quy tắc phân loại (bỏ qua dòng trống):
  - Nếu 2 ký tự đầu là `"??"` → đưa tên file (đã `.strip()`) vào khóa `"untracked"`.
  - Ngược lại, nếu `'A'` xuất hiện trong 2 ký tự đầu → đưa vào khóa `"added"`.
  - Ngược lại, nếu `'M'` xuất hiện trong 2 ký tự đầu → đưa vào khóa `"modified"`.
- Trả về từ điển có đúng 3 khóa `{"modified": [...], "added": [...], "untracked": [...]}` với mỗi danh sách đã sắp xếp theo thứ tự bảng chữ cái A → Z.

### Ví dụ
Input:
```text
 M app.py
?? notes.txt
A  models.py
M  config.py
```
Output: `{'modified': ['app.py', 'config.py'], 'added': ['models.py'], 'untracked': ['notes.txt']}`""",
                    "starter_code": """def classify_git_status(status_text: str) -> dict[str, list[str]]:
    # Phân tích 2 ký tự mã trạng thái ở đầu mỗi dòng và gom nhóm modified/added/untracked
    pass
""",
                    "solution_code": """def classify_git_status(status_text: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {"modified": [], "added": [], "untracked": []}
    for raw_line in status_text.splitlines():
        if not raw_line.strip() or len(raw_line) < 4:
            continue
        code = raw_line[:2]
        filepath = raw_line[3:].strip()
        if not filepath:
            continue
        if code == "??":
            result["untracked"].append(filepath)
        elif "A" in code:
            result["added"].append(filepath)
        elif "M" in code:
            result["modified"].append(filepath)
    for key in result:
        result[key].sort()
    return result
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "KHÔNG gọi `.strip()` lên cả dòng trước khi lấy `code = raw_line[:2]`, vì mã `' M'` có dấu cách có nghĩa ở vị trí đầu!",
                    "hint_level_2": "Lấy tên file bằng `raw_line[3:].strip()`, phân nhánh `code == '??'`, `'A' in code`, `'M' in code` rồi gọi `.sort()` từng danh sách.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "s=' M app.py\\n?? notes.txt\\nA  models.py\\nM  config.py'\nprint(classify_git_status(s))", "expected_output": "{'modified': ['app.py', 'config.py'], 'added': ['models.py'], 'untracked': ['notes.txt']}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đủ cả 3 nhóm trạng thái"},
                        {"input_data": "print(classify_git_status(''))", "expected_output": "{'modified': [], 'added': [], 'untracked': []}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: working tree sạch"},
                        {"input_data": "s='?? z.log\\n?? a.log\\nAM new_mod.py'\nprint(classify_git_status(s))", "expected_output": "{'modified': [], 'added': ['new_mod.py'], 'untracked': ['a.log', 'z.log']}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: ưu tiên A cho mã AM và sắp xếp A-Z"},
                        {"input_data": "s='\\nMM core/engine.py\\n D old.py\\n'\nprint(classify_git_status(s))", "expected_output": "{'modified': ['core/engine.py'], 'added': [], 'untracked': []}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: mã MM và bỏ qua mã D"},
                    ],
                },
                {
                    "title": "Bài tập 3.10: Kiểm tra đường dẫn bị bỏ qua theo luật `.gitignore` (`fnmatch`)",
                    "problem_md": """### Đề bài
Viết hàm `filter_ignored_paths(paths: list[str], ignore_rules: str) -> tuple[list[str], list[str]]` mô phỏng cơ chế lọc file của `.gitignore` dùng thư viện chuẩn `fnmatch`:
- Phân tích `ignore_rules` từng dòng: bỏ qua dòng trống và dòng comment bắt đầu bằng `#` (sau khi `.strip()`).
- Một đường dẫn `p` (dùng dấu `/`) bị xem là **ignored** nếu khớp ít nhất một luật `rule`:
  - Nếu `rule` kết thúc bằng `"/"` (luật thư mục, ví dụ `".venv/"`, `"__pycache__/"`): bỏ dấu `/` cuối thành `dir_pat`; `p` bị bỏ qua nếu có bất kỳ tên thư mục cha nào trong `p.split("/")[:-1]` khớp `fnmatch.fnmatch(part, dir_pat)` (hoặc `p == dir_pat`).
  - Nếu `rule` không kết thúc bằng `"/"` (luật file/wildcard, ví dụ `"*.pyc"`, `".env"`, `"logs/*.log"`): `p` bị bỏ qua nếu `fnmatch.fnmatch(p, rule)`, HOẶC nếu `rule` không chứa `"/"` và tên file cuối `p.split("/")[-1]` khớp `fnmatch.fnmatch(basename, rule)`.
- Trả về cặp `(tracked, ignored)` giữ nguyên thứ tự ban đầu của `paths`.""",
                    "starter_code": """import fnmatch


def filter_ignored_paths(paths: list[str], ignore_rules: str) -> tuple[list[str], list[str]]:
    # Tách luật từ ignore_rules (bỏ comment '#') và dùng fnmatch phân tách (tracked, ignored)
    pass
""",
                    "solution_code": """import fnmatch


def filter_ignored_paths(paths: list[str], ignore_rules: str) -> tuple[list[str], list[str]]:
    rules: list[str] = []
    for raw in ignore_rules.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        rules.append(line)

    tracked: list[str] = []
    ignored: list[str] = []

    for path in paths:
        parts = path.split("/")
        basename = parts[-1]
        parent_dirs = parts[:-1]
        is_ign = False
        for rule in rules:
            if rule.endswith("/"):
                dir_pat = rule.rstrip("/")
                if path == dir_pat or any(fnmatch.fnmatch(d, dir_pat) for d in parent_dirs):
                    is_ign = True
                    break
            else:
                if fnmatch.fnmatch(path, rule):
                    is_ign = True
                    break
                if "/" not in rule and fnmatch.fnmatch(basename, rule):
                    is_ign = True
                    break
        if is_ign:
            ignored.append(path)
        else:
            tracked.append(path)

    return tracked, ignored
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Tách `parts = path.split('/')` để lấy thư mục cha `parts[:-1]` và tên file cuối `parts[-1]`.",
                    "hint_level_2": "Xử lý riêng 2 trường hợp: `rule.endswith('/')` kiểm tra thư mục cha, ngược lại kiểm tra `fnmatch.fnmatch(path, rule)` và `fnmatch.fnmatch(basename, rule)` khi `'/' not in rule`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "rules='# py\\n.venv/\\n*.pyc\\n.env'\npaths=['app/main.py','.venv/bin/py','app/a.pyc','.env']\nprint(filter_ignored_paths(paths, rules))", "expected_output": "(['app/main.py'], ['.venv/bin/py', 'app/a.pyc', '.env'])", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: thư mục .venv/, wildcard *.pyc và file .env"},
                        {"input_data": "rules='__pycache__/\\nlogs/*.log'\npaths=['src/__pycache__/x.py','logs/app.log','src/app.log']\nprint(filter_ignored_paths(paths, rules))", "expected_output": "(['src/app.log'], ['src/__pycache__/x.py', 'logs/app.log'])", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: thư mục lồng nhau và luật có dấu /"},
                        {"input_data": "print(filter_ignored_paths(['a.py','b.py'], '# only comment\\n\\n'))", "expected_output": "(['a.py', 'b.py'], [])", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: không có luật bỏ qua nào"},
                        {"input_data": "rules='build/\\n*.tmp'\npaths=['build/out.txt','src/build','tmp/a.tmp','notes.txt']\nprint(filter_ignored_paths(paths, rules))", "expected_output": "(['src/build', 'notes.txt'], ['build/out.txt', 'tmp/a.tmp'])", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: phân biệt thư mục build/ với file tên build"},
                    ],
                },
                {
                    "title": "Bài tập 3.11: Tổng hợp Changelog từ nhật ký Conventional Commits",
                    "problem_md": """### Đề bài
Viết hàm `build_changelog(commit_lines: list[str]) -> dict[str, list[str]]` phân tích danh sách thông điệp commit theo chuẩn Conventional Commits:
- Mỗi dòng hợp lệ có dạng `<type>: <description>` hoặc `<type>(<scope>): <description>`.
- Chỉ trích xuất 3 loại chính (không phân biệt chữ hoa/thường ở `<type>`, chuẩn hóa về chữ thường): `"feat"`, `"fix"`, `"docs"`.
- Bỏ qua các dòng không chứa dấu `:`, có `<type>` khác 3 loại trên (như `chore`, `style`), scope rỗng kiểu `feat(): ...` (không có ngoặc đóng hợp lệ), hoặc phần `<description>` rỗng sau khi `.strip()`.
- Lưu ý: phần `<description>` có thể chứa dấu `:` (ví dụ URL) — phải giữ nguyên toàn bộ phần mô tả sau dấu `:` đầu tiên.
- Trả về `{"feat": [...], "fix": [...], "docs": [...]}` giữ nguyên thứ tự xuất hiện.""",
                    "starter_code": """def build_changelog(commit_lines: list[str]) -> dict[str, list[str]]:
    # Phân tích từng dòng commit, nhóm vào 'feat', 'fix', 'docs'
    pass
""",
                    "solution_code": """import re

_COMMIT_RE = re.compile(r"^([a-zA-Z]+)(?:\\(([a-zA-Z0-9_.-]+)\\))?:\\s*(.+)$")


def build_changelog(commit_lines: list[str]) -> dict[str, list[str]]:
    changelog: dict[str, list[str]] = {"feat": [], "fix": [], "docs": []}
    for raw in commit_lines:
        line = raw.strip()
        if not line:
            continue
        match = _COMMIT_RE.match(line)
        if not match:
            continue
        kind = match.group(1).lower()
        desc = match.group(3).strip()
        if kind in changelog and desc:
            changelog[kind].append(desc)
    return changelog
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Có thể dùng `re.compile(r'^([a-zA-Z]+)(?:\\(([a-zA-Z0-9_.-]+)\\))?:\\s*(.+)$')` hoặc `split(':', 1)` để tách chính xác phần header và mô tả.",
                    "hint_level_2": "Chuẩn hóa `kind = kind.lower()`, chỉ thêm vào `changelog[kind]` khi `kind in {'feat', 'fix', 'docs'}` và `desc` không rỗng.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "logs=['feat(auth): thêm OAuth','fix: chia cho 0','chore: dọn code','docs: cập nhật README']\nprint(build_changelog(logs))", "expected_output": "{'feat': ['thêm OAuth'], 'fix': ['chia cho 0'], 'docs': ['cập nhật README']}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: phân loại feat/fix/docs và bỏ qua chore"},
                        {"input_data": "logs=['DOCS: link https://py.org','feat(): sai scope','invalid line']\nprint(build_changelog(logs))", "expected_output": "{'feat': [], 'fix': [], 'docs': ['link https://py.org']}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: không phân biệt hoa thường, mô tả chứa dấu : và lọc dòng lỗi"},
                        {"input_data": "print(build_changelog([]))", "expected_output": "{'feat': [], 'fix': [], 'docs': []}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: danh sách commit rỗng"},
                        {"input_data": "logs=['feat: A','fix(api): B','feat(ui): C','fix:   ']\nprint(build_changelog(logs))", "expected_output": "{'feat': ['A', 'C'], 'fix': ['B'], 'docs': []}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: giữ đúng thứ tự và bỏ qua mô tả rỗng"},
                    ],
                },
                {
                    "title": "Bài tập 3.12: Phát hiện & Giải quyết khối xung đột Merge Conflict (`ours`/`theirs`)",
                    "problem_md": """### Đề bài
Viết hàm `resolve_merge_conflicts(content: str, strategy: str = "ours") -> tuple[str, int]` tự động phát hiện và giải quyết các khối xung đột Git trong văn bản:
- `strategy` chỉ chấp nhận `"ours"` hoặc `"theirs"`. Nếu khác → `raise ValueError("Invalid strategy")`.
- Khối xung đột chuẩn Git có cấu trúc:
  ```text
  <<<<<<< <nhãn nhánh hiện tại>
  (0 hoặc nhiều dòng thuộc ours)
  =======
  (0 hoặc nhiều dòng thuộc theirs)
  >>>>>>> <nhãn nhánh trộn vào>
  ```
- Quy tắc xử lý:
  - Các dòng nằm ngoài khối xung đột được giữ nguyên thứ tự.
  - Với mỗi khối xung đột hợp lệ: giữ lại các dòng `ours` nếu `strategy == "ours"`, ngược lại giữ các dòng `theirs`; đồng thời tăng số lượng xung đột đã giải quyết `conflict_count` lên `1`.
  - Nếu gặp khối xung đột bị thiếu `"======="` hoặc thiếu `">>>>>>>"` (cấu trúc hỏng / lồng sai) → `raise ValueError("Malformed conflict block")`.
- Trả về cặp `(resolved_text, conflict_count)` với `resolved_text = "\\n".join(result_lines)`.""",
                    "starter_code": """def resolve_merge_conflicts(content: str, strategy: str = "ours") -> tuple[str, int]:
    # Kiểm tra strategy, duyệt theo máy trạng thái (normal -> ours -> theirs) để giải quyết xung đột
    pass
""",
                    "solution_code": """def resolve_merge_conflicts(content: str, strategy: str = "ours") -> tuple[str, int]:
    if strategy not in {"ours", "theirs"}:
        raise ValueError("Invalid strategy")

    result_lines: list[str] = []
    ours_lines: list[str] = []
    theirs_lines: list[str] = []
    state = "normal"  # "normal" | "ours" | "theirs"
    conflict_count = 0

    for line in content.splitlines():
        if state == "normal":
            if line.startswith("<<<<<<<"):
                state = "ours"
                ours_lines = []
                theirs_lines = []
            elif line == "=======" or line.startswith(">>>>>>>"):
                raise ValueError("Malformed conflict block")
            else:
                result_lines.append(line)
        elif state == "ours":
            if line == "=======":
                state = "theirs"
            elif line.startswith("<<<<<<<") or line.startswith(">>>>>>>"):
                raise ValueError("Malformed conflict block")
            else:
                ours_lines.append(line)
        elif state == "theirs":
            if line.startswith(">>>>>>>"):
                result_lines.extend(ours_lines if strategy == "ours" else theirs_lines)
                conflict_count += 1
                state = "normal"
            elif line.startswith("<<<<<<<") or line == "=======":
                raise ValueError("Malformed conflict block")
            else:
                theirs_lines.append(line)

    if state != "normal":
        raise ValueError("Malformed conflict block")

    return "\\n".join(result_lines), conflict_count
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Sử dụng biến trạng thái `state` với 3 giá trị `'normal'`, `'ours'`, `'theirs'` khi duyệt từng dòng của `content.splitlines()`.",
                    "hint_level_2": "Khi gặp `>>>>>>>` ở trạng thái `'theirs'`, nối `ours_lines` hoặc `theirs_lines` vào kết quả và tăng `conflict_count`; nếu kết thúc vòng lặp mà `state != 'normal'` thì `raise ValueError`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": "txt='x = 1\\n<<<<<<< HEAD\\ny = 2\\n=======\\ny = 99\\n>>>>>>> feat/y\\nprint(x + y)'\nres, cnt = resolve_merge_conflicts(txt, 'ours')\nprint(cnt, repr(res))",
                            "expected_output": "1 'x = 1\\ny = 2\\nprint(x + y)'",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: giải quyết 1 xung đột theo chiến lược ours",
                        },
                        {
                            "input_data": "txt='<<<<<<< HEAD\\nA\\n=======\\nB\\nC\\n>>>>>>> feat'\nres, cnt = resolve_merge_conflicts(txt, 'theirs')\nprint(cnt, repr(res))",
                            "expected_output": "1 'B\\nC'",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: giải quyết theo chiến lược theirs với nhiều dòng",
                        },
                        {
                            "input_data": "txt='<<<<<<< HEAD\\n1\\n=======\\n2\\n>>>>>>> b1\\nmid\\n<<<<<<< HEAD\\n3\\n=======\\n4\\n>>>>>>> b2'\nres, cnt = resolve_merge_conflicts(txt, 'theirs')\nprint(cnt, repr(res))",
                            "expected_output": "2 '2\\nmid\\n4'",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: nhiều khối xung đột liên tiếp",
                        },
                        {
                            "input_data": "try:\n    resolve_merge_conflicts('<<<<<<< HEAD\\nonly_ours', 'ours')\nexcept ValueError:\n    print('MALFORMED')\ntry:\n    resolve_merge_conflicts('ok', 'both')\nexcept ValueError:\n    print('BAD_STRATEGY')",
                            "expected_output": "MALFORMED\nBAD_STRATEGY",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: khối xung đột hỏng và strategy không hợp lệ",
                        },
                    ],
                },
            ],
        },
    ],
}
