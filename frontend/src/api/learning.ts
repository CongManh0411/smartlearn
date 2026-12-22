import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { apiFetch } from '@/api/client'

export interface GapSummary {
  total_topics: number
  mastered_count: number
  in_progress_count: number
  weak_count: number
  not_started_count: number
  root_gap_count: number
  local_gap_count: number
  skill_imbalance_count: number
}

export interface StudyTimeBreakdown {
  reading_minutes: number
  coding_minutes: number
  review_minutes: number
  total_minutes: number
  total_hours: number
}

export interface CourseCardData {
  id: number
  code: string
  title: string
  description: string | null
  is_published: boolean
  instructor_id: number
  instructor_name: string
  is_enrolled: boolean
  diagnostic_completed: boolean
  gap_summary: GapSummary | null
  topic_count: number
  core_topic_count?: number
  optional_topic_count?: number
  done_lessons: number
  total_lessons: number
  progress_p: number
  question_count?: number
  exercise_count?: number
  estimated_minutes?: number
  study_time?: StudyTimeBreakdown
}

export interface RecommendationItem {
  rank?: number
  course_id: number
  course_code: string
  topic_id: number
  topic_code: string
  topic_title: string
  topo_rank: number
  tier: number
  tier_short: string
  category: string
  priority_score: number
  effective_m: number
  theory_m: number
  code_m: number
  confidence_c: number
  blocking_factor: number
  dominant_error_short?: string | null
  is_external_prerequisite?: boolean
  explanation_vi: string
  action_url: string
  action_label: string
  secondary_url?: string | null
  secondary_label?: string | null
}

export interface TopicMapItem {
  course_id: number
  course_code: string
  course_title: string
  topic_id: number
  topic_code: string
  topic_title: string
  topo_rank: number
  prerequisites: string[]
  color: 'red' | 'yellow' | 'green' | 'gray'
  color_label: string
  color_short_label: string
  theory_m: number
  code_m: number
  raw_m: number
  effective_m: number
  confidence_c: number
  confidence_pct: number
  progress_p: number
  mastery_status: string
  mastery_status_label: string
  gap_type: string
  gap_type_label: string
  blocking_factor: number
  dominant_error_short: string | null
  explanation_vi: string
  course_url: string
  quiz_url: string
  coding_url: string
  smart_practice_url: string
  reassessment_url: string
}

export interface TimelinePoint {
  step: number
  attempt_id: number | null
  mode: string
  mode_label: string
  topic_codes: string[]
  label: string
  theory_m: number
  code_m: number
  effective_m: number
  raw_m: number
  confidence_c: number
  recorded_at: string | null
}

export interface StudentAnalyticsData {
  student_id: number
  course_filter_id: number | null
  available_courses: Array<{
    course_id: number
    code: string
    title: string
    is_enrolled: boolean
  }>
  thresholds: Record<string, number>
  overview: {
    total_topics: number
    green_mastered_count: number
    yellow_in_progress_count: number
    red_alert_count: number
    gray_not_started_count: number
    root_gap_count: number
    local_gap_count: number
    skill_imbalance_count: number
    avg_progress_p: number
    avg_theory_m: number
    avg_code_m: number
    avg_effective_m: number
    snapshot_count: number
    timeline_event_count: number
  }
  topic_map: TopicMapItem[]
  timeline: TimelinePoint[]
  error_distribution: {
    keys: string[]
    labels: string[]
    full_labels: string[]
    values: number[]
    occurrence_values: number[]
    total_error_items: number
    total_fail_occurrences: number
    dominant_error_type: string | null
    dominant_error_short: string | null
    dominant_error_label: string | null
  }
  leitner: {
    due_today_count: number
    total_tracked: number
    box_counts: Record<string, number>
  }
}

export interface StudentDashboardData {
  selected_course_id: number | null
  kpis: {
    overall_progress_p: number
    total_done_lessons: number
    total_enrolled_lessons: number
    observed_theory_pct: number | null
    attempted_questions_count: number
    observed_code_pct: number | null
    attempted_exercises_count: number
    total_mastered_topics: number
    total_gap_alerts: number
    error_notebook_count: number
  }
  enrolled_courses: CourseCardData[]
  catalog_courses: CourseCardData[]
  top_recommendations: RecommendationItem[]
  analytics: StudentAnalyticsData
}

export interface DagNodeItem {
  id: string
  topic_id: number
  course_id: number
  code: string
  title: string
  topo_rank: number
  is_external: boolean
  is_optional?: boolean
  color: 'red' | 'yellow' | 'green' | 'gray'
  progress_p: number
  effective_m: number
  mastery_status_label: string
}

export interface DagEdgeItem {
  id: string
  edge_id?: number
  source: string
  target: string
  is_external: boolean
}

