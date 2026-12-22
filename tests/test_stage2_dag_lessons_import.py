import io
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import (
    Course,
    Lesson,
    MasterySnapshot,
    Topic,
    TopicPrerequisite,
    User,
)
from app.security import hash_password
from app.seed import SAMPLE_CURRICULUM_PATH, seed_initial_data
from app.services.dag_validator import (
    DAGCycleError,
    compute_blocking_factors,
    get_ancestors,
    get_descendants,
    topological_sort,
    validate_edge_addition,
)
from app.services.json_importer import (
    CurriculumImportError,
    export_course_to_dict,
    import_curriculum_json,
    load_curriculum_file,
)
from app.services.progress_service import (
    calculate_progress_percent,
    get_topic_progress,
    set_lesson_completion,
)


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_stage2.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    seed_initial_data(db)
    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.state.skip_db_init = True
    app.dependency_overrides[get_db] = override_get_db
    yield test_engine, TestingSessionLocal
    app.dependency_overrides.clear()
    app.state.skip_db_init = False
    test_engine.dispose()


@pytest.fixture()
def client(test_db):
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, username: str, password: str):
    res = client.post(
        "/auth/login",
        data={"username": username, "password": password},
        follow_redirects=False,
    )
    assert res.status_code == 303


# ---------------------------------------------------------------------------
# 1. Kiểm thử thuật toán Đồ thị Chủ đề Tiên quyết (dag_validator.py)
# ---------------------------------------------------------------------------
def test_dag_validator_rejects_self_loop_and_multi_hop_cycles():
    # Đồ thị kim cương chuẩn: 1 -> 2, 2 -> 3, 2 -> 4, 3 -> 4
    edges = [(1, 2), (2, 3), (2, 4), (3, 4)]
    labels = {1: "T1", 2: "T2", 3: "T3", 4: "T4"}

    # Tự lặp (Self-loop)
    ok_self, cycle_self, msg_self = validate_edge_addition(edges, 2, 2, nodes=[1, 2, 3, 4], label_lookup=labels)
    assert ok_self is False
    assert cycle_self == [2, 2]
    assert "T2" in msg_self

    # Cạnh trùng lặp
    ok_dup, _, msg_dup = validate_edge_addition(edges, 1, 2, nodes=[1, 2, 3, 4], label_lookup=labels)
    assert ok_dup is False
    assert "đã tồn tại" in msg_dup

    # Chu trình ngược nhiều bước: thêm 4 -> 1 tạo chu trình T1 -> T2 -> T3 -> T4 -> T1 (hoặc qua T2 -> T4)
    ok_cyc, cycle_path, msg_cyc = validate_edge_addition(edges, 4, 1, nodes=[1, 2, 3, 4], label_lookup=labels)
    assert ok_cyc is False
    assert cycle_path is not None
    assert cycle_path[0] == cycle_path[-1]
    assert "chu trình" in msg_cyc

    # Thêm đỉnh mới 5 phụ thuộc vào 4 là hợp lệ
    ok_valid, cycle_valid, err_valid = validate_edge_addition(edges, 4, 5, nodes=[1, 2, 3, 4, 5])
    assert ok_valid is True
    assert cycle_valid is None
    assert err_valid is None


def test_topological_sort_ancestors_and_blocking_factors():
    # Cây 8 chủ đề chuẩn của SmartLearn:
    # 1->2, 2->3, 2->4, 3->4, 4->5, 5->6, 6->7, 6->8, 7->8
    nodes = [1, 2, 3, 4, 5, 6, 7, 8]
    edges = [
        (1, 2),
        (2, 3),
        (2, 4),
        (3, 4),
        (4, 5),
        (5, 6),
        (6, 7),
        (6, 8),
        (7, 8),
    ]
    order = topological_sort(nodes, edges)
    assert order == [1, 2, 3, 4, 5, 6, 7, 8]

    assert get_ancestors(edges, 5) == {1, 2, 3, 4}
    assert get_descendants(edges, 4) == {5, 6, 7, 8}

    blocking = compute_blocking_factors(nodes, edges)
    # |V| = 8 => mẫu số = 7
    assert blocking[1] == 1.0  # Chặn cả 7 chủ đề phía sau
    assert blocking[4] == round(4 / 7, 4)  # Chặn {5, 6, 7, 8}
    assert blocking[8] == 0.0  # Đỉnh lá cuối

    with pytest.raises(DAGCycleError):
        topological_sort([1, 2, 3], [(1, 2), (2, 3), (3, 1)])


