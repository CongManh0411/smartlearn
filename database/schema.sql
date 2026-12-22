-- SmartLearn Database Schema (MySQL 8.x)
-- 14 normalized tables covering:
--   Users & RBAC, System Thresholds, Courses, Topics & DAG Prerequisites,
--   Markdown Lessons & Progress P(t), 4-type Questions & 5 Error Types,
--   CodeLearn-style Coding Exercises & Test Cases, Attempts,
--   Unique Item Evidence e_q / Leitner Box, and Mastery Snapshots.

CREATE DATABASE IF NOT EXISTS smartlearn
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE smartlearn;

-- 1. users: Tài khoản người dùng & phân quyền 3 vai trò
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'instructor', 'student') NOT NULL DEFAULT 'student',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_role (role)
) ENGINE=InnoDB;

-- 2. system_settings: Tham số ngưỡng hệ thống (Mastery, Confidence, Floors)
CREATE TABLE IF NOT EXISTS system_settings (
    setting_key VARCHAR(64) PRIMARY KEY,
    setting_value VARCHAR(128) NOT NULL,
    description VARCHAR(255) NOT NULL DEFAULT '',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 3. courses: Khóa học lập trình
CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(32) NOT NULL UNIQUE,
    title VARCHAR(160) NOT NULL,
    description TEXT,
    instructor_id INT NOT NULL,
    is_published BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_courses_instructor FOREIGN KEY (instructor_id) REFERENCES users(id) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 4. course_enrollments: Đăng ký khóa học của sinh viên
CREATE TABLE IF NOT EXISTS course_enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    diagnostic_completed BOOLEAN NOT NULL DEFAULT FALSE,
    enrolled_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_enrollment_student_course (student_id, course_id),
    CONSTRAINT fk_enrollments_student FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_enrollments_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 5. topics: Chủ đề kiến thức trong khóa học (Đỉnh của đồ thị DAG)
CREATE TABLE IF NOT EXISTS topics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    code VARCHAR(32) NOT NULL,
    title VARCHAR(160) NOT NULL,
    description TEXT,
    order_index INT NOT NULL DEFAULT 0,
    is_optional BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_topics_course_code (course_id, code),
    CONSTRAINT fk_topics_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 6. topic_prerequisites: Cạnh tiên quyết một chiều (prerequisite_topic_id -> topic_id)
CREATE TABLE IF NOT EXISTS topic_prerequisites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    prerequisite_topic_id INT NOT NULL,
    UNIQUE KEY uq_topic_prereq (topic_id, prerequisite_topic_id),
    CONSTRAINT fk_prereq_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_prereq_parent FOREIGN KEY (prerequisite_topic_id) REFERENCES topics(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 7. lessons: Bài giảng lý thuyết Markdown + Highlight.js
CREATE TABLE IF NOT EXISTS lessons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content_md MEDIUMTEXT NOT NULL,
    order_index INT NOT NULL DEFAULT 0,
    estimated_minutes INT NOT NULL DEFAULT 10,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_lessons_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 8. student_lesson_progress: Tiến độ đọc bài giảng P(t) tách rời điểm năng lực
CREATE TABLE IF NOT EXISTS student_lesson_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    lesson_id INT NOT NULL,
    is_completed BOOLEAN NOT NULL DEFAULT TRUE,
    completed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_lesson (student_id, lesson_id),
    CONSTRAINT fk_progress_student FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_progress_lesson FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 9. questions: Ngân hàng câu hỏi trắc nghiệm kiểm tra Lý thuyết & Đọc hiểu code
CREATE TABLE IF NOT EXISTS questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    question_type ENUM('concept_mcq', 'code_tracing', 'find_bug', 'fill_in_code') NOT NULL,
    skill_dimension ENUM('theory', 'code') NOT NULL DEFAULT 'theory',
    difficulty_weight TINYINT NOT NULL DEFAULT 1,
    prompt_md TEXT NOT NULL,
    code_snippet TEXT,
    options_json JSON,
    correct_answer VARCHAR(255) NOT NULL,
    explanation_md TEXT,
    primary_error_type ENUM('concept', 'syntax', 'logic', 'code_tracing', 'application') NOT NULL DEFAULT 'concept',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_questions_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    INDEX idx_questions_topic_skill (topic_id, skill_dimension)
) ENGINE=InnoDB;

-- 10. coding_exercises: Bài tập Thực hành Gõ Code kiểu CodeLearn
CREATE TABLE IF NOT EXISTS coding_exercises (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    problem_md MEDIUMTEXT NOT NULL,
    starter_code TEXT,
    solution_code TEXT,
    difficulty_weight TINYINT NOT NULL DEFAULT 2,
    hint_level_1 TEXT,
    hint_level_2 TEXT,
    primary_error_type ENUM('concept', 'syntax', 'logic', 'code_tracing', 'application') NOT NULL DEFAULT 'application',
    time_limit_sec INT NOT NULL DEFAULT 3,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_coding_exercises_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 11. coding_test_cases: Bộ Test Cases mẫu và ẩn cho bài tập gõ code
CREATE TABLE IF NOT EXISTS coding_test_cases (
    id INT AUTO_INCREMENT PRIMARY KEY,
    exercise_id INT NOT NULL,
    input_data TEXT NOT NULL,
    expected_output TEXT NOT NULL,
    is_hidden BOOLEAN NOT NULL DEFAULT FALSE,
    order_index INT NOT NULL DEFAULT 0,
    description VARCHAR(255) DEFAULT '',
    CONSTRAINT fk_test_cases_exercise FOREIGN KEY (exercise_id) REFERENCES coding_exercises(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 12. assessment_attempts: Lịch sử các phiên làm bài (Diagnostic, Topic Quiz, Re-assessment, Smart Practice, Coding Lab)
CREATE TABLE IF NOT EXISTS assessment_attempts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    topic_id INT NULL,
    mode ENUM('diagnostic', 'topic_quiz', 'reassessment', 'smart_practice', 'mini_check', 'coding_lab') NOT NULL,
    total_items INT NOT NULL DEFAULT 0,
    correct_items INT NOT NULL DEFAULT 0,
    score_percent FLOAT NOT NULL DEFAULT 0.0,
    started_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME NULL,
    CONSTRAINT fk_attempts_student FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_attempts_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    CONSTRAINT fk_attempts_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL,
    INDEX idx_attempts_student_mode (student_id, mode)
) ENGINE=InnoDB;

-- 13. student_item_states: Bằng chứng độc nhất e_q / e_p, chống học vẹt f_q, Sổ tay lỗi sai & Leitner 4 hộp
CREATE TABLE IF NOT EXISTS student_item_states (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    topic_id INT NOT NULL,
    item_type ENUM('question', 'coding_exercise') NOT NULL,
    question_id INT NULL,
    exercise_id INT NULL,
    last_is_correct BOOLEAN NOT NULL DEFAULT FALSE,
    fail_count INT NOT NULL DEFAULT 0,
    attempt_count INT NOT NULL DEFAULT 0,
    best_pass_rate FLOAT NOT NULL DEFAULT 0.0,
    effective_evidence FLOAT NOT NULL DEFAULT 0.0,
    last_error_type ENUM('concept', 'syntax', 'logic', 'code_tracing', 'application') NULL,
    last_submitted_answer TEXT,
    leitner_box TINYINT NOT NULL DEFAULT 1,
    next_review_at DATETIME NULL,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_question (student_id, question_id),
    UNIQUE KEY uq_student_exercise (student_id, exercise_id),
    CONSTRAINT fk_item_states_student FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_item_states_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_item_states_question FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
    CONSTRAINT fk_item_states_exercise FOREIGN KEY (exercise_id) REFERENCES coding_exercises(id) ON DELETE CASCADE,
    INDEX idx_item_states_review (student_id, next_review_at)
) ENGINE=InnoDB;

-- 14. mastery_snapshots: Bản chụp năng lực kép M_th, M_code, C(t), P(t) & trạng thái lỗ hổng theo thời gian
CREATE TABLE IF NOT EXISTS mastery_snapshots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    topic_id INT NOT NULL,
    attempt_id INT NULL,
    progress_p FLOAT NOT NULL DEFAULT 0.0,
    theory_m FLOAT NOT NULL DEFAULT 0.0,
    code_m FLOAT NOT NULL DEFAULT 0.0,
    confidence_c FLOAT NOT NULL DEFAULT 0.0,
    raw_m FLOAT NOT NULL DEFAULT 0.0,
    effective_m FLOAT NOT NULL DEFAULT 0.0,
    mastery_status ENUM('not_started', 'weak', 'in_progress', 'mastered') NOT NULL DEFAULT 'not_started',
    gap_type ENUM('none', 'root_gap', 'local_gap', 'skill_imbalance') NOT NULL DEFAULT 'none',
    dominant_error_type ENUM('concept', 'syntax', 'logic', 'code_tracing', 'application') NULL,
    recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_snapshots_student FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_snapshots_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_snapshots_attempt FOREIGN KEY (attempt_id) REFERENCES assessment_attempts(id) ON DELETE SET NULL,
    INDEX idx_snapshots_student_topic_time (student_id, topic_id, recorded_at)
) ENGINE=InnoDB;

-- Seed default system_settings
INSERT INTO system_settings (setting_key, setting_value, description) VALUES
('theory_weight', '0.40', 'Trọng số năng lực Trắc nghiệm Lý thuyết M_th trong M_raw'),
('code_weight', '0.60', 'Trọng số năng lực Thực hành Gõ Code M_code trong M_raw'),
('mastery_threshold', '75.0', 'Ngưỡng điểm thành thạo hiệu lực M(t) để công nhận Mastered'),
('theory_floor', '60.0', 'Sàn tối thiểu năng lực Lý thuyết M_th để công nhận Mastered'),
('code_floor', '65.0', 'Sàn tối thiểu năng lực Thực hành Code M_code để công nhận Mastered'),
('confidence_threshold', '0.75', 'Ngưỡng độ tin cậy tối thiểu C(t) để công nhận Mastered'),
('min_theory_questions', '3', 'Số câu hỏi lý thuyết độc nhất tối thiểu N_min,th đạt độ tin cậy tối đa'),
('min_code_exercises', '5', 'Số câu/bài thực hành code độc nhất tối thiểu N_min,code đạt độ tin cậy tối đa')
ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value);