export interface RoadmapTopicCard {
  topo_rank: number
  topic: {
    id: number
    course_id: number
    code: string
    title: string
    description: string | null
    order_index: number
    is_optional?: boolean
  }
  study_time?: StudyTimeBreakdown
  color: 'red' | 'yellow' | 'green' | 'gray'
  prerequisites: Array<{
    topic_id?: number
    code_label: string
    title: string
    topo_rank?: number | null
    course_id: number
    course_code?: string | null
    course_title?: string | null
    is_external: boolean
  }>
  lessons: Array<{
    id: number
    title: string
    estimated_minutes: number
    order_index: number
    is_completed: boolean
  }>
  question_count: number
  solved_question_count: number
  coding_exercises: Array<{
    id: number
    title: string
    difficulty_weight: number
    is_solved: boolean
  }>
  solved_exercise_count: number
  done_count: number
  total_count: number
  progress_p: number
  has_snapshot: boolean
  mastery: {
    total_unique_items: number
    theory_m: number
    code_m: number
    raw_m: number
    effective_m: number
    confidence_c: number
    mastery_status: string
    mastery_status_label: string
  } | null
  gap: {
    gap_type: string
    gap_type_label: string
    is_root_gap_source: boolean
    blocking_factor: number
    explanation_vi: string
  } | null
  root_gap_topic: {
    course_id: number
    topic_id: number
    code: string
    title: string
  } | null
  mini_check_targets: Array<{
    course_id: number
    course_code: string
    topic_id: number
    code: string
    title: string
    is_external: boolean
  }>
}

export interface CourseRoadmapData {
  course: {
    id: number
    code: string
    title: string
    description: string | null
    is_published: boolean
    instructor_id: number
    instructor_name: string
  }
  core_topic_count?: number
  optional_topic_count?: number
  course_study_time?: StudyTimeBreakdown
  is_enrolled: boolean
  diagnostic_completed: boolean
  course_progress: {
    course_done_lessons: number
    course_total_lessons: number
    course_progress_p: number
  }
  course_gap_summary: GapSummary
  mastery_thresholds: Record<string, number>
  recommendations: RecommendationItem[]
  resume_lesson: {
    id: number
    title: string
    topic_id: number
  } | null
  dag: {
    nodes: DagNodeItem[]
    edges: DagEdgeItem[]
  }
  topics: RoadmapTopicCard[]
}

export interface LessonReaderData {
  course: {
    id: number
    code: string
    title: string
    is_published: boolean
  }
  topic: {
    id: number
    code: string
    title: string
    is_optional?: boolean
  }
  lesson: {
    id: number
    topic_id: number
    title: string
    content_md: string
    order_index: number
    estimated_minutes: number
  }
  is_completed: boolean
  topic_progress: {
    done_count: number
    total_count: number
    progress_p: number
  }
  course_progress: {
    course_done_lessons: number
    course_total_lessons: number
    course_progress_p: number
  }
  topic_question_count: number
  topic_exercise_count: number
  first_exercise_id: number | null
  outline: Array<{
    id: number
    code: string
    title: string
    is_optional?: boolean
    progress_p: number
    done_count: number
    total_count: number
    lessons: Array<{
      id: number
      title: string
      estimated_minutes: number
      is_completed: boolean
    }>
  }>
  prev_lesson: { id: number; title: string } | null
  next_lesson: { id: number; title: string } | null
}

export const learningKeys = {
  studentDashboard: (courseId?: number | null) =>
    ['student', 'dashboard', courseId ?? 'all'] as const,
  roadmap: (courseId: number) => ['courses', courseId, 'roadmap'] as const,
  lesson: (courseId: number, lessonId: number) =>
    ['courses', courseId, 'lessons', lessonId] as const,
}

export function useStudentDashboard(courseId?: number | null) {
  const qs = courseId ? `?course_id=${courseId}` : ''
  return useQuery({
    queryKey: learningKeys.studentDashboard(courseId),
    queryFn: () => apiFetch<StudentDashboardData>(`/api/v1/student/dashboard${qs}`),
  })
}

export function useCourseRoadmap(courseId: number) {
  return useQuery({
    queryKey: learningKeys.roadmap(courseId),
    queryFn: () => apiFetch<CourseRoadmapData>(`/api/v1/courses/${courseId}/roadmap`),
    enabled: Number.isFinite(courseId) && courseId > 0,
  })
}

export function useLessonReader(courseId: number, lessonId: number) {
  return useQuery({
    queryKey: learningKeys.lesson(courseId, lessonId),
    queryFn: () =>
      apiFetch<LessonReaderData>(`/api/v1/courses/${courseId}/lessons/${lessonId}`),
    enabled: Number.isFinite(courseId) && courseId > 0 && Number.isFinite(lessonId) && lessonId > 0,
  })
}

export function useEnrollCourseMutation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (courseId: number) =>
      apiFetch<{ message: string; course_id: number; enrolled: boolean }>(
        `/api/v1/courses/${courseId}/enroll`,
        { method: 'POST' },
      ),
    onSuccess: (_, courseId) => {
      qc.invalidateQueries({ queryKey: ['student', 'dashboard'] })
      qc.invalidateQueries({ queryKey: learningKeys.roadmap(courseId) })
    },
  })
}

export function useUpdateLessonProgressMutation(courseId: number, lessonId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (completed: boolean) =>
      apiFetch<{
        message: string
        course_id: number
        lesson_id: number
        is_completed: boolean
        next_lesson_id: number | null
      }>(`/api/v1/courses/${courseId}/lessons/${lessonId}/progress`, {
        method: 'POST',
        body: { completed },
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: learningKeys.lesson(courseId, lessonId) })
      qc.invalidateQueries({ queryKey: learningKeys.roadmap(courseId) })
      qc.invalidateQueries({ queryKey: ['student', 'dashboard'] })
    },
  })
}
