"""Giai đoạn 2 (PY-G2): Cấu trúc Dữ liệu & Hàm — Rất quan trọng (Phương án B chuyên sâu)."""

from __future__ import annotations

STAGE2_COURSE: dict = {
    "code": "PY-G2",
    "title": "Lớp 2: Cấu trúc Dữ liệu, Hàm & Thuật toán (Big-O, Tìm kiếm & Sắp xếp)",
    "description": (
        "Giai đoạn 2 trong lộ trình Python đến Data Science/AI: tiếp nối khung tư duy giải bài toán 7 bước để "
        "làm chủ List, Tuple, Set, Dictionary, Indexing/Slicing, Comprehension, Hàm (def, return, *args, **kwargs), "
        "Lambda/Map/Filter/Zip, Đệ quy (Recursion), Scope (LEGB) và Độ phức tạp Thuật toán "
        "(Big-O, Tìm kiếm Linear/Binary Search, Sắp xếp Merge/Quick/Timsort) kèm 60 câu hỏi và 20 bài thực hành code."
    ),
    "is_published": True,
    "topics": [
        # =====================================================================
        # TOPIC G2-T1: List, Tuple, Indexing & Slicing
        # =====================================================================
        {
            "code": "G2-T1",
            "title": "List, Tuple, Indexing & Slicing chuyên sâu",
            "description": "Phân biệt Mutable (List) vs Immutable (Tuple), unpacking và làm chủ cú pháp cắt lát [start:stop:step].",
            "order_index": 1,
            "prerequisites": ["PY-G1:G1-T5"],
            "lessons": [
                {
                    "title": "Bài 2.1: List và Tuple — Lưu trữ có thứ tự, Mutable vs Immutable",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# List và Tuple trong Python 3.10+

## 1. Giải thích bản chất
- **`list` (`[...]`):** Danh sách có thứ tự, **khả biến (Mutable)** — có thể thêm (`.append`, `.insert`, `.extend`), xóa (`.pop`, `.remove`), sửa phần tử tại chỗ.
- **`tuple` (`(...)`):** Bộ giá trị có thứ tự, **bất biến (Immutable)** — không thể thay đổi sau khi tạo, nhẹ RAM hơn `list`, có thể làm khóa (key) trong `dict` hoặc phần tử trong `set`.
- **Ví dụ thực tế:** Danh sách bài học trong giỏ hàng thay đổi liên tục → dùng `list`; tọa độ GPS `(10.7626, 106.6601)` hoặc kích thước ảnh `(224, 224, 3)` cố định → dùng `tuple`.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# 1. Thao tác chuẩn trên List
scores = [7.5, 8.0, 9.2]
scores.append(8.8)             # Thêm vào cuối (O(1))
scores.insert(0, 6.5)          # Chèn vào đầu (O(n))
last_item = scores.pop()       # Lấy và xóa phần tử cuối -> 8.8
print("Danh sách điểm:", scores, "| Đã pop:", last_item)

# Sắp xếp: .sort() sửa tại chỗ vs sorted() trả về list mới
desc_scores = sorted(scores, reverse=True)
print("Gốc:", scores, "| Giảm dần:", desc_scores)

# 2. Tuple & Unpacking cực gọn
image_shape = (224, 224, 3)
height, width, channels = image_shape   # Unpacking
single_tuple = (42,)                    # BẮT BUỘC có dấu phẩy cho tuple 1 phần tử!
print(f"Ảnh {width}x{height}, {channels} kênh màu | Tuple 1 phần tử: {type(single_tuple)}")
```

**Output dự kiến:**
```text
Danh sách điểm: [6.5, 7.5, 8.0, 9.2] | Đã pop: 8.8
Gốc: [6.5, 7.5, 8.0, 9.2] | Giảm dần: [9.2, 8.0, 7.5, 6.5]
Ảnh 224x224, 3 kênh màu | Tuple 1 phần tử: <class 'tuple'>
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Bẫy `a = b` trên `list` (Aliasing):** `b = a` KHÔNG tạo bản sao mới mà cả hai trỏ cùng 1 list! Sửa `b[0]` sẽ làm hỏng luôn `a[0]`. Hãy dùng `b = a.copy()` hoặc `b = a[:]`.
- **Quên dấu phẩy ở tuple 1 phần tử:** `(42)` chỉ là số nguyên `int`, phải viết `(42,)` mới là `tuple`.
- **Gán nhầm kết quả `.sort()`:** `x = nums.sort()` khiến `x` bằng `None` vì `.sort()` sửa tại chỗ và trả về `None`.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Danh sách bản ghi trả về từ SQL/JSON API (`list`), bộ cấu hình bất biến (`tuple`).
- **Data / AI:** Shape của Tensor/Ảnh luôn là `tuple` `(batch, height, width, channels)`; danh sách lịch sử loss qua các epoch là `list`.

## 5. Tư duy chọn Cấu trúc Dữ liệu trong 7 bước giải bài toán
Khi phân tích Input/Output ở Bước 2–4, hãy tự hỏi 3 câu trước khi code:
1. **Dữ liệu có cần giữ thứ tự và thêm/xóa linh hoạt không?** → Chọn `list`.
2. **Dữ liệu có cố định (tọa độ, cấu hình, cặp trả về từ hàm) không?** → Chọn `tuple` để chống sửa nhầm.
3. **Có cần tra cứu nhanh theo khóa hoặc khử trùng lặp không?** → Dùng `dict` / `set` ($O(1)$) ở chương kế tiếp thay vì duyệt `list` ($O(n)$).""",
                },
                {
                    "title": "Bài 2.2: Indexing & Slicing chuyên sâu kèm Bảng Trace chỉ số âm",
                    "order_index": 2,
                    "estimated_minutes": 28,
                    "content_md": """# Indexing và Slicing `[start:stop:step]`

## 1. Giải thích bản chất
- **Indexing:** Truy cập 1 phần tử theo vị trí dương (`0, 1, 2...` từ trái) hoặc âm (`-1, -2...` từ phải).
- **Slicing (`seq[start:stop:step]`):** Cắt một đoạn con theo khoảng **nửa mở `[start, stop)`** và **luôn trả về đối tượng mới** (không làm lỗi `IndexError` kể cả khi `stop` vượt độ dài!).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
data = [10, 20, 30, 40, 50, 60]

print("Phần tử đầu & cuối:", data[0], data[-1])
print("3 phần tử đầu ([:3]):", data[:3])
print("2 phần tử cuối ([-2:]):", data[-2:])
print("Vị trí chẵn ([::2]):", data[::2])
print("Đảo ngược danh sách ([::-1]):", data[::-1])

# Chia dữ liệu Train / Validation (80% / 20%) bằng Slicing
split_idx = int(len(data) * 0.8)
train_set = data[:split_idx]
val_set = data[split_idx:]
print("Train:", train_set, "| Val:", val_set)
```

**Output dự kiến:**
```text
Phần tử đầu & cuối: 10 60
3 phần tử đầu ([:3]): [10, 20, 30]
2 phần tử cuối ([-2:]): [50, 60]
Vị trí chẵn ([::2]): [10, 30, 50]
Đảo ngược danh sách ([::-1]): [60, 50, 40, 30, 20, 10]
Train: [10, 20, 30, 40] | Val: [50, 60]
```

## 3. Bảng Trace chỉ số dương & âm trên `data = [10, 20, 30, 40, 50, 60]`

| Phần tử | `10` | `20` | `30` | `40` | `50` | `60` |
|---|---|---|---|---|---|---|
| Index dương | `0` | `1` | `2` | `3` | `4` | `5` |
| Index âm | `-6` | `-5` | `-4` | `-3` | `-2` | `-1` |

- `data[1:4]` → lấy index `1, 2, 3` → `[20, 30, 40]`.
- `data[4:1:-1]` → đi lùi từ index `4` dừng trước index `1` (`4, 3, 2`) → `[50, 40, 30]`.

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Step âm nhưng `start < stop`:** `data[1:4:-1]` trả về `[]` rỗng vì đi lùi từ 1 không bao giờ tới được 4!
- **Slicing tạo bản copy mới tốn RAM trên mảng hàng triệu phần tử:** Khi làm việc với dữ liệu cực lớn (sau này ở NumPy), cần biết sự khác biệt giữa *copy* (Python list) và *view* (NumPy array).

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Cắt trang dữ liệu trong RAM `items[offset : offset + limit]`, lấy 10 log gần nhất `logs[-10:]`.
- **Data / AI:** Tách tập `Train / Validation / Test`, cắt cửa sổ trượt chuỗi thời gian (Sliding Window) cho bài toán dự báo chứng khoán/nhu cầu.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Biểu thức nào sau đây tạo ra một **`tuple` có đúng 1 phần tử**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`(10,)`", "distractor_error_type": None},
                        {"key": "B", "text": "`(10)`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "`[10]`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`{10}`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`(10)` chỉ là ngoặc toán học quanh số nguyên `10`; dấu phẩy trong `(10,)` mới xác định đó là `tuple`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra gì?",
                    "code_snippet": "nums = [10, 20, 30, 40, 50]\nprint(nums[4:1:-1])",
                    "options_json": [
                        {"key": "A", "text": "`[50, 40, 30]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[50, 40, 30, 20]`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`[40, 30, 20]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`[]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Bắt đầu tại index `4` (`50`), lùi từng bước `-1` và dừng trước index `1` (`20`) -> lấy các index `4, 3, 2` là `[50, 40, 30]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau in ra giá trị nào?",
                    "code_snippet": "a = [1, 2, 3]\nb = a\nb.append(4)\nprint(a)",
                    "options_json": [
                        {"key": "A", "text": "`[1, 2, 3, 4]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[1, 2, 3]`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`[4, 1, 2, 3]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi vì sửa `b` không ảnh hưởng `a`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`b = a` chỉ gán thêm tham chiếu tới cùng một đối tượng `list` trong bộ nhớ. Sửa qua `b` làm thay đổi luôn `a`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã muốn in danh sách đã sắp xếp tăng dần nhưng lại in ra `None`. Vì sao?",
                    "code_snippet": "scores = [8, 5, 9]\nsorted_scores = scores.sort()\nprint(sorted_scores)",
                    "options_json": [
                        {"key": "A", "text": "`.sort()` sửa trực tiếp và trả về `None`; cần list mới hãy dùng `sorted(scores)`", "distractor_error_type": None},
                        {"key": "B", "text": "Phương thức `.sort()` chỉ sắp xếp tạm thời và tự hoàn tác nếu không gán lại chính biến `scores` ban đầu sau khi gọi hàm", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phải truyền rõ `reverse=False` hoặc `inplace=False` vào `.sort()` thì phương thức mới trả về danh sách đã sắp xếp", "distractor_error_type": "application"},
                        {"key": "D", "text": "Cần gọi `scores.sort()` rồi ép kiểu bằng `list(scores.sort())` để lấy kết quả", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`list.sort()` biến đổi list gốc tại chỗ và luôn trả về `None`. Hãy dùng `sorted(scores)` nếu muốn lấy bản sao đã sắp xếp.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm muốn xóa tất cả số chẵn trong danh sách `nums`, nhưng với `[2, 4, 6]` lại sót số `4`. Nguyên nhân là gì?",
                    "code_snippet": "nums = [2, 4, 6]\nfor x in nums:\n    if x % 2 == 0:\n        nums.remove(x)\nprint(nums)  # [4]",
                    "options_json": [
                        {"key": "A", "text": "Xóa phần tử ngay trên list đang duyệt làm dịch chỉ số và bỏ sót phần tử kế tiếp", "distractor_error_type": None},
                        {"key": "B", "text": "`.remove(x)` xóa theo cơ chế trì hoãn (lazy) nên chỉ áp dụng sau khi vòng lặp kết thúc, khiến phần tử giữa bị giữ lại", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Biểu thức `x % 2 == 0` bị đánh giá sai ở lượt lặp thứ hai vì `x` không tự cập nhật giá trị sau khi gọi `nums.remove(x)`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Phải đổi `nums` sang `tuple` để xóa phần tử an toàn hơn", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Không bao giờ vừa duyệt vừa xóa trực tiếp trên chính `list` đó. Hãy tạo list mới bằng List Comprehension: `[x for x in nums if x % 2 != 0]`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền biểu thức slicing vào chỗ `___` để lấy **3 phần tử cuối cùng** của danh sách `logs`:",
                    "code_snippet": "recent = ___",
                    "options_json": None,
                    "correct_answer": "logs[-3:]",
                    "explanation_md": "Chỉ số âm `-3` bắt đầu từ phần tử thứ 3 tính từ cuối cho đến hết danh sách.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Cho `a = [1, 2]`. Sự khác biệt giữa `a.append([3, 4])` và `a.extend([3, 4])` là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Cả hai đều sửa `a` tại chỗ và cho `[1, 2, 3, 4]`; `extend` chỉ là tên gọi khác của `append` cho nhiều phần tử", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`append` thêm cả `[3, 4]` làm 1 phần tử (`[1, 2, [3, 4]]`), còn `extend` nối từng phần tử (`[1, 2, 3, 4]`)", "distractor_error_type": None},
                        {"key": "C", "text": "`extend` trả về một list mới và giữ nguyên `a` ban đầu, còn `append` sửa trực tiếp `a` tại chỗ rồi trả về chính `a`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`append` chỉ nhận phần tử đơn kiểu số hoặc chuỗi, còn muốn thêm một `list` con bắt buộc dùng `extend`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`append(x)` luôn thêm `x` như đúng 1 phần tử ở cuối list; `extend(iterable)` duyệt qua từng phần tử của `iterable` để nối vào cuối list gốc.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dùng cú pháp unpacking với dấu `*` sau đây in ra gì?",
                    "code_snippet": "first, *middle, last = (10, 20, 30, 40, 50)\nprint(middle, type(middle).__name__)",
                    "options_json": [
                        {"key": "A", "text": "`(20, 30, 40) tuple`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[20, 30, 40, 50] list`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`[20, 30, 40] list`", "distractor_error_type": None},
                        {"key": "D", "text": "Báo lỗi `ValueError: too many values to unpack`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Unpacking với `*middle` luôn gom các phần tử ở giữa thành một **`list`** (kể cả khi nguồn là `tuple`), nên `middle` là `[20, 30, 40]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Với danh sách lồng nhau `a = [[1, 2], [3, 4]]`, sau khi chạy `b = a.copy()` và `b[0].append(99)`, giá trị của `a` là gì?",
                    "code_snippet": "a = [[1, 2], [3, 4]]\nb = a.copy()\nb[0].append(99)\nprint(a)",
                    "options_json": [
                        {"key": "A", "text": "`[[1, 2], [3, 4]]` vì `.copy()` đã tách biệt hoàn toàn mọi cấp lồng nhau, khác với phép gán tham chiếu trực tiếp `b = a`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[[1, 2, 99], [3, 4]]` vì `.copy()` là bản sao nông (shallow copy), vẫn dùng chung list con bên trong", "distractor_error_type": None},
                        {"key": "C", "text": "`[[1, 2, 99], [3, 4, 99]]` vì `b[0]` và `b[1]` cùng tham chiếu tới một list con khi gọi `.copy()` trên mảng 2D", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `AttributeError` vì list lồng nhau không hỗ trợ phương thức `.copy()`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`list.copy()` và `a[:]` chỉ sao chép nông (shallow copy). Muốn sao chép độc lập mọi tầng lồng nhau phải dùng `copy.deepcopy(a)`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã cắt lát có chỉ số `stop` vượt quá độ dài list dưới đây in ra kết quả nào?",
                    "code_snippet": "data = [5, 10, 15]\nprint(data[1:100])",
                    "options_json": [
                        {"key": "A", "text": "Báo lỗi `IndexError: list index out of range`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[5, 10, 15]`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`[10, 15, None]`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`[10, 15]`", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Khác với indexing đơn lẻ, slicing tự động kẹp biên an toàn trong độ dài list nên `data[1:100]` trả về `[10, 15]` mà không báo lỗi.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền biểu thức slicing vào chỗ `___` để tạo bản sao **đảo ngược** của danh sách `items`:",
                    "code_snippet": "reversed_items = ___",
                    "options_json": None,
                    "correct_answer": "items[::-1]",
                    "explanation_md": "Bước nhảy âm `-1` không ghi `start` và `stop` (`items[::-1]`) sẽ duyệt từ cuối về đầu và trả về list mới đảo ngược.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã tạo bảng `2x3` rồi đổi ô `(0, 0)` thành `1`, nhưng cả 2 hàng đều bị đổi thành `[1, 0, 0]`. Nguyên nhân là gì?",
                    "code_snippet": "grid = [[0] * 3] * 2\ngrid[0][0] = 1\nprint(grid)  # [[1, 0, 0], [1, 0, 0]]",
                    "options_json": [
                        {"key": "A", "text": "Toán tử `*` trong Python không hỗ trợ nhân trực tiếp một danh sách chứa số nguyên lồng nhau như `[[0] * 3] * 2` mà phải viết tường minh", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "Khi truy cập list 2 chiều, chỉ số `grid[0][0]` luôn hiểu là chọn toàn bộ cột 0 ở mọi hàng thay vì ô giao nhau của hàng 0 và cột 0", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phép `* 2` nhân bản tham chiếu tới cùng 1 list hàng; phải dùng `[[0] * 3 for _ in range(2)]`", "distractor_error_type": None},
                        {"key": "D", "text": "Nên dùng `tuple` `((0,) * 3) * 2` để tránh hai hàng bị đồng bộ", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`[[0] * 3] * 2` tạo ra 2 phần tử trỏ tới **cùng một đối tượng list hàng**. Dùng List Comprehension `[[0] * 3 for _ in range(2)]` sẽ tạo 2 hàng độc lập.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 2.1: Tạo Cửa sổ trượt (Sliding Window) bằng Slicing",
                    "problem_md": """### Đề bài
Viết hàm `sliding_windows(seq: list[int], window_size: int) -> list[list[int]]` cắt danh sách `seq` thành tất cả các cửa sổ con liên tiếp có độ dài `window_size`.
- Nếu `window_size <= 0` hoặc `window_size > len(seq)` → trả về `[]`.

### Ví dụ
- `sliding_windows([1, 2, 3, 4, 5], 3)` → `[[1, 2, 3], [2, 3, 4], [3, 4, 5]]`
- `sliding_windows([10, 20], 3)` → `[]`""",
                    "starter_code": """def sliding_windows(seq: list[int], window_size: int) -> list[list[int]]:
    # Tạo các cửa sổ trượt liên tiếp bằng Slicing
    pass
""",
                    "solution_code": """def sliding_windows(seq: list[int], window_size: int) -> list[list[int]]:
    if window_size <= 0 or window_size > len(seq):
        return []
    return [seq[i : i + window_size] for i in range(len(seq) - window_size + 1)]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Số lượng cửa sổ hợp lệ là `len(seq) - window_size + 1`.",
                    "hint_level_2": "Tại mỗi chỉ số `i`, cắt lát `seq[i : i + window_size]`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(sliding_windows([1, 2, 3, 4, 5], 3))", "expected_output": "[[1, 2, 3], [2, 3, 4], [3, 4, 5]]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: cửa sổ độ dài 3"},
                        {"input_data": "print(sliding_windows([10, 20], 3))", "expected_output": "[]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: cửa sổ lớn hơn dãy"},
                        {"input_data": "print(sliding_windows([7, 8, 9], 1))", "expected_output": "[[7], [8], [9]]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: cửa sổ 1 phần tử"},
                        {"input_data": "print(sliding_windows([1, 2, 3], 0))", "expected_output": "[]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: window_size = 0"},
                    ],
                },
                {
                    "title": "Bài tập 2.2: Xoay vòng danh sách sang phải k bước bằng Slicing",
                    "problem_md": """### Đề bài
Viết hàm `rotate_right(nums: list[int], k: int) -> list[int]` trả về danh sách mới sau khi xoay vòng `nums` sang phải `k` vị trí (không làm thay đổi `nums` gốc).
- Chú ý xử lý trường hợp `nums` rỗng hoặc `k > len(nums)`.

### Ví dụ
- `rotate_right([1, 2, 3, 4, 5], 2)` → `[4, 5, 1, 2, 3]`
- `rotate_right([1, 2, 3], 4)` → `[3, 1, 2]` (vì `4 % 3 == 1`)""",
                    "starter_code": """def rotate_right(nums: list[int], k: int) -> list[int]:
    # Xoay phải k bước bằng slicing không làm thay đổi nums gốc
    pass
""",
                    "solution_code": """def rotate_right(nums: list[int], k: int) -> list[int]:
    if not nums:
        return []
    shift = k % len(nums)
    if shift == 0:
        return nums.copy()
    return nums[-shift:] + nums[:-shift]
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Giảm `k` về phạm vi độ dài mảng bằng `shift = k % len(nums)`.",
                    "hint_level_2": "Nếu `shift == 0`, trả về bản copy `nums.copy()`; ngược lại ghép `nums[-shift:] + nums[:-shift]`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(rotate_right([1, 2, 3, 4, 5], 2))", "expected_output": "[4, 5, 1, 2, 3]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: xoay 2 bước"},
                        {"input_data": "print(rotate_right([1, 2, 3], 4))", "expected_output": "[3, 1, 2]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: k lớn hơn độ dài"},
                        {"input_data": "a = [1, 2, 3]\nprint(rotate_right(a, 0), a)", "expected_output": "[1, 2, 3] [1, 2, 3]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: k = 0"},
                        {"input_data": "print(rotate_right([], 5))", "expected_output": "[]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: danh sách rỗng"},
                    ],
                },
                {
                    "title": "Bài tập 2.1b: Tách tập Train/Test theo tỷ lệ bằng Slicing & Tuple",
                    "problem_md": """### Đề bài
Viết hàm `split_train_test(data: list, train_ratio: float = 0.8) -> tuple[list, list]` chia danh sách `data` thành một `tuple` gồm 2 danh sách `(train_set, test_set)`:
- Chỉ số cắt `split_idx = int(len(data) * train_ratio)`.
- `train_set` gồm `split_idx` phần tử đầu tiên; `test_set` gồm các phần tử còn lại.
- Không làm thay đổi danh sách `data` gốc.

### Ví dụ
- `split_train_test([1, 2, 3, 4, 5], 0.8)` → `([1, 2, 3, 4], [5])`
- `split_train_test([10, 20, 30, 40], 0.5)` → `([10, 20], [30, 40])`""",
                    "starter_code": """def split_train_test(data: list, train_ratio: float = 0.8) -> tuple[list, list]:
    # Tính split_idx và trả về tuple (train_set, test_set) bằng slicing
    pass
""",
                    "solution_code": """def split_train_test(data: list, train_ratio: float = 0.8) -> tuple[list, list]:
    split_idx = int(len(data) * train_ratio)
    return data[:split_idx], data[split_idx:]
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng `split_idx = int(len(data) * train_ratio)` để xác định vị trí cắt.",
                    "hint_level_2": "Trả về `data[:split_idx], data[split_idx:]` — Python tự đóng gói thành `tuple`.",
                    "primary_error_type": "syntax",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(split_train_test([1, 2, 3, 4, 5], 0.8))", "expected_output": "([1, 2, 3, 4], [5])", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: tỷ lệ 80/20"},
                        {"input_data": "print(split_train_test([10, 20, 30, 40], 0.5))", "expected_output": "([10, 20], [30, 40])", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: tỷ lệ 50/50"},
                        {"input_data": "print(split_train_test([], 0.8))", "expected_output": "([], [])", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: danh sách rỗng"},
                        {"input_data": "orig = [1, 2, 3]\ntr, te = split_train_test(orig, 1.0)\ntr.append(99)\nprint(orig, tr, te)", "expected_output": "[1, 2, 3] [1, 2, 3, 99] []", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tỷ lệ 1.0 và đảm bảo bản sao độc lập"},
                    ],
                },
                {
                    "title": "Bài tập 2.2b: Chuyển vị Ma trận 2D (Matrix Transpose) an toàn",
                    "problem_md": """### Đề bài
Viết hàm `transpose_matrix(matrix: list[list[int]]) -> list[list[int]]` trả về **ma trận chuyển vị** của `matrix` (hàng thành cột, cột thành hàng).
- Nếu `matrix` rỗng hoặc hàng đầu tiên rỗng (`len(matrix[0]) == 0`) → trả về `[]`.
- Không làm thay đổi ma trận `matrix` gốc; mỗi hàng trong kết quả phải là một `list` độc lập.

### Ví dụ
- `transpose_matrix([[1, 2, 3], [4, 5, 6]])` → `[[1, 4], [2, 5], [3, 6]]`
- `transpose_matrix([[7], [8], [9]])` → `[[7, 8, 9]]`""",
                    "starter_code": """def transpose_matrix(matrix: list[list[int]]) -> list[list[int]]:
    # Tạo ma trận chuyển vị không làm thay đổi matrix gốc
    pass
""",
                    "solution_code": """def transpose_matrix(matrix: list[list[int]]) -> list[list[int]]:
    if not matrix or not matrix[0]:
        return []
    rows = len(matrix)
    cols = len(matrix[0])
    return [[matrix[r][c] for r in range(rows)] for c in range(cols)]
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Ma trận kích thước `rows x cols` sau khi chuyển vị sẽ có kích thước `cols x rows`.",
                    "hint_level_2": "Hàng thứ `c` của ma trận mới là `[matrix[r][c] for r in range(rows)]`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(transpose_matrix([[1, 2, 3], [4, 5, 6]]))", "expected_output": "[[1, 4], [2, 5], [3, 6]]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: ma trận 2x3 -> 3x2"},
                        {"input_data": "print(transpose_matrix([[7], [8], [9]]))", "expected_output": "[[7, 8, 9]]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: ma trận cột 3x1 -> 1x3"},
                        {"input_data": "print(transpose_matrix([]), transpose_matrix([[]]))", "expected_output": "[] []", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: ma trận rỗng"},
                        {"input_data": "m = [[1, 2], [3, 4]]\nt = transpose_matrix(m)\nt[0][0] = 99\nprint(m, t)", "expected_output": "[[1, 2], [3, 4]] [[99, 3], [2, 4]]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: ma trận vuông và không ảnh hưởng ma trận gốc"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G2-T2: Set, Dictionary & Comprehension
        # =====================================================================
        {
            "code": "G2-T2",
            "title": "Set, Dictionary (Hash Table O(1)) & Comprehension",
            "description": "Khử trùng lặp với Set, tra cứu O(1) với Dictionary (.get, .items), List Comprehension và Dict Comprehension.",
            "order_index": 2,
            "prerequisites": ["G2-T1"],
            "lessons": [
                {
                    "title": "Bài 2.3: Set và Dictionary — Sức mạnh tra cứu O(1) của Bảng băm",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# Set và Dictionary trong Python 3.10+

## 1. Giải thích bản chất
- **`set` (`{1, 2, 3}`):** Tập hợp chứa các phần tử **duy nhất (không trùng lặp)**, không có chỉ số index, hỗ trợ phép toán tập hợp (hợp `|`, giao `&`, hiệu `-`) và kiểm tra tồn tại `x in my_set` với tốc độ **`O(1)`** (so với `O(n)` của `list`).
- **`dict` (`{"key": value}`):** Lưu cặp **Khóa → Giá trị**, giữ đúng thứ tự chèn từ Python 3.7+, tra cứu theo khóa siêu nhanh **`O(1)`**. Khóa (`key`) phải là kiểu bất biến (hashable) như `str`, `int`, `tuple`.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# 1. Set: lọc trùng & tìm kỹ năng chung giữa 2 ứng viên
skills_a = {"python", "sql", "docker", "python"}
skills_b = {"python", "pytorch", "sql"}

print("Kỹ năng A (đã lọc trùng):", sorted(skills_a))
print("Kỹ năng chung (&):", sorted(skills_a & skills_b))
print("Chỉ A có (-):", sorted(skills_a - skills_b))

# 2. Dictionary: đếm tần suất từ an toàn với .get()
words = ["ai", "python", "ai", "data", "python", "ai"]
freq: dict[str, int] = {}
for w in words:
    freq[w] = freq.get(w, 0) + 1

for word, count in freq.items():
    print(f" - {word}: {count} lần")

# Gộp 2 dictionary chuẩn Python 3.9+ bằng toán tử |
defaults = {"lr": 0.01, "epochs": 10}
override = {"epochs": 50, "batch_size": 32}
config = defaults | override
print("Cấu hình cuối:", config)
```

**Output dự kiến:**
```text
Kỹ năng A (đã lọc trùng): ['docker', 'python', 'sql']
Kỹ năng chung (&): ['python', 'sql']
Chỉ A có (-): ['docker']
 - ai: 3 lần
 - python: 2 lần
 - data: 1 lần
Cấu hình cuối: {'lr': 0.01, 'epochs': 50, 'batch_size': 32}
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Tạo set rỗng bằng `{}`:** `{}` tạo ra **`dict` rỗng**, KHÔNG phải `set`! Muốn tạo set rỗng bắt buộc viết `set()`.
- **Lỗi `KeyError` khi truy cập `d["missing"]`:** Hãy dùng `d.get("missing", default_val)` để không làm sập chương trình.
- **Dùng `list` làm key của `dict`:** Gây `TypeError: unhashable type: 'list'`. Nếu cần key dạng dãy, hãy chuyển sang `tuple`.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Dữ liệu JSON từ REST API được parse trực tiếp thành `dict`; cache phiên đăng nhập, bảng ánh xạ ID → User.
- **Data / AI:** Từ điển ánh xạ từ → số (Vocabulary `word2idx` trong NLP), cấu hình JSON của mô hình, lọc trùng bản ghi bằng `set`.
""",
                },
                {
                    "title": "Bài 2.4: List Comprehension & Dictionary Comprehension chuẩn Pythonic",
                    "order_index": 2,
                    "estimated_minutes": 28,
                    "content_md": """# List Comprehension và Dictionary Comprehension

## 1. Giải thích bản chất
- **Comprehension** là cú pháp cô đọng giúp tạo mới `list`, `dict`, hoặc `set` từ một vòng lặp kèm điều kiện lọc chỉ trong **1 dòng đọc như toán học**, đồng thời chạy **nhanh hơn vòng `for` + `.append()` khoảng 20–35%** ở tầng bytecode Python.
- Công thức chung:
  - List: `[biểu_thức for x in iterable if điều_kiện]`
  - Dict: `{key_expr: val_expr for k, v in iterable if điều_kiện}`

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# 1. List Comprehension: lọc và bình phương các số chẵn
nums = [1, 2, 3, 4, 5, 6]
even_squares = [x ** 2 for x in nums if x % 2 == 0]
print("Bình phương số chẵn:", even_squares)

# 2. Biến đổi có if-else (lưu ý vị trí if-else nằm TRƯỚC for!)
scores = [4.5, 8.0, 6.2, 3.0]
labels = ["Đạt" if s >= 5.0 else "Trượt" for s in scores]
print("Kết quả:", labels)

# 3. Dictionary Comprehension: lọc học viên đạt >= 8.0 và quy đổi thang 100
student_scores = {"An": 8.5, "Bình": 6.0, "Chi": 9.2, "Dũng": 7.5}
honors = {name: int(score * 10) for name, score in student_scores.items() if score >= 8.0}
print("Danh sách vinh danh (thang 100):", honors)
```

**Output dự kiến:**
```text
Bình phương số chẵn: [4, 16, 36]
Kết quả: ['Trượt', 'Đạt', 'Đạt', 'Trượt']
Danh sách vinh danh (thang 100): {'An': 85, 'Chi': 92}
```

## 3. Bảng Trace quy đổi vòng lặp thường → Comprehension

| Dạng bài toán | Vị trí `if` | Cú pháp chuẩn |
|---|---|---|
| **Lọc bỏ** phần tử | Sau `for` | `[x for x in data if x > 0]` |
| **Biến đổi 2 nhánh** (`if-else`) | Trước `for` | `["Dương" if x > 0 else "Âm/0" for x in data]` |
| **Đảo key-value** của dict | Không cần `if` | `{v: k for k, v in mapping.items()}` |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Đặt `if-else` ra sau `for`:** `[x for x in nums if x > 0 else 0]` → `SyntaxError`! Khi có `else`, biểu thức điều kiện phải đặt **trước** `for`.
- **Lạm dụng Comprehension lồng 3 vòng lặp:** Rất khó đọc và bảo trì. Quy tắc vàng: nếu vượt quá 1 dòng dài hoặc lồng > 2 cấp, hãy viết vòng `for` tường minh.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Serialize danh sách đối tượng sang JSON response: `[{"id": u.id, "name": u.name} for u in users]`.
- **Data / AI:** Đảo từ điển NLP `idx2word = {idx: word for word, idx in word2idx.items()}`, lọc sạch danh sách token không chứa stopword.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Biến `x = {}` trong Python có kiểu dữ liệu là gì?",
                    "code_snippet": "x = {}\nprint(type(x))",
                    "options_json": [
                        {"key": "A", "text": "`<class 'dict'>`", "distractor_error_type": None},
                        {"key": "B", "text": "`<class 'set'>`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`<class 'list'>`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`<class 'tuple'>`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`{}` luôn tạo `dict` rỗng. Để tạo `set` rỗng bắt buộc viết `set()`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra gì?",
                    "code_snippet": "d = {'a': 1, 'b': 2}\nres = {k: v * 10 for k, v in d.items() if v > 1}\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "`{'b': 20}`", "distractor_error_type": None},
                        {"key": "B", "text": "`{'a': 10, 'b': 20}`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`{'b': 2}`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`[20]`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Chỉ cặp `('b', 2)` thỏa `v > 1`, giá trị mới là `2 * 10 = 20`, nên kết quả là `{'b': 20}`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Kiểu dữ liệu nào sau đây **KHÔNG THỂ** dùng làm khóa (`key`) trong `dict`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`list` (ví dụ `[1, 2]`)", "distractor_error_type": None},
                        {"key": "B", "text": "`tuple` chứa số nguyên (ví dụ `(1, 2)`)", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`str` (ví dụ `'user_1'`)", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`int` (ví dụ `42`)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khóa của `dict` phải là đối tượng **hashable (bất biến)**. `list` là mutable nên không băm được (`TypeError: unhashable type: 'list'`).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Dòng List Comprehension dưới đây gây `SyntaxError`. Lỗi nằm ở đâu?",
                    "code_snippet": "nums = [-2, 3, -1, 5]\nfixed = [x for x in nums if x > 0 else 0]",
                    "options_json": [
                        {"key": "A", "text": "Khi có `if ... else`, biểu thức điều kiện phải đặt TRƯỚC `for`: `[x if x > 0 else 0 for x in nums]`", "distractor_error_type": None},
                        {"key": "B", "text": "List Comprehension chỉ hỗ trợ mệnh đề `if`, không cho phép viết nhánh `else`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phải đổi dấu ngoặc `[]` sang `{}` khi có `if ... else`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Thiếu dấu hai chấm `:` sau điều kiện `if x > 0` và từ khóa `else`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`if` sau `for` chỉ dùng để lọc; khi biến đổi 2 nhánh bằng `if-else`, biểu thức 3 ngôi đứng ở đầu: `[x if x > 0 else 0 for x in nums]`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã đếm số lần xuất hiện của từng từ dưới đây văng lỗi `KeyError` ngay từ phần tử đầu tiên. Sửa thế nào cho gọn chuẩn Python?",
                    "code_snippet": "counts = {}\nfor w in ['py', 'ai', 'py']:\n    counts[w] = counts[w] + 1",
                    "options_json": [
                        {"key": "A", "text": "Thay `counts[w]` bên vế phải bằng `counts.get(w, 0)`", "distractor_error_type": None},
                        {"key": "B", "text": "Khởi tạo `counts = []` thay vì `{}` để tự động cấp phát vị trí cho từ mới", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Rút gọn thành `counts[w] += 1` để Python tự coi khóa chưa tồn tại bằng `0`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Gọi `counts.pop(w)` ở vế phải để lấy giá trị hiện tại rồi cộng thêm `1` an toàn", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khi khóa `w` chưa tồn tại, `counts[w]` ném `KeyError`. Dùng `counts.get(w, 0) + 1` trả về `0` làm giá trị mặc định an toàn.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền Dict Comprehension vào chỗ `___` để đảo khóa và giá trị của từ điển `word2idx`:",
                    "code_snippet": "idx2word = ___",
                    "options_json": None,
                    "correct_answer": "{v: k for k, v in word2idx.items()} || {idx: word for word, idx in word2idx.items()}",
                    "explanation_md": "Duyệt qua `word2idx.items()` để lấy từng cặp `(k, v)` rồi tạo dictionary mới với `v` làm khóa và `k` làm giá trị.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Cho hai tập hợp `set_a` và `set_b`. Phép toán nào trả về các phần tử **thuộc `set_a` nhưng KHÔNG thuộc `set_b`**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`set_a & set_b`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`set_a - set_b`", "distractor_error_type": None},
                        {"key": "C", "text": "`set_a | set_b`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`set_a ^ set_b`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Toán tử `-` (hiệu hai tập hợp) lấy các phần tử chỉ có trong `set_a` mà không nằm trong `set_b`; `&` là giao, `|` là hợp và `^` là hiệu đối xứng.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã gộp hai `dict` bằng toán tử `|` (Python 3.9+) sau in ra gì?",
                    "code_snippet": "a = {'x': 1, 'y': 2}\nb = {'y': 20, 'z': 30}\nprint(a | b)",
                    "options_json": [
                        {"key": "A", "text": "`{'x': 1, 'y': 2, 'z': 30}`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "`{'x': 1, 'y': 22, 'z': 30}`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`{'x': 1, 'y': 20, 'z': 30}`", "distractor_error_type": None},
                        {"key": "D", "text": "Báo lỗi `KeyError` do trùng khóa `'y'`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Khi gộp `a | b`, nếu có khóa trùng lặp (`'y'`), giá trị của dictionary bên phải (`b`) sẽ ghi đè giá trị bên trái (`a`).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Vì sao `len({1, True, 1.0})` trong Python lại trả về `1` thay vì `3`?",
                    "code_snippet": "s = {1, True, 1.0}\nprint(len(s), s)",
                    "options_json": [
                        {"key": "A", "text": "Vì `set` chỉ cho phép chứa duy nhất một kiểu dữ liệu, nên các giá trị khác kiểu sau `1` đều bị tự động loại bỏ", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Vì `bool` và `float` là các kiểu dữ liệu không hashable trong Python, nên `set` tự động bỏ qua `True` và `1.0`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Vì khi đưa vào `set`, Python luôn ép `bool` về số nguyên và bỏ qua mọi số thực `float` để tránh sai số dấu phẩy động", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì `1 == True == 1.0` và `hash(1) == hash(True) == hash(1.0)`, bảng băm xem chúng là cùng một phần tử", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Trong Python, `bool` là lớp con của `int` (`True == 1`), và hai giá trị bằng nhau luôn có cùng giá trị băm (`hash`). Do đó `set` và `dict` coi `1`, `True`, `1.0` là trùng khóa.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã dùng Set Comprehension sau in ra giá trị nào?",
                    "code_snippet": "words = ['ai', 'ml', 'py', 'data']\nlens = {len(w) for w in words}\nprint(sorted(lens))",
                    "options_json": [
                        {"key": "A", "text": "`[2, 2, 2, 4]`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[2, 4]`", "distractor_error_type": None},
                        {"key": "C", "text": "`{'ai': 2, 'data': 4}`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`[4]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Set Comprehension `{len(w) for w in words}` tự động khử trùng các độ dài `2`, chỉ giữ lại `{2, 4}`; `sorted(lens)` trả về `[2, 4]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền tên phương thức của `dict` vào chỗ `___` để tự khởi tạo `[]` nếu khóa `group` chưa tồn tại rồi nối `name` vào cuối danh sách đó:",
                    "code_snippet": "groups.___(group, []).append(name)",
                    "options_json": None,
                    "correct_answer": "setdefault",
                    "explanation_md": "`dict.setdefault(key, default)` trả về giá trị hiện có nếu `key` đã tồn tại, hoặc chèn `key: default` rồi trả về `default` để gọi `.append(name)` ngay lập tức.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã xóa các sinh viên dưới 5 điểm ra khỏi `scores` văng `RuntimeError: dictionary changed size during iteration`. Cách sửa đúng là gì?",
                    "code_snippet": "scores = {'An': 8, 'Bình': 4, 'Chi': 3}\nfor k, v in scores.items():\n    if v < 5:\n        del scores[k]",
                    "options_json": [
                        {"key": "A", "text": "Thay `del scores[k]` bằng `scores.pop(k)` bên trong cùng vòng lặp để tránh lỗi thay đổi kích thước khi duyệt", "distractor_error_type": "logic"},
                        {"key": "B", "text": "Duyệt `list(scores.keys())` hoặc tạo dict mới bằng Dict Comprehension thay vì xóa trực tiếp", "distractor_error_type": None},
                        {"key": "C", "text": "Chuyển `scores` thành `set` để có thể xóa phần tử tùy ý ngay khi đang lặp", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Đổi `scores.items()` thành `scores.values()` để tránh khóa dict khi xóa", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Python cấm thêm/xóa khóa trực tiếp trên `dict` đang được lặp qua. Hãy viết `scores = {k: v for k, v in scores.items() if v >= 5}` hoặc duyệt bản sao `list(scores)`.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 2.3 (Dự án G2): Thống kê tần suất từ bằng Dictionary",
                    "problem_md": """### Đề bài
Viết hàm `word_frequency(text: str) -> dict[str, int]` đếm tần suất xuất hiện của từng từ (không phân biệt chữ hoa/thường), bỏ qua dấu chấm `.` và dấu phẩy `,`.
Trả về dictionary có các khóa được **sắp xếp theo thứ tự bảng chữ cái (A → Z)**.

### Ví dụ
- `word_frequency("Python, AI, python.")` → `{'ai': 1, 'python': 2}`""",
                    "starter_code": """def word_frequency(text: str) -> dict[str, int]:
    # Làm sạch dấu câu '.', ',', đưa về chữ thường và đếm tần suất
    pass
""",
                    "solution_code": """def word_frequency(text: str) -> dict[str, int]:
    cleaned = text.lower().replace(".", " ").replace(",", " ")
    counts: dict[str, int] = {}
    for w in cleaned.split():
        counts[w] = counts.get(w, 0) + 1
    return {k: counts[k] for k in sorted(counts)}
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Thay `.` và `,` bằng khoảng trắng, gọi `.lower().split()` để lấy danh sách từ.",
                    "hint_level_2": "Đếm bằng `counts.get(w, 0) + 1` rồi trả về `{k: counts[k] for k in sorted(counts)}`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(word_frequency('Python, AI, python.'))", "expected_output": "{'ai': 1, 'python': 2}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: dấu phẩy và dấu chấm"},
                        {"input_data": "print(word_frequency('data Data DATA'))", "expected_output": "{'data': 3}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hoa thường lẫn lộn"},
                        {"input_data": "print(word_frequency('   '))", "expected_output": "{}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: chuỗi rỗng"},
                        {"input_data": "print(word_frequency('b, a, c, a. b'))", "expected_output": "{'a': 2, 'b': 2, 'c': 1}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: kiểm tra thứ tự key A-Z"},
                    ],
                },
                {
                    "title": "Bài tập 2.4 (Dự án G2): Thống kê điểm lớp học theo Xếp loại",
                    "problem_md": """### Đề bài
Cho danh sách sinh viên dạng `list[dict]`, mỗi phần tử có `{"name": str, "score": float}`.
Viết hàm `summarize_scores(students: list[dict]) -> dict` trả về dictionary chứa đúng 4 khóa:
- `"avg"`: điểm trung bình cả lớp làm tròn 2 chữ số thập phân (`0.0` nếu lớp rỗng)
- `"passed"`: danh sách **tên** các sinh viên có `score >= 5.0` (giữ nguyên thứ tự)
- `"failed"`: danh sách **tên** các sinh viên có `score < 5.0` (giữ nguyên thứ tự)
- `"top_student"`: tên sinh viên có điểm cao nhất đầu tiên (`None` nếu lớp rỗng)

### Ví dụ
- Input: `[{"name": "An", "score": 8.0}, {"name": "Bình", "score": 4.0}]`
- Output: `{'avg': 6.0, 'passed': ['An'], 'failed': ['Bình'], 'top_student': 'An'}`""",
                    "starter_code": """def summarize_scores(students: list[dict]) -> dict:
    # Tính avg, passed, failed, top_student
    pass
""",
                    "solution_code": """def summarize_scores(students: list[dict]) -> dict:
    if not students:
        return {"avg": 0.0, "passed": [], "failed": [], "top_student": None}
    avg = round(sum(s["score"] for s in students) / len(students), 2)
    passed = [s["name"] for s in students if s["score"] >= 5.0]
    failed = [s["name"] for s in students if s["score"] < 5.0]
    top = max(students, key=lambda s: s["score"])["name"]
    return {"avg": avg, "passed": passed, "failed": failed, "top_student": top}
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Xử lý trường hợp `not students` trước để tránh lỗi chia cho 0 và `max()` trên danh sách rỗng.",
                    "hint_level_2": "Dùng List Comprehension cho `passed`, `failed` và `max(students, key=lambda s: s['score'])` cho `top_student`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(summarize_scores([{'name': 'An', 'score': 8.0}, {'name': 'Bình', 'score': 4.0}]))", "expected_output": "{'avg': 6.0, 'passed': ['An'], 'failed': ['Bình'], 'top_student': 'An'}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 2 sinh viên"},
                        {"input_data": "print(summarize_scores([]))", "expected_output": "{'avg': 0.0, 'passed': [], 'failed': [], 'top_student': None}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "print(summarize_scores([{'name': 'A', 'score': 5.0}, {'name': 'B', 'score': 9.5}, {'name': 'C', 'score': 9.5}]))", "expected_output": "{'avg': 8.0, 'passed': ['A', 'B', 'C'], 'failed': [], 'top_student': 'B'}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: biên 5.0 và hòa điểm cao nhất"},
                        {"input_data": "print(summarize_scores([{'name': 'X', 'score': 2.5}, {'name': 'Y', 'score': 4.9}, {'name': 'Z', 'score': 3.1}]))", "expected_output": "{'avg': 3.5, 'passed': [], 'failed': ['X', 'Y', 'Z'], 'top_student': 'Y'}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tất cả trượt nhưng vẫn chọn đúng top_student"},
                    ],
                },
                {
                    "title": "Bài tập 2.3b: So sánh Tập kỹ năng ứng viên bằng Set (Giao & Hiệu)",
                    "problem_md": """### Đề bài
Viết hàm `compare_skills(required: list[str], candidate: list[str]) -> dict[str, list[str]]` đối chiếu kỹ năng yêu cầu của vị trí tuyển dụng với kỹ năng của ứng viên:
- Chuẩn hóa mỗi kỹ năng bằng `.strip().lower()` và bỏ qua chuỗi rỗng.
- Trả về dictionary có đúng 3 khóa, mỗi giá trị là `list[str]` đã sắp xếp theo thứ tự A→Z:
  - `"matched"`: kỹ năng ứng viên đã có trong danh sách yêu cầu (`req & cand`)
  - `"missing"`: kỹ năng vị trí yêu cầu nhưng ứng viên còn thiếu (`req - cand`)
  - `"extra"`: kỹ năng ứng viên có thêm ngoài yêu cầu (`cand - req`)

### Ví dụ
- `compare_skills(["Python", "SQL", "Docker"], ["python", "PyTorch", "sql"])`
  → `{'matched': ['python', 'sql'], 'missing': ['docker'], 'extra': ['pytorch']}`""",
                    "starter_code": """def compare_skills(required: list[str], candidate: list[str]) -> dict[str, list[str]]:
    # Chuẩn hóa sang set và tính matched, missing, extra
    pass
""",
                    "solution_code": """def compare_skills(required: list[str], candidate: list[str]) -> dict[str, list[str]]:
    req_set = {s.strip().lower() for s in required if s.strip()}
    cand_set = {s.strip().lower() for s in candidate if s.strip()}
    return {
        "matched": sorted(req_set & cand_set),
        "missing": sorted(req_set - cand_set),
        "extra": sorted(cand_set - req_set),
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng Set Comprehension `{s.strip().lower() for s in ... if s.strip()}` để chuẩn hóa và lọc trùng.",
                    "hint_level_2": "Dùng `&` cho `matched`, `-` cho `missing`/`extra` và bọc `sorted(...)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(compare_skills(['Python', 'SQL', 'Docker'], ['python', 'PyTorch', 'sql']))", "expected_output": "{'matched': ['python', 'sql'], 'missing': ['docker'], 'extra': ['pytorch']}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đủ cả 3 nhóm kỹ năng"},
                        {"input_data": "print(compare_skills(['Python'], [' Python ', 'PYTHON']))", "expected_output": "{'matched': ['python'], 'missing': [], 'extra': []}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: khoảng trắng và trùng lặp"},
                        {"input_data": "print(compare_skills([], ['  ', 'Git']))", "expected_output": "{'matched': [], 'missing': [], 'extra': ['git']}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: yêu cầu rỗng và chuỗi toàn khoảng trắng"},
                        {"input_data": "print(compare_skills(['C++', 'Rust'], ['Go', 'Java']))", "expected_output": "{'matched': [], 'missing': ['c++', 'rust'], 'extra': ['go', 'java']}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: không có kỹ năng chung"},
                    ],
                },
                {
                    "title": "Bài tập 2.4b: Gom nhóm Sinh viên theo Lớp học bằng Dictionary",
                    "problem_md": """### Đề bài
Cho danh sách bản ghi `records: list[tuple[str, str]]`, mỗi phần tử là cặp `(class_name, student_name)`.
Viết hàm `group_by_class(records: list[tuple[str, str]]) -> dict[str, list[str]]`:
- Gom tất cả sinh viên theo từng `class_name`.
- Trong mỗi lớp, loại bỏ tên bị trùng lặp và sắp xếp danh sách tên theo thứ tự A→Z.
- Trả về dictionary với các khóa `class_name` được sắp xếp theo thứ tự A→Z.

### Ví dụ
- `group_by_class([("10A", "Chi"), ("10B", "An"), ("10A", "Bình"), ("10A", "Chi")])`
  → `{'10A': ['Bình', 'Chi'], '10B': ['An']}`""",
                    "starter_code": """def group_by_class(records: list[tuple[str, str]]) -> dict[str, list[str]]:
    # Gom nhóm theo lớp, lọc trùng tên và sắp xếp A-Z
    pass
""",
                    "solution_code": """def group_by_class(records: list[tuple[str, str]]) -> dict[str, list[str]]:
    grouped: dict[str, set[str]] = {}
    for cls, name in records:
        grouped.setdefault(cls, set()).add(name)
    return {cls: sorted(grouped[cls]) for cls in sorted(grouped)}
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Lưu giá trị tạm của mỗi lớp bằng một `set` thông qua `grouped.setdefault(cls, set()).add(name)`.",
                    "hint_level_2": "Cuối cùng dùng Dict Comprehension `{cls: sorted(grouped[cls]) for cls in sorted(grouped)}`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(group_by_class([('10A', 'Chi'), ('10B', 'An'), ('10A', 'Bình'), ('10A', 'Chi')]))", "expected_output": "{'10A': ['Bình', 'Chi'], '10B': ['An']}", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 2 lớp có tên trùng"},
                        {"input_data": "print(group_by_class([]))", "expected_output": "{}", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "print(group_by_class([('AI2', 'Zoe'), ('AI1', 'Bob'), ('AI1', 'Amy')]))", "expected_output": "{'AI1': ['Amy', 'Bob'], 'AI2': ['Zoe']}", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: sắp xếp cả key lớp lẫn tên"},
                        {"input_data": "print(group_by_class([('K1', 'An'), ('K1', 'An'), ('K1', 'An')]))", "expected_output": "{'K1': ['An']}", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: tất cả bản ghi trùng nhau"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G2-T3: Hàm (def, return), Tham số (*args, **kwargs) & Scope
        # =====================================================================
        {
            "code": "G2-T3",
            "title": "Hàm (def, return), Tham số (*args, **kwargs) & Phạm vi biến (Scope)",
            "description": "Thiết kế hàm sạch, tham số mặc định an toàn, gom tham số *args/**kwargs và quy tắc phạm vi LEGB.",
            "order_index": 3,
            "prerequisites": ["G2-T2"],
            "lessons": [
                {
                    "title": "Bài 2.5: Hàm def, return, Tham số mặc định, *args và **kwargs",
                    "order_index": 1,
                    "estimated_minutes": 30,
                    "content_md": """# Thiết kế Hàm sạch với `def`, `return`, `*args` và `**kwargs`

## 1. Giải thích bản chất
- **Hàm (`def`)** đóng gói một khối logic có đầu vào (tham số) và đầu ra (`return`) để tái sử dụng, giúp code không bị trùng lặp (nguyên tắc DRY).
- Nếu hàm không có lệnh `return`, Python mặc định trả về `None`.
- **Thứ tự chuẩn của tham số trong định nghĩa hàm:** `positional -> default -> *args -> **kwargs`.
  - `*args`: gom toàn bộ tham số vị trí dư thành một **`tuple`**.
  - `**kwargs`: gom toàn bộ tham số có tên dư thành một **`dict`**.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
# 1. Tham số mặc định an toàn & trả về nhiều giá trị (Tuple)
def compute_stats(values: list[float], precision: int = 2) -> tuple[float, float]:
    avg = round(sum(values) / len(values), precision)
    return avg, max(values)

mean_val, max_val = compute_stats([7.5, 8.2, 9.1])
print(f"Trung bình: {mean_val} | Cao nhất: {max_val}")

# 2. *args và **kwargs trong hàm ghi log cấu hình thực tế
def log_experiment(model_name: str, *metrics: float, **hyperparams) -> None:
    print(f"Model: {model_name}")
    print("Metrics (*args -> tuple):", metrics)
    print("Hyperparams (**kwargs -> dict):", hyperparams)

log_experiment("ResNet50", 0.91, 0.89, lr=0.001, epochs=30)
```

**Output dự kiến:**
```text
Trung bình: 8.27 | Cao nhất: 9.1
Model: ResNet50
Metrics (*args -> tuple): (0.91, 0.89)
Hyperparams (**kwargs -> dict): {'lr': 0.001, 'epochs': 30}
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **BẪY KINH ĐIỂN — Mutable Default Argument:**
```python
def add_tag(tag, tags=[]):  # NGUY HIỂM! list [] chỉ tạo 1 lần duy nhất!
    tags.append(tag)
    return tags
```
  Gọi `add_tag("a")` rồi `add_tag("b")` sẽ ra `["a", "b"]` thay vì `["b"]`!
  - *Cách sửa chuẩn Senior:*
```python
def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    if tags is None:
        tags = []
    tags.append(tag)
    return tags
```
- **Nhầm `print()` với `return`:** `print()` chỉ hiển thị ra màn hình, còn `return` mới giao dữ liệu cho phần code gọi hàm dùng tiếp.

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Viết wrapper/middleware nhận `*args, **kwargs` để chuyển tiếp tham số nguyên vẹn.
- **Data / AI:** Các hàm khởi tạo lớp mạng PyTorch/scikit-learn/Matplotlib đều nhận hàng chục tham số tùy chọn thông qua `**kwargs`.
""",
                },
                {
                    "title": "Bài 2.6: Phạm vi biến (Scope LEGB: Local, Enclosing, Global, Built-in)",
                    "order_index": 2,
                    "estimated_minutes": 25,
                    "content_md": """# Phạm vi biến (Scope) & Quy tắc LEGB

## 1. Giải thích bản chất
Khi bạn nhắc tới tên một biến `x`, Python tìm kiếm theo đúng thứ tự **LEGB**:
1. **L (Local):** Biến khai báo bên trong hàm hiện tại.
2. **E (Enclosing):** Biến nằm ở hàm bao ngoài (hàm lồng nhau).
3. **G (Global):** Biến khai báo ở cấp ngoài cùng của file (module).
4. **B (Built-in):** Các tên có sẵn của Python (`len`, `sum`, `print`, `max`...).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
counter = 100   # Global scope

def read_global() -> int:
    # Chỉ ĐỌC biến global thì không cần từ khóa global
    return counter + 1

def shadow_local() -> int:
    counter = 5  # Tạo biến LOCAL mới, không ảnh hưởng biến global bên ngoài
    return counter

def increment_global() -> None:
    global counter  # Khai báo rõ ràng khi muốn GÁN LẠI biến global
    counter += 1

def make_counter(start: int = 0):
    current = start  # Biến thuộc phạm vi Enclosing (E)
    def step() -> int:
        nonlocal current  # Cho phép cập nhật biến của hàm bao ngoài mà không dùng global
        current += 1
        return current
    return step

print("Đọc global:", read_global())
print("Biến local che khuất:", shadow_local(), "| Global vẫn là:", counter)
increment_global()
print("Sau khi increment_global():", counter)
c = make_counter(10)
print("Bộ đếm nonlocal:", c(), c())
```

**Output dự kiến:**
```text
Đọc global: 101
Biến local che khuất: 5 | Global vẫn là: 100
Sau khi increment_global(): 101
Bộ đếm nonlocal: 11 12
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Lỗi `UnboundLocalError`:**
```python
x = 10
def broken():
    x = x + 1   # Python thấy có phép gán `x =` nên coi x là LOCAL -> lỗi chưa gán trước khi đọc!
```
- **Lạm dụng từ khóa `global`:** Làm code rối, khó viết unit test và dễ sinh bug khó dò.
- **Best Practice:** Truyền dữ liệu vào qua **tham số** và lấy kết quả ra qua **`return`** (Pure Function).

## 4. Ứng dụng thực tế (Backend / Data / AI)
- Viết các hàm xử lý dữ liệu không phụ thuộc trạng thái toàn cục (stateless / pure) giúp dễ chạy song song (Multiprocessing) và dễ test bằng `pytest`.
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Bên trong hàm `def f(*args, **kwargs):`, kiểu dữ liệu của `args` và `kwargs` lần lượt là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`tuple` và `dict`", "distractor_error_type": None},
                        {"key": "B", "text": "`list` và `dict`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`dict` và `tuple`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`list` và `tuple`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`*args` gom các đối số vị trí thành `tuple`, còn `**kwargs` gom các đối số từ khóa thành `dict`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã dưới đây (dùng mutable default argument) in ra gì?",
                    "code_snippet": "def push(val, box=[]):\n    box.append(val)\n    return box\n\nprint(push(1))\nprint(push(2))",
                    "options_json": [
                        {"key": "A", "text": "`[1]` rồi `[1, 2]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[1]` rồi `[2]`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`[1, 2]` rồi `[1, 2]`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Giá trị mặc định `[]` chỉ được tạo **1 lần duy nhất** lúc định nghĩa hàm `def`, nên hai lần gọi cùng sửa chung 1 list -> `[1]` rồi `[1, 2]`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra giá trị nào?",
                    "code_snippet": "x = 50\ndef test():\n    x = 10\n    return x\n\ntest()\nprint(x)",
                    "options_json": [
                        {"key": "A", "text": "50", "distractor_error_type": None},
                        {"key": "B", "text": "10", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "60", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`None`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`x = 10` bên trong `test()` là biến cục bộ (local), hoàn toàn không thay đổi biến toàn cục `x = 50`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã dưới đây văng `UnboundLocalError: cannot access local variable 'count'`. Nguyên nhân là gì?",
                    "code_snippet": "count = 0\ndef hit():\n    count += 1\nhit()",
                    "options_json": [
                        {"key": "A", "text": "Gán lại biến global trong hàm mà không khai báo `global count` (hoặc tốt hơn là truyền tham số và `return`)", "distractor_error_type": None},
                        {"key": "B", "text": "Toán tử `+=` không dùng được cho biến kiểu số nguyên `int` mang giá trị `0` ở ngoài hàm", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Thiếu lệnh `return count` ở cuối hàm `hit()` nên không cập nhật được giá trị ra bên ngoài", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Tên `count` trùng với từ khóa dành riêng của Python nên không thể gán lại giá trị mới", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Vì có phép gán `count += 1` trong hàm, Python xem `count` là biến local chưa được khởi tạo. Cần `global count` hoặc truyền qua tham số.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Hàm `double(n)` dưới đây khiến câu lệnh `print(double(5) + 1)` báo `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'`. Vì sao?",
                    "code_snippet": "def double(n):\n    print(n * 2)\n\nprint(double(5) + 1)",
                    "options_json": [
                        {"key": "A", "text": "Hàm chỉ gọi `print()` mà không có `return`, nên trả về `None`", "distractor_error_type": None},
                        {"key": "B", "text": "Python không cho phép dùng toán tử `+ 1` trực tiếp sau lời gọi hàm, phải gán vào biến trung gian", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Chưa khai báo kiểu trả về `-> int` nên trình thông dịch tự động xem kết quả của hàm là `NoneType`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Phải dùng `n ** 2` thay cho `n * 2` thì kết quả mới mang kiểu số nguyên cộng được với `1`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Hàm không có `return` luôn trả về `None`. Không thể thực hiện `None + 1`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền phần khai báo tham số vào chỗ `___` để hàm `sum_all` nhận số lượng số nguyên tùy ý và trả về tổng của chúng:",
                    "code_snippet": "def sum_all(___):\n    return sum(nums)",
                    "options_json": None,
                    "correct_answer": "*nums || *nums: int",
                    "explanation_md": "Dùng `*nums` để gom mọi đối số vị trí truyền vào thành một tuple `nums`, sau đó `sum(nums)` tính tổng.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Thứ tự ưu tiên tra cứu tên biến theo quy tắc **LEGB** của Python là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Local → Global → Enclosing → Built-in", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Built-in → Global → Enclosing → Local", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Local → Enclosing → Global → Built-in", "distractor_error_type": None},
                        {"key": "D", "text": "Global → Local → Enclosing → Built-in", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Python tìm từ trong ra ngoài: Local (hàm hiện tại) → Enclosing (hàm bao ngoài) → Global (module) → Built-in (tên có sẵn).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã truyền đối số bằng toán tử giải nén `*` và `**` sau in ra gì?",
                    "code_snippet": "def calc(a, b, c=10):\n    return a + b * c\n\nprint(calc(*[2, 3], **{'c': 5}))",
                    "options_json": [
                        {"key": "A", "text": "`25`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`17`", "distractor_error_type": None},
                        {"key": "C", "text": "`32`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `TypeError`", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`*[2, 3]` truyền `a = 2, b = 3`, còn `**{'c': 5}` truyền `c = 5`. Phép nhân ưu tiên trước phép cộng: `2 + 3 * 5 = 17`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã Closure sử dụng từ khóa `nonlocal` dưới đây in ra gì?",
                    "code_snippet": "def make_counter():\n    n = 0\n    def inc():\n        nonlocal n\n        n += 1\n        return n\n    return inc\n\nc = make_counter()\nprint(c(), c())",
                    "options_json": [
                        {"key": "A", "text": "`1 1`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`0 1`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`1 2`", "distractor_error_type": None},
                        {"key": "D", "text": "Báo lỗi `UnboundLocalError`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`nonlocal n` cho phép hàm con `inc()` cập nhật biến `n` thuộc phạm vi bao ngoài (Enclosing) và duy trì trạng thái qua từng lần gọi: `1` rồi `2`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tham số vào chỗ `___` để hàm `build_profile` gom toàn bộ tham số từ khóa tùy chọn vào dictionary `details`:",
                    "code_snippet": "def build_profile(name, ___):\n    return {'name': name, **details}",
                    "options_json": None,
                    "correct_answer": "**details",
                    "explanation_md": "Tiền tố `**` trước `details` gom mọi đối số dạng `key=value` truyền thêm thành một `dict` mang tên `details`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Định nghĩa hàm sau bị `SyntaxError` ngay lúc nạp file. Nguyên nhân là gì?",
                    "code_snippet": "def greet(prefix='Hi', name):\n    return f'{prefix} {name}'",
                    "options_json": [
                        {"key": "A", "text": "Giá trị mặc định dạng chuỗi trong chữ ký hàm bắt buộc dùng dấu nháy kép `\"Hi\"` thay vì nháy đơn", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "Tham số bắt buộc (`name`) không được đứng sau tham số có mặc định (`prefix='Hi'`)", "distractor_error_type": None},
                        {"key": "C", "text": "Không thể trả về trực tiếp `f-string` mà không gán qua biến trung gian", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Hàm có tham số mặc định bắt buộc khai báo `**kwargs` trước tham số bắt buộc", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Theo quy tắc thứ tự tham số Python, các tham số bắt buộc phải đứng trước các tham số có giá trị mặc định: `def greet(name, prefix='Hi'):`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm `get_sorted(vals)` được kỳ vọng là Pure Function (không làm thay đổi dữ liệu đầu vào), nhưng sau khi gọi thì `raw` bị thay đổi thứ tự. Vì sao?",
                    "code_snippet": "def get_sorted(vals):\n    vals.sort()\n    return vals\n\nraw = [3, 1, 2]\nout = get_sorted(raw)\nprint(raw)  # [1, 2, 3]",
                    "options_json": [
                        {"key": "A", "text": "Biến `raw` được khai báo ở Global scope nên mọi hàm nhận nó đều tự động ghi đè lên bản gốc", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Thiếu từ khóa `global vals` để tách biệt phạm vi bộ nhớ giữa hàm và biến bên ngoài", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Câu lệnh `return vals` tự động đồng bộ ngược lại biến `raw` bên ngoài ngay cả khi hàm không gọi `.sort()`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`vals` nhận cùng tham chiếu với `raw` và `.sort()` sửa tại chỗ; hãy dùng `return sorted(vals)`", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Python truyền tham chiếu đối tượng. Gọi `vals.sort()` làm biến đổi trực tiếp list gốc `raw`; dùng `return sorted(vals)` trả về bản sao mới mà không gây hiệu ứng phụ.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 2.5: Hàm tính hóa đơn linh hoạt với *args và tham số keyword-only",
                    "problem_md": """### Đề bài
Viết hàm `calc_order_total(*prices: float, discount: float = 0.0, tax: float = 0.0) -> float` thực hiện:
1. Cộng tổng tất cả các mức giá truyền qua `*prices`.
2. Áp dụng giảm giá theo tỷ lệ `discount` (`0.0` đến `1.0`, ví dụ `0.1` là giảm 10%).
3. Cộng thuế theo tỷ lệ `tax` lên số tiền sau giảm giá.
4. Trả về kết quả làm tròn 2 chữ số thập phân (`round(..., 2)`).

### Ví dụ
- `calc_order_total(100, 200, discount=0.1, tax=0.08)` → `291.6` (300 × 0.9 × 1.08)
- `calc_order_total()` → `0.0`""",
                    "starter_code": """def calc_order_total(*prices: float, discount: float = 0.0, tax: float = 0.0) -> float:
    # Tính tổng đơn hàng sau giảm giá và thuế
    pass
""",
                    "solution_code": """def calc_order_total(*prices: float, discount: float = 0.0, tax: float = 0.0) -> float:
    subtotal = sum(prices)
    after_discount = subtotal * (1.0 - discount)
    total = after_discount * (1.0 + tax)
    return round(total, 2)
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "`sum(prices)` tính tổng mọi số truyền qua `*prices` (trả `0` nếu không truyền gì).",
                    "hint_level_2": "Nhân lần lượt `(1 - discount)` rồi `(1 + tax)` và làm tròn bằng `round(..., 2)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(calc_order_total(100, 200, discount=0.1, tax=0.08))", "expected_output": "291.6", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: có cả giảm giá và thuế"},
                        {"input_data": "print(calc_order_total(50, 50))", "expected_output": "100.0", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: tham số mặc định"},
                        {"input_data": "print(calc_order_total())", "expected_output": "0.0", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: không có sản phẩm"},
                        {"input_data": "print(calc_order_total(19.99, 29.99, discount=0.15, tax=0.1))", "expected_output": "46.73", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: số thập phân lẻ"},
                    ],
                },
                {
                    "title": "Bài tập 2.6: Quản lý danh sách tag an toàn (tránh Mutable Default Bug)",
                    "problem_md": """### Đề bài
Viết hàm `append_unique_tag(tag: str, tags: list[str] | None = None) -> list[str]`:
- Nếu `tags` là `None`, khởi tạo một danh sách mới rỗng (tuyệt đối không dùng `tags=[]`).
- Chuẩn hóa `tag` bằng `.strip().lower()`.
- Nếu tag khác rỗng và chưa có trong `tags`, thêm nó vào cuối danh sách.
- Trả về danh sách `tags`.

### Ví dụ
- Gọi lần 1: `append_unique_tag(" Python ")` → `['python']`
- Gọi lần 2 (không truyền `tags`): `append_unique_tag("AI")` → `['ai']` (KHÔNG được lẫn `'python'` từ lần gọi trước!)""",
                    "starter_code": """def append_unique_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    # Khởi tạo an toàn và thêm tag không trùng lặp
    pass
""",
                    "solution_code": """def append_unique_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    if tags is None:
        tags = []
    clean = tag.strip().lower()
    if clean and clean not in tags:
        tags.append(clean)
    return tags
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Luôn kiểm tra `if tags is None: tags = []` ở đầu hàm.",
                    "hint_level_2": "Kiểm tra `if clean and clean not in tags:` trước khi `.append(clean)`.",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(append_unique_tag(' Python '))\nprint(append_unique_tag('AI'))", "expected_output": "['python']\n['ai']", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 2 lần gọi độc lập không rò rỉ dữ liệu"},
                        {"input_data": "t = ['ai']\nprint(append_unique_tag('AI', t))", "expected_output": "['ai']", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: không thêm trùng lặp"},
                        {"input_data": "print(append_unique_tag('   '))", "expected_output": "[]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: tag rỗng"},
                        {"input_data": "t = ['sql']\nprint(append_unique_tag('  Data ', t))", "expected_output": "['sql', 'data']", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: thêm vào danh sách có sẵn"},
                    ],
                },
                {
                    "title": "Bài tập 2.5b: Xây dựng URL Query String linh hoạt với **kwargs",
                    "problem_md": """### Đề bài
Viết hàm `build_query(base_url: str, **params) -> str` tạo chuỗi URL hoàn chỉnh từ `base_url` và các tham số truy vấn `**params`:
- Bỏ qua mọi tham số có giá trị bằng `None`.
- Sắp xếp các khóa hợp lệ theo thứ tự bảng chữ cái A→Z và nối từng cặp `key=value` bằng dấu `&`.
- Nếu không có tham số hợp lệ nào → trả về nguyên `base_url`; ngược lại trả về `f"{base_url}?{query}"`.

### Ví dụ
- `build_query("https://api.edu/courses", page=2, lang="vi", tag=None)` → `"https://api.edu/courses?lang=vi&page=2"`
- `build_query("https://api.edu/courses", tag=None)` → `"https://api.edu/courses"`""",
                    "starter_code": """def build_query(base_url: str, **params) -> str:
    # Lọc bỏ giá trị None, sắp xếp khóa A-Z và ghép chuỗi truy vấn
    pass
""",
                    "solution_code": """def build_query(base_url: str, **params) -> str:
    pairs = [f"{k}={params[k]}" for k in sorted(params) if params[k] is not None]
    if not pairs:
        return base_url
    return f"{base_url}?{'&'.join(pairs)}"
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Duyệt qua `sorted(params)` và chỉ giữ lại các khóa thỏa `params[k] is not None`.",
                    "hint_level_2": "Nối danh sách `f'{k}={params[k]}'` bằng `'&'.join(pairs)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(build_query('https://api.edu/courses', page=2, lang='vi', tag=None))", "expected_output": "https://api.edu/courses?lang=vi&page=2", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: lọc None và sắp xếp A-Z"},
                        {"input_data": "print(build_query('https://api.edu/courses', tag=None))", "expected_output": "https://api.edu/courses", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: toàn bộ tham số là None"},
                        {"input_data": "print(build_query('/search'))", "expected_output": "/search", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: không truyền kwargs"},
                        {"input_data": "print(build_query('/items', offset=0, limit=10, active=False))", "expected_output": "/items?active=False&limit=10&offset=0", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: giữ lại các giá trị falsy hợp lệ (0, False)"},
                    ],
                },
                {
                    "title": "Bài tập 2.6b: Bộ đếm trạng thái Closure bằng nonlocal (không dùng global)",
                    "problem_md": """### Đề bài
Viết hàm `make_step_counter(start: int = 0, step: int = 1)` trả về một hàm con `next_val(reset_to: int | None = None) -> int`:
- Khi gọi `next_val()` (hoặc `reset_to=None`): tăng giá trị bộ đếm thêm `step` và trả về giá trị mới.
- Khi gọi `next_val(reset_to=k)`: đặt lại bộ đếm về đúng `k` và trả về `k`.
- Không dùng biến `global` — hai bộ đếm tạo từ hai lần gọi `make_step_counter` phải giữ trạng thái hoàn toàn độc lập.

### Ví dụ
```python
c = make_step_counter(10, 5)
c()             # -> 15
c()             # -> 20
c(reset_to=0)   # -> 0
c()             # -> 5
```""",
                    "starter_code": """def make_step_counter(start: int = 0, step: int = 1):
    # Dùng biến trong phạm vi Enclosing + nonlocal trong hàm con
    pass
""",
                    "solution_code": """def make_step_counter(start: int = 0, step: int = 1):
    current = start

    def next_val(reset_to: int | None = None) -> int:
        nonlocal current
        if reset_to is not None:
            current = reset_to
        else:
            current += step
        return current

    return next_val
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Lưu `current = start` ở hàm ngoài và khai báo `nonlocal current` bên trong `next_val`.",
                    "hint_level_2": "Kiểm tra `if reset_to is not None:` (tránh `if reset_to:` vì `0` là falsy!).",
                    "primary_error_type": "concept",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "c = make_step_counter(10, 5)\nprint(c(), c(), c(0), c())", "expected_output": "15 20 0 5", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: tăng theo bước 5 và reset về 0"},
                        {"input_data": "c1 = make_step_counter()\nc2 = make_step_counter(100, 10)\nprint(c1(), c2(), c1())", "expected_output": "1 110 2", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hai bộ đếm độc lập"},
                        {"input_data": "c = make_step_counter(5, -2)\nprint(c(), c(), c(10), c())", "expected_output": "3 1 10 8", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: bước nhảy âm"},
                        {"input_data": "c = make_step_counter(0, 3)\nprint(c(reset_to=-6), c())", "expected_output": "-6 -3", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: truyền reset_to theo keyword"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G2-T4: Lambda, Map, Filter, Zip & Đệ quy (Recursion)
        # =====================================================================
        {
            "code": "G2-T4",
            "title": "Lambda, Map, Filter, Zip, Đệ quy (Recursion) & Quản lý Sinh viên",
            "description": "Hàm ẩn danh lambda, kết hợp sorted/map/filter/zip, tư duy Đệ quy (Base Case & Call Stack) và dự án Quản lý sinh viên.",
            "order_index": 4,
            "prerequisites": ["G2-T3"],
            "lessons": [
                {
                    "title": "Bài 2.7: Lambda, Map, Filter, Zip và Sắp xếp nâng cao với key=",
                    "order_index": 1,
                    "estimated_minutes": 28,
                    "content_md": """# Lập trình Hàm thực chiến: `lambda`, `map`, `filter`, `zip`

## 1. Giải thích bản chất
- **`lambda args: expr`:** Hàm ẩn danh viết gọn trên 1 dòng, lý tưởng khi truyền làm tiêu chí sắp xếp (`key=`) hoặc phép biến đổi ngắn.
- **`map(fn, iterable)`:** Áp dụng hàm `fn` lên từng phần tử (trả về iterator lười — lazy).
- **`filter(fn, iterable)`:** Chỉ giữ lại các phần tử làm `fn(x)` trả `True`.
- **`zip(a, b, ...)`:** Ghép song song từng phần tử tương ứng của nhiều danh sách thành các `tuple`. (Python 3.10+ có thêm `zip(a, b, strict=True)` để báo lỗi nếu độ dài khác nhau!).

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
names = ["An", "Bình", "Chi"]
scores = [7.5, 9.2, 8.4]

# 1. zip() ghép song song 2 danh sách (strict=True chuẩn Python 3.10+)
students = [{"name": n, "score": s} for n, s in zip(names, scores, strict=True)]

# 2. sorted() kết hợp lambda sắp xếp theo điểm giảm dần
ranked = sorted(students, key=lambda st: st["score"], reverse=True)
print("Bảng xếp hạng:", ranked)

# 3. map & filter
temps_c = [0, 20, 37, -5]
temps_f = list(map(lambda c: round(c * 9 / 5 + 32, 1), temps_c))
positive_c = list(filter(lambda c: c > 0, temps_c))
print("Độ F:", temps_f, "| Nhiệt độ dương:", positive_c)
```

**Output dự kiến:**
```text
Bảng xếp hạng: [{'name': 'Bình', 'score': 9.2}, {'name': 'Chi', 'score': 8.4}, {'name': 'An', 'score': 7.5}]
Độ F: [32.0, 68.0, 98.6, 23.0] | Nhiệt độ dương: [20, 37]
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên rằng `map`/`filter`/`zip` là Iterator dùng 1 lần:** Sau khi duyệt xong 1 lần (`list(z)`), lần thứ 2 `list(z)` sẽ rỗng `[]`!
- **Không gán `f = lambda x: ...` cho logic dài:** PEP 8 khuyến nghị luôn dùng `def` nếu muốn đặt tên hàm.
- **Best Practice:** Với biến đổi đơn giản, List Comprehension thường dễ đọc hơn `map(lambda ...)`; còn `sorted(..., key=lambda ...)` và `zip(..., strict=True)` thì cực kỳ sáng giá!

## 4. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Sắp xếp danh sách đơn hàng/sản phẩm theo nhiều tiêu chí: `key=lambda x: (-x["score"], x["name"])`.
- **Data / AI:** Ghép cặp nhãn thực tế và nhãn dự đoán `for y_true, y_pred in zip(actuals, preds, strict=True):` để tính Accuracy/RMSE.
""",
                },
                {
                    "title": "Bài 2.8: Đệ quy (Recursion), Call Stack Trace & Bài toán Quản lý Sinh viên",
                    "order_index": 2,
                    "estimated_minutes": 30,
                    "content_md": """# Đệ quy (Recursion) và Theo dõi Call Stack

## 1. Giải thích bản chất
- **Đệ quy** là kỹ thuật một hàm **tự gọi lại chính nó** trên một bài toán con có kích thước nhỏ hơn.
- Mọi hàm đệ quy đúng ĐỀU phải có đủ 2 phần:
  1. **Base Case (Điểm neo / Điều kiện dừng):** Trường hợp nhỏ nhất trả kết quả trực tiếp, không gọi đệ quy nữa.
  2. **Recursive Case (Bước đệ quy):** Gọi lại chính nó và **tiến gần hơn tới Base Case**.

## 2. Cú pháp & Code mẫu (Python 3.10+)

```python
from functools import lru_cache

# 1. Đệ quy tính giai thừa n!
def factorial(n: int) -> int:
    if n <= 1:               # Base case
        return 1
    return n * factorial(n - 1)  # Recursive case

print("5! =", factorial(5))

# 2. Đệ quy Fibonacci tối ưu bằng ghi nhớ (Memoization - @lru_cache)
@lru_cache(maxsize=None)
def fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

print("Fib(35) tức thì:", fib(35))
```

**Output dự kiến:**
```text
5! = 120
Fib(35) tức thì: 9227465
```

## 3. Bảng Trace Call Stack của `factorial(4)`

| Bước | Lời gọi trên Stack | Trạng thái | Giá trị trả về |
|---|---|---|---|
| 1 (Đi xuống) | `factorial(4)` | Chờ `4 * factorial(3)` | — |
| 2 (Đi xuống) | `factorial(3)` | Chờ `3 * factorial(2)` | — |
| 3 (Đi xuống) | `factorial(2)` | Chờ `2 * factorial(1)` | — |
| 4 (Base case) | `factorial(1)` | Chạm điều kiện dừng `n <= 1` | `1` |
| 5 (Quay lui) | `factorial(2)` | `2 * 1` | `2` |
| 6 (Quay lui) | `factorial(3)` | `3 * 2` | `6` |
| 7 (Quay lui) | `factorial(4)` | `4 * 6` | **`24`** |

## 4. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Thiếu Base Case hoặc bước đệ quy không giảm về Base Case:** Văng `RecursionError: maximum recursion depth exceeded` (mặc định Python giới hạn 1.000 tầng stack).
- **Fibonacci đệ quy thô không có cache:** Độ phức tạp hàm mũ `O(2^n)` — `fib(40)` đã mất hàng chục giây! Dùng `@lru_cache` hoặc vòng lặp để hạ xuống `O(n)`.

## 5. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Duyệt cây thư mục lồng nhau, cây danh mục sản phẩm (category tree), kiểm tra chu trình đồ thị DAG (chính SmartLearn dùng DFS đệ quy/vòng lặp để kiểm tra lộ trình khóa học!).
- **Data / AI:** Cây quyết định (Decision Tree), phân tích JSON lồng nhiều tầng từ API LLM.

## 6. Áp dụng 7 Bước Tư duy cho Bài toán Quản lý Sinh viên & Đệ quy
1. **Đọc đề & chia nhỏ bài toán:** Với bài toán đa yêu cầu (lọc theo từ khóa + lọc ngưỡng điểm + sắp xếp đa tiêu chí), tách thành 2 bước độc lập: **Lọc (Filter)** rồi mới **Sắp xếp (Sort)**.
2. **Xác định Input/Output & Biên:** Danh sách rỗng `[]`, tên khác chữ hoa/thường, hai sinh viên bằng điểm GPA (cần tie-breaker theo tên tăng dần).
3. **Thuật toán tiếng Việt:** Chuẩn hóa từ khóa → duyệt giữ các hồ sơ thỏa cả 2 điều kiện → sắp xếp theo `(-gpa, name)` → trả về danh sách kết quả không làm hỏng dữ liệu gốc.""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Thành phần nào **BẮT BUỘC** phải có trong hàm đệ quy để tránh lỗi `RecursionError`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Điều kiện dừng (Base Case) mà lời gọi đệ quy hội tụ về đó", "distractor_error_type": None},
                        {"key": "B", "text": "Vòng lặp `while True` kèm `break` bên trong để thoát tầng gọi sâu", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Biến toàn cục `global` để đếm độ sâu và ngắt khi vượt giới hạn", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Từ khóa `lambda` hoặc `nonlocal` ở đầu thân hàm", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Thiếu Base Case (hoặc tham số không tiến về Base Case) sẽ làm hàm tự gọi vô tận cho đến khi tràn Call Stack (`RecursionError`).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã sau in ra danh sách nào?",
                    "code_snippet": "items = [('B', 2), ('A', 2), ('C', 1)]\nres = sorted(items, key=lambda x: (x[1], x[0]))\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "`[('C', 1), ('A', 2), ('B', 2)]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[('A', 2), ('B', 2), ('C', 1)]`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`[('C', 1), ('B', 2), ('A', 2)]`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "`[('B', 2), ('A', 2), ('C', 1)]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khóa sắp xếp `(x[1], x[0])` ưu tiên số tăng dần trước (`1` trước `2`), nếu bằng số thì so chữ cái tăng dần (`'A'` trước `'B'`).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Kết quả in ra của đoạn mã dùng `zip` dưới đây là gì?",
                    "code_snippet": "z = zip([1, 2], ['a', 'b'])\nfirst = list(z)\nsecond = list(z)\nprint(len(first), len(second))",
                    "options_json": [
                        {"key": "A", "text": "`2 0`", "distractor_error_type": None},
                        {"key": "B", "text": "`2 2`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`4 0`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "Báo lỗi `StopIteration`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`zip` trả về một iterator chỉ tiêu thụ được **1 lần**. Sau `first = list(z)`, iterator đã cạn nên `second = list(z)` trả về `[]` (độ dài `0`).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm đệ quy tính tổng `1 + 2 + ... + n` dưới đây bị lỗi `RecursionError` khi gọi `rec_sum(5)`. Lỗi nằm ở đâu?",
                    "code_snippet": "def rec_sum(n):\n    if n == 0:\n        return 0\n    return n + rec_sum(n + 1)",
                    "options_json": [
                        {"key": "A", "text": "Gọi `rec_sum(n + 1)` đi xa khỏi điểm neo `0`, phải sửa thành `rec_sum(n - 1)`", "distractor_error_type": None},
                        {"key": "B", "text": "Base case trả về `0` khiến phép cộng không dừng lại được; phải trả về `1` để kết thúc đệ quy", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Điều kiện dừng `n == 0` không hợp lệ cho tổng từ `1`; phải sửa thành `n == 1` mới tránh được `RecursionError`", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Thiếu nhánh `else:` sau `return 0` nên hàm luôn gọi đệ quy vô tận", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`n + 1` tăng mãi (`5 -> 6 -> 7 ...`) không bao giờ chạm `0`. Phải giảm `rec_sum(n - 1)`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã sau muốn sắp xếp danh sách sinh viên theo **điểm giảm dần**, nếu bằng điểm thì **tên tăng dần (A→Z)**, nhưng lại bị sai thứ tự tên (Z→A). Vì sao?",
                    "code_snippet": "students = [('Bình', 9), ('An', 9), ('Chi', 8)]\nranked = sorted(students, key=lambda s: (s[1], s[0]), reverse=True)",
                    "options_json": [
                        {"key": "A", "text": "`reverse=True` đảo ngược cả tên thành Z→A; nên bỏ `reverse=True` và dùng `key=lambda s: (-s[1], s[0])`", "distractor_error_type": None},
                        {"key": "B", "text": "Hàm `lambda` không thể trả về `tuple` gồm cả kiểu số và chuỗi để so sánh cùng lúc", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Phải đổi thành `(s[0], s[1])` để ưu tiên sắp xếp tên A→Z rồi mới tới điểm giảm dần", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Hàm `sorted()` không hỗ trợ nhiều tiêu chí; phải dùng `students.sort()` trực tiếp", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Dùng `(-s[1], s[0])` với `reverse=False` (mặc định) giúp điểm lớn (âm nhỏ hơn) đứng trước và tên tăng dần A→Z khi cùng điểm.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền hàm `lambda` vào chỗ `___` để `filter` chỉ giữ lại các chuỗi có độ dài lớn hơn `3`:",
                    "code_snippet": "long_words = list(filter(___, words))",
                    "options_json": None,
                    "correct_answer": "lambda w: len(w) > 3 || lambda x: len(x) > 3 || lambda s: len(s) > 3",
                    "explanation_md": "`filter` giữ lại các phần tử làm hàm điều kiện `lambda w: len(w) > 3` trả về `True`.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Mặc định (không truyền `strict=True`), `list(zip([1, 2, 3], ['a', 'b']))` trả về kết quả nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`[(1, 'a'), (2, 'b'), (3, None)]` (đệm `None` vào)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`[(1, 'a'), (2, 'b')]` (dừng theo danh sách ngắn hơn)", "distractor_error_type": None},
                        {"key": "C", "text": "Luôn ném `ValueError` khi hai danh sách truyền vào khác độ dài", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`[(1, 'a'), (2, 'b'), (3, 'a')]` (lặp lại từ đầu)", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`zip()` mặc định dừng ngay khi iterable ngắn nhất hết phần tử. Từ Python 3.10+, truyền `strict=True` nếu muốn bắt lỗi lệch độ dài.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm đệ quy `power(a, n)` sau in ra giá trị nào khi gọi `power(2, 4)`?",
                    "code_snippet": "def power(a, n):\n    if n == 0:\n        return 1\n    return a * power(a, n - 1)\n\nprint(power(2, 4))",
                    "options_json": [
                        {"key": "A", "text": "`8`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`32`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`16`", "distractor_error_type": None},
                        {"key": "D", "text": "`1`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Chuỗi gọi: `2 * power(2, 3) -> 2 * 2 * power(2, 2) -> ... -> 2 * 2 * 2 * 2 * 1 = 16`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Cơ chế nào giúp decorator `@functools.lru_cache` tăng tốc hàm đệ quy Fibonacci từ `O(2^n)` xuống `O(n)`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Tự động chia nhánh đệ quy chạy song song trên nhiều lõi CPU bằng đa luồng, bỏ qua giới hạn GIL của Python", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Biên dịch trước hàm Python sang mã máy C (JIT compilation) để giảm thời gian thực thi mỗi lời gọi đệ quy", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Tự động khử đệ quy sang vòng lặp `while` và loại bỏ hoàn toàn Base Case ở thời điểm chạy", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Ghi nhớ (Memoization) kết quả các bài toán con đã tính để tra cứu lại trong `O(1)` thay vì tính lặp", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Fibonacci đệ quy thô tính đi tính lại các bài toán con trùng lặp (như `fib(3)`, `fib(4)`). `@lru_cache` lưu kết quả theo tham số đầu vào nên mỗi `fib(k)` chỉ tính đúng 1 lần.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã dùng `map` kết hợp `lambda` sau in ra kết quả nào?",
                    "code_snippet": "names = [' an ', 'Bình']\nres = list(map(lambda s: s.strip().upper(), names))\nprint(res)",
                    "options_json": [
                        {"key": "A", "text": "`[' an ', 'Bình']`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`['AN ', 'BÌNH']`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`['AN', 'BÌNH']`", "distractor_error_type": None},
                        {"key": "D", "text": "`<map object>`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Mỗi phần tử được `.strip()` bỏ khoảng trắng hai đầu rồi `.upper()` viết hoa, sau đó `list(...)` thu thập kết quả thành `['AN', 'BÌNH']`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Điền đối số từ khóa (Python 3.10+) vào chỗ `___` để `zip` ném `ValueError` nếu `y_true` và `y_pred` khác độ dài:",
                    "code_snippet": "pairs = list(zip(y_true, y_pred, ___))",
                    "options_json": None,
                    "correct_answer": "strict=True",
                    "explanation_md": "Tham số `strict=True` (từ Python 3.10) buộc các iterable truyền vào `zip` phải có độ dài bằng nhau, tránh mất dữ liệu âm thầm.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn mã tạo 3 hàm trả về `0, 1, 2` nhưng kết quả lại in `[2, 2, 2]`. Nguyên nhân và cách sửa là gì?",
                    "code_snippet": "funcs = [lambda: i for i in range(3)]\nprint([f() for f in funcs])  # [2, 2, 2]",
                    "options_json": [
                        {"key": "A", "text": "`range(3)` giữ lại phần tử cuối cùng là `2` và lặp lại giá trị đó 3 lần", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "Bẫy late-binding: các `lambda` cùng đọc biến `i` sau khi vòng lặp kết thúc (`i=2`); sửa bằng `lambda i=i: i`", "distractor_error_type": None},
                        {"key": "C", "text": "Không thể định nghĩa `lambda` bên trong List Comprehension; phải viết bằng `def` bên ngoài", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Do `list` là kiểu khả biến nên ghi đè phần tử cuối; hãy đổi thành `tuple` hoặc `set` để bảo toàn giá trị `0, 1, 2`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Closure trong Python liên kết muộn theo tên biến `i`. Ràng buộc giá trị tại thời điểm tạo hàm bằng tham số mặc định `lambda i=i: i` sẽ cho ra `[0, 1, 2]`.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 2.7 (Dự án G2): Hệ thống Quản lý Sinh viên — Tìm kiếm & Sắp xếp đa tiêu chí",
                    "problem_md": """### Đề bài chi tiết
Xây dựng hàm `query_students(students: list[dict], keyword: str = "", min_score: float = 0.0) -> list[dict]` cho hệ thống **Quản lý Sinh viên**:
- Mỗi sinh viên là dict `{"id": str, "name": str, "score": float}`.
- **Yêu cầu tính năng:**
  1. Lọc các sinh viên có `score >= min_score` và tên chứa `keyword` (không phân biệt chữ hoa/thường; nếu `keyword == ""` thì khớp tất cả).
  2. Sắp xếp kết quả theo **điểm giảm dần (`score` cao → thấp)**; nếu bằng điểm thì theo **tên tăng dần (A → Z)**.
  3. Không làm thay đổi danh sách `students` gốc.

### Gợi ý thuật toán
1. Chuẩn hóa `kw = keyword.strip().lower()`.
2. Dùng List Comprehension lọc theo `kw in s["name"].lower() and s["score"] >= min_score`.
3. Dùng `sorted(filtered, key=lambda s: (-s["score"], s["name"]))`.""",
                    "starter_code": """def query_students(students: list[dict], keyword: str = "", min_score: float = 0.0) -> list[dict]:
    # Lọc theo từ khóa, điểm tối thiểu và sắp xếp đa tiêu chí
    pass
""",
                    "solution_code": """def query_students(students: list[dict], keyword: str = "", min_score: float = 0.0) -> list[dict]:
    kw = keyword.strip().lower()
    filtered = [
        s for s in students
        if s["score"] >= min_score and (not kw or kw in s["name"].lower())
    ]
    return sorted(filtered, key=lambda s: (-s["score"], s["name"]))
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Chuẩn hóa cả `keyword` lẫn `s['name']` về chữ thường bằng `.lower()` trước khi kiểm tra `in`.",
                    "hint_level_2": "Dùng khóa sắp xếp `key=lambda s: (-s['score'], s['name'])` để giảm dần điểm và tăng dần tên.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": "data=[{'id':'1','name':'Bình','score':8.5},{'id':'2','name':'An','score':8.5},{'id':'3','name':'Chi','score':9.0}]\nprint([s['name'] for s in query_students(data)])",
                            "expected_output": "['Chi', 'An', 'Bình']",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: sắp xếp điểm giảm dần, hòa điểm tên A-Z",
                        },
                        {
                            "input_data": "data=[{'id':'1','name':'Nguyễn An','score':7.0},{'id':'2','name':'Trần An','score':4.5},{'id':'3','name':'Lê Bình','score':9.0}]\nprint([s['id'] for s in query_students(data, keyword='an', min_score=5.0)])",
                            "expected_output": "['1']",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: lọc kết hợp keyword và min_score",
                        },
                        {
                            "input_data": "data=[{'id':'1','name':'A','score':6.0}]\nprint(query_students(data, keyword='xyz'))",
                            "expected_output": "[]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: không khớp từ khóa",
                        },
                        {
                            "input_data": "data=[{'id':'1','name':'Zoe','score':10.0},{'id':'2','name':'Amy','score':10.0}]\nprint([s['name'] for s in query_students(data, min_score=10.0)])",
                            "expected_output": "['Amy', 'Zoe']",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: cùng điểm tối đa 10.0",
                        },
                    ],
                },
                {
                    "title": "Bài tập 2.8: Đệ quy làm phẳng JSON/Danh sách lồng nhau nhiều cấp (Flatten)",
                    "problem_md": """### Đề bài
Viết hàm đệ quy `flatten_list(nested: list) -> list` làm phẳng một danh sách có thể lồng nhau nhiều cấp độ bất kỳ thành 1 danh sách phẳng duy nhất.

### Ví dụ
- `flatten_list([1, [2, [3, 4], 5], 6])` → `[1, 2, 3, 4, 5, 6]`
- `flatten_list([[], [1, []], 2])` → `[1, 2]`

### Gợi ý thuật toán
Duyệt từng `item` trong `nested`: nếu `isinstance(item, list)` thì gọi đệ quy `result.extend(flatten_list(item))`, ngược lại `result.append(item)`.""",
                    "starter_code": """def flatten_list(nested: list) -> list:
    # Cài đặt hàm đệ quy làm phẳng danh sách lồng nhau
    pass
""",
                    "solution_code": """def flatten_list(nested: list) -> list:
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten_list(item))
        else:
            result.append(item)
    return result
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Kiểm tra xem phần tử có phải danh sách con bằng `isinstance(item, list)`.",
                    "hint_level_2": "Dùng `result.extend(flatten_list(item))` để nối các phần tử đã làm phẳng vào kết quả.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(flatten_list([1, [2, [3, 4], 5], 6]))", "expected_output": "[1, 2, 3, 4, 5, 6]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: lồng 3 cấp"},
                        {"input_data": "print(flatten_list([[], [1, []], 2]))", "expected_output": "[1, 2]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: chứa list rỗng bên trong"},
                        {"input_data": "print(flatten_list([]))", "expected_output": "[]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: danh sách rỗng"},
                        {"input_data": "print(flatten_list([[[[9]]]]))", "expected_output": "[9]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: lồng sâu 4 cấp"},
                    ],
                },
                {
                    "title": "Bài tập 2.7b: Tính Độ chính xác (Accuracy) an toàn với zip(strict=True)",
                    "problem_md": """### Đề bài
Viết hàm `compute_accuracy(y_true: list, y_pred: list) -> float` đánh giá độ chính xác của mô hình phân loại:
- Ghép cặp từng nhãn thực tế và nhãn dự đoán bằng `zip(y_true, y_pred, strict=True)`.
- Nếu `len(y_true) != len(y_pred)` → phải ném ngoại lệ `ValueError`.
- Nếu cả hai danh sách đều rỗng → trả về `0.0`.
- Ngược lại trả về tỷ lệ dự đoán đúng làm tròn 4 chữ số thập phân (`round(correct / len(y_true), 4)`).

### Ví dụ
- `compute_accuracy([1, 0, 1, 1], [1, 1, 1, 1])` → `0.75`
- `compute_accuracy([], [])` → `0.0`""",
                    "starter_code": """def compute_accuracy(y_true: list, y_pred: list) -> float:
    # Dùng zip(..., strict=True) để đếm số cặp khớp nhãn
    pass
""",
                    "solution_code": """def compute_accuracy(y_true: list, y_pred: list) -> float:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    if not y_true:
        return 0.0
    correct = sum(1 for yt, yp in zip(y_true, y_pred, strict=True) if yt == yp)
    return round(correct / len(y_true), 4)
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Dùng `zip(y_true, y_pred, strict=True)` để tự động phát hiện lệch độ dài và ném `ValueError`.",
                    "hint_level_2": "Xử lý trường hợp rỗng trả về `0.0`, rồi tính `round(correct / len(y_true), 4)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(compute_accuracy([1, 0, 1, 1], [1, 1, 1, 1]))", "expected_output": "0.75", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: đúng 3/4"},
                        {"input_data": "print(compute_accuracy([], []))", "expected_output": "0.0", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: danh sách rỗng"},
                        {"input_data": "print(compute_accuracy(['cat', 'dog', 'cat'], ['cat', 'cat', 'cat']))", "expected_output": "0.6667", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: làm tròn 4 chữ số thập phân"},
                        {"input_data": "try:\n    compute_accuracy([1, 0], [1])\n    print('NO_ERROR')\nexcept ValueError:\n    print('VALUE_ERROR')", "expected_output": "VALUE_ERROR", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: ném ValueError khi lệch độ dài"},
                    ],
                },
                {
                    "title": "Bài tập 2.8b: Đệ quy có Ghi nhớ (@lru_cache) — Đếm cách leo cầu thang",
                    "problem_md": """### Đề bài
Một cầu thang có `n` bậc. Mỗi lần bạn có thể bước lên **1 bậc** hoặc **2 bậc**.
Viết hàm đệ quy có ghi nhớ `count_ways(n: int) -> int` tính tổng số cách khác nhau để leo đúng lên bậc thứ `n`:
- Nếu `n < 0` → trả về `0`.
- Nếu `n == 0` hoặc `n == 1` → trả về `1`.
- Công thức truy hồi: `count_ways(n) = count_ways(n - 1) + count_ways(n - 2)`.
- Yêu cầu sử dụng `@functools.lru_cache(maxsize=None)` (hoặc bảng memoization) để chạy tức thì kể cả với `n = 45`.

### Ví dụ
- `count_ways(3)` → `3` (các cách: `1+1+1`, `1+2`, `2+1`)
- `count_ways(5)` → `8`""",
                    "starter_code": """from functools import lru_cache

@lru_cache(maxsize=None)
def count_ways(n: int) -> int:
    # Cài đặt đệ quy có ghi nhớ
    pass
""",
                    "solution_code": """from functools import lru_cache

@lru_cache(maxsize=None)
def count_ways(n: int) -> int:
    if n < 0:
        return 0
    if n <= 1:
        return 1
    return count_ways(n - 1) + count_ways(n - 2)
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Base Case: `n < 0` trả `0`, `n <= 1` trả `1`.",
                    "hint_level_2": "Gắn `@lru_cache(maxsize=None)` phía trên `def count_ways(n)` và trả về `count_ways(n - 1) + count_ways(n - 2)`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(count_ways(3))", "expected_output": "3", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: 3 bậc"},
                        {"input_data": "print(count_ways(5))", "expected_output": "8", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: 5 bậc"},
                        {"input_data": "print(count_ways(0), count_ways(-2))", "expected_output": "1 0", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: biên n = 0 và n âm"},
                        {"input_data": "print(count_ways(40))", "expected_output": "165580141", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: n = 40 kiểm tra tốc độ Memoization"},
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G2-T5: Độ phức tạp Thuật toán: Big-O, Tìm kiếm & Sắp xếp
        # =====================================================================
        {
            "code": "G2-T5",
            "title": "Độ phức tạp Thuật toán: Big-O, Tìm kiếm & Sắp xếp",
            "description": "Phân tích độ phức tạp thời gian & không gian (Big-O), so sánh List vs Set/Dict lookup, tối ưu Two-Sum & Two Pointers, thuật toán Tìm kiếm (Linear, Binary Search, bisect) và Sắp xếp (Insertion, Selection, Merge Sort, Quick Sort, Timsort).",
            "order_index": 5,
            "prerequisites": ["G2-T4"],
            "lessons": [
                {
                    "title": "Bài 2.9: Độ phức tạp Thời gian & Không gian (Big-O), Hash Lookup và Two Pointers",
                    "order_index": 1,
                    "estimated_minutes": 32,
                    "content_md": """# Độ phức tạp Thuật toán (Big-O), Hash Table và Kỹ thuật Two Pointers

## 1. Giải thích bản chất
- **Big-O Notation** mô tả **tốc độ tăng trưởng** của số phép toán (Time Complexity — độ phức tạp thời gian) hoặc bộ nhớ phụ tiêu tốn (Space Complexity — độ phức tạp không gian) khi kích thước đầu vào `n` tiến tới rất lớn.
- Khi viết Big-O, ta **bỏ qua hằng số nhân** và **chỉ giữ lại số hạng tăng trưởng nhanh nhất**: ví dụ `3n² + 20n + 100` rút gọn thành **`O(n²)`**.
- **5 lớp độ phức tạp cốt lõi từ nhanh nhất đến chậm nhất:**
  1. **`O(1)` (Hằng số):** Truy cập `arr[i]`, kiểm tra `k in my_dict` hay `x in my_set`, `list.append(x)` (trung bình). Không phụ thuộc `n`.
  2. **`O(log n)` (Logarit):** Mỗi bước giảm không gian tìm kiếm đi một nửa — tiêu biểu là **Tìm kiếm nhị phân (Binary Search)**. Với `n = 1_000_000`, chỉ cần tối đa `~20` bước!
  3. **`O(n)` (Tuyến tính):** Duyệt mảng một lượt (`sum`, `max`, `x in my_list`, Two Pointers, Two-Sum bằng Hash Map).
  4. **`O(n log n)` (Tuyến tính-logarit):** Các thuật toán sắp xếp hiệu quả như **Merge Sort**, **Quick Sort** (trung bình) và **Python Timsort** (`sorted()`).
  5. **`O(n²)` (Bậc hai):** Hai vòng lặp lồng nhau duyệt mọi cặp phần tử `(i, j)`, ví dụ Two-Sum vét cạn (Brute Force) hoặc Bubble/Insertion/Selection Sort.

## 2. Bảng so sánh chi phí thao tác: `list` vs `set` / `dict`

| Thao tác trên `n` phần tử | `list` | `set` / `dict` (Hash Table) | Tác động thực tế khi `n = 100_000` |
|---|---|---|---|
| Truy cập theo chỉ số `a[i]` | **`O(1)`** | Không có chỉ số | Tức thì |
| Kiểm tra tồn tại `x in container` | **`O(n)`** | **`O(1)`** trung bình | `set` nhanh hơn hàng chục nghìn lần |
| Thêm vào cuối / chèn khóa | `.append`: `O(1)` | `.add` / `d[k]=v`: `O(1)` | Tương đương |
| Chèn / xóa ở đầu `insert(0, x)` | **`O(n)`** (dịch toàn bộ) | Không áp dụng | Tránh `list.pop(0)` trong vòng lặp! |
| Không gian bộ nhớ (Space) | Nhỏ gọn hơn | Lớn hơn (lưu bảng băm) | Đánh đổi RAM lấy tốc độ (Space-Time Tradeoff) |

## 3. Code mẫu: Tối ưu bài toán Two-Sum từ `O(n²)` xuống `O(n)` (Python 3.10+)

```python
# Cách 1: Vét cạn (Brute Force) — Time: O(n²), Space: O(1)
def two_sum_bruteforce(nums: list[int], target: int) -> list[int]:
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []

# Cách 2: Hash Map (dict) — Time: O(n), Space: O(n)
def two_sum_hashmap(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:          # Tra cứu O(1)!
            return [seen[need], i]
        seen[x] = i               # Lưu SAU khi kiểm tra để tránh tự cộng chính mình
    return []

# Cách 3: Hai con trỏ (Two Pointers) trên mảng ĐÃ SẮP XẾP — Time: O(n), Space: O(1)
def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    left, right = 0, len(nums) - 1
    while left < right:
        current = nums[left] + nums[right]
        if current == target:
            return [left, right]
        if current < target:
            left += 1             # Tổng quá nhỏ -> dịch trái sang số lớn hơn
        else:
            right -= 1            # Tổng quá lớn -> dịch phải sang số nhỏ hơn
    return []

sample = [2, 7, 11, 15]
print("Brute Force:", two_sum_bruteforce(sample, 9))
print("Hash Map O(n):", two_sum_hashmap(sample, 9))
print("Two Pointers O(n), O(1) RAM:", two_sum_sorted(sample, 18))
```

**Output dự kiến:**
```text
Brute Force: [0, 1]
Hash Map O(n): [0, 1]
Two Pointers O(n), O(1) RAM: [1, 2]
```

## 4. Bảng Trace Two Pointers trên `nums = [1, 3, 4, 6, 8, 9]`, `target = 11`

| Bước | `left` (`nums[left]`) | `right` (`nums[right]`) | `current = nums[l] + nums[r]` | So sánh với `11` | Hành động |
|---|---|---|---|---|---|
| 1 | `0` (`1`) | `5` (`9`) | `10` | `10 < 11` | `left += 1` |
| 2 | `1` (`3`) | `5` (`9`) | `12` | `12 > 11` | `right -= 1` |
| 3 | `1` (`3`) | `4` (`8`) | `11` | `11 == 11` | Trả về `[1, 4]` |

## 5. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Bẫy kiểm tra `x in list` bên trong vòng lặp `for`:** Trông như chỉ có 1 vòng `for`, nhưng thực chất tổng độ phức tạp là **`O(n²)`**! Chỉ cần chuyển danh sách tra cứu thành `lookup = set(items)` ở ngoài vòng lặp để hạ ngay xuống **`O(n)`**.
- **Nối chuỗi bằng `s += part` trong vòng lặp lớn:** Chuỗi `str` là immutable, nối từng lần có thể lên tới `O(n²)`; hãy gom vào list và gọi `"".join(parts)` với chi phí `O(n)`.
- **Lưu `seen[x] = i` trước khi kiểm tra `need in seen` trong Two-Sum:** Khi `target = 2 * x`, code sẽ ghép nhầm `[i, i]` (tự cộng chính mình).

## 6. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Chống gian lận/khử trùng hàng triệu `user_id` bằng `set` (`O(n)`) thay vì lồng vòng lặp (`O(n²)` gây treo API timeout).
- **Data / AI:** Tiền xử lý bảng ánh xạ từ vựng NLP (`word2idx`) dùng `dict` tra cứu `O(1)`; tìm cửa sổ thời gian/hai con trỏ trên chuỗi log đã sắp xếp theo timestamp với `O(1)` RAM.
""",
                },
                {
                    "title": "Bài 2.10: Thuật toán Tìm kiếm (Linear, Binary Search, bisect) & Sắp xếp (Merge, Quick, Timsort)",
                    "order_index": 2,
                    "estimated_minutes": 35,
                    "content_md": """# Thuật toán Tìm kiếm và Sắp xếp trong Python 3.10+

## 1. Giải thích bản chất: Tìm kiếm (Searching)
- **Tìm kiếm tuyến tính (Linear Search) — `O(n)`:** Kiểm tra lần lượt từng phần tử từ đầu đến cuối. Hoạt động trên **mọi mảng** (kể cả chưa sắp xếp), nhưng chậm khi `n` lớn.
- **Tìm kiếm nhị phân (Binary Search) — `O(log n)`:** Bắt buộc mảng **đã sắp xếp tăng dần** (hoặc giảm dần). Tại mỗi bước so sánh `target` với phần tử giữa `mid = (left + right) // 2` để loại bỏ ngay **một nửa** không gian tìm kiếm.
- **Module chuẩn `bisect` của Python:** Cài đặt Binary Search viết bằng C siêu nhanh:
  - `bisect.bisect_left(a, x)`: trả về chỉ số đầu tiên có thể chèn `x` (tức vị trí đầu tiên của `x` nếu `x` tồn tại — **Lower Bound**).
  - `bisect.bisect_right(a, x)`: trả về chỉ số ngay sau phần tử cuối cùng bằng `x` (**Upper Bound**).

## 2. Giải thích bản chất: Các thuật toán Sắp xếp (Sorting)
1. **Selection Sort — `O(n²)`:** Mỗi lượt tìm phần tử nhỏ nhất ở đoạn còn lại rồi hoán đổi lên đầu. Không ổn định (unstable), luôn tốn `O(n²)` phép so sánh.
2. **Insertion Sort — `O(n²)` tệ nhất, `O(n)` tốt nhất:** Giống cách xếp bài trên tay — chèn từng phần tử vào đúng chỗ trong phần đã sắp xếp phía trước. **Ổn định (stable)** và cực nhanh trên mảng nhỏ hoặc gần như đã sắp xếp.
3. **Merge Sort — luôn `O(n log n)`, Space `O(n)`, Stable:** Chiến lược **Chia để trị (Divide & Conquer)**: chia đôi mảng đệ quy cho đến khi còn 1 phần tử, rồi gộp (merge) hai mảng con đã sắp xếp bằng kỹ thuật 2 con trỏ.
4. **Quick Sort — trung bình `O(n log n)`, tệ nhất `O(n²)`, Unstable:** Chọn một phần tử chốt (`pivot`), phân hoạch các phần tử nhỏ hơn sang trái và lớn hơn sang phải rồi đệ quy. Nhanh thực tế nhờ tận dụng bộ nhớ đệm (cache locality), nhưng rơi vào `O(n²)` nếu chọn pivot cực trị trên mảng đã sắp xếp.
5. **Timsort (thuật toán gốc trong `sorted()` và `.sort()` của Python):** Kết hợp **Merge Sort + Insertion Sort** trên các đoạn con đã có thứ tự tự nhiên (*runs*). Đạt **`O(n log n)` tệ nhất**, **`O(n)` tốt nhất**, và **luôn ổn định (Stable)** — bảo toàn thứ tự tương đối của các phần tử bằng khóa!

## 3. Code mẫu: Binary Search, `bisect`, Merge Sort và Timsort đa tiêu chí

```python
import bisect

# 1. Binary Search tìm vị trí xuất hiện ĐẦU TIÊN (Lower Bound) — O(log n)
def first_occurrence(nums: list[int], target: int) -> int:
    left, right = 0, len(nums) - 1
    ans = -1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            ans = mid          # Ghi nhận và tiếp tục tìm sang TRÁI xem còn sớm hơn không
            right = mid - 1
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return ans

# 2. Dùng module bisect của thư viện chuẩn Python
arr = [10, 20, 20, 20, 35, 50]
idx_left = bisect.bisect_left(arr, 20)
idx_right = bisect.bisect_right(arr, 20)
print("Binary Search vị trí đầu của 20:", first_occurrence(arr, 20))
print(f"bisect_left={idx_left}, bisect_right={idx_right} -> số lần xuất hiện: {idx_right - idx_left}")

# 3. Merge Sort — Chia để trị O(n log n), luôn ổn định
def merge_sort(nums: list[int]) -> list[int]:
    if len(nums) <= 1:
        return nums.copy()
    mid = len(nums) // 2
    left = merge_sort(nums[:mid])
    right = merge_sort(nums[mid:])
    merged: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:   # Dấu <= giữ tính ổn định (stable)
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

print("Merge Sort:", merge_sort([38, 27, 43, 3, 9, 82, 10]))

# 4. Timsort với khóa đa tiêu chí (points giảm dần, penalty tăng dần, name A-Z)
players = [
    {"name": "Chi", "points": 90, "penalty": 15},
    {"name": "An", "points": 90, "penalty": 10},
    {"name": "Bình", "points": 95, "penalty": 30},
]
ranked = sorted(players, key=lambda p: (-p["points"], p["penalty"], p["name"]))
print("Bảng xếp hạng:", [p["name"] for p in ranked])
```

**Output dự kiến:**
```text
Binary Search vị trí đầu của 20: 1
bisect_left=1, bisect_right=4 -> số lần xuất hiện: 3
Merge Sort: [3, 9, 10, 27, 38, 43, 82]
Bảng xếp hạng: ['Bình', 'An', 'Chi']
```

## 4. Bảng so sánh tổng hợp các thuật toán Sắp xếp

| Thuật toán | Tốt nhất | Trung bình | Xấu nhất | Bộ nhớ phụ | Ổn định (Stable)? |
|---|---|---|---|---|---|
| Selection Sort | `O(n²)` | `O(n²)` | `O(n²)` | `O(1)` | Không |
| Insertion Sort | **`O(n)`** | `O(n²)` | `O(n²)` | `O(1)` | **Có** |
| Merge Sort | `O(n log n)` | `O(n log n)` | **`O(n log n)`** | `O(n)` | **Có** |
| Quick Sort | `O(n log n)` | `O(n log n)` | `O(n²)` | `O(log n)` | Không |
| **Timsort (Python)** | **`O(n)`** | `O(n log n)` | **`O(n log n)`** | `O(n)` | **Có** |

## 5. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Vòng lặp vô hạn trong Binary Search:** Viết `left = mid` hoặc `right = mid` khi vòng lặp dùng `while left <= right:` sẽ khiến `left` và `right` kẹt mãi! Luôn thu hẹp chặt `left = mid + 1` và `right = mid - 1`.
- **Quên kiểm tra biên khi dùng `bisect_left`:** Nếu `x` lớn hơn mọi phần tử, `bisect_left(a, x)` trả về `len(a)`; luôn kiểm tra `idx < len(a) and a[idx] == x` trước khi kết luận tìm thấy!
- **Trong sản phẩm thực tế (Production):** Luôn ưu tiên `sorted()` / `.sort()` (Timsort bằng C) thay vì tự viết lại Bubble/Quick Sort bằng Python thuần, trừ khi giải bài thuật toán hoặc xử lý luồng dữ liệu đặc thù.

## 6. Ứng dụng thực tế (Backend / Data / AI)
- **Backend:** Phân trang, tìm kiếm mốc thời gian trong log hàng triệu dòng bằng `bisect`, xếp hạng bảng điểm / sản phẩm đa tiêu chí bằng Timsort.
- **Data / AI:** Tìm ngưỡng phân loại tối ưu (threshold tuning), sắp xếp top-k xác suất dự đoán của LLM/mô hình phân loại, trộn kết quả tìm kiếm từ nhiều shard (k-way merge).
""",
                },
            ],
            "questions": [
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Thứ tự sắp xếp các lớp độ phức tạp Big-O từ **nhanh nhất đến chậm nhất** (khi `n` rất lớn) là đáp án nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`O(1) < O(n) < O(log n) < O(n log n) < O(n²)`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`O(1) < O(log n) < O(n) < O(n log n) < O(n²)`", "distractor_error_type": None},
                        {"key": "C", "text": "`O(log n) < O(1) < O(n) < O(n²) < O(n log n)`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`O(1) < O(log n) < O(n log n) < O(n) < O(n²)`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Khi `n` tăng lớn: hằng số `O(1)` nhanh nhất, tiếp đến logarit `O(log n)`, tuyến tính `O(n)`, tuyến tính-logarit `O(n log n)` và bậc hai `O(n²)`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Điều kiện **BẮT BUỘC** đối với mảng đầu vào để thuật toán Tìm kiếm nhị phân (Binary Search) hoạt động đúng là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Mảng phải đã được sắp xếp theo một thứ tự xác định (tăng dần hoặc giảm dần)", "distractor_error_type": None},
                        {"key": "B", "text": "Mảng chỉ được chứa các số nguyên dương, không có số âm hay số `0` khi tính chỉ số giữa", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Độ dài mảng bắt buộc là lũy thừa của `2` để mỗi bước chia đôi đều không bị dư phần", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Tất cả phần tử phải phân biệt hoàn toàn, không được có giá trị trùng lặp trong mảng gốc", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Binary Search dựa vào tính đơn điệu của mảng đã sắp xếp để loại bỏ một nửa không gian tìm kiếm ở mỗi bước (vẫn xử lý tốt phần tử trùng lặp nếu dùng biến thể Lower/Upper Bound).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn mã duyệt mọi cặp chỉ số `(i, j)` sau có độ phức tạp thời gian theo `n = len(nums)` là bao nhiêu?",
                    "code_snippet": "count = 0\nfor i in range(n):\n    for j in range(i + 1, n):\n        if nums[i] + nums[j] == 0:\n            count += 1",
                    "options_json": [
                        {"key": "A", "text": "`O(n)`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`O(n log n)`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`O(n²)`", "distractor_error_type": None},
                        {"key": "D", "text": "`O(log n)`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Tổng số lần lặp của vòng trong là `(n-1) + (n-2) + ... + 1 = n(n - 1) / 2`. Bỏ hằng số `1/2` và số hạng bậc thấp, độ phức tạp là `O(n²)`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Cho tập `ids` có `1_000_000` phần tử. Vì sao chuyển `ids` sang `set` rồi kiểm tra `x in ids_set` nhanh hơn rất nhiều so với `x in ids_list`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Vì `set` luôn tự động giữ các phần tử theo thứ tự tăng dần nên toán tử `in` chạy được Binary Search trong `O(log n)`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Vì `set` lưu trữ dữ liệu nén gọn trong bộ nhớ đệm CPU nên đọc toàn bộ phần tử nhanh hơn `list` gấp nhiều lần", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Vì toán tử `in` trên `list` chỉ hỗ trợ tìm chuỗi, còn với số nguyên phải dùng `.index()`", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "Vì `set` dùng bảng băm (Hash Table) tra cứu trung bình `O(1)`, còn `list` phải duyệt tuyến tính `O(n)`", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Kiểm tra `x in my_list` phải quét lần lượt tới `n` phần tử (`O(n)`), trong khi `x in my_set` tính `hash(x)` để nhảy thẳng tới ô nhớ tương ứng trong `O(1)` trung bình.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Nhận định nào sau đây **ĐÚNG** khi so sánh **Merge Sort** và **Quick Sort** chuẩn?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Quick Sort luôn đảm bảo `O(n log n)` ở mọi trường hợp kể cả tệ nhất và không cần thêm bộ nhớ phụ cho stack", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Merge Sort đảm bảo `O(n log n)` ở trường hợp tệ nhất và có tính ổn định (stable), nhưng cần `O(n)` bộ nhớ phụ", "distractor_error_type": None},
                        {"key": "C", "text": "Merge Sort sắp xếp tại chỗ với `O(1)` bộ nhớ phụ nhưng không ổn định vì bước trộn hoán đổi phần tử", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Quick Sort là thuật toán ổn định (stable) và luôn tốn `O(n²)` bộ nhớ phụ khi chia mảng bằng phần tử chốt (pivot)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Merge Sort luôn chia đều hai nửa nên trường hợp xấu nhất vẫn là `O(n log n)` và giữ nguyên thứ tự phần tử bằng nhau (stable), đổi lại cần mảng phụ `O(n)`. Quick Sort có thể suy biến về `O(n²)` khi chọn pivot xấu.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Thuật toán **Timsort** đứng sau `sorted()` và `list.sort()` trong Python có đặc điểm nổi bật nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Là biến thể Quick Sort thuần chọn pivot ngẫu nhiên, không ổn định và suy biến về `O(n²)` ở trường hợp tệ nhất", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Chỉ tối ưu cho danh sách số nguyên `int` đồng nhất và không hỗ trợ hàm trích xuất khóa `key=` khi sắp xếp", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Lai Merge Sort với Insertion Sort, ổn định (stable), tệ nhất `O(n log n)`, đạt `O(n)` khi gần có thứ tự", "distractor_error_type": None},
                        {"key": "D", "text": "Đạt độ phức tạp thời gian `O(1)` cho mọi danh sách nhờ lưu sẵn chỉ mục sắp xếp trong bảng băm (Hash Table)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Timsort tận dụng các đoạn con đã có thứ tự (runs) bằng Insertion Sort rồi trộn chúng theo kiểu Merge Sort, vừa đảm bảo tính ổn định vừa cực nhanh trên dữ liệu thực tế.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn mã dùng module `bisect` dưới đây in ra hai số nào?",
                    "code_snippet": "import bisect\na = [10, 20, 20, 30]\nprint(bisect.bisect_left(a, 20), bisect.bisect_right(a, 20))",
                    "options_json": [
                        {"key": "A", "text": "`1 3`", "distractor_error_type": None},
                        {"key": "B", "text": "`1 2`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`0 3`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`2 3`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`bisect_left` trả về vị trí chèn bên trái mọi số `20` (index `1`); `bisect_right` trả về vị trí ngay sau số `20` cuối cùng (index `3`).",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền biểu thức chia lấy nguyên vào chỗ `___` để tính chỉ số giữa `mid` trong Binary Search:",
                    "code_snippet": "while left <= right:\n    mid = ___",
                    "options_json": None,
                    "correct_answer": "(left + right) // 2 || left + (right - left) // 2",
                    "explanation_md": "Trong Python dùng phép chia lấy nguyên `// 2` (không dùng `/` vì `/` trả về `float` gây `TypeError` khi truy cập `nums[mid]`).",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Hàm Binary Search dưới đây bị **vòng lặp vô hạn (Timeout)** khi tìm phần tử không có trong mảng. Lỗi nằm ở đâu?",
                    "code_snippet": "def bsearch(nums, target):\n    left, right = 0, len(nums) - 1\n    while left <= right:\n        mid = (left + right) // 2\n        if nums[mid] == target:\n            return mid\n        elif nums[mid] < target:\n            left = mid\n        else:\n            right = mid\n    return -1",
                    "options_json": [
                        {"key": "A", "text": "Phải đổi phép chia `// 2` thành `/ 2` để `mid` không bị làm tròn xuống lặp lại", "distractor_error_type": "syntax"},
                        {"key": "B", "text": "Gán `left = mid` và `right = mid` không loại trừ `mid`; phải dùng `mid + 1` và `mid - 1`", "distractor_error_type": None},
                        {"key": "C", "text": "Khởi tạo `right = len(nums)` và đổi điều kiện thành `while left < right` để tránh bị kẹt biên", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Thiếu lệnh `break` ngay sau `return mid` nên vòng lặp không dừng được khi tìm thấy hoặc đi qua giữa", "distractor_error_type": "syntax"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Khi `left == right` và `nums[mid] != target`, gán `left = mid` hoặc `right = mid` giữ nguyên biên mãi mãi. Phải cập nhật `mid + 1` và `mid - 1`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Theo dõi kỹ thuật Two Pointers trên mảng đã sắp xếp dưới đây. Kết quả in ra là gì?",
                    "code_snippet": "nums = [1, 3, 4, 6, 8, 9]\nl, r = 0, len(nums) - 1\nsteps = 0\nwhile l < r:\n    steps += 1\n    s = nums[l] + nums[r]\n    if s == 11:\n        break\n    elif s < 11:\n        l += 1\n    else:\n        r -= 1\nprint(l, r, steps)",
                    "options_json": [
                        {"key": "A", "text": "`1 4 2`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`2 3 3`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`0 5 1`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`1 4 3`", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Bước 1: `1+9=10 < 11 -> l=1`; Bước 2: `3+9=12 > 11 -> r=4`; Bước 3: `3+8=11 == 11 -> break`. Kết quả: `l=1, r=4, steps=3`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền điều kiện kiểm tra vào chỗ `___` để hoàn thiện hàm Two-Sum chạy trong `O(n)` bằng Hash Map:",
                    "code_snippet": "seen = {}\nfor i, x in enumerate(nums):\n    need = target - x\n    if ___:\n        return [seen[need], i]\n    seen[x] = i",
                    "options_json": None,
                    "correct_answer": "need in seen",
                    "explanation_md": "Kiểm tra `need in seen` tra cứu trong bảng băm `dict` với độ phức tạp `O(1)` để xem số bù `target - x` đã xuất hiện trước đó chưa.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm Two-Sum `O(n)` dưới đây trả về sai `[0, 0]` với `nums = [3, 5], target = 6` (dùng cùng 1 phần tử hai lần). Lỗi nằm ở đâu?",
                    "code_snippet": "def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        seen[x] = i\n        need = target - x\n        if need in seen:\n            return [seen[need], i]\n    return []",
                    "options_json": [
                        {"key": "A", "text": "Dictionary `seen` không nên dùng số nguyên `3` làm khóa vì dễ xung đột chỉ số", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Phép tính `need = target - x` bị ngược dấu; phải viết `need = x - target` thì mới không tự khớp", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Gán `seen[x] = i` trước khi kiểm tra `need in seen` nên tự khớp; phải đặt sau khối `if`", "distractor_error_type": None},
                        {"key": "D", "text": "Phải sắp xếp `nums` tăng dần trước khi duyệt với Hash Map `seen`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Khi ghi `seen[3] = 0` trước, phép kiểm tra `need = 6 - 3 = 3 in seen` lập tức đúng với chính chỉ số `0`. Phải kiểm tra `if need in seen:` trước rồi mới lưu `seen[x] = i`.",
                    "primary_error_type": "logic",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 2.9: Tìm kiếm Nhị phân O(log n) — Vị trí xuất hiện đầu tiên",
                    "problem_md": """### Đề bài
Cho danh sách số nguyên `nums` **đã sắp xếp tăng dần** (có thể chứa phần tử trùng nhau) và số nguyên `target`.
Viết hàm `first_occurrence(nums: list[int], target: int) -> int` sử dụng **Tìm kiếm nhị phân (`O(log n)`)** trả về **chỉ số nhỏ nhất** `i` sao cho `nums[i] == target`.
- Nếu `target` không có trong `nums` → trả về `-1`.

### Phân tích bài toán theo tư duy 7 bước
1. **Input / Output:** `nums` đã tăng dần + `target` → chỉ số đầu tiên (`int`, hoặc `-1`).
2. **Trường hợp biên:** Mảng rỗng `[]`, toàn bộ phần tử đều bằng `target`, `target` nhỏ hơn phần tử đầu hoặc lớn hơn phần tử cuối.
3. **Thuật toán tự nhiên:** Giữ hai con trỏ `left = 0`, `right = len(nums) - 1`, `ans = -1`. Khi `nums[mid] == target`, ghi nhận `ans = mid` nhưng **vẫn thu hẹp sang trái** (`right = mid - 1`) để xem còn vị trí nhỏ hơn không.

### Ví dụ
- `first_occurrence([1, 2, 2, 2, 5], 2)` → `1`
- `first_occurrence([1, 3, 5, 7], 4)` → `-1`""",
                    "starter_code": """def first_occurrence(nums: list[int], target: int) -> int:
    # Cài đặt Binary Search tìm vị trí xuất hiện đầu tiên O(log n)
    pass
""",
                    "solution_code": """def first_occurrence(nums: list[int], target: int) -> int:
    left, right = 0, len(nums) - 1
    ans = -1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            ans = mid
            right = mid - 1
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return ans
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Khi `nums[mid] == target`, đừng `return` ngay: hãy lưu `ans = mid` rồi tiếp tục tìm nửa bên trái (`right = mid - 1`).",
                    "hint_level_2": "Khởi tạo `ans = -1`; cập nhật `left = mid + 1` khi `nums[mid] < target` và `right = mid - 1` trong trường hợp còn lại.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(first_occurrence([1, 2, 2, 2, 5], 2))", "expected_output": "1", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: có nhiều phần tử trùng nhau"},
                        {"input_data": "print(first_occurrence([1, 3, 5, 7], 4))", "expected_output": "-1", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: không tìm thấy"},
                        {"input_data": "print(first_occurrence([], 10), first_occurrence([7, 7, 7], 7))", "expected_output": "-1 0", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: mảng rỗng và toàn bộ trùng target"},
                        {"input_data": "big = list(range(100000))\nprint(first_occurrence(big, 99999), first_occurrence(big, 100000))", "expected_output": "99999 -1", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: mảng 100,000 phần tử kiểm tra O(log n)"},
                    ],
                },
                {
                    "title": "Bài tập 2.10: Tối ưu Two-Sum độ phức tạp O(n) bằng Hash Map",
                    "problem_md": """### Đề bài
Cho danh sách số nguyên `nums` và số nguyên `target`.
Viết hàm `two_sum(nums: list[int], target: int) -> list[int]` tìm cặp chỉ số `[i, j]` (`i < j`) **đầu tiên phát hiện được khi duyệt từ trái sang phải** sao cho `nums[i] + nums[j] == target`.
- Không được sử dụng cùng một phần tử hai lần (`i != j`).
- Nếu không tồn tại cặp nào thỏa mãn → trả về `[]`.
- Yêu cầu độ phức tạp thời gian **`O(n)`** bằng `dict` (Hash Map) để xử lý mượt mảng lớn.

### Phân tích bài toán theo tư duy 7 bước
1. **Cách nghĩ tự nhiên (Brute-force $O(n^2)$):** Thử mọi cặp `(i, j)` → quá chậm với mảng lớn.
2. **Tối ưu bằng cấu trúc dữ liệu:** Khi đứng ở phần tử `x`, ta chỉ cần hỏi *"số bù `need = target - x` đã xuất hiện trước đó chưa?"* → dùng `dict` `seen[giá_trị] = chỉ_số` để hỏi trong $O(1)$.
3. **Biên quan trọng:** Kiểm tra `need in seen` **TRƯỚC** khi lưu `seen[x] = i` để tránh ghép chính phần tử đó với bản thân nó (ví dụ `x = 3, target = 6`).

### Ví dụ
- `two_sum([2, 7, 11, 15], 9)` → `[0, 1]`
- `two_sum([3, 3], 6)` → `[0, 1]`
- `two_sum([1, 2, 3], 10)` → `[]`""",
                    "starter_code": """def two_sum(nums: list[int], target: int) -> list[int]:
    # Dùng dictionary lưu giá trị đã đi qua để đạt O(n)
    pass
""",
                    "solution_code": """def two_sum(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        if x not in seen:
            seen[x] = i
    return []
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Với mỗi `(i, x)`, tính phần bù `need = target - x` rồi kiểm tra `if need in seen:` trong `O(1)`.",
                    "hint_level_2": "Chỉ ghi `seen[x] = i` SAU khi kiểm tra `need in seen` để không bao giờ tự ghép `[i, i]`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(two_sum([2, 7, 11, 15], 9))", "expected_output": "[0, 1]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: cặp cơ bản"},
                        {"input_data": "print(two_sum([3, 3], 6))", "expected_output": "[0, 1]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: hai phần tử giá trị bằng nhau"},
                        {"input_data": "print(two_sum([-4, 1, 7, -3], -7), two_sum([3, 5], 6))", "expected_output": "[0, 3] []", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: số âm và không tự cộng chính mình"},
                        {"input_data": "arr = list(range(50000))\nprint(two_sum(arr, 99997))", "expected_output": "[49998, 49999]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: mảng 50,000 phần tử kiểm tra O(n)"},
                    ],
                },
                {
                    "title": "Bài tập 2.11: Gộp 2 mảng đã sắp xếp & Cài đặt Merge Sort O(n log n)",
                    "problem_md": """### Đề bài
Viết hàm `merge_sort(nums: list[int]) -> list[int]` cài đặt thuật toán **Merge Sort** (Chia để trị + gộp 2 mảng đã sắp xếp bằng 2 con trỏ) trả về danh sách mới đã sắp xếp tăng dần.
- Không làm thay đổi danh sách `nums` gốc.
- Gợi ý: viết thêm hàm phụ `merge_sorted(left, right)` gộp 2 danh sách đã sắp xếp trong `O(len(left) + len(right))`.

### Ví dụ
- `merge_sort([5, 2, 9, 1, 5, 6])` → `[1, 2, 5, 5, 6, 9]`
- `merge_sort([])` → `[]`""",
                    "starter_code": """def merge_sort(nums: list[int]) -> list[int]:
    # Chia đôi mảng, gọi đệ quy và gộp 2 mảng con đã sắp xếp
    pass
""",
                    "solution_code": """def merge_sort(nums: list[int]) -> list[int]:
    if len(nums) <= 1:
        return nums.copy()
    mid = len(nums) // 2
    left = merge_sort(nums[:mid])
    right = merge_sort(nums[mid:])
    merged: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Base Case: nếu `len(nums) <= 1`, trả về `nums.copy()`. Chia đôi tại `mid = len(nums) // 2`.",
                    "hint_level_2": "Dùng 2 chỉ số `i = j = 0` so sánh `left[i] <= right[j]` rồi nối phần dư bằng `merged.extend(left[i:])` và `merged.extend(right[j:])`.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {"input_data": "print(merge_sort([5, 2, 9, 1, 5, 6]))", "expected_output": "[1, 2, 5, 5, 6, 9]", "is_hidden": False, "order_index": 1, "description": "Mẫu 1: mảng có phần tử trùng"},
                        {"input_data": "print(merge_sort([]))", "expected_output": "[]", "is_hidden": False, "order_index": 2, "description": "Mẫu 2: mảng rỗng"},
                        {"input_data": "orig = [3, -1, 0, -5, 2]\nres = merge_sort(orig)\nprint(res, orig)", "expected_output": "[-5, -1, 0, 2, 3] [3, -1, 0, -5, 2]", "is_hidden": True, "order_index": 3, "description": "Ẩn 1: số âm và không mutate mảng gốc"},
                        {"input_data": "print(merge_sort([42]), merge_sort([9, 8, 7, 6, 5, 4, 3, 2, 1]))", "expected_output": "[42] [1, 2, 3, 4, 5, 6, 7, 8, 9]", "is_hidden": True, "order_index": 4, "description": "Ẩn 2: 1 phần tử và mảng đảo ngược hoàn toàn"},
                    ],
                },
                {
                    "title": "Bài tập 2.12: Sắp xếp Bảng xếp hạng Đa tiêu chí bằng Timsort Custom Key",
                    "problem_md": """### Đề bài
Cho danh sách thí sinh `players: list[dict]`, mỗi phần tử có dạng:
`{"name": str, "points": int, "solved": int, "penalty": int}`.
Viết hàm `rank_leaderboard(players: list[dict]) -> list[dict]` sử dụng **Timsort (`sorted(..., key=...)`)** để xếp hạng theo đúng 4 tiêu chí ưu tiên lần lượt:
1. `points` **giảm dần** (cao → thấp).
2. Nếu bằng `points` → `solved` **giảm dần** (cao → thấp).
3. Nếu bằng `solved` → `penalty` **tăng dần** (thấp → cao).
4. Nếu vẫn hòa → `name` **tăng dần A → Z** không phân biệt chữ hoa/thường (`p["name"].lower()`, nếu trùng thì theo `p["name"]`).
- Không làm thay đổi danh sách `players` gốc.

### Ví dụ
```python
players = [
    {"name": "Chi", "points": 300, "solved": 3, "penalty": 45},
    {"name": "An", "points": 300, "solved": 3, "penalty": 40},
    {"name": "Bình", "points": 300, "solved": 4, "penalty": 90},
]
# Thứ tự đúng: Bình (solved=4) -> An (penalty=40) -> Chi (penalty=45)
```""",
                    "starter_code": """def rank_leaderboard(players: list[dict]) -> list[dict]:
    # Sắp xếp đa tiêu chí bằng sorted() với tuple key
    pass
""",
                    "solution_code": """def rank_leaderboard(players: list[dict]) -> list[dict]:
    return sorted(
        players,
        key=lambda p: (-p["points"], -p["solved"], p["penalty"], p["name"].lower(), p["name"]),
    )
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Với tiêu chí số muốn giảm dần mà không dùng `reverse=True`, hãy đổi dấu thành `-p['points']` và `-p['solved']`.",
                    "hint_level_2": "Khóa tuple: `(-p['points'], -p['solved'], p['penalty'], p['name'].lower(), p['name'])`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 3,
                    "test_cases": [
                        {
                            "input_data": "p=[{'name':'Chi','points':300,'solved':3,'penalty':45},{'name':'An','points':300,'solved':3,'penalty':40},{'name':'Bình','points':300,'solved':4,'penalty':90}]\nprint([x['name'] for x in rank_leaderboard(p)])",
                            "expected_output": "['Bình', 'An', 'Chi']",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: phân hạng theo solved rồi penalty",
                        },
                        {
                            "input_data": "p=[{'name':'zoe','points':200,'solved':2,'penalty':20},{'name':'Amy','points':200,'solved':2,'penalty':20},{'name':'Bob','points':250,'solved':2,'penalty':50}]\nprint([x['name'] for x in rank_leaderboard(p)])",
                            "expected_output": "['Bob', 'Amy', 'zoe']",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: điểm cao nhất và hòa 3 tiêu chí đầu xét tên không phân biệt hoa thường",
                        },
                        {
                            "input_data": "print(rank_leaderboard([]))",
                            "expected_output": "[]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bảng xếp hạng rỗng",
                        },
                        {
                            "input_data": "orig=[{'name':'b','points':100,'solved':1,'penalty':10},{'name':'A','points':100,'solved':1,'penalty':10}]\nres=rank_leaderboard(orig)\nprint([x['name'] for x in res], [x['name'] for x in orig])",
                            "expected_output": "['A', 'b'] ['b', 'A']",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: hòa mọi chỉ số, so tên case-insensitive và không sửa list gốc",
                        },
                    ],
                },
            ],
        },
    ],
}
