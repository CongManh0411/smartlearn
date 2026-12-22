from pathlib import Path
from typing import Any, Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app import config as app_config
from app.database import get_db
from app.models import (
    CodingExercise,
    Course,
    CourseEnrollment,
    Lesson,
    Question,
    StudentItemState,
    SystemSetting,
    Topic,
    USER_ROLES,
    User,
)
from app.security import (
    flash_message,
    get_current_user_optional,
    hash_password,
    pop_flashes,
    require_roles,
)
from app.services.analytics_service import get_student_analytics
from app.services.gap_detector import analyze_student_course_gaps
from app.services.progress_service import get_course_progress
from app.services.recommendation_engine import generate_course_recommendations

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


@router.get("/")
def landing_page(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if not app_config.ENABLE_LEGACY_ROUTES:
        return RedirectResponse(url="/app", status_code=302)
    stats = {
        "users": db.query(User).count(),
        "courses": db.query(Course).filter(Course.is_published.is_(True)).count(),
        "topics": db.query(Topic).count(),
        "lessons": db.query(Lesson).count(),
    }
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "user": user,
            "stats": stats,
            "show_demo_accounts": bool(app_config.SHOW_DEMO_ACCOUNTS),
            "enable_legacy_routes": bool(app_config.ENABLE_LEGACY_ROUTES),
            "flashes": pop_flashes(request),
        },
    )


@router.get("/dashboard")
def role_redirect(user: Optional[User] = Depends(get_current_user_optional)):
    if not app_config.ENABLE_LEGACY_ROUTES:
        return RedirectResponse(url="/app", status_code=303)
    if not user:
        return RedirectResponse(url="/auth/login", status_code=303)
    if user.role == "admin":
        return RedirectResponse(url="/admin", status_code=303)
    if user.role == "instructor":
        return RedirectResponse(url="/instructor", status_code=303)
    return RedirectResponse(url="/student", status_code=303)


