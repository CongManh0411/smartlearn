"""Giai đoạn 6 (PY-G6): Machine Learning Nhập môn với scikit-learn."""

from __future__ import annotations

STAGE6_COURSE: dict = {
    "code": "PY-G6",
    "title": "Lớp 6: Machine Learning Nhập môn với scikit-learn",
    "description": (
        "Giai đoạn 6 đặt nền móng thực chiến cho kỹ sư AI/ML với thư viện scikit-learn: "
        "nắm vững Supervised Learning, Train/Test Split chống Data Leakage, Feature Engineering & Pipeline, "
        "Hồi quy (Linear Regression, Ridge, MAE/MSE/RMSE/R²), Phân loại (Logistic Regression, KNN, Decision Tree trực quan, "
        "Random Forest, xử lý dữ liệu mất cân bằng & Confusion Matrix), Overfitting/Cross-Validation, "
        "lưu/tải mô hình bằng joblib và Dự án cuối khóa Dự đoán Khách hàng Rời bỏ Dịch vụ (Customer Churn Prediction)."
    ),
    "is_published": True,
    "topics": [
        # =====================================================================
        # TOPIC G6-T1: Tổng quan ML, Train/Test Split & Tiền xử lý (Pipeline)
        # =====================================================================
        {
            "code": "G6-T1",
            "title": "Tổng quan Machine Learning, Chia Train/Test & Tiền xử lý (scikit-learn)",
            "description": (
                "Phân biệt Supervised/Unsupervised Learning, chia Train/Test có stratify và random_state, "
                "nhận diện lỗi Data Leakage, chuẩn hóa đặc trưng bằng StandardScaler/MinMaxScaler và đóng gói scikit-learn Pipeline."
            ),
            "order_index": 1,
            "prerequisites": ["PY-G5:G5-T4"],
            "lessons": [
                {
                    "title": "Bài 6.1: Bản chất Machine Learning, Train/Test Split & Hiểm họa Data Leakage",
                    "order_index": 1,
                    "estimated_minutes": 32,
                    "content_md": """# Tổng quan Machine Learning, `train_test_split` & Data Leakage

## 1. Giải thích bản chất
Trong lập trình truyền thống, lập trình viên tự viết **luật (`if/else`)** + đưa **dữ liệu** vào để máy tính ra **kết quả**. Ngược lại, trong **Machine Learning (Học máy)**, ta cung cấp **dữ liệu (`X`)** và (ở học có giám sát) **đáp án mẫu (`y`)** để thuật toán tự học ra **quy luật (mô hình)** có khả năng dự đoán tốt trên **dữ liệu mới chưa từng thấy (generalization)**.

### Phân loại hai nhánh nền tảng của Học máy
| Nhánh học máy | Đầu vào | Mục tiêu cốt lõi | Ví dụ bài toán điển hình |
|---|---|---|---|
| **Supervised Learning** (Học có giám sát) | Ma trận đặc trưng `X` (2D: `n_samples × n_features`) + nhãn mục tiêu `y` (1D: `n_samples,`) | Học hàm ánh xạ `f(X) ≈ y` | **Hồi quy** (dự đoán giá nhà, doanh thu) và **Phân loại** (lọc email spam, chẩn đoán bệnh) |
| **Unsupervised Learning** (Học không giám sát) | Chỉ có ma trận đặc trưng `X` (không có nhãn `y`) | Khám phá cấu trúc ẩn trong dữ liệu | Phân cụm khách hàng (K-Means), giảm chiều dữ liệu (PCA), phát hiện bất thường |

### Tại sao bắt buộc phải chia Train / Test?
Nếu bạn huấn luyện mô hình trên toàn bộ dữ liệu rồi chấm điểm trên **chính tập dữ liệu đó**, một mô hình "học vẹt" sẽ đạt 100% điểm nhưng thất bại thảm hại khi gặp khách hàng mới ngoài thực tế!
- **Tập Train (`X_train, y_train`)**: dùng để mô hình học tham số (ví dụ trọng số, ngưỡng chia) và tính thống kê tiền xử lý (`mean`, `std`, `min`, `max`).
- **Tập Test (`X_test, y_test`)**: được **khóa kín** giống như "đề thi thật", chỉ dùng **một lần cuối cùng** để đo năng lực tổng quát hóa khách quan.
- **`random_state`**: hạt giống ngẫu nhiên cố định (ví dụ `42`) giúp đồng đội chạy lại code ra **đúng cùng một phép chia**, đảm bảo tính tái lập (reproducibility).
- **`stratify=y`** (cực kỳ quan trọng trong phân loại): giữ nguyên tỷ lệ các lớp giữa tập Train và Test — đặc biệt sống còn khi dữ liệu mất cân bằng (ví dụ chỉ 5% giao dịch gian lận).

### Hiểm họa số 1 của người mới: Rò rỉ dữ liệu (Data Leakage)
**Data Leakage** xảy ra khi thông tin từ tập Test vô tình "lọt" vào quá trình huấn luyện hoặc tiền xử lý:
- **Sai (Leakage):** Gọi `scaler.fit_transform(X)` trên **toàn bộ `X`** rồi mới gọi `train_test_split(...)`. Lúc này `mean` và `std` của tập Train đã "nhìn trộm" phân phối của tập Test!
- **Đúng (Sạch):** **Chia `train_test_split` TRƯỚC**, sau đó chỉ gọi `scaler.fit_transform(X_train)` trên tập Train và gọi `scaler.transform(X_test)` (KHÔNG gọi `fit` lại!) trên tập Test.

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.model_selection import train_test_split

# 20 mẫu, mỗi mẫu có 2 đặc trưng: [số giờ học, điểm chuyên cần]
rng = np.random.default_rng(42)
X = np.column_stack([
    rng.uniform(1.0, 10.0, size=20),
    rng.uniform(50.0, 100.0, size=20),
])
# Nhãn mất cân bằng: 16 mẫu lớp 0 (80%) và 4 mẫu lớp 1 (20%)
y = np.array([0] * 16 + [1] * 4)

# Chia 75% Train / 25% Test, giữ nguyên tỷ lệ lớp bằng stratify=y
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y,
)

print("Train shape:", X_train.shape, "| Test shape:", X_test.shape)
print(f"Tỷ lệ lớp 1 toàn tập: {float(np.mean(y == 1)):.2f}")
print(f"Tỷ lệ lớp 1 Train   : {float(np.mean(y_train == 1)):.2f}")
print(f"Tỷ lệ lớp 1 Test    : {float(np.mean(y_test == 1)):.2f}")
```

**Output dự kiến:**
```text
Train shape: (15, 2) | Test shape: (5, 2)
Tỷ lệ lớp 1 toàn tập: 0.20
Tỷ lệ lớp 1 Train   : 0.20
Tỷ lệ lớp 1 Test    : 0.20
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Truyền mảng 1D cho `X`:** scikit-learn luôn yêu cầu `X` là mảng **2D** có shape `(n_samples, n_features)`. Nếu chỉ có 1 đặc trưng (ví dụ `x = np.array([1, 2, 3])`), phải reshape thành `x.reshape(-1, 1)` để tránh `ValueError: Expected 2D array, got 1D array instead`.
- **Dùng `stratify=y` cho bài toán Hồi quy:** `stratify` chỉ dùng cho nhãn rời rạc (phân loại) và yêu cầu mỗi lớp có ít nhất 2 mẫu; với `y` liên tục sẽ văng `ValueError`.
- **Trộn ngẫu nhiên dữ liệu chuỗi thời gian (Time Series):** Với dữ liệu theo thời gian (giá cổ phiếu, doanh số theo ngày), **KHÔNG** xáo trộn ngẫu nhiên vì sẽ dùng tương lai để dự đoán quá khứ — hãy chia theo mốc thời gian (`shuffle=False`).
""",
                },
                {
                    "title": "Bài 6.2: Chuẩn hóa Đặc trưng (StandardScaler, MinMaxScaler) & scikit-learn Pipeline",
                    "order_index": 2,
                    "estimated_minutes": 32,
                    "content_md": """# Chuẩn hóa Đặc trưng & Đóng gói Quy trình với `Pipeline`

## 1. Giải thích bản chất
Trong thực tế, các cột đặc trưng có đơn vị đo chênh lệch hàng nghìn lần: cột `tuổi` nằm trong `[18, 65]` trong khi cột `thu_nhập` nằm trong `[10_000_000, 150_000_000]`.
- Các thuật toán nhạy cảm với khoảng cách hoặc độ lớn trọng số như **KNN**, **Logistic Regression**, **Ridge/Lasso**, **SVM**, **Mạng Nơ-ron** sẽ bị cột có biên độ lớn "át vía" hoàn toàn nếu không chuẩn hóa!
- Ngược lại, các thuật toán dựa trên ngưỡng rẽ nhánh như **Decision Tree** (và Random Forest) nhìn chung không bị ảnh hưởng bởi phép co giãn đơn điệu trên từng cột.

### So sánh hai bộ chuẩn hóa phổ biến nhất
| Bộ biến đổi (`Transformer`) | Công thức biến đổi | Miền giá trị sau chuẩn hóa trên Train | Khi nào ưu tiên dùng? |
|---|---|---|---|
| **`StandardScaler`** | $z = \\frac{x - \\mu}{\\sigma}$ (Z-score) | Trung bình `0`, độ lệch chuẩn `1` (không bị chặn cứng biên) | Mặc định hàng đầu cho Linear/Ridge, Logistic Regression, SVM, PCA; chịu outlier tốt hơn MinMax |
| **`MinMaxScaler`** | $x' = \\frac{x - x_{\\min}}{x_{\\max} - x_{\\min}}$ | Nằm trong đoạn `[0, 1]` (hoặc `feature_range`) | Khi cần biên `[0, 1]` rõ ràng (ví dụ ảnh, mạng nơ-ron) và dữ liệu ít ngoại lai cực đoan |

> **Chú ý quan trọng với `MinMaxScaler`:** Trên tập **Test**, nếu xuất hiện giá trị lớn hơn `max` của tập Train hoặc nhỏ hơn `min` của tập Train, kết quả sau `transform(X_test)` có thể **vượt ra ngoài `[0, 1]`** (ví dụ `1.2` hoặc `-0.3`). Đây là hành vi hoàn toàn đúng để tránh Data Leakage!

### Kiến trúc thống nhất của scikit-learn: `Estimator`, `Transformer` và `Pipeline`
Mọi thành phần trong scikit-learn tuân theo 3 phương thức nhất quán:
1. `.fit(X, y)`: học tham số từ dữ liệu huấn luyện (ví dụ `mean_`, `scale_` ở Scaler; `coef_` ở LinearRegression).
2. `.transform(X)` (với Transformer) hoặc `.predict(X)` (với Predictor): áp dụng tham số đã học lên dữ liệu mới.
3. `.fit_transform(X)`: viết gọn cho `fit` rồi `transform` **CHỈ dùng trên tập Train**.

**`sklearn.pipeline.Pipeline`** nối chuỗi các bước tiền xử lý (Transformer) và mô hình cuối cùng (Estimator) thành **một đối tượng duy nhất**:
- Khi gọi `pipe.fit(X_train, y_train)`: mọi Transformer tự động gọi `fit_transform` tuần tự chỉ trên `X_train`, rồi truyền đầu ra sạch cho mô hình cuối cùng `.fit(...)`.
- Khi gọi `pipe.predict(X_test)`: mọi Transformer tự động chỉ gọi `.transform(X_test)` (tuyệt đối không `fit` lại!), sau đó đưa vào mô hình dự đoán.
- Kết quả: **code ngắn gọn, dễ triển khai production, và loại bỏ 100% nguy cơ Data Leakage** (đặc biệt khi kết hợp với Cross-Validation ở G6-T4)!

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler

# 2 đặc trưng khác hẳn thang đo: [diện tích m2 (30..120), khoảng cách km (1..15)]
X = np.array([
    [40.0, 10.0], [50.0, 8.0], [60.0, 6.0], [70.0, 5.0],
    [80.0, 4.0],  [90.0, 3.0], [100.0, 2.0], [110.0, 1.0],
])
# Giá nhà (tỷ VNĐ) = 0.05 * diện_tích - 0.1 * khoảng_cách + 1.0
y = 0.05 * X[:, 0] - 0.1 * X[:, 1] + 1.0

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# 1) So sánh chuẩn hóa thủ công sạch (chỉ fit trên X_train)
mm = MinMaxScaler()
X_train_mm = mm.fit_transform(X_train)
X_test_mm = mm.transform(X_test)
print("MinMax trên Train min/max:", round(float(X_train_mm.min()), 2), round(float(X_train_mm.max()), 2))

# 2) Đóng gói toàn bộ quy trình bằng Pipeline
pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("regressor", LinearRegression()),
])
pipe.fit(X_train, y_train)
preds = pipe.predict(X_test)
print("Giá thực tế Test:", [round(float(v), 2) for v in y_test])
print("Giá dự đoán Test:", [round(float(v), 2) for v in preds])
```

**Output dự kiến:**
```text
MinMax trên Train min/max: 0.0 1.0
Giá thực tế Test: [2.7, 5.2]
Giá dự đoán Test: [2.7, 5.2]
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Gọi `scaler.fit_transform(X_test)` thay vì `scaler.transform(X_test)`:** Đây là lỗi rất phổ biến khiến tập Test bị chuẩn hóa theo hệ tọa độ hoàn toàn khác với tập Train, làm sai lệch toàn bộ dự đoán (đặc biệt nếu `X_test` chỉ có 1 mẫu, `std = 0` khiến mọi giá trị biến thành `0`!).
- **Mã hóa biến phân loại (Categorical Encoding):** Các cột chữ như `city = ["Hà Nội", "TP.HCM", "Đà Nẵng"]` không thể gán số tùy tiện `0, 1, 2` cho mô hình tuyến tính vì máy sẽ hiểu nhầm "Đà Nẵng > TP.HCM > Hà Nội". Thay vào đó hãy dùng **One-Hot Encoding** (`OneHotEncoder(sparse_output=False, handle_unknown="ignore")`) trong `ColumnTransformer` + `Pipeline`.
- **Thứ tự bước trong `Pipeline`:** Tất cả các bước trước bước cuối đều phải có cả `.fit()` và `.transform()`; chỉ bước cuối cùng mới là mô hình dự đoán (`.fit()` và `.predict()`).
""",
                },
            ],
            "questions": [
                # --- 6 THEORY QUESTIONS (4 concept_mcq + 2 code_tracing) ---
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Bài toán nào sau đây thuộc nhánh **Học có giám sát (Supervised Learning)**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Phân cụm khách hàng chưa gắn nhãn thành 4 nhóm hành vi mua sắm", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Dự đoán giá bán căn hộ dựa trên diện tích, số phòng và lịch sử giá đã bán", "distractor_error_type": None},
                        {"key": "C", "text": "Giảm số chiều dữ liệu ảnh từ 784 xuống 2 chiều bằng PCA để vẽ biểu đồ", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Tìm các sản phẩm thường được mua cùng nhau mà không có cột nhãn mục tiêu", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Dự đoán giá bán căn hộ có nhãn mục tiêu `y` (lịch sử giá đã bán) nên thuộc Supervised Learning (cụ thể là bài toán Hồi quy).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Tham số `stratify=y` trong `train_test_split(X, y, test_size=0.2, stratify=y)` có tác dụng gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Chuẩn hóa tự động các cột đặc trưng `X` về trung bình 0 và độ lệch chuẩn 1", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Sắp xếp dữ liệu tăng dần theo giá trị của nhãn `y` trước khi chia", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Giữ nguyên tỷ lệ phân bố các lớp của `y` giống nhau giữa tập Train và tập Test", "distractor_error_type": None},
                        {"key": "D", "text": "Loại bỏ các dòng dữ liệu trùng lặp và giá trị `NaN` trước khi chia tập", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`stratify=y` thực hiện lấy mẫu phân tầng, đảm bảo tỷ lệ từng lớp trong `y_train` và `y_test` khớp với toàn bộ tập dữ liệu gốc.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Hành động nào sau đây gây ra lỗi **Data Leakage (rò rỉ dữ liệu)** nghiêm trọng trong quy trình Machine Learning?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Gọi `StandardScaler().fit_transform(X)` trên toàn bộ tập dữ liệu trước khi gọi `train_test_split`", "distractor_error_type": None},
                        {"key": "B", "text": "Chia `train_test_split` trước, sau đó dùng `Pipeline([('scaler', StandardScaler()), ('clf', ...)])`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Cố định `random_state=42` trong `train_test_split` để tái lập kết quả", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Chỉ gọi `scaler.fit(X_train)` rồi dùng `scaler.transform(X_test)` trên tập kiểm thử", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Fit scaler trên toàn bộ `X` trước khi chia làm giá trị `mean` và `std` dùng cho tập Train bị nhiễm thông tin phân phối của tập Test (Data Leakage).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi sử dụng `MinMaxScaler(feature_range=(0, 1))` fit trên `X_train` có miền `[10, 50]`, nếu tập `X_test` chứa một mẫu có giá trị `60`, giá trị sau `scaler.transform(X_test)` sẽ là bao nhiêu?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Tự động bị cắt về biên trên `1.0` của `feature_range` khi vượt ngưỡng `max`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Báo lỗi `ValueError` vì dữ liệu kiểm thử vượt ngoài miền `[10, 50]` khi `fit`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`0.0` vì `MinMaxScaler` coi mẫu ngoài biên là nhiễu và tự gán về mức tối thiểu", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`1.25` (vượt quá `1.0` vì scaler dùng `min=10, max=50` học từ `X_train`)", "distractor_error_type": None},
                    ],
                    "correct_answer": "D",
                    "explanation_md": "Theo công thức `(60 - 10) / (50 - 10) = 50 / 40 = 1.25`. Mặc định `clip=False`, nên giá trị ngoài biên Train sẽ vượt khỏi `[0, 1]`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Cho đoạn code dùng `StandardScaler` dưới đây. Kết quả in ra là gì?",
                    "code_snippet": "import numpy as np\nfrom sklearn.preprocessing import StandardScaler\n\nX_train = np.array([[10.0], [20.0], [30.0]])\nX_test = np.array([[20.0]])\nscaler = StandardScaler().fit(X_train)\nprint(round(float(scaler.transform(X_test)[0, 0]), 2))",
                    "options_json": [
                        {"key": "A", "text": "`0.0`", "distractor_error_type": None},
                        {"key": "B", "text": "`1.0`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`20.0`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`-1.0`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trung bình của `X_train` là `20.0`. Vì `X_test` đúng bằng `20.0`, Z-score là `(20.0 - 20.0) / std = 0.0`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi gọi `pipe.predict(X_test)` trên đối tượng `Pipeline` sau đây, những phương thức nào được scikit-learn gọi bên trong?",
                    "code_snippet": "pipe = Pipeline([\n    ('scaler', StandardScaler()),\n    ('model', LinearRegression()),\n])\npipe.fit(X_train, y_train)\npreds = pipe.predict(X_test)",
                    "options_json": [
                        {"key": "A", "text": "`scaler.fit_transform(X_test)` rồi `model.predict(...)`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`scaler.transform(X_test)` rồi `model.predict(...)`", "distractor_error_type": None},
                        {"key": "C", "text": "`scaler.fit(X_test)` rồi `model.fit_predict(...)`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Bỏ qua `scaler` và gọi thẳng `model.predict(X_test)`", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Khi gọi `pipe.predict(X_test)`, mọi bước trung gian chỉ gọi `.transform(...)` (không `fit` lại), còn bước cuối gọi `.predict(...)`.",
                    "primary_error_type": "code_tracing",
                },
                # --- 6 CODE QUESTIONS (2 code_tracing + 2 find_bug + 2 fill_in_code) ---
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Với `X` có `shape = (100, 4)` và `y` có `shape = (100,)`, đoạn code sau in ra gì?",
                    "code_snippet": "X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)\nprint(X_tr.shape, X_te.shape)",
                    "options_json": [
                        {"key": "A", "text": "`(20, 4) (80, 4)`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`(80, 4) (20, 4)`", "distractor_error_type": None},
                        {"key": "C", "text": "`(80,) (20,)`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`(100, 3) (100, 1)`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`test_size=0.2` chia theo số hàng (mẫu): 80 mẫu vào Train `(80, 4)` và 20 mẫu vào Test `(20, 4)`, giữ nguyên 4 cột đặc trưng.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn code dưới đây dùng `MinMaxScaler` chuẩn hóa cột dữ liệu `[0, 50, 100]`. Giá trị in ra là bao nhiêu?",
                    "code_snippet": "from sklearn.preprocessing import MinMaxScaler\nimport numpy as np\n\nmm = MinMaxScaler().fit(np.array([[0.0], [50.0], [100.0]]))\nprint(round(float(mm.transform(np.array([[25.0]]))[0, 0]), 2))",
                    "options_json": [
                        {"key": "A", "text": "`0.5`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`25.0`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`0.25`", "distractor_error_type": None},
                        {"key": "D", "text": "`-0.5`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Công thức Min-Max: `(25.0 - 0.0) / (100.0 - 0.0) = 0.25`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn tiền xử lý dưới đây mắc lỗi nghiêm trọng trên tập Test. Cần sửa dòng nào?",
                    "code_snippet": "scaler = StandardScaler()\nX_train_s = scaler.fit_transform(X_train)\nX_test_s = scaler.fit_transform(X_test)",
                    "options_json": [
                        {"key": "A", "text": "Đổi dòng 3 thành `X_test_s = scaler.transform(X_test)` để giữ mean/std của `X_train`", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi dòng 2 thành `X_train_s = scaler.transform(X_train)` để tránh khớp quá sát phân phối tập huấn luyện", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Gộp `X_train` và `X_test` trước rồi gọi `fit_transform` một lần để hai tập dùng chung bộ mean/std", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Đổi dòng 3 thành `X_test_s = scaler.fit(X_test)` để gán lại đối tượng đã khớp", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Không bao giờ gọi `fit_transform` trên `X_test`. Phải dùng `scaler.transform(X_test)` để áp dụng thống kê đã fit trên `X_train`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn code dưới đây văng `ValueError: Expected 2D array, got 1D array instead` khi gọi `scaler.fit(X)`. Cách sửa chuẩn là gì?",
                    "code_snippet": "import numpy as np\nfrom sklearn.preprocessing import StandardScaler\n\nX = np.array([10.0, 20.0, 30.0, 40.0])\nscaler = StandardScaler().fit(X)",
                    "options_json": [
                        {"key": "A", "text": "Chuyển `X` sang Python `list` trước khi truyền vào `fit` vì `fit` tự suy luận thành mảng 2D", "distractor_error_type": "application"},
                        {"key": "B", "text": "Reshape `X` thành mảng 2D dạng cột: `X = X.reshape(-1, 1)`", "distractor_error_type": None},
                        {"key": "C", "text": "Reshape `X` thành mảng 2D dạng hàng: `X = X.reshape(1, -1)` để giữ 4 giá trị trên một mẫu", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Đổi `StandardScaler` sang `MinMaxScaler` vì chuẩn hóa Min-Max chỉ cần vector 1D để tìm min/max", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "4 mẫu với 1 đặc trưng phải có shape `(4, 1)`, tức `X.reshape(-1, 1)`. Nếu dùng `(1, -1)` máy sẽ hiểu nhầm là 1 mẫu có 4 đặc trưng!",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên tham số chuẩn của `train_test_split` vào chỗ `___` để cố định hạt giống ngẫu nhiên (tái lập kết quả chia tập):",
                    "code_snippet": "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, ___=42)",
                    "options_json": None,
                    "correct_answer": "random_state",
                    "explanation_md": "Tham số `random_state` cố định bộ sinh số ngẫu nhiên để mỗi lần chạy ra đúng cùng một phép chia.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền tên lớp của `sklearn.pipeline` vào chỗ `___` để đóng gói chuỗi bước `StandardScaler` và `LinearRegression` thành một bộ ước lượng sạch:",
                    "code_snippet": "from sklearn.pipeline import ___\n\npipe = ___([\n    ('scaler', StandardScaler()),\n    ('model', LinearRegression()),\n])",
                    "options_json": None,
                    "correct_answer": "Pipeline",
                    "explanation_md": "`sklearn.pipeline.Pipeline` nhận danh sách các cặp `(tên_bước, bộ_biến_đổi_hoặc_mô_hình)` và tự động chống Data Leakage.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 6.1: Chia Train/Test phân tầng (Stratified Split) với scikit-learn",
                    "problem_md": """### Đề bài
Viết hàm `split_dataset_summary(X, y, test_size=0.25, random_state=42) -> dict` sử dụng `numpy` và `sklearn.model_selection.train_test_split`:
1. Chuyển `X` sang mảng NumPy `float` và `y` sang mảng NumPy `int`.
2. Chia dữ liệu bằng `train_test_split(X_arr, y_arr, test_size=test_size, random_state=random_state, stratify=y_arr)`.
3. Trả về dictionary gồm đúng 4 khóa:
   - `"n_train"`: số mẫu tập huấn luyện (`int`).
   - `"n_test"`: số mẫu tập kiểm thử (`int`).
   - `"train_pos_rate"`: tỷ lệ nhãn `1` trong `y_train`, ép kiểu `float` và làm tròn 4 chữ số thập phân.
   - `"test_pos_rate"`: tỷ lệ nhãn `1` trong `y_test`, ép kiểu `float` và làm tròn 4 chữ số thập phân.""",
                    "starter_code": """import numpy as np
from sklearn.model_selection import train_test_split

def split_dataset_summary(X, y, test_size=0.25, random_state=42) -> dict:
    # Chia tập Train/Test có stratify=y và trả về thống kê số lượng & tỷ lệ lớp 1
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.model_selection import train_test_split

def split_dataset_summary(X, y, test_size=0.25, random_state=42) -> dict:
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    X_train, X_test, y_train, y_test = train_test_split(
        X_arr,
        y_arr,
        test_size=test_size,
        random_state=random_state,
        stratify=y_arr,
    )
    return {
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "train_pos_rate": round(float(np.mean(y_train == 1)), 4),
        "test_pos_rate": round(float(np.mean(y_test == 1)), 4),
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Truyền đầy đủ `test_size=test_size`, `random_state=random_state`, và `stratify=y_arr` vào `train_test_split`.",
                    "hint_level_2": "Tỷ lệ nhãn `1` có thể tính bằng `float(np.mean(y_train == 1))` rồi gọi `round(..., 4)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "X = [[i, i * 2] for i in range(16)]\ny = [0]*8 + [1]*8\nprint(split_dataset_summary(X, y, 0.25, 42))",
                            "expected_output": "{'n_train': 12, 'n_test': 4, 'train_pos_rate': 0.5, 'test_pos_rate': 0.5}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: dữ liệu cân bằng 50/50 với test_size=0.25",
                        },
                        {
                            "input_data": "X = [[i] for i in range(20)]\ny = [0]*15 + [1]*5\nprint(split_dataset_summary(X, y, 0.2, 42))",
                            "expected_output": "{'n_train': 16, 'n_test': 4, 'train_pos_rate': 0.25, 'test_pos_rate': 0.25}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: dữ liệu mất cân bằng 25% lớp 1",
                        },
                        {
                            "input_data": "X = [[i, i+1, i+2] for i in range(12)]\ny = [0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 1]\nprint(split_dataset_summary(X, y, 0.5, 7))",
                            "expected_output": "{'n_train': 6, 'n_test': 6, 'train_pos_rate': 0.3333, 'test_pos_rate': 0.5}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: tỷ lệ lớp lẻ với test_size=0.5",
                        },
                        {
                            "input_data": "X = [[i] for i in range(10)]\ny = [1, 1, 0, 0, 1, 0, 1, 0, 1, 0]\nprint(split_dataset_summary(X, y, 0.4, 0))",
                            "expected_output": "{'n_train': 6, 'n_test': 4, 'train_pos_rate': 0.5, 'test_pos_rate': 0.5}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: kiểm tra random_state=0 và test_size=0.4",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.2: Chuẩn hóa Z-Score chống Data Leakage với StandardScaler",
                    "problem_md": """### Đề bài
Viết hàm `leak_free_standard_scale(X_train, X_test) -> dict` dùng `StandardScaler` theo đúng nguyên tắc chống Data Leakage:
1. Chỉ gọi `fit_transform` trên `X_train`.
2. Chỉ gọi `transform` (tuyệt đối không `fit` lại) trên `X_test`.
3. Trả về dictionary gồm 3 khóa (mọi số thực ép về `float` thuần Python và làm tròn 4 chữ số thập phân):
   - `"train_scaled"`: danh sách 2D các giá trị đã chuẩn hóa của `X_train`.
   - `"test_scaled"`: danh sách 2D các giá trị đã chuẩn hóa của `X_test`.
   - `"train_mean"`: danh sách 1D trung bình từng cột học được từ `scaler.mean_`.""",
                    "starter_code": """import numpy as np
from sklearn.preprocessing import StandardScaler

def leak_free_standard_scale(X_train, X_test) -> dict:
    # Fit StandardScaler CHỈ trên X_train rồi transform X_test
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.preprocessing import StandardScaler

def leak_free_standard_scale(X_train, X_test) -> dict:
    scaler = StandardScaler()
    X_tr = scaler.fit_transform(np.asarray(X_train, dtype=float))
    X_te = scaler.transform(np.asarray(X_test, dtype=float))
    return {
        "train_scaled": [[round(float(v), 4) for v in row] for row in X_tr],
        "test_scaled": [[round(float(v), 4) for v in row] for row in X_te],
        "train_mean": [round(float(m), 4) for m in scaler.mean_],
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Khởi tạo `scaler = StandardScaler()`, gọi `scaler.fit_transform(X_train)` rồi `scaler.transform(X_test)`.",
                    "hint_level_2": "Dùng `[[round(float(v), 4) for v in row] for row in arr]` để chuyển mảng NumPy về `list[list[float]]` chuẩn.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "print(leak_free_standard_scale([[10, 100], [20, 200], [30, 300]], [[20, 250]]))",
                            "expected_output": "{'train_scaled': [[-1.2247, -1.2247], [0.0, 0.0], [1.2247, 1.2247]], 'test_scaled': [[0.0, 0.6124]], 'train_mean': [20.0, 200.0]}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: 2 đặc trưng khác thang đo 10x",
                        },
                        {
                            "input_data": "print(leak_free_standard_scale([[0], [2], [4]], [[6], [-2]]))",
                            "expected_output": "{'train_scaled': [[-1.2247], [0.0], [1.2247]], 'test_scaled': [[2.4495], [-2.4495]], 'train_mean': [2.0]}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: tập Test có giá trị nằm ngoài miền Train",
                        },
                        {
                            "input_data": "print(leak_free_standard_scale([[1, 5], [3, 5]], [[2, 10]]))",
                            "expected_output": "{'train_scaled': [[-1.0, 0.0], [1.0, 0.0]], 'test_scaled': [[0.0, 5.0]], 'train_mean': [2.0, 5.0]}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: cột đặc trưng hằng số trên Train (std=0)",
                        },
                        {
                            "input_data": "print(leak_free_standard_scale([[2, 10], [4, 20], [6, 30], [8, 40]], [[5, 25], [10, 50]]))",
                            "expected_output": "{'train_scaled': [[-1.3416, -1.3416], [-0.4472, -0.4472], [0.4472, 0.4472], [1.3416, 1.3416]], 'test_scaled': [[0.0, 0.0], [2.2361, 2.2361]], 'train_mean': [5.0, 25.0]}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 4 mẫu train và 2 mẫu test",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.3: Chuẩn hóa MinMaxScaler & Phát hiện Giá trị Vượt biên trên Test",
                    "problem_md": """### Đề bài
Khi dùng `MinMaxScaler` fit trên `X_train`, dữ liệu mới trong `X_test` có thể nằm ngoài đoạn `[0.0, 1.0]`.
Viết hàm `minmax_scale_and_clip(X_train, X_test) -> dict`:
1. Fit `MinMaxScaler(feature_range=(0.0, 1.0))` CHỈ trên `X_train`, sau đó `transform` tập `X_test` thành `X_te_scaled`.
2. Đếm số phần tử trong `X_te_scaled` bị vượt ra ngoài đoạn `[0.0, 1.0]` (`< 0.0` hoặc `> 1.0`).
3. Tạo phiên bản cắt biên an toàn `X_te_clipped = np.clip(X_te_scaled, 0.0, 1.0)`.
4. Trả về dictionary gồm 3 khóa (làm tròn 4 chữ số thập phân, ép kiểu `float`/`int` thuần Python):
   - `"test_scaled"`: danh sách 2D của `X_te_scaled`.
   - `"out_of_range_count"`: số phần tử ngoài `[0.0, 1.0]` (`int`).
   - `"test_clipped"`: danh sách 2D của `X_te_clipped`.""",
                    "starter_code": """import numpy as np
from sklearn.preprocessing import MinMaxScaler

def minmax_scale_and_clip(X_train, X_test) -> dict:
    # Fit MinMaxScaler trên X_train, transform X_test, đếm phần tử ngoài [0, 1] và clip
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.preprocessing import MinMaxScaler

def minmax_scale_and_clip(X_train, X_test) -> dict:
    scaler = MinMaxScaler(feature_range=(0.0, 1.0))
    scaler.fit(np.asarray(X_train, dtype=float))
    X_te_scaled = scaler.transform(np.asarray(X_test, dtype=float))
    out_of_range = int(np.sum((X_te_scaled < 0.0) | (X_te_scaled > 1.0)))
    X_te_clipped = np.clip(X_te_scaled, 0.0, 1.0)
    return {
        "test_scaled": [[round(float(v), 4) for v in row] for row in X_te_scaled],
        "out_of_range_count": out_of_range,
        "test_clipped": [[round(float(v), 4) for v in row] for row in X_te_clipped],
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Gọi `scaler.fit(X_train)` rồi `X_te_scaled = scaler.transform(X_test)`.",
                    "hint_level_2": "Dùng `int(np.sum((X_te_scaled < 0.0) | (X_te_scaled > 1.0)))` và `np.clip(X_te_scaled, 0.0, 1.0)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "print(minmax_scale_and_clip([[0, 10], [10, 20]], [[5, 15], [12, 5]]))",
                            "expected_output": "{'test_scaled': [[0.5, 0.5], [1.2, -0.5]], 'out_of_range_count': 2, 'test_clipped': [[0.5, 0.5], [1.0, 0.0]]}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: có cả giá trị > 1.0 và < 0.0 trên Test",
                        },
                        {
                            "input_data": "print(minmax_scale_and_clip([[100], [200], [300]], [[150], [250]]))",
                            "expected_output": "{'test_scaled': [[0.25], [0.75]], 'out_of_range_count': 0, 'test_clipped': [[0.25], [0.75]]}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: mọi giá trị Test đều nằm gọn trong [0, 1]",
                        },
                        {
                            "input_data": "print(minmax_scale_and_clip([[1, 2], [5, 10]], [[-1, 14], [3, 6]]))",
                            "expected_output": "{'test_scaled': [[-0.5, 1.5], [0.5, 0.5]], 'out_of_range_count': 2, 'test_clipped': [[0.0, 1.0], [0.5, 0.5]]}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: kiểm tra giá trị âm và vượt 1.0 trên 2 cột",
                        },
                        {
                            "input_data": "print(minmax_scale_and_clip([[20, 0], [40, 100]], [[20, 100], [60, -50]]))",
                            "expected_output": "{'test_scaled': [[0.0, 1.0], [2.0, -0.5]], 'out_of_range_count': 2, 'test_clipped': [[0.0, 1.0], [1.0, 0.0]]}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: biên đúng bằng 0.0 và 1.0 KHÔNG tính là vượt biên",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.4: Đóng gói Quy trình Chuẩn hóa + Hồi quy bằng scikit-learn Pipeline",
                    "problem_md": """### Đề bài
Viết hàm `build_preprocess_predict_pipeline(X_train, y_train, X_test) -> list[float]` sử dụng `sklearn.pipeline.Pipeline`:
1. Tạo `Pipeline` gồm 2 bước tuần tự:
   - `("scaler", StandardScaler())`
   - `("model", LinearRegression())`
2. Huấn luyện `Pipeline` trên `(X_train, y_train)`.
3. Dự đoán trên `X_test` và trả về danh sách các số thực `float` đã làm tròn 4 chữ số thập phân.""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def build_preprocess_predict_pipeline(X_train, y_train, X_test) -> list[float]:
    # Xây dựng Pipeline(StandardScaler -> LinearRegression), fit và predict trên X_test
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def build_preprocess_predict_pipeline(X_train, y_train, X_test) -> list[float]:
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LinearRegression()),
    ])
    pipe.fit(np.asarray(X_train, dtype=float), np.asarray(y_train, dtype=float))
    preds = pipe.predict(np.asarray(X_test, dtype=float))
    return [round(float(v), 4) for v in preds]
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Khởi tạo `pipe = Pipeline([('scaler', StandardScaler()), ('model', LinearRegression())])`.",
                    "hint_level_2": "Gọi `pipe.fit(X_train, y_train)` rồi `preds = pipe.predict(X_test)` và trả về `[round(float(v), 4) for v in preds]`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "print(build_preprocess_predict_pipeline([[1, 10], [2, 20], [3, 30], [4, 40]], [3, 5, 7, 9], [[5, 50], [6, 60]]))",
                            "expected_output": "[11.0, 13.0]",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: quan hệ tuyến tính 2 đặc trưng",
                        },
                        {
                            "input_data": "print(build_preprocess_predict_pipeline([[1, 0], [0, 1], [2, 1], [1, 2]], [3, 4, 7, 8], [[3, 2], [0, 0]]))",
                            "expected_output": "[11.0, 1.5]",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: hệ số chặn khác 0",
                        },
                        {
                            "input_data": "print(build_preprocess_predict_pipeline([[10], [20], [30], [40]], [25, 45, 65, 85], [[50], [15]]))",
                            "expected_output": "[105.0, 35.0]",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: hồi quy 1 đặc trưng",
                        },
                        {
                            "input_data": "print(build_preprocess_predict_pipeline([[1, 2], [2, 1], [3, 4], [4, 3]], [10, 8, 22, 20], [[5, 5], [2, 3]]))",
                            "expected_output": "[30.0, 16.0]",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: ngoại suy và nội suy đa biến",
                        },
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G6-T2: Hồi quy (Linear Regression, Ridge & MSE/MAE/RMSE/R²)
        # =====================================================================
        {
            "code": "G6-T2",
            "title": "Bài toán Hồi quy (Regression): Linear Regression, Ridge & Đánh giá MSE/MAE/R²",
            "description": (
                "Nắm vững phương trình Hồi quy tuyến tính (coef_, intercept_), trực giác tối thiểu hóa OLS, "
                "các thước đo đánh giá MAE/MSE/RMSE/R² và điều chuẩn L2 với Ridge Regression để ổn định trọng số."
            ),
            "order_index": 2,
            "prerequisites": ["G6-T1"],
            "lessons": [
                {
                    "title": "Bài 6.3: Linear Regression, Hệ số coef_/intercept_ & Trực giác OLS",
                    "order_index": 1,
                    "estimated_minutes": 32,
                    "content_md": """# Hồi quy Tuyến tính (`LinearRegression`) & Trực giác OLS

## 1. Giải thích bản chất
**Hồi quy (Regression)** là bài toán Học có giám sát trong đó nhãn mục tiêu `y` là một **số thực liên tục** (ví dụ: giá nhà, nhiệt độ ngày mai, thời gian giao hàng, doanh thu quý).

Mô hình **Hồi quy tuyến tính (Linear Regression)** giả định rằng giá trị dự đoán $\\hat{y}$ là tổ hợp tuyến tính của các đặc trưng đầu vào:
$$\\hat{y} = w_1 x_1 + w_2 x_2 + \\dots + w_d x_d + b = \\mathbf{w}^\\top \\mathbf{x} + b$$

Trong scikit-learn, sau khi gọi `.fit(X, y)`:
- **`model.coef_`**: mảng 1D chứa vector trọng số $\\mathbf{w} = [w_1, w_2, \\dots, w_d]$.
  - *Ý nghĩa diễn giải:* Khi giữ nguyên mọi đặc trưng khác, nếu đặc trưng $x_j$ tăng thêm `1` đơn vị thì giá trị dự đoán $\\hat{y}$ thay đổi một lượng đúng bằng $w_j$!
- **`model.intercept_`**: hệ số chặn $b$ (giá trị dự đoán cơ sở khi tất cả $x_j = 0$).

> **Quy ước đặt tên dấu gạch dưới `_` của scikit-learn:** Mọi thuộc tính kết thúc bằng dấu `_` (như `coef_`, `intercept_`, `mean_`) đều là **tham số học được sau khi gọi `.fit()`**. Truy cập chúng trước khi `.fit()` sẽ văng `AttributeError` hoặc `NotFittedError`.

### Trực giác hàm mất mát Bình phương tối thiểu (OLS — Ordinary Least Squares)
Làm sao máy tính biết đường thẳng nào là "tốt nhất" trong vô số đường thẳng đi qua đám mây điểm?
- Với mỗi mẫu thứ $i$, sai số (residual) là $e_i = y_i - \\hat{y}_i$.
- Thuật toán OLS tìm bộ $(w, b)$ sao cho **tổng bình phương sai số** là nhỏ nhất:
$$\\mathcal{L}_{\\text{OLS}}(\\mathbf{w}, b) = \\frac{1}{n} \\sum_{i=1}^{n} (y_i - \\hat{y}_i)^2$$
- **Tại sao bình phương sai số?**
  1. Triệt tiêu dấu âm/dương để sai số dương và âm không tự bù trừ nhau.
  2. Hàm bình phương trơn, khả vi và **lồi chặt (strictly convex)** nên có duy nhất điểm cực tiểu toàn cục (tìm được nghiệm giải tích bằng SVD / phân rã ma trận trong `LinearRegression`).
  3. Phạt rất nặng những điểm dự đoán lệch xa (vừa giúp bám sát dữ liệu, vừa khiến OLS khá nhạy cảm với outlier!).

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.linear_model import LinearRegression

# Bài toán: dự đoán giá bán (triệu VNĐ) từ [diện tích (m2), số phòng ngủ]
X = np.array([
    [40.0, 1.0],
    [55.0, 2.0],
    [70.0, 2.0],
    [85.0, 3.0],
    [100.0, 3.0],
])
# Quy luật thật: giá = 35 * diện_tích + 120 * số_phòng + 200
y = np.array([1720.0, 2365.0, 2890.0, 3535.0, 4060.0])

model = LinearRegression()
model.fit(X, y)

print("Trọng số coef_   :", [round(float(c), 2) for c in model.coef_])
print("Hệ số chặn b     :", round(float(model.intercept_), 2))

# Dự đoán cho căn hộ mới: 60 m2, 2 phòng ngủ
X_new = np.array([[60.0, 2.0]])
pred = float(model.predict(X_new)[0])
print(f"Giá dự đoán (60m2, 2PN): {pred:.2f} triệu VNĐ")
```

**Output dự kiến:**
```text
Trọng số coef_   : [35.0, 120.0]
Hệ số chặn b     : 200.0
Giá dự đoán (60m2, 2PN): 2540.00 triệu VNĐ
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **So sánh độ quan trọng đặc trưng trực tiếp bằng `coef_` khi CHƯA chuẩn hóa:** Trong ví dụ trên, `120` lớn hơn `35` không có nghĩa là số phòng ngủ "quan trọng gấp 3.4 lần" diện tích — đơn giản vì `1 phòng ngủ` có bước nhảy lớn hơn `1 m²`! Muốn so sánh độ ảnh hưởng tương đối giữa các cột qua `coef_`, bắt buộc phải đưa qua `StandardScaler` trước.
- **Hiện tượng đa cộng tuyến (Multicollinearity):** Khi hai đặc trưng gần như trùng lặp nhau (ví dụ `diện_tích_m2` và `diện_tích_ft2` kèm nhiễu nhỏ), OLS có thể sinh ra hai trọng số khổng lồ trái dấu (ví dụ `+5000` và `-4998`), làm mô hình cực kỳ bất ổn trên dữ liệu mới! Cách trị dứt điểm chính là **Ridge Regression** ở Bài 6.4.
- **Ngoại suy quá xa (Extrapolation):** Mô hình tuyến tính dự đoán rất ổn trong miền dữ liệu đã thấy, nhưng kéo dài quá xa biên huấn luyện thường dẫn đến kết quả phi thực tế (ví dụ dự đoán giá nhà âm).
""",
                },
                {
                    "title": "Bài 6.4: Thước đo Hồi quy (MAE, MSE, RMSE, R²) & Điều chuẩn L2 với Ridge",
                    "order_index": 2,
                    "estimated_minutes": 32,
                    "content_md": """# Đánh giá Hồi quy (MAE, MSE, RMSE, $R^2$) & Ridge Regression

## 1. Giải thích bản chất
Sau khi có dự đoán $\\hat{y}$, ta cần chọn thước đo đánh giá phù hợp với bài toán nghiệp vụ:

| Thước đo | Công thức | Đơn vị | Ý nghĩa & Đặc tính cốt lõi |
|---|---|---|---|
| **MAE** (Mean Absolute Error) | $\\frac{1}{n}\\sum \\|y_i - \\hat{y}_i\\|$ | Cùng đơn vị với `y` | Sai số tuyệt đối trung bình; dễ giải thích cho nghiệp vụ và **ít bị kéo lệch bởi outlier** hơn MSE/RMSE |
| **MSE** (Mean Squared Error) | $\\frac{1}{n}\\sum (y_i - \\hat{y}_i)^2$ | Bình phương đơn vị `y` | Phạt nặng sai số lớn; thuận lợi cho tối ưu đạo hàm nhưng khó đọc trực tiếp theo đơn vị gốc |
| **RMSE** (Root MSE) | $\\sqrt{\\text{MSE}}$ | Cùng đơn vị với `y` | Phổ biến nhất trong thực tế: vừa giữ hình phạt mạnh với sai số lớn, vừa có **cùng đơn vị** với `y` |
| **$R^2$** (Coefficient of Determination) | $1 - \\frac{\\sum (y_i - \\hat{y}_i)^2}{\\sum (y_i - \\bar{y})^2}$ | Không đơn vị (`<= 1.0`) | Tỷ lệ phương sai của `y` được mô hình giải thích: `1.0` = hoàn hảo, `0.0` = ngang bằng đoán bừa trung bình $\\bar{y}$, **`< 0` = tệ hơn cả đoán hằng số $\\bar{y}$!** |

> **Lưu ý tương thích phiên bản scikit-learn:** Tham số `mean_squared_error(..., squared=False)` đã bị xóa từ scikit-learn 1.6. Để code chạy chuẩn trên mọi phiên bản (kể cả 1.4 lẫn 1.10+), hãy luôn tính RMSE bằng `float(np.sqrt(mean_squared_error(y_true, y_pred)))`!

### Điều chuẩn L2 với `Ridge` Regression
Khi dữ liệu có nhiều đặc trưng tương quan mạnh (đa cộng tuyến) hoặc có nhiễu, `LinearRegression` thường làm trọng số `coef_` phình to để cố khớp từng điểm nhiễu. **Ridge Regression** thêm một hạng phạt tỷ lệ với bình phương độ lớn vector trọng số (chuẩn L2):
$$\\mathcal{L}_{\\text{Ridge}}(\\mathbf{w}, b) = \\sum_{i=1}^{n} (y_i - \\hat{y}_i)^2 + \\alpha \\sum_{j=1}^{d} w_j^2$$
- **Siêu tham số `alpha` ($\\alpha \\ge 0$)** điều khiển mức độ "kìm hãm" trọng số:
  - `alpha = 0`: quay về đúng `LinearRegression` (OLS).
  - `alpha` vừa phải: **co nhỏ trọng số (`shrinkage`)**, giảm phương sai (variance), giúp mô hình ổn định và dự đoán chuẩn hơn trên tập Test.
  - `alpha` quá lớn (ví dụ `10_000`): ép mọi trọng số gần về `0`, mô hình trở nên quá đơn giản (**Underfitting**).
- Lưu ý: hạng phạt L2 chỉ áp dụng lên `coef_` ($w_j$), **KHÔNG** phạt hệ số chặn `intercept_` ($b$).

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Hai đặc trưng gần như đa cộng tuyến + nhiễu nhẹ trên y_train
X_train = np.array([
    [1.0, 1.02], [2.0, 1.98], [3.0, 3.03], [4.0, 3.97], [5.0, 5.02]
])
y_train = np.array([2.6, 3.4, 6.7, 7.3, 10.6])
X_test = np.array([[6.0, 5.95], [7.0, 7.05]])
y_test = np.array([12.0, 14.0])

ols = Pipeline([("scaler", StandardScaler()), ("model", LinearRegression())])
ridge = Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=0.5))])

ols.fit(X_train, y_train)
ridge.fit(X_train, y_train)

for name, pipe in [("LinearRegression", ols), ("Ridge(alpha=0.5)", ridge)]:
    preds = pipe.predict(X_test)
    mae = float(mean_absolute_error(y_test, preds))
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    r2 = float(r2_score(y_test, preds))
    w_norm = float(np.linalg.norm(pipe.named_steps["model"].coef_))
    print(f"{name:16s} | MAE={mae:.4f} | RMSE={rmse:.4f} | R2={r2:.4f} | ||w||2={w_norm:.4f}")
```

**Output dự kiến:**
```text
LinearRegression | MAE=1.3052 | RMSE=1.3072 | R2=-0.7088 | ||w||2=49.8918
Ridge(alpha=0.5) | MAE=0.2351 | RMSE=0.2351 | R2=0.9447 | ||w||2=1.9002
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Quên `StandardScaler` trước `Ridge`:** Vì Ridge phạt tổng $\\sum w_j^2$, nếu đặc trưng $x_1$ đo bằng `km` còn $x_2$ đo bằng `mét`, trọng số của hai cột có thang độ lớn hoàn toàn khác nhau khiến hình phạt L2 trở nên bất công! Luôn đặt `StandardScaler()` ngay trước `Ridge()` trong `Pipeline`.
- **Nhầm rằng $R^2$ luôn nằm trong `[0, 1]`:** Trên tập **Test** (hoặc khi dự đoán lệch hoàn toàn), $R^2$ hoàn toàn có thể **âm** (`< 0`), báo hiệu mô hình đang dự đoán còn tệ hơn việc đoán cứng một số duy nhất là giá trị trung bình của `y_test`.
- **Dùng sai thứ tự tham số trong `r2_score(y_true, y_pred)`:** Khác với MAE/MSE có tính đối xứng, `r2_score` **KHÔNG đối xứng** vì mẫu số tính theo phương sai của tham số thứ nhất (`y_true`). Luôn truyền `y_true` trước, `y_pred` sau!
""",
                },
            ],
            "questions": [
                # --- 6 THEORY QUESTIONS ---
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong mô hình `LinearRegression` với 1 đặc trưng `y_hat = 3.5 * x + 10`, giá trị `model.coef_` và `model.intercept_` lần lượt có ý nghĩa gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`coef_` là độ dốc `3.5` (mức tăng của `y` khi `x` tăng 1 đơn vị); `intercept_` là hệ số chặn `10`", "distractor_error_type": None},
                        {"key": "B", "text": "`coef_` là sai số dư trung bình `3.5` giữa `y` và `y_hat`; `intercept_` là giá trị $R^2$ bằng `10`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`coef_` là hệ số chặn `10` (giá trị `y` khi `x = 0`); `intercept_` là độ dốc `3.5` khi `x` tăng 1 đơn vị", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`coef_` là tốc độ học (learning rate) `3.5`; `intercept_` là số vòng lặp tối ưu hóa `10`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`coef_` lưu vector trọng số (độ dốc ứng với từng đặc trưng), còn `intercept_` lưu hệ số chặn `b` khi mọi đặc trưng bằng `0`.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Nếu một mô hình hồi quy có điểm **`r2_score = 0.0`** trên tập kiểm thử, điều đó có nghĩa là gì?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Mô hình dự đoán chính xác tuyệt đối 100% vì tổng sai số dư trên tập kiểm thử đã về mức 0", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Mô hình chỉ dự đoán ngang bằng với việc luôn trả về giá trị trung bình của `y_true`", "distractor_error_type": None},
                        {"key": "C", "text": "Mô hình không tìm thấy tương quan tuyến tính nên mọi hệ số góc đều tự động triệt tiêu", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Tất cả giá trị dự đoán trên tập kiểm thử đều bị ép về hằng số `0` sau khi chuẩn hóa", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Theo công thức $R^2 = 1 - SS_{res}/SS_{tot}$, khi `y_pred` luôn bằng trung bình $\\bar{y}$ thì $SS_{res} = SS_{tot}$ nên $R^2 = 0.0$.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "So với **MAE**, thước đo **RMSE** có đặc điểm nổi bật nào sau đây?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "RMSE luôn nhỏ hơn hoặc bằng MAE trên mọi tập dữ liệu do bước lấy căn bậc hai cuối cùng làm thu nhỏ sai số", "distractor_error_type": "concept"},
                        {"key": "B", "text": "RMSE không cùng đơn vị với biến mục tiêu `y` vì phép bình phương khiến đơn vị bị nhân lên giống với MSE", "distractor_error_type": "concept"},
                        {"key": "C", "text": "RMSE phạt nặng sai số lớn (outlier) vì bình phương sai số trước khi lấy trung bình và căn bậc hai", "distractor_error_type": None},
                        {"key": "D", "text": "RMSE ít nhạy cảm với ngoại lai (outlier) hơn MAE vì phép trung bình giúp làm mượt các sai số quá lớn", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "RMSE luôn `>= MAE` và cùng đơn vị với `y`; vì bình phương sai số nên các lỗi lớn bị khuếch đại mạnh hơn nhiều so với MAE.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Điều gì xảy ra khi tăng siêu tham số `alpha` trong `Ridge(alpha=...)` từ `0.01` lên `10000.0`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Các trọng số `coef_` tăng mạnh không giới hạn, gây Overfitting nặng", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Hầu hết trọng số `coef_` bị ép nhỏ gần về `0`, làm mô hình đơn giản quá mức và dễ bị Underfitting", "distractor_error_type": None},
                        {"key": "C", "text": "Mô hình tự động loại bỏ hoàn toàn các cột dư thừa bằng cách đặt chính xác nhiều trọng số bằng `0` như Lasso", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Mô hình bỏ qua dữ liệu `y_train` và chỉ chạy `StandardScaler`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Ridge dùng chuẩn L2 (`alpha * sum(w^2)`): `alpha` rất lớn sẽ co nhỏ mọi trọng số gần về `0` (nhưng hiếm khi bằng đúng `0`), làm tăng Bias (Underfitting).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Cho `y_true = [10, 20, 30]` và `y_pred = [12, 20, 28]`. Giá trị `MAE` và `MSE` tương ứng là bao nhiêu?",
                    "code_snippet": "y_true = [10, 20, 30]\ny_pred = [12, 20, 28]",
                    "options_json": [
                        {"key": "A", "text": "`MAE = 0.0000`, `MSE = 0.0000`", "distractor_error_type": "logic"},
                        {"key": "B", "text": "`MAE = 4.0000`, `MSE = 8.0000`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`MAE = 1.3333`, `MSE = 2.6667`", "distractor_error_type": None},
                        {"key": "D", "text": "`MAE = 2.0000`, `MSE = 4.0000`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Các sai số tuyệt đối là `[2, 0, 2]` -> `MAE = (2+0+2)/3 = 1.3333`. Các bình phương sai số là `[4, 0, 4]` -> `MSE = (4+0+4)/3 = 2.6667`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Tại sao kết quả `r2_score([1, 2, 3, 4], [4, 3, 2, 1])` lại là một **số âm** (`-3.0`)?",
                    "code_snippet": "from sklearn.metrics import r2_score\nprint(r2_score([1, 2, 3, 4], [4, 3, 2, 1]))",
                    "options_json": [
                        {"key": "A", "text": "Vì `y_pred` dự đoán ngược chiều hoàn toàn, tổng bình phương sai số (`20`) lớn gấp 4 lần phương sai gốc quanh trung bình (`5`)", "distractor_error_type": None},
                        {"key": "B", "text": "Vì `r2_score` tính độ tương quan giữa `y_true` và `y_pred` rồi nhân thêm hệ số số mẫu nên dễ ra số âm khi hai mảng nghịch biến", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Vì tổng hiệu có dấu `(y_true - y_pred)` bị âm ở các phần tử cuối nên biểu thức tính điểm $R^2$ không lấy bình phương sai số", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì `r2_score` chỉ đảm bảo nằm trong `[0, 1]` trên tập huấn luyện `LinearRegression`, còn mọi tập dữ liệu khác đều có thể bị âm", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trung bình `y_true` là `2.5` -> `SS_tot = 2.25 + 0.25 + 0.25 + 2.25 = 5.0`. `SS_res = 9 + 1 + 1 + 9 = 20.0`. Suy ra `R^2 = 1 - 20/5 = -3.0`.",
                    "primary_error_type": "code_tracing",
                },
                # --- 6 CODE QUESTIONS ---
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn code `LinearRegression` sau in ra giá trị bao nhiêu?",
                    "code_snippet": "import numpy as np\nfrom sklearn.linear_model import LinearRegression\n\nX = np.array([[1], [2], [3], [4]])\ny = np.array([5, 7, 9, 11])\nm = LinearRegression().fit(X, y)\nprint(round(float(m.predict([[6]])[0]), 1))",
                    "options_json": [
                        {"key": "A", "text": "`13.0`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`15.0`", "distractor_error_type": None},
                        {"key": "C", "text": "`12.0`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`17.0`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Dữ liệu tuân theo đúng đường thẳng `y = 2*x + 3`. Tại `x = 6`, dự đoán là `2*6 + 3 = 15.0`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Với ma trận `X` có `shape = (50, 6)` và nhãn `y` có `shape = (50,)`, sau khi gọi `model = LinearRegression().fit(X, y)`, thuộc tính `model.coef_.shape` là gì?",
                    "code_snippet": "model = LinearRegression().fit(X, y)\nprint(model.coef_.shape)",
                    "options_json": [
                        {"key": "A", "text": "`(50,)`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`(50, 6)`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "`(6,)`", "distractor_error_type": None},
                        {"key": "D", "text": "`(7,)`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Mỗi đặc trưng có đúng 1 trọng số trong `coef_` (hệ số chặn lưu riêng ở `intercept_`), nên với 6 đặc trưng thì `coef_.shape == (6,)`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn code tính **RMSE** dưới đây sẽ bị lỗi `TypeError` trên scikit-learn >= 1.6 (vì tham số `squared` đã bị gỡ bỏ). Cách viết an toàn tương thích mọi phiên bản là gì?",
                    "code_snippet": "from sklearn.metrics import mean_squared_error\nrmse = mean_squared_error(y_test, y_pred, squared=False)",
                    "options_json": [
                        {"key": "A", "text": "`rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))`", "distractor_error_type": None},
                        {"key": "B", "text": "`rmse = mean_squared_error(y_test, y_pred) ** 2`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`rmse = mean_absolute_error(y_test, y_pred)`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`rmse = mean_squared_error(y_test, y_pred, squared=True)`", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Lấy căn bậc hai bằng `np.sqrt(mean_squared_error(y_test, y_pred))` hoạt động ổn định trên mọi phiên bản scikit-learn từ cũ tới mới nhất.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn code đánh giá mô hình Ridge sau bị sai logic tính $R^2$ và thiếu chuẩn hóa trước Ridge. Lỗi trực tiếp làm điểm $R^2$ sai lệch ở dòng 4 là gì?",
                    "code_snippet": "model = Ridge(alpha=1.0)\nmodel.fit(X_train, y_train)\ny_pred = model.predict(X_test)\nscore = r2_score(y_pred, y_test)",
                    "options_json": [
                        {"key": "A", "text": "Truyền ngược thứ tự tham số: phải gọi `r2_score(y_test, y_pred)` thay vì `(y_pred, y_test)`", "distractor_error_type": None},
                        {"key": "B", "text": "Phải truyền `X_test` thay cho `y_test` vào `r2_score(X_test, y_pred)` giống cú pháp `model.score()`", "distractor_error_type": "application"},
                        {"key": "C", "text": "`Ridge` không có phương thức `.predict()`, phải gọi `.transform(X_test)` để thu được dự đoán", "distractor_error_type": "syntax"},
                        {"key": "D", "text": "`alpha=1.0` không hợp lệ vì hệ số phạt L2 bắt buộc là số nguyên dương", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`r2_score(y_true, y_pred)` không đối xứng! Truyền ngược `(y_pred, y_test)` sẽ chia cho phương sai của `y_pred` thay vì `y_test`, cho ra kết quả sai.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên thuộc tính chứa vector trọng số (hệ số góc) đã học của mô hình `LinearRegression` vào chỗ `___`:",
                    "code_snippet": "model = LinearRegression().fit(X_train, y_train)\nweights = model.___",
                    "options_json": None,
                    "correct_answer": "coef_",
                    "explanation_md": "Sau khi `.fit()`, các hệ số ứng với từng cột đặc trưng được lưu ở `model.coef_` (có dấu gạch dưới ở cuối).",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền tên tham số điều chỉnh cường độ điều chuẩn L2 của `Ridge` vào chỗ `___`:",
                    "code_snippet": "from sklearn.linear_model import Ridge\nmodel = Ridge(___=10.0).fit(X_train, y_train)",
                    "options_json": None,
                    "correct_answer": "alpha",
                    "explanation_md": "Trong `sklearn.linear_model.Ridge`, tham số cường độ phạt L2 mang tên `alpha` (mặc định `1.0`).",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 6.5: Huấn luyện LinearRegression & Trích xuất Hệ số (coef_, intercept_)",
                    "problem_md": """### Đề bài
Viết hàm `fit_linear_regression(X, y, X_new) -> dict` dùng `sklearn.linear_model.LinearRegression`:
1. Huấn luyện `LinearRegression()` trên `(X, y)`.
2. Dự đoán đầu ra cho các mẫu mới `X_new`.
3. Trả về dictionary gồm đúng 3 khóa (tất cả làm tròn 4 chữ số thập phân và ép kiểu `float` thuần Python):
   - `"coef"`: danh sách 1D các trọng số từ `model.coef_`.
   - `"intercept"`: giá trị hệ số chặn từ `model.intercept_`.
   - `"predictions"`: danh sách 1D các giá trị dự đoán cho `X_new`.""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import LinearRegression

def fit_linear_regression(X, y, X_new) -> dict:
    # Fit LinearRegression và trả về coef, intercept, predictions làm tròn 4 chữ số
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import LinearRegression

def fit_linear_regression(X, y, X_new) -> dict:
    model = LinearRegression()
    model.fit(np.asarray(X, dtype=float), np.asarray(y, dtype=float))
    preds = model.predict(np.asarray(X_new, dtype=float))
    return {
        "coef": [round(float(c), 4) for c in model.coef_],
        "intercept": round(float(model.intercept_), 4),
        "predictions": [round(float(p), 4) for p in preds],
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Gọi `model = LinearRegression()`, `model.fit(X, y)` rồi `model.predict(X_new)`.",
                    "hint_level_2": "Nhớ chuyển `model.coef_`, `model.intercept_` và kết quả `predict` qua `round(float(...), 4)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "print(fit_linear_regression([[1], [2], [3], [4]], [5, 8, 11, 14], [[5], [10]]))",
                            "expected_output": "{'coef': [3.0], 'intercept': 2.0, 'predictions': [17.0, 32.0]}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: hồi quy đơn biến y = 3x + 2",
                        },
                        {
                            "input_data": "print(fit_linear_regression([[1, 1], [2, 1], [1, 2], [2, 2]], [6, 8, 9, 11], [[3, 3]]))",
                            "expected_output": "{'coef': [2.0, 3.0], 'intercept': 1.0, 'predictions': [16.0]}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: hồi quy 2 biến y = 2x1 + 3x2 + 1",
                        },
                        {
                            "input_data": "print(fit_linear_regression([[0], [5], [10]], [10, 0, -10], [[2.5], [7.5]]))",
                            "expected_output": "{'coef': [-2.0], 'intercept': 10.0, 'predictions': [5.0, -5.0]}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: hệ số góc âm y = -2x + 10",
                        },
                        {
                            "input_data": "print(fit_linear_regression([[1, 0, 2], [0, 1, 1], [2, 1, 0], [1, 2, 1]], [7, 5, 5, 8], [[2, 2, 2]]))",
                            "expected_output": "{'coef': [1.25, 1.75, 2.5], 'intercept': 0.75, 'predictions': [11.75]}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: hồi quy 3 đặc trưng với hệ số thập phân",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.6: Bộ Thước đo Đánh giá Hồi quy (MAE, MSE, RMSE, R²)",
                    "problem_md": """### Đề bài
Viết hàm `evaluate_regression_metrics(y_true, y_pred) -> dict` dùng `numpy` và `sklearn.metrics`:
1. Tính `mae` bằng `mean_absolute_error(y_true, y_pred)`.
2. Tính `mse` bằng `mean_squared_error(y_true, y_pred)`.
3. Tính `rmse` bằng `float(np.sqrt(mse))` (KHÔNG dùng `squared=False` để đảm bảo tương thích mọi phiên bản scikit-learn).
4. Tính `r2` bằng `r2_score(y_true, y_pred)`.
5. Trả về dictionary `{"mae": ..., "mse": ..., "rmse": ..., "r2": ...}` làm tròn 4 chữ số thập phân.""",
                    "starter_code": """import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def evaluate_regression_metrics(y_true, y_pred) -> dict:
    # Tính MAE, MSE, RMSE và R^2 làm tròn 4 chữ số thập phân
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def evaluate_regression_metrics(y_true, y_pred) -> dict:
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    mae = float(mean_absolute_error(yt, yp))
    mse = float(mean_squared_error(yt, yp))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(yt, yp))
    return {
        "mae": round(mae, 4),
        "mse": round(mse, 4),
        "rmse": round(rmse, 4),
        "r2": round(r2, 4),
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Luôn truyền `y_true` là đối số đầu tiên và `y_pred` là đối số thứ hai cho các hàm trong `sklearn.metrics`.",
                    "hint_level_2": "Tính `rmse = float(np.sqrt(mse))` trực tiếp từ `mse` chưa làm tròn, sau đó mới làm tròn từng giá trị 4 chữ số.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "print(evaluate_regression_metrics([3.0, -0.5, 2.0, 7.0], [2.5, 0.0, 2.0, 8.0]))",
                            "expected_output": "{'mae': 0.5, 'mse': 0.375, 'rmse': 0.6124, 'r2': 0.9486}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: dự đoán gần đúng với R2 cao",
                        },
                        {
                            "input_data": "print(evaluate_regression_metrics([10, 20, 30], [10, 20, 30]))",
                            "expected_output": "{'mae': 0.0, 'mse': 0.0, 'rmse': 0.0, 'r2': 1.0}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: dự đoán hoàn hảo 100%",
                        },
                        {
                            "input_data": "print(evaluate_regression_metrics([10, 20, 30], [20, 20, 20]))",
                            "expected_output": "{'mae': 6.6667, 'mse': 66.6667, 'rmse': 8.165, 'r2': 0.0}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: mô hình đoán cứng giá trị trung bình (R2 = 0.0)",
                        },
                        {
                            "input_data": "print(evaluate_regression_metrics([1, 2, 3, 4], [4, 3, 2, 1]))",
                            "expected_output": "{'mae': 2.0, 'mse': 5.0, 'rmse': 2.2361, 'r2': -3.0}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: mô hình dự đoán ngược chiều (R2 âm)",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.7: So sánh LinearRegression và Ridge (L2 Shrinkage) trên Dữ liệu Đa cộng tuyến",
                    "problem_md": """### Đề bài
Viết hàm `compare_linear_vs_ridge(X_train, y_train, X_test, y_test, alpha=1.0) -> dict`:
1. Huấn luyện cả `LinearRegression()` và `Ridge(alpha=float(alpha))` trực tiếp trên `(X_train, y_train)`.
2. Tính RMSE của từng mô hình trên `(X_test, y_test)`.
3. Tính chuẩn L2 (`np.linalg.norm(model.coef_)`) của vector trọng số ở mỗi mô hình để quan sát hiệu ứng co nhỏ trọng số (shrinkage) của Ridge.
4. Trả về dictionary gồm 4 khóa (làm tròn 4 chữ số thập phân):
   - `"linear_rmse"`, `"ridge_rmse"`, `"linear_coef_l2"`, `"ridge_coef_l2"`.""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error

def compare_linear_vs_ridge(X_train, y_train, X_test, y_test, alpha=1.0) -> dict:
    # So sánh Test RMSE và chuẩn L2 của trọng số giữa LinearRegression và Ridge
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error

def compare_linear_vs_ridge(X_train, y_train, X_test, y_test, alpha=1.0) -> dict:
    X_tr = np.asarray(X_train, dtype=float)
    y_tr = np.asarray(y_train, dtype=float)
    X_te = np.asarray(X_test, dtype=float)
    y_te = np.asarray(y_test, dtype=float)

    lr = LinearRegression().fit(X_tr, y_tr)
    rg = Ridge(alpha=float(alpha)).fit(X_tr, y_tr)

    lr_rmse = float(np.sqrt(mean_squared_error(y_te, lr.predict(X_te))))
    rg_rmse = float(np.sqrt(mean_squared_error(y_te, rg.predict(X_te))))
    return {
        "linear_rmse": round(lr_rmse, 4),
        "ridge_rmse": round(rg_rmse, 4),
        "linear_coef_l2": round(float(np.linalg.norm(lr.coef_)), 4),
        "ridge_coef_l2": round(float(np.linalg.norm(rg.coef_)), 4),
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Chuẩn L2 của vector trọng số được tính gọn bằng `float(np.linalg.norm(model.coef_))`.",
                    "hint_level_2": "Tính RMSE bằng `float(np.sqrt(mean_squared_error(y_te, model.predict(X_te))))`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "Xtr = [[1.0, 1.01], [2.0, 1.99], [3.0, 3.02], [4.0, 3.98], [5.0, 5.01]]\nytr = [2.1, 3.9, 6.2, 7.8, 10.1]\nprint(compare_linear_vs_ridge(Xtr, ytr, [[6.0, 6.0], [7.0, 7.0]], [12.0, 14.0], 1.0))",
                            "expected_output": "{'linear_rmse': 0.0, 'ridge_rmse': 0.3478, 'linear_coef_l2': 12.8062, 'ridge_coef_l2': 1.3411}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: đa cộng tuyến làm trọng số OLS phình lên 12.8, Ridge co về 1.34",
                        },
                        {
                            "input_data": "print(compare_linear_vs_ridge([[1], [2], [3], [4]], [2, 4, 6, 8], [[5], [6]], [10, 12], 10.0))",
                            "expected_output": "{'linear_rmse': 0.0, 'ridge_rmse': 4.0552, 'linear_coef_l2': 2.0, 'ridge_coef_l2': 0.6667}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: alpha quá lớn trên dữ liệu sạch gây co trọng số mạnh",
                        },
                        {
                            "input_data": "Xtr = [[1.0, 1.01], [2.0, 1.99], [3.0, 3.02], [4.0, 3.98], [5.0, 5.01]]\nytr = [2.1, 3.9, 6.2, 7.8, 10.1]\nprint(compare_linear_vs_ridge(Xtr, ytr, [[6.0, 6.0], [7.0, 7.0]], [12.0, 14.0], 10.0))",
                            "expected_output": "{'linear_rmse': 0.0, 'ridge_rmse': 2.3601, 'linear_coef_l2': 12.8062, 'ridge_coef_l2': 0.9385}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: tăng alpha từ 1.0 lên 10.0 tiếp tục giảm ||w||2",
                        },
                        {
                            "input_data": "print(compare_linear_vs_ridge([[1, 2], [2, 1], [3, 4], [4, 3]], [5, 4, 11, 10], [[5, 6]], [17], 2.0))",
                            "expected_output": "{'linear_rmse': 0.0, 'ridge_rmse': 2.05, 'linear_coef_l2': 2.2361, 'ridge_coef_l2': 1.7335}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 2 đặc trưng độc lập tuyến tính với alpha=2.0",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.8: Chọn Siêu tham số Ridge alpha Tốt nhất trong Pipeline trên Tập Validation",
                    "problem_md": """### Đề bài
Viết hàm `select_best_ridge_alpha(X_train, y_train, X_val, y_val, alphas) -> dict`:
1. Duyệt qua từng giá trị `a` trong danh sách `alphas`.
2. Xây dựng `Pipeline([("scaler", StandardScaler()), ("ridge", Ridge(alpha=float(a)))])`, huấn luyện trên `(X_train, y_train)` và tính **RMSE** trên `(X_val, y_val)`.
3. Tìm `best_alpha` cho **Validation RMSE nhỏ nhất** (nếu hòa giữ giá trị xuất hiện trước).
4. Trả về dictionary gồm 3 khóa:
   - `"best_alpha"`: `float(best_alpha)`.
   - `"best_val_rmse"`: Validation RMSE tốt nhất, làm tròn 4 chữ số thập phân.
   - `"val_rmse_by_alpha"`: dictionary ánh xạ `str(float(a)) -> round(rmse, 4)` cho mọi `a` trong `alphas`.""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def select_best_ridge_alpha(X_train, y_train, X_val, y_val, alphas) -> dict:
    # Duyệt qua alphas với Pipeline(StandardScaler -> Ridge) và chọn alpha có Val RMSE thấp nhất
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def select_best_ridge_alpha(X_train, y_train, X_val, y_val, alphas) -> dict:
    X_tr = np.asarray(X_train, dtype=float)
    y_tr = np.asarray(y_train, dtype=float)
    X_va = np.asarray(X_val, dtype=float)
    y_va = np.asarray(y_val, dtype=float)

    rmse_map = {}
    best_alpha = None
    best_rmse = None
    for a in alphas:
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("ridge", Ridge(alpha=float(a))),
        ])
        pipe.fit(X_tr, y_tr)
        rmse = float(np.sqrt(mean_squared_error(y_va, pipe.predict(X_va))))
        rmse_map[str(float(a))] = round(rmse, 4)
        if best_rmse is None or rmse < best_rmse:
            best_rmse = rmse
            best_alpha = float(a)
    return {
        "best_alpha": float(best_alpha),
        "best_val_rmse": round(float(best_rmse), 4),
        "val_rmse_by_alpha": rmse_map,
    }
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Khởi tạo lại `Pipeline` mới trong mỗi vòng lặp `for a in alphas` với `Ridge(alpha=float(a))`.",
                    "hint_level_2": "Lưu `rmse_map[str(float(a))] = round(rmse, 4)` và so sánh giá trị `rmse` chưa làm tròn để chọn `best_alpha`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "Xtr = [[1.0, 1.02], [2.0, 1.98], [3.0, 3.03], [4.0, 3.97], [5.0, 5.02]]\nytr = [2.6, 3.4, 6.7, 7.3, 10.6]\nprint(select_best_ridge_alpha(Xtr, ytr, [[6.0, 5.95], [7.0, 7.05]], [12.0, 14.0], [0.001, 0.5, 50.0]))",
                            "expected_output": "{'best_alpha': 0.5, 'best_val_rmse': 0.2351, 'val_rmse_by_alpha': {'0.001': 0.5838, '0.5': 0.2351, '50.0': 5.7765}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: alpha vừa phải (0.5) thắng cả alpha quá nhỏ và quá lớn",
                        },
                        {
                            "input_data": "print(select_best_ridge_alpha([[1], [2], [3], [4]], [3, 5, 7, 9], [[5], [6]], [11, 13], [0.001, 1.0, 10.0]))",
                            "expected_output": "{'best_alpha': 0.001, 'best_val_rmse': 0.0015, 'val_rmse_by_alpha': {'0.001': 0.0015, '1.0': 1.2166, '10.0': 4.3448}}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: dữ liệu tuyến tính hoàn toàn không nhiễu ưu tiên alpha nhỏ",
                        },
                        {
                            "input_data": "Xtr = [[1.0, 1.01], [2.0, 1.99], [3.0, 3.02], [4.0, 3.98], [5.0, 5.01]]\nytr = [2.1, 3.9, 6.2, 7.8, 10.1]\nprint(select_best_ridge_alpha(Xtr, ytr, [[6.0, 6.0], [7.0, 7.0]], [12.0, 14.0], [0.01, 1.0, 100.0]))",
                            "expected_output": "{'best_alpha': 0.01, 'best_val_rmse': 0.0192, 'val_rmse_by_alpha': {'0.01': 0.0192, '1.0': 0.6522, '100.0': 6.4114}}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: đa cộng tuyến nhẹ với 3 mức alpha",
                        },
                        {
                            "input_data": "print(select_best_ridge_alpha([[1, 0], [2, 1], [3, 0], [4, 1], [5, 0]], [2, 5, 6, 9, 10], [[6, 1], [7, 0]], [13, 14], [0.1, 10.0]))",
                            "expected_output": "{'best_alpha': 0.1, 'best_val_rmse': 0.1396, 'val_rmse_by_alpha': {'0.1': 0.1396, '10.0': 4.7451}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 2 đặc trưng với danh sách 2 ứng viên alpha",
                        },
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G6-T3: Phân loại (Logistic, KNN, Decision Tree & Confusion Matrix)
        # =====================================================================
        {
            "code": "G6-T3",
            "title": "Bài toán Phân loại: Logistic Regression, KNN, Decision Tree trực quan, Random Forest & Dữ liệu Mất cân bằng",
            "description": (
                "Thực hành 4 họ mô hình phân loại cốt lõi (LogisticRegression, KNN, DecisionTree trực quan với export_text/feature_importances_, "
                "RandomForestClassifier), xử lý dữ liệu mất cân bằng (class_weight='balanced', ngưỡng xác suất) và làm chủ Confusion Matrix / Precision / Recall / F1."
            ),
            "order_index": 3,
            "prerequisites": ["G6-T2"],
            "lessons": [
                {
                    "title": "Bài 6.5: Logistic Regression, KNN, Decision Tree trực quan & Random Forest",
                    "order_index": 1,
                    "estimated_minutes": 38,
                    "content_md": """# 3 Mô hình Phân loại Nền tảng: Logistic Regression, KNN & Decision Tree

## 1. Giải thích bản chất
Khác với Hồi quy (dự đoán số thực liên tục), **Phân loại (Classification)** dự đoán **nhãn rời rạc** (ví dụ `0 = Hợp lệ`, `1 = Gian lận`, hoặc nhiều lớp `Mèo / Chó / Chim`). Trong scikit-learn, 3 họ thuật toán nền tảng mà mọi kỹ sư ML cần nắm chắc là:

### 1) `LogisticRegression` — Ranh giới tuyến tính & Xác suất Sigmoid
Mặc dù mang chữ "Regression", đây là thuật toán **Phân loại**! Nó tính điểm tuyến tính $z = \\mathbf{w}^\\top \\mathbf{x} + b$ rồi nén qua hàm **Sigmoid**:
$$P(y = 1 \\mid \\mathbf{x}) = \\sigma(z) = \\frac{1}{1 + e^{-z}} \\in (0, 1)$$
- Phương thức **`.predict_proba(X)`** trả về ma trận xác suất `[P(class=0), P(class=1)]` cho từng mẫu.
- Phương thức **`.predict(X)`** mặc định áp dụng ngưỡng quyết định **`threshold = 0.5`**: nếu $P(y=1) \\ge 0.5$ thì gán nhãn `1`, ngược lại `0`.
- *Ứng dụng thực tế:* Khi cần bắt sót ít nhất có thể (ví dụ sàng lọc ung thư), ta có thể **hạ ngưỡng xuống `0.3`** thay vì dùng cứng `0.5`!

### 2) `KNeighborsClassifier` (KNN) — Học lười (Lazy Learner) dựa trên khoảng cách
- KNN không xây phương trình tường minh khi `.fit()`; nó lưu tập huấn luyện và khi dự đoán một điểm mới, nó tìm **`k` láng giềng gần nhất** (thường theo khoảng cách Euclid) rồi **bỏ phiếu theo đa số**.
- **`k` quá nhỏ (ví dụ `k=1`):** ranh giới quyết định zíc-zắc, rất dễ bị **Overfitting** theo điểm nhiễu.
- **`k` quá lớn:** ranh giới quá mượt, làm mờ các cụm nhỏ (**Underfitting**).
- **Bắt buộc chuẩn hóa (`StandardScaler`):** Vì KNN đo khoảng cách trực tiếp, một cột có thang `1000..10000` sẽ lấn át hoàn toàn cột có thang `0..1`!

### 3) `DecisionTreeClassifier` — Cây quyết định rẽ nhánh phi tuyến
- Xây dựng các câu hỏi điều kiện dạng `if feature_j <= threshold` để chia dữ liệu sao cho mỗi nút con ngày càng **thuần khiết** (giảm độ hỗn tạp **Gini Impurity** hoặc **Entropy**).
- **Ưu điểm:** Xử lý tốt quan hệ **phi tuyến**, dễ giải thích cho nghiệp vụ, và **không đòi hỏi chuẩn hóa thang đo**!
- **Nhược điểm:** Nếu không giới hạn độ sâu (`max_depth=None`), cây sẽ tự chia cho đến khi thuộc lòng 100% tập Train (Overfitting rất nặng).

| Mô hình | Ranh giới quyết định | Cần `StandardScaler`? | Siêu tham số kiểm soát độ phức tạp |
|---|---|---|---|
| `LogisticRegression` | Tuyến tính (siêu phẳng) | **Có** (rất nên dùng) | Cường độ điều chuẩn |
| `KNeighborsClassifier` | Phi tuyến, cục bộ | **Bắt buộc!** | `n_neighbors` (`k`) |
| `DecisionTreeClassifier` | Phi tuyến (bậc thang vuông góc trục) | Không bắt buộc | `max_depth`, `min_samples_leaf` |

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# Dữ liệu 2 đặc trưng khác hẳn thang đo: [thu nhập (nghìn $), tỷ lệ nợ (0..1)]
X_train = np.array([
    [30, 0.80], [35, 0.75], [40, 0.85], [45, 0.70],
    [80, 0.15], [85, 0.20], [90, 0.10], [95, 0.25],
])
y_train = np.array([0, 0, 0, 0, 1, 1, 1, 1])  # 0: rủi ro cao, 1: duyệt vay
X_new = np.array([[38, 0.78], [88, 0.18]])

models = {
    "Logistic": Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=42))]),
    "KNN(k=3)": Pipeline([("scaler", StandardScaler()), ("clf", KNeighborsClassifier(n_neighbors=3))]),
    "Tree(d=2)": DecisionTreeClassifier(max_depth=2, random_state=42),
}

for name, clf in models.items():
    clf.fit(X_train, y_train)
    preds = [int(p) for p in clf.predict(X_new)]
    probs = [round(float(p), 3) for p in clf.predict_proba(X_new)[:, 1]]
    print(f"{name:10s} | preds={preds} | P(y=1)={probs}")
```

**Output dự kiến:**
```text
Logistic   | preds=[0, 1] | P(y=1)=[0.126, 0.872]
KNN(k=3)   | preds=[0, 1] | P(y=1)=[0.0, 1.0]
Tree(d=2)  | preds=[0, 1] | P(y=1)=[0.0, 1.0]
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Dùng KNN mà quên `StandardScaler`:** Đây là lỗi kinh điển nhất! Chỉ cần 1 cột có đơn vị triệu đồng bên cạnh cột tuổi, độ chính xác KNN có thể tụt từ `100%` xuống gần đoán mò.
- **Lấy nhầm cột `predict_proba(X)[:, 0]` thay vì `[:, 1]`:** Trong phân loại nhị phân nhãn `[0, 1]`, cột `0` là xác suất lớp `0`, còn cột `1` mới là xác suất của lớp dương `1` (`clf.classes_`).
- **Không đặt `max_depth` cho `DecisionTreeClassifier`:** Luôn kiểm soát `max_depth` (hoặc `min_samples_leaf`) và đặt `random_state=42` để tránh cây học vẹt và đảm bảo tính tái lập.

## 4. Mở rộng thực chiến: Decision Tree trực quan & `RandomForestClassifier`
- **Giải thích trực quan cách Cây Quyết định ra quyết định:** Dùng `sklearn.tree.export_text(tree, feature_names=...)` để in ra toàn bộ luật `if/else` và đọc `tree.feature_importances_` để biết đặc trưng nào quan trọng nhất.
- **Random Forest (`RandomForestClassifier`):** Kết hợp hàng chục đến hàng trăm cây quyết định (Bagging + chọn ngẫu nhiên tập con đặc trưng) rồi lấy đa số phiếu — giảm mạnh Overfitting so với 1 cây đơn lẻ và là mô hình chuẩn rất mạnh cho dữ liệu dạng bảng (Tabular Data).

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier, export_text

# Dữ liệu mẫu (cùng tập với mục 2 để đoạn mã chạy độc lập được)
X_train = np.array([
    [30, 0.80], [35, 0.75], [40, 0.85], [45, 0.70],
    [80, 0.15], [85, 0.20], [90, 0.10], [95, 0.25],
])
y_train = np.array([0, 0, 0, 0, 1, 1, 1, 1])
X_new = np.array([[38, 0.78], [88, 0.18]])

tree = DecisionTreeClassifier(max_depth=2, random_state=42).fit(X_train, y_train)
print(export_text(tree, feature_names=["income_k", "debt_ratio"]))
print("Độ quan trọng đặc trưng (Tree):", tree.feature_importances_.round(3))

rf = RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42).fit(X_train, y_train)
print("Dự đoán Random Forest:", rf.predict(X_new).tolist())
```
""",
                },
                {
                    "title": "Bài 6.6: Ma trận Nhầm lẫn, Xử lý Dữ liệu Mất cân bằng & Precision/Recall/F1",
                    "order_index": 2,
                    "estimated_minutes": 36,
                    "content_md": """# Confusion Matrix, Bẫy Accuracy & Precision / Recall / F1-Score

## 1. Giải thích bản chất
Giả sử bạn xây mô hình phát hiện **giao dịch gian lận thẻ tín dụng** trên 1.000 giao dịch, trong đó chỉ có **10 giao dịch gian lận (lớp `1`, chiếm 1%)** và **990 giao dịch bình thường (lớp `0`, chiếm 99%)**.
Nếu một mô hình "lười biếng" **luôn đoán `0` cho mọi giao dịch**, nó đạt **`Accuracy = 990 / 1000 = 99%`** — nghe có vẻ xuất sắc nhưng thực chất **vô dụng 100%** vì bỏ lọt toàn bộ 10 vụ gian lận! Đây chính là **Bẫy Accuracy (Accuracy Trap)** trên dữ liệu mất cân bằng (Imbalanced Data).

### Ma trận Nhầm lẫn (Confusion Matrix)
Để nhìn xuyên suốt mọi loại lỗi trong phân loại nhị phân, ta dùng bảng 2×2 `confusion_matrix(y_true, y_pred, labels=[0, 1])`:

| Thực tế \\ Dự đoán | Dự đoán `0` (Âm) | Dự đoán `1` (Dương) |
|---|---|---|
| **Thực tế `0` (Âm)** | **TN** (True Negative — đúng âm) | **FP** (False Positive — **báo động giả** / lỗi loại I) |
| **Thực tế `1` (Dương)** | **FN** (False Negative — **bỏ sót** / lỗi loại II) | **TP** (True Positive — đúng dương) |

> **Mẹo nhớ thứ tự của scikit-learn:** `tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()`. Truyền `labels=[0, 1]` đảm bảo ma trận **luôn đủ 2×2** kể cả khi tập kiểm thử tạm thời không có mẫu nào thuộc lớp `1`!

### 3 Thước đo cốt lõi cứu nguy cho bài toán mất cân bằng
1. **Precision (Độ chính xác dương):**
   $$\\text{Precision} = \\frac{TP}{TP + FP}$$
   - *Câu hỏi:* "Trong tất cả những lần mô hình **hô lên là lớp 1**, có bao nhiêu phần trăm là **đúng thật**?"
   - *Ưu tiên cao khi **FP rất đắt giá***: lọc email Spam (đừng cho nhầm thư mời phỏng vấn vào thùng rác!), gợi ý khóa tài khoản khách hàng VIP.
2. **Recall (Độ nhạy / Độ phủ — Sensitivity):**
   $$\\text{Recall} = \\frac{TP}{TP + FN}$$
   - *Câu hỏi:* "Trong tất cả các ca **thực sự là lớp 1**, mô hình **bắt được** bao nhiêu phần trăm?"
   - *Ưu tiên cao khi **FN cực kỳ nguy hiểm***: chẩn đoán ung thư, phát hiện gian lận ngân hàng, cảnh báo lỗi phanh xe tự lái.
3. **F1-Score (Trung bình điều hòa giữa Precision và Recall):**
   $$F_1 = \\frac{2 \\cdot \\text{Precision} \\cdot \\text{Recall}}{\\text{Precision} + \\text{Recall}}$$
   - Vì là **trung bình điều hòa (harmonic mean)**, F1 chỉ cao khi **cả Precision lẫn Recall đều cao**! Nếu 1 trong 2 bằng `0` (như mô hình lười đạt 99% Accuracy ở trên), F1 lập tức tụt về **`0.0`**.

### Đánh đổi Precision–Recall theo ngưỡng quyết định (Threshold Trade-off)
- **Tăng ngưỡng** (ví dụ `0.5 → 0.8`): mô hình thận trọng hơn → ít báo động giả hơn (**Precision tăng**), nhưng dễ bỏ sót ca dương hơn (**Recall giảm**).
- **Giảm ngưỡng** (ví dụ `0.5 → 0.2`): mô hình "bắt rộng" hơn → ít bỏ sót hơn (**Recall tăng**), nhưng nhiều báo động giả hơn (**Precision giảm**).

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# 10 giao dịch: 9 bình thường (0), 1 gian lận (1)
y_true = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 1])

# Mô hình A ("lười"): luôn đoán 0
y_pred_lazy = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
# Mô hình B: bắt được ca gian lận (TP=1) nhưng báo nhầm 1 ca (FP=1)
y_pred_good = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1, 1])

for name, yp in [("Mo hinh A (luoi)", y_pred_lazy), ("Mo hinh B (tot) ", y_pred_good)]:
    tn, fp, fn, tp = confusion_matrix(y_true, yp, labels=[0, 1]).ravel()
    acc = float(accuracy_score(y_true, yp))
    prec = float(precision_score(y_true, yp, zero_division=0))
    rec = float(recall_score(y_true, yp, zero_division=0))
    f1 = float(f1_score(y_true, yp, zero_division=0))
    print(f"{name} | TN={tn} FP={fp} FN={fn} TP={tp} | Acc={acc:.2f} P={prec:.2f} R={rec:.2f} F1={f1:.4f}")
```

**Output dự kiến:**
```text
Mo hinh A (luoi) | TN=9 FP=0 FN=1 TP=0 | Acc=0.90 P=0.00 R=0.00 F1=0.0000
Mo hinh B (tot)  | TN=8 FP=1 FN=0 TP=1 | Acc=0.90 P=0.50 R=1.00 F1=0.6667
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Cảnh báo `UndefinedMetricWarning` khi `TP + FP = 0`:** Nếu mô hình không dự đoán bất kỳ mẫu nào là lớp `1`, công thức Precision có mẫu số bằng `0`. Hãy luôn truyền **`zero_division=0`** vào `precision_score`, `recall_score`, `f1_score` để trả về `0.0` sạch sẽ không cảnh báo.
- **Lạm dụng trung bình cộng `(P + R) / 2` thay cho F1:** Nếu `Precision = 1.0` và `Recall = 0.0`, trung bình cộng vẫn cho `0.5` gây ảo giác, trong khi `F1 = 0.0` phản ánh trung thực sự thất bại.
- **Chỉ nhìn mỗi Accuracy khi chọn mô hình:** Trong các bài toán thực tế (gian lận, bệnh hiếm, khách hàng rời bỏ), hãy luôn in kèm Confusion Matrix và tối ưu theo **F1**, **Recall**, hoặc **Precision** tùy theo chi phí nghiệp vụ của FP vs FN.

## 4. Chiến lược Xử lý Dữ liệu Mất cân bằng (Imbalanced Data) trong thực tế
Khi lớp dương (`churn = 1` hoặc gian lận) chỉ chiếm 5%–25% dữ liệu, 3 kỹ thuật cốt lõi trong scikit-learn giúp mô hình không bỏ sót lớp thiểu số là:
1. **`class_weight="balanced"`:** Tự động tăng trọng số phạt lên lớp thiểu số theo tỷ lệ nghịch tần suất (`LogisticRegression(class_weight="balanced")`, `RandomForestClassifier(class_weight="balanced")`).
2. **Chia tập phân tầng (`stratify=y` & `StratifiedKFold`):** Giữ nguyên tỷ lệ lớp thiểu số ở mọi tập Train/Validation/Test.
3. **Tinh chỉnh ngưỡng quyết định (`predict_proba[:, 1] >= threshold`):** Hạ ngưỡng xuống `0.3–0.4` khi chi phí bỏ sót khách hàng rời bỏ (FN) đắt hơn chi phí gửi ưu đãi giữ chân (FP).

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

# Gắn class_weight='balanced' để phạt nặng hơn khi bỏ sót lớp thiểu số (churn=1)
clf_lr = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
clf_rf = RandomForestClassifier(n_estimators=50, max_depth=4, class_weight="balanced", random_state=42)
```
""",
                },
            ],
            "questions": [
                # --- 6 THEORY QUESTIONS ---
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong 3 thuật toán phân loại sau, thuật toán nào **nhạy cảm nhất với chênh lệch thang đo giữa các đặc trưng** (bắt buộc phải chuẩn hóa như `StandardScaler`)?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "`KNeighborsClassifier` (KNN) vì dự đoán dựa trực tiếp trên khoảng cách hình học giữa các điểm", "distractor_error_type": None},
                        {"key": "B", "text": "`DecisionTreeClassifier` vì mỗi nút chia phải tính khoảng cách Euclid giữa các điểm dữ liệu", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Cả 3 mô hình đều tự động chuẩn hóa thang đo nên không cần `StandardScaler`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`DecisionTreeClassifier` nhạy cảm nhất vì độ đo Gini phụ thuộc trực tiếp vào độ lớn đơn vị đặc trưng", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "KNN tính khoảng cách (Euclid/Manhattan) trực tiếp trên tọa độ đặc trưng, nên cột có biên độ lớn sẽ chi phối hoàn toàn láng giềng gần nhất nếu không chuẩn hóa.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Trong bài toán sàng lọc bệnh hiểm nghèo (lớp `1` = mắc bệnh, lớp `0` = khỏe mạnh), việc **bỏ sót người bệnh (FN)** cực kỳ nguy hiểm. Ta cần ưu tiên tối ưu thước đo nào hàng đầu?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Accuracy (Độ chính xác: `(TP + TN) / N`)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Recall (Độ nhạy: `TP / (TP + FN)`)", "distractor_error_type": None},
                        {"key": "C", "text": "MSE (Sai số bình phương trung bình)", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Hệ số xác định $R^2$ (mức khớp hồi quy)", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Recall đo tỷ lệ ca bệnh thật mà mô hình phát hiện được (`TP / (TP + FN)`). Giảm FN đồng nghĩa với tối đa hóa Recall.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Trong `LogisticRegression`, nếu ta **tăng ngưỡng quyết định (threshold)** từ `0.5` lên `0.85` để chỉ dự đoán lớp `1` khi cực kỳ chắc chắn, điều gì thường xảy ra?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Số mẫu được gán nhãn `1` tăng mạnh vì ngưỡng cao hơn giúp mô hình ưu tiên phát hiện ca dương và đẩy **Recall lên cao**", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Giảm báo động giả (FP) nên **Precision thường tăng**, nhưng dễ bỏ sót ca dương (FN) nên **Recall thường giảm**", "distractor_error_type": None},
                        {"key": "C", "text": "Cả **Precision lẫn Recall đều tăng đồng thời** vì mô hình loại bỏ bớt các mẫu mơ hồ giữa `0.5` và `0.85`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Xác suất dự đoán trả về từ `predict_proba` sẽ tự động bị đẩy lệch xuống thấp hơn để khớp với ngưỡng quyết định mới", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Tăng ngưỡng làm mô hình khắt khe hơn khi gán nhãn `1`: ít FP hơn (Precision tăng) nhưng nhiều FN hơn (Recall giảm).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Tại sao **F1-score** dùng trung bình điều hòa $2PR / (P+R)$ thay vì trung bình cộng $(P+R)/2$?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Vì trung bình điều hòa giúp giảm chi phí tính toán trên tập dữ liệu lớn khi phải đánh giá mô hình liên tục qua nhiều vòng", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Vì trung bình điều hòa phạt rất nặng khi một trong hai chỉ số Precision hoặc Recall rất thấp, buộc cả hai phải cân bằng cao", "distractor_error_type": None},
                        {"key": "C", "text": "Vì trung bình điều hòa cho phép điểm F1 vượt lên trên `1.0` để phân biệt rõ hơn giữa các mô hình đạt độ chính xác rất cao", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì trung bình điều hòa luôn hội tụ về đúng giá trị Accuracy ngay cả khi tập dữ liệu kiểm thử bị mất cân bằng lớp nghiêm trọng", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Ví dụ khi `P = 1.0, R = 0.01`, trung bình cộng vẫn tới `0.505` nhưng F1 chỉ là `0.0198`, phản ánh chính xác điểm yếu chí tử của mô hình.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Một mô hình phân loại thu được `TP = 40`, `FP = 10`, `FN = 40`, `TN = 110`. Giá trị **Precision** và **Recall** lần lượt là bao nhiêu?",
                    "code_snippet": "TP = 40; FP = 10; FN = 40; TN = 110",
                    "options_json": [
                        {"key": "A", "text": "`Precision = 0.50`, `Recall = 0.80`", "distractor_error_type": "concept"},
                        {"key": "B", "text": "`Precision = 0.80`, `Recall = 0.50`", "distractor_error_type": None},
                        {"key": "C", "text": "`Precision = 0.75`, `Recall = 0.75`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`Precision = 0.40`, `Recall = 0.20`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "`Precision = TP / (TP + FP) = 40 / (40 + 10) = 0.80`. `Recall = TP / (TP + FN) = 40 / (40 + 40) = 0.50`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Hàm Sigmoid của `LogisticRegression` có công thức $\\sigma(z) = 1 / (1 + e^{-z})$. Khi đầu vào tuyến tính $z = 0$, xác suất dự đoán $P(y = 1 \\mid x)$ bằng bao nhiêu?",
                    "code_snippet": "import math\nz = 0.0\nprob = 1.0 / (1.0 + math.exp(-z))",
                    "options_json": [
                        {"key": "A", "text": "`0.0`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`1.0`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`0.5`", "distractor_error_type": None},
                        {"key": "D", "text": "`-0.5`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Khi `z = 0`, `exp(0) = 1`, suy ra `1 / (1 + 1) = 0.5` — đây chính là ranh giới quyết định (decision boundary) mặc định của Logistic Regression!",
                    "primary_error_type": "code_tracing",
                },
                # --- 6 CODE QUESTIONS ---
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Đoạn code dưới đây dùng `confusion_matrix` của scikit-learn. Giá trị `(tn, fp, fn, tp)` in ra là gì?",
                    "code_snippet": "from sklearn.metrics import confusion_matrix\n\ny_true = [0, 0, 1, 1]\ny_pred = [0, 1, 0, 1]\ntn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()\nprint(int(tn), int(fp), int(fn), int(tp))",
                    "options_json": [
                        {"key": "A", "text": "`1 1 1 1`", "distractor_error_type": None},
                        {"key": "B", "text": "`2 0 0 2`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`1 0 1 2`", "distractor_error_type": "code_tracing"},
                        {"key": "D", "text": "`0 2 2 0`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Từng cặp `(true, pred)`: `(0,0)->TN`, `(0,1)->FP`, `(1,0)->FN`, `(1,1)->TP`. Mỗi ô đúng bằng `1`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Cho `probs = np.array([[0.8, 0.2], [0.3, 0.7], [0.4, 0.6]])` là đầu ra của `clf.predict_proba(X_test)` với 2 lớp `[0, 1]`. Đoạn code sau in ra gì?",
                    "code_snippet": "preds = [int(p >= 0.65) for p in probs[:, 1]]\nprint(preds)",
                    "options_json": [
                        {"key": "A", "text": "`[0, 1, 1]`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`[1, 0, 0]`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`[0, 1, 0]`", "distractor_error_type": None},
                        {"key": "D", "text": "`[1, 1, 1]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Cột `probs[:, 1]` là `[0.2, 0.7, 0.6]`. So với ngưỡng `0.65`: chỉ có `0.7 >= 0.65`, nên kết quả là `[0, 1, 0]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn code muốn dự đoán nhãn lớp `1` khi xác suất lớp dương `>= 0.7`, nhưng kết quả lại hoàn toàn đảo ngược! Sai ở đâu?",
                    "code_snippet": "probs = clf.predict_proba(X_test)\npreds = (probs[:, 0] >= 0.7).astype(int)",
                    "options_json": [
                        {"key": "A", "text": "Lấy nhầm cột `probs[:, 0]` (lớp `0`) thay vì `probs[:, 1]` (lớp `1`)", "distractor_error_type": None},
                        {"key": "B", "text": "Phải đổi `>=` thành `<=` để giữ các mẫu có xác suất lớp `0` không vượt quá `0.7`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`predict_proba` trả về mảng 1D xác suất lớp dương nên phải viết `(probs >= 0.7).astype(int)`", "distractor_error_type": "application"},
                        {"key": "D", "text": "Phải dùng `clf.predict(X_test)` trước rồi mới so sánh với ngưỡng `0.7`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Với nhãn `[0, 1]`, cột `0` là `P(y=0)` và cột `1` là `P(y=1)`. Muốn áp ngưỡng cho lớp `1` phải lấy `probs[:, 1]`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Khi `y_true = [0, 0, 0]` và `y_pred = [0, 0, 0]` (tập nhỏ không có mẫu lớp `1`), dòng code dưới đây văng `ValueError: not enough values to unpack (expected 4, got 1)`. Sửa thế nào?",
                    "code_snippet": "tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()",
                    "options_json": [
                        {"key": "A", "text": "Truyền thêm `labels=[0, 1]`: `confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()`", "distractor_error_type": None},
                        {"key": "B", "text": "Bỏ `.ravel()` và unpack trực tiếp `tn, fp, fn, tp = confusion_matrix(y_true, y_pred)`", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Đổi thứ tự unpack thành `tp, fn, fp, tn` vì khi thiếu lớp `1` thứ tự phần tử bị đảo ngược", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Truyền `zero_division=0` vào `confusion_matrix` để tránh lỗi khi thiếu lớp", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Khi dữ liệu chỉ chứa 1 lớp duy nhất, `confusion_matrix` mặc định trả về ma trận `(1, 1)`. Truyền `labels=[0, 1]` ép ma trận luôn có kích thước `(2, 2)` gồm 4 phần tử.",
                    "primary_error_type": "application",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên phương thức của bộ phân loại scikit-learn vào chỗ `___` để lấy **ma trận xác suất dự đoán** cho từng lớp:",
                    "code_snippet": "probs = clf.___(X_test)[:, 1]",
                    "options_json": None,
                    "correct_answer": "predict_proba",
                    "explanation_md": "`predict_proba(X)` trả về mảng 2D chứa xác suất thuộc về từng lớp; còn `predict(X)` chỉ trả về nhãn cứng đã cắt ngưỡng.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền tên siêu tham số giới hạn **độ sâu tối đa** của `DecisionTreeClassifier` vào chỗ `___` để chống Overfitting:",
                    "code_snippet": "clf = DecisionTreeClassifier(___=3, random_state=42)",
                    "options_json": None,
                    "correct_answer": "max_depth",
                    "explanation_md": "Tham số `max_depth` giới hạn số tầng rẽ nhánh tối đa của cây quyết định, giúp kiểm soát trực tiếp độ phức tạp mô hình.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 6.9: Báo cáo Đánh giá Phân loại Nhị phân & Bẫy Accuracy",
                    "problem_md": """### Đề bài
Viết hàm `binary_classification_report(y_true, y_pred) -> dict` dùng `sklearn.metrics`:
1. Tính `tn, fp, fn, tp` từ `confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()`.
2. Tính `accuracy`, `precision`, `recall`, `f1` bằng `accuracy_score`, `precision_score`, `recall_score`, `f1_score` (nhớ truyền `zero_division=0` cho 3 hàm sau).
3. Trả về dictionary gồm đúng 8 khóa: `"tn"`, `"fp"`, `"fn"`, `"tp"` (kiểu `int`), và `"accuracy"`, `"precision"`, `"recall"`, `"f1"` (kiểu `float` làm tròn 4 chữ số thập phân).""",
                    "starter_code": """import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

def binary_classification_report(y_true, y_pred) -> dict:
    # Tính TN, FP, FN, TP và 4 chỉ số Accuracy, Precision, Recall, F1
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

def binary_classification_report(y_true, y_pred) -> dict:
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_pred, dtype=int)
    cm = confusion_matrix(yt, yp, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()
    return {
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "accuracy": round(float(accuracy_score(yt, yp)), 4),
        "precision": round(float(precision_score(yt, yp, zero_division=0)), 4),
        "recall": round(float(recall_score(yt, yp, zero_division=0)), 4),
        "f1": round(float(f1_score(yt, yp, zero_division=0)), 4),
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Luôn truyền `labels=[0, 1]` vào `confusion_matrix` để `.ravel()` luôn trả về đúng 4 phần tử `tn, fp, fn, tp`.",
                    "hint_level_2": "Truyền `zero_division=0` vào `precision_score`, `recall_score`, `f1_score` để xử lý trường hợp mô hình không đoán lớp 1 nào.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "print(binary_classification_report([1, 1, 0, 0, 1, 0], [1, 0, 0, 1, 1, 0]))",
                            "expected_output": "{'tn': 2, 'fp': 1, 'fn': 1, 'tp': 2, 'accuracy': 0.6667, 'precision': 0.6667, 'recall': 0.6667, 'f1': 0.6667}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: dữ liệu cân bằng có cả FP và FN",
                        },
                        {
                            "input_data": "print(binary_classification_report([0, 0, 0, 0, 0, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]))",
                            "expected_output": "{'tn': 9, 'fp': 0, 'fn': 1, 'tp': 0, 'accuracy': 0.9, 'precision': 0.0, 'recall': 0.0, 'f1': 0.0}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: bẫy Accuracy 90% nhưng Precision/Recall/F1 = 0.0",
                        },
                        {
                            "input_data": "print(binary_classification_report([1, 0, 1, 0], [1, 0, 1, 0]))",
                            "expected_output": "{'tn': 2, 'fp': 0, 'fn': 0, 'tp': 2, 'accuracy': 1.0, 'precision': 1.0, 'recall': 1.0, 'f1': 1.0}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: dự đoán hoàn hảo 100%",
                        },
                        {
                            "input_data": "print(binary_classification_report([1, 1, 1, 0, 0], [1, 1, 0, 1, 0]))",
                            "expected_output": "{'tn': 1, 'fp': 1, 'fn': 1, 'tp': 2, 'accuracy': 0.6, 'precision': 0.6667, 'recall': 0.6667, 'f1': 0.6667}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 5 mẫu với TN=1, FP=1, FN=1, TP=2",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.10: Dự đoán LogisticRegression theo Ngưỡng Xác suất Tùy chỉnh",
                    "problem_md": """### Đề bài
Viết hàm `logistic_threshold_predict(X_train, y_train, X_test, threshold=0.5) -> dict`:
1. Xây dựng `Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=42))])` và huấn luyện trên `(X_train, y_train)`.
2. Lấy xác suất thuộc lớp `1` bằng `pipe.predict_proba(X_test)[:, 1]`.
3. Gán nhãn `1` nếu xác suất `>= threshold`, ngược lại `0`.
4. Trả về dictionary gồm 2 khóa:
   - `"preds"`: danh sách nhãn `list[int]`.
   - `"positive_count"`: tổng số mẫu được dự đoán là lớp `1` (`int`).""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def logistic_threshold_predict(X_train, y_train, X_test, threshold=0.5) -> dict:
    # Fit Pipeline(StandardScaler -> LogisticRegression) và áp ngưỡng threshold lên xác suất lớp 1
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def logistic_threshold_predict(X_train, y_train, X_test, threshold=0.5) -> dict:
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    pipe.fit(np.asarray(X_train, dtype=float), np.asarray(y_train, dtype=int))
    probs = pipe.predict_proba(np.asarray(X_test, dtype=float))[:, 1]
    preds = [int(p >= threshold) for p in probs]
    return {
        "preds": preds,
        "positive_count": int(sum(preds)),
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Sử dụng `pipe.predict_proba(X_test)[:, 1]` để lấy vector xác suất của lớp `1`.",
                    "hint_level_2": "Dùng `[int(p >= threshold) for p in probs]` để sinh danh sách `int` thuần Python.",
                    "primary_error_type": "logic",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "Xtr = [[-4,-4],[-3,-2],[-2,-3],[-1,-1],[1,1],[2,3],[3,2],[4,4]]\nytr = [0,0,0,0,1,1,1,1]\nXte = [[-3,-3],[-0.5,-0.5],[0.5,0.5],[3,3]]\nprint(logistic_threshold_predict(Xtr, ytr, Xte, 0.5))",
                            "expected_output": "{'preds': [0, 0, 1, 1], 'positive_count': 2}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: ngưỡng mặc định 0.5",
                        },
                        {
                            "input_data": "Xtr = [[-4,-4],[-3,-2],[-2,-3],[-1,-1],[1,1],[2,3],[3,2],[4,4]]\nytr = [0,0,0,0,1,1,1,1]\nXte = [[-3,-3],[-0.5,-0.5],[0.5,0.5],[3,3]]\nprint(logistic_threshold_predict(Xtr, ytr, Xte, 0.8))",
                            "expected_output": "{'preds': [0, 0, 0, 1], 'positive_count': 1}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: tăng ngưỡng lên 0.8 làm giảm số dự đoán dương",
                        },
                        {
                            "input_data": "Xtr = [[-4,-4],[-3,-2],[-2,-3],[-1,-1],[1,1],[2,3],[3,2],[4,4]]\nytr = [0,0,0,0,1,1,1,1]\nXte = [[-3,-3],[-0.5,-0.5],[0.5,0.5],[3,3]]\nprint(logistic_threshold_predict(Xtr, ytr, Xte, 0.25))",
                            "expected_output": "{'preds': [0, 1, 1, 1], 'positive_count': 3}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: hạ ngưỡng xuống 0.25 làm tăng số dự đoán dương",
                        },
                        {
                            "input_data": "print(logistic_threshold_predict([[1],[2],[3],[8],[9],[10]], [0,0,0,1,1,1], [[0],[7.5],[12]], 0.5))",
                            "expected_output": "{'preds': [0, 1, 1], 'positive_count': 2}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: bài toán 1 đặc trưng",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.11: Chứng minh Tác động Sống còn của StandardScaler lên KNN",
                    "problem_md": """### Đề bài
Viết hàm `knn_scaling_impact(X_train, y_train, X_test, y_test, n_neighbors=3) -> dict`:
1. Huấn luyện `KNeighborsClassifier(n_neighbors=int(n_neighbors))` trên dữ liệu **thô** `(X_train, y_train)` và tính `raw_accuracy` trên `(X_test, y_test)`.
2. Huấn luyện `Pipeline([("scaler", StandardScaler()), ("knn", KNeighborsClassifier(n_neighbors=int(n_neighbors)))])` trên `(X_train, y_train)` và tính `scaled_accuracy` trên `(X_test, y_test)`.
3. Trả về dictionary gồm 3 khóa:
   - `"raw_accuracy"`: độ chính xác không chuẩn hóa (làm tròn 4 chữ số).
   - `"scaled_accuracy"`: độ chính xác có `StandardScaler` (làm tròn 4 chữ số).
   - `"improved"`: `bool(scaled_accuracy > raw_accuracy)`.""",
                    "starter_code": """import numpy as np
from sklearn.metrics import accuracy_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def knn_scaling_impact(X_train, y_train, X_test, y_test, n_neighbors=3) -> dict:
    # So sánh độ chính xác của KNN thô và KNN có StandardScaler trong Pipeline
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.metrics import accuracy_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def knn_scaling_impact(X_train, y_train, X_test, y_test, n_neighbors=3) -> dict:
    X_tr = np.asarray(X_train, dtype=float)
    y_tr = np.asarray(y_train, dtype=int)
    X_te = np.asarray(X_test, dtype=float)
    y_te = np.asarray(y_test, dtype=int)

    raw_knn = KNeighborsClassifier(n_neighbors=int(n_neighbors)).fit(X_tr, y_tr)
    raw_acc = float(accuracy_score(y_te, raw_knn.predict(X_te)))

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("knn", KNeighborsClassifier(n_neighbors=int(n_neighbors))),
    ]).fit(X_tr, y_tr)
    scaled_acc = float(accuracy_score(y_te, pipe.predict(X_te)))
    return {
        "raw_accuracy": round(raw_acc, 4),
        "scaled_accuracy": round(scaled_acc, 4),
        "improved": bool(scaled_acc > raw_acc),
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Đo `accuracy_score(y_te, model.predict(X_te))` cho cả 2 mô hình: KNN thô và Pipeline(StandardScaler -> KNN).",
                    "hint_level_2": "Nhớ ép kiểu `bool(scaled_acc > raw_acc)` để tránh trả về `np.bool_`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "Xtr = [[1000,0.0],[1100,0.1],[1200,1.0],[2000,0.0],[2100,0.05],[2200,0.95],[3000,1.0],[3100,0.9],[3200,0.0],[4000,1.0],[4100,0.95],[4200,0.1]]\nytr = [0,0,1,0,0,1,1,1,0,1,1,0]\nXte = [[1050,0.95],[2050,0.98],[3050,0.02],[4050,0.05]]\nprint(knn_scaling_impact(Xtr, ytr, Xte, [1,1,0,0], 3))",
                            "expected_output": "{'raw_accuracy': 0.0, 'scaled_accuracy': 1.0, 'improved': True}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: cột nhiễu thang nghìn làm KNN thô sai sạch (0%), Scaling cứu lên 100%",
                        },
                        {
                            "input_data": "print(knn_scaling_impact([[0,0],[0.2,0.1],[0.1,0.2],[5,5],[5.1,4.9],[4.9,5.2]], [0,0,0,1,1,1], [[0.1,0.1],[5.0,5.0]], [0,1], 3))",
                            "expected_output": "{'raw_accuracy': 1.0, 'scaled_accuracy': 1.0, 'improved': False}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: hai cột cùng thang đo nên cả hai đều đạt 100%",
                        },
                        {
                            "input_data": "Xtr = [[1000,0.0],[1100,0.1],[1200,1.0],[2000,0.0],[2100,0.05],[2200,0.95],[3000,1.0],[3100,0.9],[3200,0.0],[4000,1.0],[4100,0.95],[4200,0.1]]\nytr = [0,0,1,0,0,1,1,1,0,1,1,0]\nXte = [[1050,0.95],[2050,0.98],[3050,0.02],[4050,0.05]]\nprint(knn_scaling_impact(Xtr, ytr, Xte, [1,1,0,0], 5))",
                            "expected_output": "{'raw_accuracy': 0.25, 'scaled_accuracy': 1.0, 'improved': True}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: kiểm tra với k=5",
                        },
                        {
                            "input_data": "Xtr = [[10000,0.0],[10050,0.0],[10100,1.0],[20000,1.0],[20050,1.0],[20100,0.0]]\nytr = [0,0,1,1,1,0]\nprint(knn_scaling_impact(Xtr, ytr, [[10020,1.0],[20020,0.0]], [1,0], 3))",
                            "expected_output": "{'raw_accuracy': 0.0, 'scaled_accuracy': 1.0, 'improved': True}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: chênh lệch thang đo 10000x",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.12: Decision Tree Trực quan (Độ sâu & Feature Importance) vs Random Forest",
                    "problem_md": """### Đề bài
Mở rộng bài toán phân loại cây quyết định: viết hàm `compare_tree_and_forest(X_train, y_train, X_val, y_val, depths, random_state=42) -> dict`:
1. Với mỗi `d` trong `depths`, huấn luyện `DecisionTreeClassifier(max_depth=int(d), random_state=random_state)` trên `(X_train, y_train)` và đo độ chính xác trên `(X_val, y_val)`.
2. Chọn `best_depth` có `accuracy_score` trên tập Validation cao nhất (nếu hòa chọn `d` nhỏ hơn).
3. Từ cây tốt nhất (`best_tree`), trích xuất:
   - `"feature_importances"`: `[round(float(v), 4) for v in best_tree.feature_importances_]`
   - `"top_feature_idx"`: `int(np.argmax(best_tree.feature_importances_))` (chỉ số đặc trưng quyết định mạnh nhất).
4. Huấn luyện thêm `RandomForestClassifier(n_estimators=40, max_depth=best_depth, random_state=random_state)` trên `(X_train, y_train)` và đo `"rf_val_acc"` trên `(X_val, y_val)`.
5. Trả về dictionary gồm 5 khóa: `{"best_depth", "tree_val_acc", "top_feature_idx", "feature_importances", "rf_val_acc"}` (làm tròn 4 chữ số).""",
                    "starter_code": """import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.tree import DecisionTreeClassifier

def compare_tree_and_forest(X_train, y_train, X_val, y_val, depths, random_state=42) -> dict:
    # 1. Chọn best_depth cho DecisionTreeClassifier trên X_val
    # 2. Trích xuất feature_importances_ và top_feature_idx của cây tốt nhất
    # 3. Huấn luyện RandomForestClassifier(n_estimators=40, max_depth=best_depth, random_state=random_state)
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.tree import DecisionTreeClassifier

def compare_tree_and_forest(X_train, y_train, X_val, y_val, depths, random_state=42) -> dict:
    X_tr = np.asarray(X_train, dtype=float)
    y_tr = np.asarray(y_train, dtype=int)
    X_va = np.asarray(X_val, dtype=float)
    y_va = np.asarray(y_val, dtype=int)

    best_depth = None
    best_val_acc = None
    best_tree = None
    for d in depths:
        clf = DecisionTreeClassifier(max_depth=int(d), random_state=random_state)
        clf.fit(X_tr, y_tr)
        va_acc = float(accuracy_score(y_va, clf.predict(X_va)))
        if best_val_acc is None or va_acc > best_val_acc or (va_acc == best_val_acc and int(d) < best_depth):
            best_val_acc = va_acc
            best_depth = int(d)
            best_tree = clf

    importances = [round(float(v), 4) for v in best_tree.feature_importances_]
    top_feature_idx = int(np.argmax(best_tree.feature_importances_))

    rf = RandomForestClassifier(n_estimators=40, max_depth=best_depth, random_state=random_state)
    rf.fit(X_tr, y_tr)
    rf_val_acc = float(accuracy_score(y_va, rf.predict(X_va)))

    return {
        "best_depth": int(best_depth),
        "tree_val_acc": round(float(best_val_acc), 4),
        "top_feature_idx": top_feature_idx,
        "feature_importances": importances,
        "rf_val_acc": round(float(rf_val_acc), 4),
    }
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Giữ lại đối tượng `best_tree` tương ứng với `best_depth` (khi hòa độ chính xác thì ưu tiên độ sâu nhỏ hơn để tránh Overfitting).",
                    "hint_level_2": "Đọc `best_tree.feature_importances_` và dùng `int(np.argmax(...))` để lấy đặc trưng quan trọng nhất, sau đó fit `RandomForestClassifier(n_estimators=40, max_depth=best_depth, random_state=random_state)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "Xtr = [[1, 10], [2, 20], [3, 15], [4, 5], [8, 12], [9, 8], [10, 18], [11, 6]]\nytr = [0, 0, 0, 0, 1, 1, 1, 1]\nXva = [[2.5, 9], [9.5, 11]]\nprint(compare_tree_and_forest(Xtr, ytr, Xva, [0, 1], [1, 2, 3], 42))",
                            "expected_output": "{'best_depth': 1, 'tree_val_acc': 1.0, 'top_feature_idx': 0, 'feature_importances': [1.0, 0.0], 'rf_val_acc': 1.0}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: cột 0 tách hoàn hảo ở depth=1, Random Forest đạt 1.0",
                        },
                        {
                            "input_data": "Xtr = [[0, 0], [0, 1], [1, 0], [1, 1], [0.1, 0.1], [0.1, 0.9], [0.9, 0.1], [0.9, 0.9]]\nytr = [0, 1, 1, 0, 0, 1, 1, 0]\nXva = [[0.05, 0.05], [0.05, 0.95], [0.95, 0.05], [0.95, 0.95]]\nprint(compare_tree_and_forest(Xtr, ytr, Xva, [0, 1, 1, 0], [1, 2, 3], 42))",
                            "expected_output": "{'best_depth': 2, 'tree_val_acc': 1.0, 'top_feature_idx': 1, 'feature_importances': [0.0, 1.0], 'rf_val_acc': 1.0}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: bài toán phi tuyến XOR cần depth=2",
                        },
                        {
                            "input_data": "Xtr = [[5, 1], [5, 2], [5, 3], [5, 4], [5, 10], [5, 11], [5, 12], [5, 13]]\nytr = [0, 0, 0, 0, 1, 1, 1, 1]\nXva = [[5, 2.5], [5, 11.5]]\nprint(compare_tree_and_forest(Xtr, ytr, Xva, [0, 1], [1, 2], 42))",
                            "expected_output": "{'best_depth': 1, 'tree_val_acc': 1.0, 'top_feature_idx': 1, 'feature_importances': [0.0, 1.0], 'rf_val_acc': 1.0}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: đặc trưng thứ 2 (idx=1) quyết định 100%",
                        },
                        {
                            "input_data": "Xtr = [[1, 1], [2, 1], [1, 2], [2, 2], [1, 9], [2, 9], [9, 1], [9, 2], [9, 9], [8, 9], [9, 8], [8, 8]]\nytr = [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0]\nXva = [[1.5, 1.5], [1.5, 9.0], [9.0, 1.5], [8.5, 8.5]]\nprint(compare_tree_and_forest(Xtr, ytr, Xva, [0, 1, 1, 0], [1, 2, 3], 42))",
                            "expected_output": "{'best_depth': 2, 'tree_val_acc': 1.0, 'top_feature_idx': 1, 'feature_importances': [0.0833, 0.9167], 'rf_val_acc': 1.0}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: 4 cụm phi tuyến, kiểm tra feature_importances_ của 2 cột",
                        },
                    ],
                },
            ],
        },
        # =====================================================================
        # TOPIC G6-T4: Overfitting/Underfitting, Cross-Validation & Tuning
        # =====================================================================
        {
            "code": "G6-T4",
            "title": "Overfitting, Cross-Validation, Lưu Mô hình (joblib) & Dự án Customer Churn",
            "description": (
                "Hiểu sự đánh đổi Bias–Variance, chẩn đoán Underfitting/Overfitting với PolynomialFeatures, "
                "đánh giá khách quan bằng K-Fold Cross-Validation & GridSearchCV, tạo đặc trưng (Feature Engineering), "
                "lưu/tải mô hình bằng joblib để dự đoán dữ liệu mới và hoàn thành Dự án cuối khóa Customer Churn Prediction."
            ),
            "order_index": 4,
            "prerequisites": ["G6-T3"],
            "lessons": [
                {
                    "title": "Bài 6.7: Đánh đổi Bias–Variance, Underfitting vs Overfitting & PolynomialFeatures",
                    "order_index": 1,
                    "estimated_minutes": 34,
                    "content_md": """# Đánh đổi Bias–Variance, Underfitting vs Overfitting & `PolynomialFeatures`

## 1. Giải thích bản chất
Mục tiêu tối thượng của Machine Learning **không phải** là đạt 100% trên tập huấn luyện, mà là **tổng quát hóa tốt trên dữ liệu chưa từng thấy**. Mọi sai số dự đoán đều bắt nguồn từ sự đánh đổi giữa **Bias (Độ chệch)** và **Variance (Phương sai)**:

| Trạng thái mô hình | Đặc điểm Bias / Variance | Dấu hiệu trên Train & Test Score | Nguyên nhân & Cách khắc phục |
|---|---|---|---|
| **Underfitting** (Chưa khớp / Học nông) | **High Bias**, Low Variance | **Cả Train và Test đều thấp** | Mô hình quá đơn giản (ví dụ dùng đường thẳng `degree=1` cho dữ liệu parabol, `Ridge` có `alpha` quá lớn, `Tree` có `max_depth=1`). *Khắc phục:* tăng độ phức tạp, thêm đặc trưng hữu ích (`PolynomialFeatures`), giảm điều chuẩn. |
| **Good Fit** (Vừa khớp) | Cân bằng Bias & Variance | **Train cao và Test cũng cao**, khoảng cách nhỏ | Mô hình nắm bắt đúng quy luật gốc mà bỏ qua nhiễu ngẫu nhiên. |
| **Overfitting** (Quá khớp / Học vẹt) | Low Bias, **High Variance** | **Train rất cao (~1.0), nhưng Test tụt mạnh** (khoảng cách lớn!) | Mô hình quá phức tạp so với lượng dữ liệu (ví dụ đa thức `degree=12` trên 15 điểm, `Tree` sâu vô hạn, `KNN` với `k=1`). *Khắc phục:* thu thập thêm dữ liệu, giảm độ phức tạp (`max_depth`, `degree`), tăng **Regularization** (`Ridge alpha`). |

### Mở rộng đặc trưng phi tuyến với `PolynomialFeatures`
Khi quan hệ thực tế là đường cong (ví dụ $y \\approx x^2$), `LinearRegression` thuần chỉ vẽ được đường thẳng (`degree=1` → Underfitting).
`PolynomialFeatures(degree=d)` tạo thêm các cột lũy thừa và tích chéo $[1, x, x^2, \\dots, x^d]$, giúp `LinearRegression` học được đường cong bậc $d$ ngay trong một `Pipeline`:
- `degree = 1`: đường thẳng → **Underfitting** trên dữ liệu bậc 2.
- `degree = 2`: parabol → **Good Fit**!
- `degree = 5` (trên ít điểm nhiễu): đường cong uốn lượn dữ dội để đi qua từng điểm nhiễu → **Train $R^2 = 1.0$ nhưng Test $R^2$ âm nặng (Overfitting)!**

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

# Dữ liệu tuân theo parabol y = x^2 kèm nhiễu nhẹ
X_train = np.array([[-2.0], [-1.2], [-0.4], [0.4], [1.2], [2.0]])
y_train = np.array([4.8, 0.6, 1.2, -0.8, 2.4, 3.1])
X_test = np.array([[-1.6], [0.0], [1.6], [2.4]])
y_test = np.array([2.56, 0.0, 2.56, 5.76])

for deg in [1, 2, 5]:
    pipe = Pipeline([
        ("poly", PolynomialFeatures(degree=deg)),
        ("lr", LinearRegression()),
    ])
    pipe.fit(X_train, y_train)
    tr_r2 = float(r2_score(y_train, pipe.predict(X_train)))
    te_r2 = float(r2_score(y_test, pipe.predict(X_test)))
    print(f"Degree={deg} | Train R2={tr_r2:7.4f} | Test R2={te_r2:8.4f}")

# Kiểm soát Overfitting của degree=5 bằng StandardScaler + Ridge(alpha=2.0)
reg_pipe = Pipeline([
    ("poly", PolynomialFeatures(degree=5, include_bias=False)),
    ("scaler", StandardScaler()),
    ("ridge", Ridge(alpha=2.0)),
])
reg_pipe.fit(X_train, y_train)
print(
    f"Degree=5 + Ridge | Train R2={float(r2_score(y_train, reg_pipe.predict(X_train))):7.4f} "
    f"| Test R2={float(r2_score(y_test, reg_pipe.predict(X_test))):8.4f}"
)
```

**Output dự kiến:**
```text
Degree=1 | Train R2= 0.0190 | Test R2= -0.3924
Degree=2 | Train R2= 0.7600 | Test R2=  0.9732
Degree=5 | Train R2= 1.0000 | Test R2=-17.9232
Degree=5 + Ridge | Train R2= 0.7789 | Test R2=  0.8624
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Dùng `PolynomialFeatures(degree=...)` bậc cao trên nhiều cột đặc trưng:** Với `10` đặc trưng và `degree=4`, số cột bùng nổ lên tới `1001` cột (**Curse of Dimensionality**), gây Overfitting nặng và chậm máy. Luôn kiểm tra `shape` và kết hợp với `StandardScaler` + `Ridge`!
- **Bỏ qua cột bias trùng lặp:** `PolynomialFeatures` mặc định có `include_bias=True` (tạo thêm cột toàn số `1`). Khi đứng trước `StandardScaler` + `Ridge`/`LinearRegression`, nên đặt `include_bias=False` vì mô hình tuyến tính đã có sẵn `intercept_`.
- **Chẩn đoán sai bằng cách chỉ xem Train score:** Một mô hình có `Train Accuracy = 99%` chưa nói lên điều gì nếu chưa đặt cạnh `Validation/Test Accuracy`. Luôn theo dõi **cả 2 đường cong Train & Validation**!
""",
                },
                {
                    "title": "Bài 6.8: K-Fold CV, GridSearchCV, Lưu Mô hình (joblib) & Dự án Customer Churn",
                    "order_index": 2,
                    "estimated_minutes": 40,
                    "content_md": """# K-Fold Cross-Validation, Tinh chỉnh Siêu tham số & Quy trình ML Chuẩn ngành

## 1. Giải thích bản chất
Nếu bạn chỉ chia 1 lần Train/Test và thử hàng chục giá trị siêu tham số (`alpha`, `k`, `max_depth`) rồi chọn bộ nào cho điểm cao nhất **trên tập Test**, bạn đã vô tình gây ra **Validation Leakage (Overfit vào tập Test)**! Khi đó tập Test không còn phản ánh năng lực thật trên dữ liệu mới nữa.

### Giải pháp chuẩn ngành: Chia 3 phần & K-Fold Cross-Validation
1. **Khóa kín tập Test (`X_test, y_test`)** ngay từ đầu bằng `train_test_split`. Tuyệt đối **không chạm vào tập Test** trong suốt quá trình chọn mô hình và tinh chỉnh siêu tham số!
2. Trên **tập Train (`X_train, y_train`)**, sử dụng **K-Fold Cross-Validation** (thường $K = 5$ hoặc $K = 10$):
   - Chia `X_train` thành $K$ phần (fold) đều nhau.
   - Lặp $K$ vòng: mỗi vòng lấy $K - 1$ fold để huấn luyện và 1 fold còn lại để đánh giá validation.
   - Kết quả là **trung bình (`mean`)** và **độ lệch chuẩn (`std`)** của $K$ điểm số — vừa tận dụng 100% dữ liệu Train, vừa đánh giá ổn định hơn nhiều so với 1 lần chia ngẫu nhiên duy nhất!
3. **Bắt buộc đặt `Pipeline` bên trong `cross_val_score` / `GridSearchCV`:**
   - Ở mỗi vòng fold, `Pipeline` tự động fit `StandardScaler` **chỉ trên $K-1$ fold huấn luyện** và `transform` trên fold validation. Nhờ vậy, không có dù chỉ 1 bit rò rỉ dữ liệu giữa các fold!

### Quy ước `scoring` âm trong scikit-learn (`neg_mean_squared_error`)
Trong scikit-learn, mọi công cụ tìm kiếm (`cross_val_score`, `GridSearchCV`) đều tuân theo quy ước thống nhất: **"Điểm càng CAO càng TỐT" (higher is better)**.
- Với `accuracy`, `f1`, `r2`: giá trị lớn hơn là tốt hơn nên dùng trực tiếp `"accuracy"`, `"f1"`, `"r2"`.
- Với các hàm **lỗi** (MSE, MAE — nhỏ hơn mới tốt hơn): scikit-learn nhân thêm dấu trừ (`"neg_mean_squared_error"`, `"neg_mean_absolute_error"`).
- Do đó, khi đổi `neg_mean_squared_error` về RMSE dương trên từng fold, ta viết: `fold_rmses = np.sqrt(-scores)`!

### Tinh chỉnh siêu tham số tự động với `GridSearchCV`
Thay vì viết vòng lặp lồng nhau thủ công, `GridSearchCV` nhận một `Pipeline` và lưới tham số `param_grid` (dùng cú pháp hai dấu gạch dưới `<tên_bước>__<tên_tham_số>`, ví dụ `"ridge__alpha": [0.1, 1.0, 10.0]`):
- Tự động chạy K-Fold CV cho mọi tổ hợp.
- Lưu bộ tốt nhất ở `grid.best_params_`, `grid.best_score_`.
- Tự động huấn luyện lại (refit) mô hình tốt nhất trên **toàn bộ `X_train, y_train`** thành `grid.best_estimator_` để bạn đánh giá **1 lần cuối cùng** trên `X_test, y_test`!

## 2. Cú pháp & Code mẫu (scikit-learn)

```python
import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Tập dữ liệu phân loại 2 lớp có 2 điểm nhiễu nhãn
X = np.array([
    [-5, -5], [-4, -4.5], [-4.5, -4], [-3, -3.5], [-3.5, -3],
    [-2, -2], [-2.5, -2.5], [-1.5, -2], [-2, -1.5], [-3, -2],
    [5, 5],   [4, 4.5],   [4.5, 4],   [3, 3.5],   [3.5, 3],
    [2, 2],   [2.5, 2.5], [1.5, 2],   [2, 1.5],   [3, 2],
], dtype=float)
y = np.array([0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1])

# Bước 1: Tách và khóa kín tập Test (20%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Bước 2: Dùng Pipeline + GridSearchCV trên X_train (tuyệt đối chống Leakage!)
pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("knn", KNeighborsClassifier()),
])
cv = KFold(n_splits=4, shuffle=True, random_state=42)
grid = GridSearchCV(
    estimator=pipe,
    param_grid={"knn__n_neighbors": [1, 3, 5]},
    cv=cv,
    scoring="accuracy",
)
grid.fit(X_train, y_train)

print("Siêu tham số tốt nhất:", grid.best_params_)
print(f"Điểm CV trung bình   : {float(grid.best_score_):.4f}")

# Bước 3: Đánh giá 1 lần cuối cùng trên tập Test chưa từng chạm tới
y_pred = grid.best_estimator_.predict(X_test)
print(f"Test Accuracy={float(accuracy_score(y_test, y_pred)):.4f} | Test F1={float(f1_score(y_test, y_pred)):.4f}")
```

**Output dự kiến:**
```text
Siêu tham số tốt nhất: {'knn__n_neighbors': 3}
Điểm CV trung bình   : 0.8750
Test Accuracy=1.0000 | Test F1=1.0000
```

## 3. Lỗi thường gặp (Pitfalls) & Mẹo tối ưu (Best Practices)
- **Sai cú pháp `param_grid` trong `Pipeline`:** Viết `{"n_neighbors": [1, 3, 5]}` sẽ văng `ValueError: Invalid parameter 'n_neighbors' for estimator Pipeline`. Bắt buộc phải gắn tiền tố tên bước kèm **hai dấu gạch dưới**: `{"knn__n_neighbors": [1, 3, 5]}`.
- **Quên `shuffle=True` trong `KFold` khi dữ liệu đang xếp theo nhãn:** Nếu nửa đầu mảng toàn lớp `0` và nửa sau toàn lớp `1`, `KFold(shuffle=False)` sẽ tạo ra những fold chỉ có 1 lớp duy nhất! Hãy đặt `KFold(n_splits=5, shuffle=True, random_state=42)` (hoặc `StratifiedKFold` cho phân loại).
- **Quên đổi dấu khi dùng `neg_mean_squared_error`:** Lấy `np.sqrt(scores)` trực tiếp trên số âm sẽ trả ra `nan`! Luôn viết `np.sqrt(-scores)`.

## 4. Lưu & Tải Mô hình (Model Persistence với `joblib`) và Dự đoán Dữ liệu Mới
Một dự án Machine Learning thực tế **chưa hoàn chỉnh** nếu chỉ in ra độ chính xác trong Notebook. Để đưa vào ứng dụng Web/API dự đoán khách hàng mới, ta cần:
1. **Tạo đặc trưng nhất quán (Feature Engineering):** Viết hàm biến đổi dùng chung cho cả dữ liệu huấn luyện và khách hàng mới (ví dụ `total_spend = tenure_months * monthly_fee`, `tickets_per_month = support_tickets / max(tenure_months, 1)`).
2. **Lưu toàn bộ `Pipeline` (cả Scaler lẫn Classifier) bằng `joblib.dump`:** Tránh lỗi lệch thang đo khi triển khai.
3. **Tải lại mô hình bằng `joblib.load` và gọi `.predict()` / `.predict_proba()` trên dữ liệu khách hàng mới.**

```python
import io
import joblib
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Ví dụ tối giản chạy độc lập (trong dự án thật, thay model bằng grid.best_estimator_)
X_sample = np.array([[10, 0.8], [15, 0.7], [80, 0.2], [85, 0.15]])
y_sample = np.array([0, 0, 1, 1])
X_new = np.array([[12, 0.75], [82, 0.18]])
best_model = Pipeline([
    ("scaler", StandardScaler()),
    ("knn", KNeighborsClassifier(n_neighbors=1)),
]).fit(X_sample, y_sample)

# Lưu toàn bộ Pipeline đã huấn luyện (dùng tên file 'churn_model.joblib' hoặc io.BytesIO)
buffer = io.BytesIO()
joblib.dump(best_model, buffer)

# Ở dịch vụ dự đoán (Inference API): tải lại Pipeline và dự đoán khách hàng mới
buffer.seek(0)
loaded_model = joblib.load(buffer)
new_preds = loaded_model.predict(X_new)
print("Dự đoán sau khi load joblib:", new_preds.tolist())
```
""",
                },
            ],
            "questions": [
                # --- 6 THEORY QUESTIONS ---
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Một mô hình đạt **`Train Accuracy = 0.99`** nhưng **`Validation Accuracy = 0.62`**. Mô hình đang gặp tình trạng nào?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "**Underfitting** (High Bias — mô hình quá đơn giản so với dữ liệu)", "distractor_error_type": "concept"},
                        {"key": "B", "text": "**Overfitting** (High Variance — học vẹt dữ liệu huấn luyện)", "distractor_error_type": None},
                        {"key": "C", "text": "**Good Fit** vì điểm trên tập Train đạt mức gần như tuyệt đối", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Thiếu số vòng lặp huấn luyện nên mô hình chưa kịp hội tụ ổn định", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "Train rất cao nhưng Validation/Test tụt sâu (khoảng cách lớn) là dấu hiệu kinh điển của Overfitting (High Variance).",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 1,
                    "prompt_md": "Dấu hiệu nào cho thấy một mô hình đang bị **Underfitting (High Bias)**?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Cả điểm trên tập Train lẫn điểm trên tập Validation/Test đều thấp", "distractor_error_type": None},
                        {"key": "B", "text": "Điểm Train đạt `1.00`, còn điểm Test tụt xuống `0.55`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Điểm Train đạt `0.92` và điểm Test giữ mức cao `0.91`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Thời gian huấn luyện trên tập Train kéo dài quá lâu", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Underfitting xảy ra khi mô hình quá đơn giản không đủ sức biểu diễn quy luật dữ liệu, khiến sai số cao ngay cả trên tập Train lẫn Test.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Tại sao trong scikit-learn, tham số `scoring` của `cross_val_score` cho sai số hồi quy lại có tên là **`'neg_mean_squared_error'`** (giá trị âm)?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Vì bình phương sai số trên tập kiểm thử có thể mang dấu âm khi mô hình dự đoán kém hơn giá trị trung bình", "distractor_error_type": "concept"},
                        {"key": "B", "text": "Để thống nhất quy ước 'điểm càng cao càng tốt' trên toàn bộ công cụ tối ưu hóa như `GridSearchCV`", "distractor_error_type": None},
                        {"key": "C", "text": "Để tránh lỗi tràn số thực (overflow) khi tính bình phương sai số trên dữ liệu lớn", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì hàm `cross_val_score` trong scikit-learn chỉ hỗ trợ tối thiểu hóa hàm lỗi dương bằng cách tự nhân `-1`", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "B",
                    "explanation_md": "scikit-learn thống nhất mọi hàm `scoring` theo quy ước higher-is-better, nên các hàm mất mát (nhỏ hơn = tốt hơn) được đảo dấu thành số âm.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "concept_mcq",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Vì sao ta phải đưa `Pipeline([('scaler', StandardScaler()), ('clf', ...)])` vào `cross_val_score` thay vì chuẩn hóa `X_train` một lần trước khi chạy `cross_val_score`?",
                    "code_snippet": None,
                    "options_json": [
                        {"key": "A", "text": "Để mỗi fold chỉ fit `StandardScaler` trên `K-1` fold huấn luyện, ngăn rò rỉ thống kê từ fold validation", "distractor_error_type": None},
                        {"key": "B", "text": "Vì `cross_val_score` chỉ nhận dữ liệu thô ban đầu và báo lỗi nếu đầu vào là mảng NumPy đã qua bước chuẩn hóa", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Để bỏ qua bước `transform` lặp lại ở từng vòng kiểm thử, giúp giảm thời gian chạy", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Vì lớp `StandardScaler` bắt buộc phải nằm trong `Pipeline` thì mới lưu được `mean_` và `scale_` để dự đoán", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Nếu chuẩn hóa `X_train` trước CV, fold validation ở mỗi vòng đã góp phần tính `mean/std` của phần train (Data Leakage trong CV). Dùng `Pipeline` loại bỏ hoàn toàn lỗi này.",
                    "primary_error_type": "concept",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 2,
                    "prompt_md": "Cho `X_train` gồm 100 mẫu và ta chạy 5-Fold Cross-Validation (`KFold(n_splits=5)`). Trong **mỗi vòng lặp**, mô hình được huấn luyện trên bao nhiêu mẫu và đánh giá trên bao nhiêu mẫu?",
                    "code_snippet": "kf = KFold(n_splits=5, shuffle=True, random_state=42)\nscores = cross_val_score(pipe, X_train, y_train, cv=kf)",
                    "options_json": [
                        {"key": "A", "text": "Huấn luyện 50 mẫu, đánh giá 50 mẫu", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "Huấn luyện 20 mẫu, đánh giá 80 mẫu", "distractor_error_type": "logic"},
                        {"key": "C", "text": "Huấn luyện 80 mẫu, đánh giá 20 mẫu", "distractor_error_type": None},
                        {"key": "D", "text": "Huấn luyện 100 mẫu, đánh giá 20 mẫu", "distractor_error_type": "concept"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "100 mẫu chia làm 5 fold (mỗi fold 20 mẫu). Mỗi vòng lấy 4 fold (80 mẫu) làm train và 1 fold (20 mẫu) làm validation.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "theory",
                    "difficulty_weight": 3,
                    "prompt_md": "Với lưới `param_grid = {'poly__degree': [1, 2, 3], 'ridge__alpha': [0.1, 1.0, 10.0, 100.0]}` và `cv=5`, `GridSearchCV` sẽ thực hiện tổng cộng bao nhiêu lần huấn luyện `.fit()` trong giai đoạn Cross-Validation (chưa tính 1 lần `refit` cuối cùng)?",
                    "code_snippet": "grid = GridSearchCV(pipe, param_grid, cv=5)",
                    "options_json": [
                        {"key": "A", "text": "`12` lần", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`35` lần", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`60` lần", "distractor_error_type": None},
                        {"key": "D", "text": "`17` lần", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "Có `3 × 4 = 12` tổ hợp siêu tham số; mỗi tổ hợp chạy qua `5` fold → tổng cộng `12 × 5 = 60` lần fit CV (cộng 1 lần refit cuối là 61).",
                    "primary_error_type": "code_tracing",
                },
                # --- 6 CODE QUESTIONS ---
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Khi truyền 1 đặc trưng `X = [[2], [3]]` vào `PolynomialFeatures(degree=2, include_bias=False)`, mảng đầu ra có những cột nào?",
                    "code_snippet": "from sklearn.preprocessing import PolynomialFeatures\npoly = PolynomialFeatures(degree=2, include_bias=False)\nprint(poly.fit_transform([[2], [3]]).tolist())",
                    "options_json": [
                        {"key": "A", "text": "`[[2.0, 4.0], [3.0, 9.0]]`", "distractor_error_type": None},
                        {"key": "B", "text": "`[[1.0, 2.0, 4.0], [1.0, 3.0, 9.0]]`", "distractor_error_type": "code_tracing"},
                        {"key": "C", "text": "`[[4.0], [9.0]]`", "distractor_error_type": "concept"},
                        {"key": "D", "text": "`[[2.0, 4.0, 8.0], [3.0, 9.0, 27.0]]`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "`degree=2` với `include_bias=False` sinh ra `[x, x^2]`, tức `[[2.0, 4.0], [3.0, 9.0]]`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "code_tracing",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Giả sử `cross_val_score(..., scoring='neg_mean_squared_error')` trả về `scores = np.array([-4.0, -9.0, -16.0])`. Giá trị `mean_rmse` được tính ở dòng 2 bằng bao nhiêu?",
                    "code_snippet": "scores = np.array([-4.0, -9.0, -16.0])\nmean_rmse = float(np.mean(np.sqrt(-scores)))\nprint(mean_rmse)",
                    "options_json": [
                        {"key": "A", "text": "`-3.0`", "distractor_error_type": "code_tracing"},
                        {"key": "B", "text": "`9.6667`", "distractor_error_type": "logic"},
                        {"key": "C", "text": "`3.0`", "distractor_error_type": None},
                        {"key": "D", "text": "`nan`", "distractor_error_type": "code_tracing"},
                    ],
                    "correct_answer": "C",
                    "explanation_md": "`-scores` là `[4.0, 9.0, 16.0]`, lấy căn bậc hai được RMSE từng fold là `[2.0, 3.0, 4.0]`, trung bình là `(2 + 3 + 4) / 3 = 3.0`.",
                    "primary_error_type": "code_tracing",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 2,
                    "prompt_md": "Đoạn code dưới đây văng `ValueError: Invalid parameter 'alpha' for estimator Pipeline`. Sửa `param_grid` thế nào cho đúng?",
                    "code_snippet": "pipe = Pipeline([('scaler', StandardScaler()), ('ridge', Ridge())])\ngrid = GridSearchCV(pipe, param_grid={'alpha': [0.1, 1.0, 10.0]}, cv=5)\ngrid.fit(X_train, y_train)",
                    "options_json": [
                        {"key": "A", "text": "Đổi khóa thành `'ridge__alpha'` (tên bước + hai dấu gạch dưới + tên tham số)", "distractor_error_type": None},
                        {"key": "B", "text": "Đổi khóa thành `'ridge.alpha'` (dùng dấu chấm như truy cập thuộc tính)", "distractor_error_type": "syntax"},
                        {"key": "C", "text": "Đổi khóa thành `'scaler__alpha'` để áp điều chuẩn ngay ở bước tiền xử lý", "distractor_error_type": "logic"},
                        {"key": "D", "text": "Bỏ `Pipeline` và truyền thẳng danh sách các bước vào `GridSearchCV`", "distractor_error_type": "application"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Trong `Pipeline`, tham số của bước con được truy cập theo cú pháp `<step_name>__<param_name>`, ở đây là `'ridge__alpha'`.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "find_bug",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Đoạn code dưới đây chạy CV để chọn `k` tốt nhất cho KNN nhưng đang phạm lỗi nghiêm trọng về phương pháp luận đánh giá. Lỗi ở đâu?",
                    "code_snippet": "for k in [1, 3, 5, 7]:\n    pipe = Pipeline([('scaler', StandardScaler()), ('knn', KNeighborsClassifier(n_neighbors=k))])\n    pipe.fit(X_train, y_train)\n    acc = accuracy_score(y_test, pipe.predict(X_test))\n    # chọn k có acc cao nhất trên X_test",
                    "options_json": [
                        {"key": "A", "text": "Dùng `X_test, y_test` để chọn `k` gây rò rỉ tập kiểm thử; nên dùng CV trên `X_train` rồi đánh giá cuối trên `X_test`", "distractor_error_type": None},
                        {"key": "B", "text": "Thiếu `PolynomialFeatures` trước `KNeighborsClassifier` nên mô hình không tạo được ranh giới quyết định phi tuyến khi đổi `k`", "distractor_error_type": "concept"},
                        {"key": "C", "text": "Giá trị `n_neighbors` chỉ nên là số chẵn để giảm phương sai và tránh khớp nhiễu ở biên quyết định", "distractor_error_type": "concept"},
                        {"key": "D", "text": "Chưa gọi `pipe.fit(X_test, y_test)` trước khi đo `accuracy_score` nên điểm trên tập kiểm thử chưa được cập nhật", "distractor_error_type": "logic"},
                    ],
                    "correct_answer": "A",
                    "explanation_md": "Tập Test phải được giữ nguyên chưa từng chạm tới trong quá trình chọn siêu tham số; hãy dùng `cross_val_score` hoặc tập Validation tách từ `X_train` để chọn `k`.",
                    "primary_error_type": "logic",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 1,
                    "prompt_md": "Điền tên hàm đánh giá chéo trong `sklearn.model_selection` vào chỗ `___`:",
                    "code_snippet": "from sklearn.model_selection import ___\nscores = ___(pipe, X_train, y_train, cv=5, scoring='accuracy')",
                    "options_json": None,
                    "correct_answer": "cross_val_score",
                    "explanation_md": "`sklearn.model_selection.cross_val_score` tự động chạy K-Fold Cross-Validation và trả về mảng điểm số từng fold.",
                    "primary_error_type": "syntax",
                },
                {
                    "question_type": "fill_in_code",
                    "skill_dimension": "code",
                    "difficulty_weight": 3,
                    "prompt_md": "Điền tên thuộc tính của `GridSearchCV` chứa **mô hình tốt nhất đã được huấn luyện lại trên toàn bộ `X_train`** vào chỗ `___`:",
                    "code_snippet": "grid.fit(X_train, y_train)\ny_pred = grid.___.predict(X_test)",
                    "options_json": None,
                    "correct_answer": "best_estimator_",
                    "explanation_md": "Sau khi `.fit()`, `GridSearchCV` (với `refit=True` mặc định) lưu bộ ước lượng tốt nhất đã refit ở thuộc tính `grid.best_estimator_`.",
                    "primary_error_type": "syntax",
                },
            ],
            "coding_exercises": [
                {
                    "title": "Bài tập 6.13: Chẩn đoán Underfitting / Good Fit / Overfitting với PolynomialFeatures",
                    "problem_md": """### Đề bài
Viết hàm `evaluate_polynomial_degree(X_train, y_train, X_test, y_test, degree) -> dict`:
1. Xây dựng `Pipeline([("poly", PolynomialFeatures(degree=int(degree))), ("lr", LinearRegression())])` và huấn luyện trên `(X_train, y_train)`.
2. Tính `train_r2` và `test_r2` bằng `r2_score`.
3. Chẩn đoán trạng thái `"status"` theo quy tắc:
   - Nếu `train_r2 < 0.70` và `test_r2 < 0.70` → `"underfitting"`
   - Ngược lại, nếu `(train_r2 - test_r2) > 0.15` → `"overfitting"`
   - Ngược lại → `"good_fit"`
4. Trả về dictionary `{"degree": int(degree), "train_r2": ..., "test_r2": ..., "status": ...}` với các điểm $R^2$ làm tròn 4 chữ số thập phân.""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures

def evaluate_polynomial_degree(X_train, y_train, X_test, y_test, degree) -> dict:
    # Fit Pipeline(PolynomialFeatures -> LinearRegression), tính train_r2/test_r2 và chẩn đoán status
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures

def evaluate_polynomial_degree(X_train, y_train, X_test, y_test, degree) -> dict:
    X_tr = np.asarray(X_train, dtype=float)
    y_tr = np.asarray(y_train, dtype=float)
    X_te = np.asarray(X_test, dtype=float)
    y_te = np.asarray(y_test, dtype=float)

    pipe = Pipeline([
        ("poly", PolynomialFeatures(degree=int(degree))),
        ("lr", LinearRegression()),
    ])
    pipe.fit(X_tr, y_tr)
    tr_r2 = float(r2_score(y_tr, pipe.predict(X_tr)))
    te_r2 = float(r2_score(y_te, pipe.predict(X_te)))
    if tr_r2 < 0.70 and te_r2 < 0.70:
        status = "underfitting"
    elif (tr_r2 - te_r2) > 0.15:
        status = "overfitting"
    else:
        status = "good_fit"
    return {
        "degree": int(degree),
        "train_r2": round(tr_r2, 4),
        "test_r2": round(te_r2, 4),
        "status": status,
    }
""",
                    "difficulty_weight": 1,
                    "hint_level_1": "Kết hợp `PolynomialFeatures(degree=int(degree))` và `LinearRegression()` trong một `Pipeline`.",
                    "hint_level_2": "Kiểm tra điều kiện `underfitting` trước (`tr_r2 < 0.70 and te_r2 < 0.70`), rồi mới kiểm tra `overfitting` (`tr_r2 - te_r2 > 0.15`).",
                    "primary_error_type": "logic",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "Xtr = [[-3.0],[-2.0],[-1.0],[0.0],[1.0],[2.0],[3.0]]\nytr = [9.2,3.8,1.3,-0.2,1.1,4.3,8.8]\nXte = [[-2.5],[-0.5],[0.5],[2.5]]\nyte = [6.25,0.25,0.25,6.25]\nprint(evaluate_polynomial_degree(Xtr, ytr, Xte, yte, 1))",
                            "expected_output": "{'degree': 1, 'train_r2': 0.0001, 'test_r2': -0.0699, 'status': 'underfitting'}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: bậc 1 khớp đường parabol -> underfitting",
                        },
                        {
                            "input_data": "Xtr = [[-3.0],[-2.0],[-1.0],[0.0],[1.0],[2.0],[3.0]]\nytr = [9.2,3.8,1.3,-0.2,1.1,4.3,8.8]\nXte = [[-2.5],[-0.5],[0.5],[2.5]]\nyte = [6.25,0.25,0.25,6.25]\nprint(evaluate_polynomial_degree(Xtr, ytr, Xte, yte, 2))",
                            "expected_output": "{'degree': 2, 'train_r2': 0.9961, 'test_r2': 0.9997, 'status': 'good_fit'}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: bậc 2 khớp đúng parabol -> good_fit",
                        },
                        {
                            "input_data": "Xtr = [[-2.0],[-1.2],[-0.4],[0.4],[1.2],[2.0]]\nytr = [4.8,0.6,1.2,-0.8,2.4,3.1]\nXte = [[-1.6],[0.0],[1.6],[2.4]]\nyte = [2.56,0.0,2.56,5.76]\nprint(evaluate_polynomial_degree(Xtr, ytr, Xte, yte, 5))",
                            "expected_output": "{'degree': 5, 'train_r2': 1.0, 'test_r2': -17.9232, 'status': 'overfitting'}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: bậc 5 trên 6 điểm nhiễu -> overfitting nặng",
                        },
                        {
                            "input_data": "print(evaluate_polynomial_degree([[-2],[-1],[0],[1],[2],[3]], [-8,-1,0,1,8,27], [[-1.5],[1.5],[2.5]], [-3.375,3.375,15.625], 3))",
                            "expected_output": "{'degree': 3, 'train_r2': 1.0, 'test_r2': 1.0, 'status': 'good_fit'}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: dữ liệu bậc 3 khớp hoàn hảo với degree=3",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.14: Đánh giá Hồi quy bằng K-Fold Cross-Validation trong Pipeline",
                    "problem_md": """### Đề bài
Viết hàm `kfold_cv_regression(X, y, alpha=1.0, n_splits=5) -> dict`:
1. Tạo `Pipeline([("scaler", StandardScaler()), ("ridge", Ridge(alpha=float(alpha)))])`.
2. Tạo `KFold(n_splits=int(n_splits), shuffle=True, random_state=42)`.
3. Chạy `cross_val_score(pipe, X_arr, y_arr, cv=kf, scoring="neg_mean_squared_error")`.
4. Chuyển điểm âm trên từng fold thành RMSE dương: `fold_rmses = np.sqrt(np.maximum(0.0, -neg_mse))`.
5. Trả về dictionary gồm 3 khóa:
   - `"mean_rmse"`: trung bình RMSE qua các fold (làm tròn 4 chữ số).
   - `"std_rmse"`: độ lệch chuẩn RMSE qua các fold (dùng `np.std`, làm tròn 4 chữ số).
   - `"fold_count"`: số fold (`int`).""",
                    "starter_code": """import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def kfold_cv_regression(X, y, alpha=1.0, n_splits=5) -> dict:
    # Đánh giá Pipeline(StandardScaler -> Ridge) bằng KFold CV và trả về mean/std RMSE
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def kfold_cv_regression(X, y, alpha=1.0, n_splits=5) -> dict:
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("ridge", Ridge(alpha=float(alpha))),
    ])
    kf = KFold(n_splits=int(n_splits), shuffle=True, random_state=42)
    neg_mse = cross_val_score(pipe, X_arr, y_arr, cv=kf, scoring="neg_mean_squared_error")
    fold_rmses = np.sqrt(np.maximum(0.0, -neg_mse))
    return {
        "mean_rmse": round(float(np.mean(fold_rmses)), 4),
        "std_rmse": round(float(np.std(fold_rmses)), 4),
        "fold_count": int(len(fold_rmses)),
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Đặt `scoring='neg_mean_squared_error'` trong `cross_val_score`, rồi đổi dấu `-neg_mse` trước khi lấy `np.sqrt(...)`.",
                    "hint_level_2": "Nhớ dùng `KFold(n_splits=int(n_splits), shuffle=True, random_state=42)` để kết quả tái lập chính xác.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "X = [[i, (i % 3) + 1.0] for i in range(1, 11)]\ny = [2.0 * x[0] + 1.5 * x[1] + 3.0 for x in X]\nprint(kfold_cv_regression(X, y, 0.0, 5))",
                            "expected_output": "{'mean_rmse': 0.0, 'std_rmse': 0.0, 'fold_count': 5}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: dữ liệu tuyến tính hoàn hảo với alpha=0.0",
                        },
                        {
                            "input_data": "X = [[i, (i % 3) + 1.0] for i in range(1, 11)]\ny = [2.0 * x[0] + 1.5 * x[1] + 3.0 for x in X]\nprint(kfold_cv_regression(X, y, 1.0, 5))",
                            "expected_output": "{'mean_rmse': 0.8719, 'std_rmse': 0.3389, 'fold_count': 5}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: cùng dữ liệu với Ridge alpha=1.0 và 5 folds",
                        },
                        {
                            "input_data": "X = [[1],[2],[3],[4],[5],[6],[7],[8]]\ny = [3.1, 4.9, 7.2, 8.8, 11.1, 12.9, 15.2, 16.8]\nprint(kfold_cv_regression(X, y, 0.5, 4))",
                            "expected_output": "{'mean_rmse': 0.3561, 'std_rmse': 0.146, 'fold_count': 4}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: 4-Fold CV với dữ liệu nhiễu nhẹ và alpha=0.5",
                        },
                        {
                            "input_data": "X = [[1],[2],[3],[4],[5],[6],[7],[8]]\ny = [3.1, 4.9, 7.2, 8.8, 11.1, 12.9, 15.2, 16.8]\nprint(kfold_cv_regression(X, y, 10.0, 4))",
                            "expected_output": "{'mean_rmse': 2.7343, 'std_rmse': 1.002, 'fold_count': 4}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: alpha=10.0 làm tăng mạnh RMSE trung bình",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.15: Tinh chỉnh Siêu tham số k của KNN bằng K-Fold Cross-Validation",
                    "problem_md": """### Đề bài
Viết hàm `tune_knn_with_cv(X, y, k_values, n_splits=5) -> dict`:
1. Dùng `KFold(n_splits=int(n_splits), shuffle=True, random_state=42)`.
2. Với mỗi `k` trong `k_values`, dựng `Pipeline([("scaler", StandardScaler()), ("knn", KNeighborsClassifier(n_neighbors=int(k)))])` và tính trung bình độ chính xác qua các fold bằng `cross_val_score(..., scoring="accuracy")`.
3. Chọn `best_k` có điểm CV trung bình cao nhất (nếu bằng nhau chọn `k` nhỏ hơn).
4. Trả về dictionary gồm 3 khóa:
   - `"best_k"`: `int(best_k)`.
   - `"best_cv_acc"`: điểm CV cao nhất làm tròn 4 chữ số.
   - `"scores"`: dictionary ánh xạ `int(k) -> round(cv_acc, 4)` cho từng `k` trong `k_values`.""",
                    "starter_code": """import numpy as np
from sklearn.model_selection import KFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def tune_knn_with_cv(X, y, k_values, n_splits=5) -> dict:
    # Chọn giá trị k tốt nhất cho Pipeline(StandardScaler -> KNN) bằng KFold CV
    pass
""",
                    "solution_code": """import numpy as np
from sklearn.model_selection import KFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def tune_knn_with_cv(X, y, k_values, n_splits=5) -> dict:
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    kf = KFold(n_splits=int(n_splits), shuffle=True, random_state=42)
    scores = {}
    best_k = None
    best_acc = None
    for k in k_values:
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("knn", KNeighborsClassifier(n_neighbors=int(k))),
        ])
        cv_acc = float(np.mean(cross_val_score(pipe, X_arr, y_arr, cv=kf, scoring="accuracy")))
        scores[int(k)] = round(cv_acc, 4)
        if best_acc is None or cv_acc > best_acc or (cv_acc == best_acc and int(k) < best_k):
            best_acc = cv_acc
            best_k = int(k)
    return {
        "best_k": int(best_k),
        "best_cv_acc": round(float(best_acc), 4),
        "scores": scores,
    }
""",
                    "difficulty_weight": 2,
                    "hint_level_1": "Đặt `StandardScaler()` và `KNeighborsClassifier(n_neighbors=int(k))` trong cùng một `Pipeline` trước khi truyền vào `cross_val_score`.",
                    "hint_level_2": "Khi hòa điểm `cv_acc == best_acc`, nhớ chọn `int(k) < best_k`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 20,
                    "test_cases": [
                        {
                            "input_data": "X = [[-5,-5],[-4,-4.5],[-4.5,-4],[-3,-3.5],[-3.5,-3],[-2,-2],[-2.5,-2.5],[-1.5,-2],[-2,-1.5],[-3,-2],[5,5],[4,4.5],[4.5,4],[3,3.5],[3.5,3],[2,2],[2.5,2.5],[1.5,2],[2,1.5],[3,2]]\ny = [0,0,0,0,1,0,0,0,0,0,1,1,1,1,0,1,1,1,1,1]\nprint(tune_knn_with_cv(X, y, [1, 3, 5], 5))",
                            "expected_output": "{'best_k': 3, 'best_cv_acc': 0.9, 'scores': {1: 0.8, 3: 0.9, 5: 0.9}}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: dữ liệu có 2 điểm nhiễu làm k=1 overfit (0.8), k=3 đạt 0.9",
                        },
                        {
                            "input_data": "X = [[-5,-5],[-4,-4.5],[-4.5,-4],[-3,-3.5],[-3.5,-3],[-2,-2],[-2.5,-2.5],[-1.5,-2],[-2,-1.5],[-3,-2],[5,5],[4,4.5],[4.5,4],[3,3.5],[3.5,3],[2,2],[2.5,2.5],[1.5,2],[2,1.5],[3,2]]\ny = [0]*10 + [1]*10\nprint(tune_knn_with_cv(X, y, [1, 3, 5], 5))",
                            "expected_output": "{'best_k': 1, 'best_cv_acc': 1.0, 'scores': {1: 1.0, 3: 1.0, 5: 1.0}}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: dữ liệu sạch tách biệt hoàn toàn, hòa điểm chọn k nhỏ nhất",
                        },
                        {
                            "input_data": "X = [[-5,-5],[-4,-4.5],[-4.5,-4],[-3,-3.5],[-3.5,-3],[-2,-2],[-2.5,-2.5],[-1.5,-2],[-2,-1.5],[-3,-2],[5,5],[4,4.5],[4.5,4],[3,3.5],[3.5,3],[2,2],[2.5,2.5],[1.5,2],[2,1.5],[3,2]]\ny = [0,0,0,0,1,0,0,0,0,0,1,1,1,1,0,1,1,1,1,1]\nprint(tune_knn_with_cv(X, y, [1, 5, 7], 4))",
                            "expected_output": "{'best_k': 5, 'best_cv_acc': 0.9, 'scores': {1: 0.8, 5: 0.9, 7: 0.9}}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: 4-Fold CV với lưới [1, 5, 7]",
                        },
                        {
                            "input_data": "X = [[i, 0] for i in range(12)]\ny = [0,0,0,0,0,0,1,1,1,1,1,1]\nprint(tune_knn_with_cv(X, y, [1, 3, 5], 4))",
                            "expected_output": "{'best_k': 5, 'best_cv_acc': 1.0, 'scores': {1: 0.8333, 3: 0.9167, 5: 1.0}}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: k=5 thắng rõ ràng ở vùng biên",
                        },
                    ],
                },
                {
                    "title": "Bài tập 6.16 (Capstone Cuối khóa): Dự đoán Khách hàng Rời bỏ Dịch vụ (Customer Churn Prediction)",
                    "problem_md": """### Đề bài Dự án Cuối khóa Lớp 6 *(End-to-End ML với Pandas, scikit-learn & joblib)*
Xây dựng trọn vẹn quy trình **Dự đoán Khách hàng Rời bỏ Dịch vụ (Customer Churn Prediction)** qua hàm `run_customer_churn_pipeline(records: list[dict], new_customers: list[dict], random_state: int = 42) -> dict`:
- Mỗi bản ghi trong `records` gồm: `tenure_months`, `monthly_fee`, `support_tickets`, `is_monthly_contract` và nhãn mất cân bằng `churn` (`0` = ở lại, `1` = rời bỏ).
- `new_customers` gồm các khách hàng mới (4 cột đặc trưng đầu, chưa có nhãn `churn`).

Thực hiện đủ **5 bước chuẩn kỹ sư ML**:
1. **Feature Engineering (Tạo đặc trưng):** Với cả `records` và `new_customers`, tạo 2 đặc trưng mới:
   - `total_spend = tenure_months * monthly_fee`
   - `tickets_per_month = support_tickets / np.maximum(tenure_months, 1.0)`
   Ghép thành ma trận 6 cột theo đúng thứ tự: `[tenure_months, monthly_fee, support_tickets, is_monthly_contract, total_spend, tickets_per_month]`.
2. **Chia tập phân tầng chống Data Leakage:** Tách `X, y` bằng `train_test_split(..., test_size=0.25, random_state=random_state, stratify=y)`.
3. **Xử lý dữ liệu mất cân bằng & So sánh mô hình bằng 3-Fold `StratifiedKFold` CV (`scoring="f1"`)** trên `(X_train, y_train)`:
   - `"logistic_balanced"`: `Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=random_state))])`
   - `"random_forest_balanced"`: `Pipeline([("clf", RandomForestClassifier(n_estimators=50, max_depth=4, class_weight="balanced", random_state=random_state))])`
   Chọn mô hình có trung bình CV F1 cao hơn (hòa giữ `"logistic_balanced"`).
4. **Refit & Lưu/Tải mô hình (`joblib`):** Huấn luyện lại `best_pipe` trên toàn bộ `(X_train, y_train)`, lưu ra `buf = io.BytesIO()` bằng **`joblib.dump(best_pipe, buf)`**, đặt `buf.seek(0)` và tải lại bằng **`loaded_pipe = joblib.load(buf)`**.
5. **Đánh giá Test & Dự đoán khách hàng mới:** Dùng `loaded_pipe` chấm `test_f1`, `test_recall` (với `zero_division=0`) trên `(X_test, y_test)` và dự đoán nhãn `new_preds` (`list[int]`) cho `new_customers`.

**Output:** Dictionary gồm 6 khóa: `{"best_model", "best_cv_f1", "test_f1", "test_recall", "new_preds", "persisted_bytes"}` (trong đó `persisted_bytes` = `int(buf.getbuffer().nbytes > 0)` — cờ nhị phân `1` xác nhận mô hình đã lưu thành công > 0 byte, tránh lệch kích thước pickle giữa các phiên bản scikit-learn/Python; các điểm số làm tròn 4 chữ số).""",
                    "starter_code": """import io
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def run_customer_churn_pipeline(records: list[dict], new_customers: list[dict], random_state: int = 42) -> dict:
    # 1. Feature Engineering (total_spend, tickets_per_month)
    # 2. Stratified train_test_split (test_size=0.25)
    # 3. 3-Fold StratifiedKFold CV (scoring='f1') giữa logistic_balanced & random_forest_balanced
    # 4. Refit, lưu/tải mô hình qua joblib.dump/load với io.BytesIO
    # 5. Đánh giá trên X_test và dự đoán new_customers bằng mô hình đã tải lại
    pass
""",
                    "solution_code": """import io
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def run_customer_churn_pipeline(records: list[dict], new_customers: list[dict], random_state: int = 42) -> dict:
    def _build_features(items: list[dict]) -> np.ndarray:
        df_local = pd.DataFrame(items)
        tenure = df_local["tenure_months"].astype(float).to_numpy()
        fee = df_local["monthly_fee"].astype(float).to_numpy()
        tickets = df_local["support_tickets"].astype(float).to_numpy()
        monthly_c = df_local["is_monthly_contract"].astype(float).to_numpy()
        total_spend = tenure * fee
        tickets_per_month = tickets / np.maximum(tenure, 1.0)
        return np.column_stack([tenure, fee, tickets, monthly_c, total_spend, tickets_per_month])

    X = _build_features(records)
    y = np.asarray([int(r["churn"]) for r in records], dtype=int)
    X_new = _build_features(new_customers)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=random_state, stratify=y
    )

    candidates = [
        (
            "logistic_balanced",
            Pipeline([
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=random_state)),
            ]),
        ),
        (
            "random_forest_balanced",
            Pipeline([
                ("clf", RandomForestClassifier(n_estimators=50, max_depth=4, class_weight="balanced", random_state=random_state)),
            ]),
        ),
    ]
    skf = StratifiedKFold(n_splits=3, shuffle=True, random_state=random_state)
    best_name = None
    best_pipe = None
    best_cv_f1 = None
    for name, pipe in candidates:
        cv_f1 = float(np.mean(cross_val_score(pipe, X_train, y_train, cv=skf, scoring="f1")))
        if best_cv_f1 is None or cv_f1 > best_cv_f1:
            best_cv_f1 = cv_f1
            best_name = name
            best_pipe = pipe

    best_pipe.fit(X_train, y_train)
    buf = io.BytesIO()
    joblib.dump(best_pipe, buf)
    buf.seek(0)
    loaded_pipe = joblib.load(buf)

    y_pred = loaded_pipe.predict(X_test)
    new_preds = [int(p) for p in loaded_pipe.predict(X_new)]
    return {
        "best_model": best_name,
        "best_cv_f1": round(float(best_cv_f1), 4),
        "test_f1": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "test_recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "new_preds": new_preds,
        "persisted_bytes": int(buf.getbuffer().nbytes > 0),
    }
""",
                    "difficulty_weight": 3,
                    "hint_level_1": "Viết hàm phụ `_build_features(items)` dùng chung cho cả `records` lẫn `new_customers` để đảm bảo 6 cột đặc trưng khớp thứ tự 100%.",
                    "hint_level_2": "Sau khi chọn `best_pipe` bằng `StratifiedKFold(n_splits=3, shuffle=True, random_state=random_state)`, gọi `best_pipe.fit(X_train, y_train)`, `joblib.dump(best_pipe, buf)`, `buf.seek(0)` và `loaded_pipe = joblib.load(buf)`.",
                    "primary_error_type": "application",
                    "time_limit_sec": 25,
                    "test_cases": [
                        {
                            "input_data": "recs = [{'tenure_months': 24 + (i % 6), 'monthly_fee': 45 + (i % 5), 'support_tickets': i % 2, 'is_monthly_contract': 0, 'churn': 0} for i in range(24)] + [{'tenure_months': 1 + (i % 3), 'monthly_fee': 90 + (i % 6), 'support_tickets': 5 + (i % 2), 'is_monthly_contract': 1, 'churn': 1} for i in range(8)]\nnew_c = [{'tenure_months': 28, 'monthly_fee': 46, 'support_tickets': 0, 'is_monthly_contract': 0}, {'tenure_months': 2, 'monthly_fee': 96, 'support_tickets': 6, 'is_monthly_contract': 1}]\nprint(run_customer_churn_pipeline(recs, new_c, 42))",
                            "expected_output": "{'best_model': 'logistic_balanced', 'best_cv_f1': 1.0, 'test_f1': 1.0, 'test_recall': 1.0, 'new_preds': [0, 1], 'persisted_bytes': 1}",
                            "is_hidden": False,
                            "order_index": 1,
                            "description": "Mẫu 1: dữ liệu Churn mất cân bằng tuyến tính (25% churn) -> logistic_balanced thắng & dự đoán đúng khách hàng mới",
                        },
                        {
                            "input_data": "nl_recs = [{'tenure_months': 12 + (i % 5), 'monthly_fee': 25 + (i % 4), 'support_tickets': 2, 'is_monthly_contract': 1, 'churn': 0} for i in range(12)] + [{'tenure_months': 12 + (i % 5), 'monthly_fee': 115 + (i % 4), 'support_tickets': 2, 'is_monthly_contract': 1, 'churn': 0} for i in range(12)] + [{'tenure_months': 12 + (i % 5), 'monthly_fee': 60 + (i % 4), 'support_tickets': 2, 'is_monthly_contract': 1, 'churn': 1} for i in range(8)]\nnl_new = [{'tenure_months': 14, 'monthly_fee': 26, 'support_tickets': 2, 'is_monthly_contract': 1}, {'tenure_months': 14, 'monthly_fee': 62, 'support_tickets': 2, 'is_monthly_contract': 1}, {'tenure_months': 14, 'monthly_fee': 117, 'support_tickets': 2, 'is_monthly_contract': 1}]\nprint(run_customer_churn_pipeline(nl_recs, nl_new, 42))",
                            "expected_output": "{'best_model': 'random_forest_balanced', 'best_cv_f1': 1.0, 'test_f1': 1.0, 'test_recall': 1.0, 'new_preds': [0, 1, 0], 'persisted_bytes': 1}",
                            "is_hidden": False,
                            "order_index": 2,
                            "description": "Mẫu 2: bài toán Churn phi tuyến (nhóm cước trung bình rời bỏ) -> random_forest_balanced thắng vượt trội",
                        },
                        {
                            "input_data": "recs = [{'tenure_months': 24 + (i % 6), 'monthly_fee': 45 + (i % 5), 'support_tickets': i % 2, 'is_monthly_contract': 0, 'churn': 0} for i in range(24)] + [{'tenure_months': 1 + (i % 3), 'monthly_fee': 90 + (i % 6), 'support_tickets': 5 + (i % 2), 'is_monthly_contract': 1, 'churn': 1} for i in range(8)]\nnew_c = [{'tenure_months': 2, 'monthly_fee': 96, 'support_tickets': 6, 'is_monthly_contract': 1}, {'tenure_months': 28, 'monthly_fee': 46, 'support_tickets': 0, 'is_monthly_contract': 0}]\nprint(run_customer_churn_pipeline(recs, new_c, 7))",
                            "expected_output": "{'best_model': 'logistic_balanced', 'best_cv_f1': 1.0, 'test_f1': 1.0, 'test_recall': 1.0, 'new_preds': [1, 0], 'persisted_bytes': 1}",
                            "is_hidden": True,
                            "order_index": 3,
                            "description": "Ẩn 1: seed=7 và đảo thứ tự khách hàng mới",
                        },
                        {
                            "input_data": "nl_recs = [{'tenure_months': 12 + (i % 5), 'monthly_fee': 25 + (i % 4), 'support_tickets': 2, 'is_monthly_contract': 1, 'churn': 0} for i in range(12)] + [{'tenure_months': 12 + (i % 5), 'monthly_fee': 115 + (i % 4), 'support_tickets': 2, 'is_monthly_contract': 1, 'churn': 0} for i in range(12)] + [{'tenure_months': 12 + (i % 5), 'monthly_fee': 60 + (i % 4), 'support_tickets': 2, 'is_monthly_contract': 1, 'churn': 1} for i in range(8)]\nnl_new = [{'tenure_months': 14, 'monthly_fee': 62, 'support_tickets': 2, 'is_monthly_contract': 1}, {'tenure_months': 14, 'monthly_fee': 117, 'support_tickets': 2, 'is_monthly_contract': 1}]\nprint(run_customer_churn_pipeline(nl_recs, nl_new, 7))",
                            "expected_output": "{'best_model': 'random_forest_balanced', 'best_cv_f1': 0.8889, 'test_f1': 1.0, 'test_recall': 1.0, 'new_preds': [1, 0], 'persisted_bytes': 1}",
                            "is_hidden": True,
                            "order_index": 4,
                            "description": "Ẩn 2: Churn phi tuyến với random_state=7",
                        },
                    ],
                },
            ],
        },
    ],
}