# ---------------------------------------------------------------------------
# 2. Kiểm thử Tiến độ bài giảng P(t) tách rời Năng lực M(t)
# ---------------------------------------------------------------------------
def test_lesson_progress_formula_and_independence_from_mastery(test_db):
    _, SessionLocal = test_db
    assert calculate_progress_percent(0, 0) == 0.0
    assert calculate_progress_percent(1, 2) == 50.0
    assert calculate_progress_percent(2, 2) == 100.0

    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").first()
        t1 = db.query(Topic).filter(Topic.code == "T1").first()
        lessons = db.query(Lesson).filter(Lesson.topic_id == t1.id).order_by(Lesson.order_index.asc()).all()
        assert len(lessons) == 2

        # Ban đầu P(T1) = 0%
        p0 = get_topic_progress(db, student.id, t1.id)
        assert p0["progress_p"] == 0.0

        # Hoàn thành 1/2 bài => P(T1) = 50%
        set_lesson_completion(db, student.id, lessons[0].id, is_completed=True)
        p1 = get_topic_progress(db, student.id, t1.id)
        assert p1["done_count"] == 1
        assert p1["progress_p"] == 50.0

        # Hoàn thành 2/2 bài => P(T1) = 100%, nhưng KHÔNG sinh điểm năng lực ảo MasterySnapshot
        set_lesson_completion(db, student.id, lessons[1].id, is_completed=True)
        p2 = get_topic_progress(db, student.id, t1.id)
        assert p2["done_count"] == 2
        assert p2["progress_p"] == 100.0

        snap_count = (
            db.query(MasterySnapshot)
            .filter(MasterySnapshot.student_id == student.id, MasterySnapshot.topic_id == t1.id)
            .count()
        )
        assert snap_count == 0

        # Bỏ đánh dấu bài 2 => quay về 50%
        set_lesson_completion(db, student.id, lessons[1].id, is_completed=False)
        p3 = get_topic_progress(db, student.id, t1.id)
        assert p3["progress_p"] == 50.0
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 3. Kiểm thử JSON Curriculum Importer / Exporter & Rollback khi có chu trình
# ---------------------------------------------------------------------------
def test_json_importer_idempotency_export_and_atomic_cycle_rollback(test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        instructor = db.query(User).filter(User.username == "instructor").first()
        initial_courses = db.query(Course).count()
        initial_topics = db.query(Topic).count()
        initial_edges = db.query(TopicPrerequisite).count()
        assert initial_courses == 2
        assert initial_topics == 8
        assert initial_edges == 9  # 4 cạnh trong PY-BASIC + 1 cạnh liên môn T4->O1 + 4 cạnh trong PY-OOP

        # Chạy import lại file mẫu lần 2 -> Idempotent, không sinh bản ghi trùng
        stats = load_curriculum_file(db, SAMPLE_CURRICULUM_PATH, instructor_id=instructor.id)
        assert stats["courses_created"] == 0
        assert stats["courses_updated"] == 2
        assert stats["topics_created"] == 0
        assert stats["prerequisites_created"] == 0
        assert db.query(Course).count() == 2
        assert db.query(Topic).count() == 8
        assert db.query(TopicPrerequisite).count() == 9

        # Export khóa PY-OOP kiểm tra tiên quyết liên môn PY-BASIC:T4 được bảo toàn
        oop_course = db.query(Course).filter(Course.code == "PY-OOP").first()
        exported = export_course_to_dict(db, oop_course.id)
        assert exported["code"] == "PY-OOP"
        o1_exported = next(t for t in exported["topics"] if t["code"] == "O1")
        assert "PY-BASIC:T4" in o1_exported["prerequisites"]

        # Thử import JSON chứa chu trình C1 -> C2 -> C1 => phải ném lỗi và rollback khóa học lỗi
        cyclic_json = {
            "code": "PY-CYCLIC",
            "title": "Khóa học lỗi chu trình",
            "is_published": True,
            "topics": [
                {"code": "C1", "title": "Đỉnh 1", "prerequisites": ["C2"], "lessons": []},
                {"code": "C2", "title": "Đỉnh 2", "prerequisites": ["C1"], "lessons": []},
            ],
        }
        with pytest.raises(CurriculumImportError):
            import_curriculum_json(db, cyclic_json, instructor_id=instructor.id)

        assert db.query(Course).filter(Course.code == "PY-CYCLIC").first() is None
        assert db.query(Course).count() == 2
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 4. Kiểm thử End-to-End CRUD Giảng viên, Bảo mật phân quyền & Luồng đọc Sinh viên
# ---------------------------------------------------------------------------
def test_instructor_course_topic_dag_and_lesson_crud_e2e(client, test_db):
    _, SessionLocal = test_db
    _login(client, "instructor", "instructor123")

    # 1. Tạo khóa học nháp mới
    res_course = client.post(
        "/instructor/courses/create",
        data={
            "code": "py-dsa",
            "title": "Cấu trúc dữ liệu Python",
            "description": "Khóa học thử nghiệm Chặng 2",
        },
        follow_redirects=False,
    )
    assert res_course.status_code == 303

    db = SessionLocal()
    try:
        dsa = db.query(Course).filter(Course.code == "PY-DSA").first()
        assert dsa is not None
        assert dsa.is_published is False
        dsa_id = dsa.id
    finally:
        db.close()

    # 2. Tạo 2 chủ đề D1, D2 và thiết lập cạnh D1 -> D2
    client.post(
        f"/instructor/courses/{dsa_id}/topics/create",
        data={"code": "d1", "title": "Mảng động", "order_index": 1},
        follow_redirects=False,
    )
    client.post(
        f"/instructor/courses/{dsa_id}/topics/create",
        data={"code": "d2", "title": "Danh sách liên kết", "order_index": 2},
        follow_redirects=False,
    )

    db = SessionLocal()
    try:
        d1 = db.query(Topic).filter(Topic.course_id == dsa_id, Topic.code == "D1").first()
        d2 = db.query(Topic).filter(Topic.course_id == dsa_id, Topic.code == "D2").first()
        d1_id, d2_id = d1.id, d2.id
    finally:
        db.close()

    add_ok = client.post(
        f"/instructor/courses/{dsa_id}/prerequisites/add",
        data={"prerequisite_topic_id": d1_id, "topic_id": d2_id},
        follow_redirects=True,
    )
    assert add_ok.status_code == 200
    assert "DAG hợp lệ" in add_ok.text

    # 3. Cố tình thêm cạnh ngược D2 -> D1 gây chu trình => phải bị chặn!
    add_cycle = client.post(
        f"/instructor/courses/{dsa_id}/prerequisites/add",
        data={"prerequisite_topic_id": d2_id, "topic_id": d1_id},
        follow_redirects=True,
    )
    assert add_cycle.status_code == 200
    assert "chu trình" in add_cycle.text

    db = SessionLocal()
    try:
        reverse_edge = (
            db.query(TopicPrerequisite)
            .filter(
                TopicPrerequisite.prerequisite_topic_id == d2_id,
                TopicPrerequisite.topic_id == d1_id,
            )
            .first()
        )
        assert reverse_edge is None
    finally:
        db.close()

    # 4. Tạo bài giảng Markdown có khối code Python cho D1
    create_lesson_res = client.post(
        f"/instructor/topics/{d1_id}/lessons/create",
        data={
            "title": "Bài D1.1: Độ phức tạp thao tác append()",
            "order_index": 1,
            "estimated_minutes": 8,
            "content_md": "# Mảng động\n\n```python\narr = [1, 2, 3]\narr.append(4)\n```",
        },
        follow_redirects=True,
    )
    assert create_lesson_res.status_code == 200
    assert "Bài D1.1" in create_lesson_res.text

    # 5. Kiểm tra upload file JSON qua multipart/form-data
    upload_payload = json.dumps(
        {
            "code": "PY-FILE",
            "title": "Khóa học nhập từ File Upload",
            "is_published": True,
            "topics": [
                {
                    "code": "F1",
                    "title": "Đọc ghi File với Context Manager",
                    "order_index": 1,
                    "prerequisites": ["PY-BASIC:T4"],
                    "lessons": [
                        {
                            "title": "Bài F1.1: Từ khóa with open()",
                            "content_md": "# Đọc file an toàn\n```python\nwith open('data.txt') as f:\n    pass\n```",
                        }
                    ],
                }
            ],
        },
        ensure_ascii=False,
    ).encode("utf-8")

    import_res = client.post(
        "/instructor/import",
        files={"json_file": ("py_file.json", io.BytesIO(upload_payload), "application/json")},
        follow_redirects=True,
    )
    assert import_res.status_code == 200
    assert "Import JSON thành công" in import_res.text
    assert "PY-FILE" in import_res.text


def test_rbac_course_ownership_and_draft_protection(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        # Tạo giảng viên thứ 2 và một khóa học nháp của giảng viên 1
        gv2 = User(
            username="instructor2",
            email="gv2@smartlearn.edu.vn",
            full_name="Giảng viên Thứ Hai",
            password_hash=hash_password("instructor123"),
            role="instructor",
            is_active=True,
        )
        db.add(gv2)
        gv1 = db.query(User).filter(User.username == "instructor").first()
        draft_course = Course(
            code="PY-DRAFT",
            title="Khóa học Nháp Nội bộ",
            instructor_id=gv1.id,
            is_published=False,
        )
        db.add(draft_course)
        db.commit()
        db.refresh(draft_course)
        draft_id = draft_course.id
        py_basic_id = db.query(Course).filter(Course.code == "PY-BASIC").first().id
    finally:
        db.close()

    # Giảng viên 2 không được sửa khóa học của Giảng viên 1
    _login(client, "instructor2", "instructor123")
    assert client.get(f"/instructor/courses/{py_basic_id}").status_code == 403
    client.post("/auth/logout", follow_redirects=False)

    # Sinh viên không được xem khóa học nháp và không được vào trang Import JSON
    _login(client, "student", "student123")
    assert client.get(f"/courses/{draft_id}").status_code == 403
    assert client.get("/instructor/import").status_code == 403


def test_student_enrollment_highlightjs_reader_and_progress_flow(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        py_basic = db.query(Course).filter(Course.code == "PY-BASIC").first()
        t1 = db.query(Topic).filter(Topic.course_id == py_basic.id, Topic.code == "T1").first()
        t1_lessons = (
            db.query(Lesson)
            .filter(Lesson.topic_id == t1.id)
            .order_by(Lesson.order_index.asc(), Lesson.id.asc())
            .all()
        )
        course_id = py_basic.id
        lesson1_id = t1_lessons[0].id
        lesson2_id = t1_lessons[1].id
    finally:
        db.close()

    _login(client, "student", "student123")

    # 1. Ghi danh khóa học PY-BASIC
    enroll_res = client.post(f"/courses/{course_id}/enroll", follow_redirects=True)
    assert enroll_res.status_code == 200
    assert "Đã ghi danh" in enroll_res.text

    # 2. Mở trang đọc bài giảng 1.1: kiểm tra Highlight.js, Marked.js và nội dung code mẫu
    reader_res = client.get(f"/courses/{course_id}/lessons/{lesson1_id}")
    assert reader_res.status_code == 200
    assert "highlight.min.js" in reader_res.text
    assert "marked.min.js" in reader_res.text
    assert "student_name" in reader_res.text

    # 3. Đánh dấu hoàn thành bài 1.1 & tự động chuyển sang bài 1.2 (go_next=1)
    prog_res = client.post(
        f"/courses/{course_id}/lessons/{lesson1_id}/progress",
        data={"completed": "1", "go_next": "1"},
        follow_redirects=False,
    )
    assert prog_res.status_code == 303
    assert prog_res.headers["location"] == f"/courses/{course_id}/lessons/{lesson2_id}"

    # 4. Kiểm tra trang Lộ trình khóa học hiển thị đúng P(T1) = 50.0% (1/2 bài)
    roadmap_res = client.get(f"/courses/{course_id}")
    assert roadmap_res.status_code == 200
    assert "50.0% (1/2 bài)" in roadmap_res.text

    # 5. Kiểm tra Dashboard Sinh viên hiển thị khóa học đang học và tiến độ P(t) > 0%
    dash_res = client.get("/student")
    assert dash_res.status_code == 200
    assert "1 / 8 bài giảng đã hoàn thành" in dash_res.text
    assert "12.5%" in dash_res.text