@router.get("/admin")
def admin_dashboard(
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.id.asc()).all()
    settings = db.query(SystemSetting).order_by(SystemSetting.setting_key.asc()).all()
    courses = db.query(Course).order_by(Course.id.asc()).all()
    user_map = {u.id: u for u in users}

    admin_courses: list[dict[str, Any]] = []
    for c in courses:
        t_ids = [row[0] for row in db.query(Topic.id).filter(Topic.course_id == c.id).all()]
        l_count = db.query(Lesson).filter(Lesson.topic_id.in_(t_ids)).count() if t_ids else 0
        admin_courses.append(
            {
                "course": c,
                "instructor_name": user_map.get(c.instructor_id).full_name if c.instructor_id in user_map else "N/A",
                "topic_count": len(t_ids),
                "lesson_count": l_count,
            }
        )

    role_counts = {
        "admin": sum(1 for u in users if u.role == "admin"),
        "instructor": sum(1 for u in users if u.role == "instructor"),
        "student": sum(1 for u in users if u.role == "student"),
        "active": sum(1 for u in users if u.is_active),
    }
    return templates.TemplateResponse(
        request=request,
        name="admin/dashboard.html",
        context={
            "user": admin,
            "users": users,
            "settings": settings,
            "admin_courses": admin_courses,
            "role_counts": role_counts,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/admin/users/create")
def admin_create_user(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    username_clean = username.strip().lower()
    email_clean = email.strip().lower()
    if role not in USER_ROLES:
        flash_message(request, "danger", "Vai trò không hợp lệ.")
        return RedirectResponse(url="/admin", status_code=303)

    if len(password) < 6:
        flash_message(request, "danger", "Mật khẩu phải có ít nhất 6 ký tự.")
        return RedirectResponse(url="/admin", status_code=303)

    exists = db.query(User).filter(or_(User.username == username_clean, User.email == email_clean)).first()
    if exists:
        flash_message(request, "danger", "Tên đăng nhập hoặc email đã tồn tại.")
        return RedirectResponse(url="/admin", status_code=303)

    db.add(
        User(
            username=username_clean,
            email=email_clean,
            full_name=full_name.strip(),
            password_hash=hash_password(password),
            role=role,
            is_active=True,
        )
    )
    db.commit()
    flash_message(request, "success", f"Đã tạo tài khoản '{username_clean}' với vai trò {role}.")
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/users/{user_id}/toggle-active")
def admin_toggle_user_active(
    request: Request,
    user_id: int,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if not target:
        flash_message(request, "danger", "Không tìm thấy người dùng.")
        return RedirectResponse(url="/admin", status_code=303)

    if target.id == admin.id:
        flash_message(request, "warning", "Bạn không thể tự khóa tài khoản Quản trị viên đang đăng nhập.")
        return RedirectResponse(url="/admin", status_code=303)

    target.is_active = not target.is_active
    db.commit()
    state_label = "mở khóa" if target.is_active else "khóa"
    flash_message(request, "info", f"Đã {state_label} tài khoản '{target.username}'.")
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/users/{user_id}/role")
def admin_change_user_role(
    request: Request,
    user_id: int,
    role: str = Form(...),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if not target or role not in USER_ROLES:
        flash_message(request, "danger", "Yêu cầu đổi vai trò không hợp lệ.")
        return RedirectResponse(url="/admin", status_code=303)

    if target.id == admin.id and role != "admin":
        flash_message(request, "warning", "Không thể tự hạ quyền Quản trị viên của chính mình.")
        return RedirectResponse(url="/admin", status_code=303)

    target.role = role
    db.commit()
    flash_message(request, "success", f"Đã cập nhật vai trò của '{target.username}' thành {role}.")
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/settings")
async def admin_update_settings(
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    form_data = await request.form()
    updated_count = 0
    for key, value in form_data.items():
        setting = db.get(SystemSetting, key)
        if setting and str(value).strip() != setting.setting_value:
            setting.setting_value = str(value).strip()
            updated_count += 1
    db.commit()
    flash_message(request, "success", f"Đã lưu cấu hình ngưỡng hệ thống ({updated_count} tham số thay đổi).")
    return RedirectResponse(url="/admin", status_code=303)


@router.get("/student")
def student_dashboard(
    request: Request,
    course_id: Optional[str] = Query(default=None),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    parsed_course_id: Optional[int] = None
    if course_id is not None and str(course_id).strip().isdigit():
        candidate_cid = int(str(course_id).strip())
        candidate_course = db.get(Course, candidate_cid)
        if candidate_course and (candidate_course.is_published or student.role == "admin"):
            parsed_course_id = candidate_cid
    published_courses = db.query(Course).filter(Course.is_published.is_(True)).order_by(Course.id.asc()).all()
    enrollments_map = {
        enr.course_id: enr
        for enr in db.query(CourseEnrollment).filter(CourseEnrollment.student_id == student.id).all()
    }
    enrolled_course_ids = set(enrollments_map.keys())
    instructors_map = {
        u.id: u.full_name
        for u in db.query(User).filter(User.role.in_(("instructor", "admin"))).all()
    }

    enrolled_cards: list[dict[str, Any]] = []
    catalog_cards: list[dict[str, Any]] = []
    total_done_lessons = 0
    total_enrolled_lessons = 0
    total_mastered_topics = 0
    total_gap_alerts = 0
    all_dashboard_recs: list[dict[str, Any]] = []

    for c in published_courses:
        prog = get_course_progress(db, student_id=student.id, course_id=c.id)
        is_enrolled = c.id in enrolled_course_ids
        enr_obj = enrollments_map.get(c.id)
        gap_summary = None
        if is_enrolled:
            c_profile = analyze_student_course_gaps(db, student_id=student.id, course_id=c.id)
            gap_summary = c_profile["summary"]
            total_mastered_topics += gap_summary["mastered_count"]
            total_gap_alerts += gap_summary["root_gap_count"] + gap_summary["local_gap_count"]
            c_recs = generate_course_recommendations(
                db,
                student_id=student.id,
                course_id=c.id,
                limit=3,
                course_profile=c_profile,
            )
            all_dashboard_recs.extend(c_recs["top_recommendations"])

        card = {
            "course": c,
            "instructor_name": instructors_map.get(c.instructor_id, "Giảng viên SmartLearn"),
            "is_enrolled": is_enrolled,
            "diagnostic_completed": bool(enr_obj and enr_obj.diagnostic_completed),
            "gap_summary": gap_summary,
            "topic_count": len(prog["topics"]),
            "done_lessons": prog["course_done_lessons"],
            "total_lessons": prog["course_total_lessons"],
            "progress_p": prog["course_progress_p"],
        }
        if is_enrolled:
            enrolled_cards.append(card)
            total_done_lessons += prog["course_done_lessons"]
            total_enrolled_lessons += prog["course_total_lessons"]
        else:
            catalog_cards.append(card)

    overall_p = (
        round((total_done_lessons / total_enrolled_lessons) * 100.0, 2)
        if total_enrolled_lessons > 0
        else 0.0
    )

    # Gộp & lọc trùng Top-3 gợi ý lộ trình ưu tiên nhất trên các khóa đã ghi danh
    dedup_recs: dict[tuple[int, str], dict[str, Any]] = {}
    for rec in all_dashboard_recs:
        key = (rec["topic_id"], rec["category"])
        if key not in dedup_recs or rec["priority_score"] > dedup_recs[key]["priority_score"]:
            dedup_recs[key] = rec
    top_recommendations = sorted(
        dedup_recs.values(),
        key=lambda r: (-r["priority_score"], r["tier"], r["topo_rank"], r["topic_id"]),
    )[:3]

    # Tổng hợp nhanh bằng chứng thực tế từ các câu hỏi & bài tập code đã làm ở Chặng 3
    item_states = db.query(StudentItemState).filter(StudentItemState.student_id == student.id).all()
    q_states = [st for st in item_states if st.item_type == "question"]
    ex_states = [st for st in item_states if st.item_type == "coding_exercise"]
    error_notebook_count = sum(1 for st in item_states if (st.fail_count or 0) > 0 or not st.last_is_correct)

    observed_theory_pct = (
        round((sum(st.effective_evidence for st in q_states) / len(q_states)) * 100.0, 1)
        if q_states
        else None
    )
    observed_code_pct = (
        round((sum(st.effective_evidence for st in ex_states) / len(ex_states)) * 100.0, 1)
        if ex_states
        else None
    )

    analytics = get_student_analytics(db=db, student_id=student.id, course_id=parsed_course_id)

    return templates.TemplateResponse(
        request=request,
        name="student/dashboard.html",
        context={
            "user": student,
            "enrolled_cards": enrolled_cards,
            "catalog_cards": catalog_cards,
            "overall_progress_p": overall_p,
            "total_done_lessons": total_done_lessons,
            "total_enrolled_lessons": total_enrolled_lessons,
            "observed_theory_pct": observed_theory_pct,
            "attempted_questions_count": len(q_states),
            "observed_code_pct": observed_code_pct,
            "attempted_exercises_count": len(ex_states),
            "total_mastered_topics": total_mastered_topics,
            "total_gap_alerts": total_gap_alerts,
            "top_recommendations": top_recommendations,
            "error_notebook_count": error_notebook_count,
            "analytics": analytics,
            "selected_course_id": parsed_course_id,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/api/student/analytics")
def student_analytics_api(
    course_id: Optional[int] = Query(default=None),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    """API JSON cung cấp dữ liệu Dashboard Sinh viên (Bản đồ 3 màu, Timeline Snapshots, 5 Nhóm Lỗi & Leitner)."""
    if course_id is not None:
        course = db.get(Course, course_id)
        if not course or (not course.is_published and student.role != "admin"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy khóa học hoặc khóa học chưa xuất bản.",
            )
    return get_student_analytics(db=db, student_id=student.id, course_id=course_id)
