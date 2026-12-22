import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { apiFetch } from '@/api/client'
import type { RecommendationItem } from '@/api/learning'

export type AssessmentMode =
  | 'diagnostic'
  | 'mini_check'
  | 'topic_quiz'
  | 'reassessment'
  | 'smart_practice'

export interface GradedQuestionResult {
  question_id: number
  submitted_answer: string
  selected_option_text?: string | null
  correct_answer: string
  correct_option_text?: string | null
  is_blank: boolean
  is_correct: boolean
  detected_error_type: string | null
  detected_error_label: string | null
  explanation_md: string
  previous_leitner_box?: number
  leitner_box?: number
  box_transition_label?: string
}

export interface QuestionCardItem {
  index: number
  question_id: number
  topic_id: number
  topic_code: string | null
  topic_title: string | null
  question_type: string
  type_label: string
  skill_dimension: string
  skill_label: string
  difficulty_weight: number
  difficulty_label: string
  primary_error_type: string
  primary_error_short: string
  prompt_md: string
  code_snippet: string | null
  is_mcq: boolean
  options: Array<{ key: string; text: string }>
  state: {
    last_is_correct: boolean
    fail_count: number
    attempt_count: number
    effective_evidence: number
    leitner_box: number
  } | null
  graded: GradedQuestionResult | null
}

export interface QuizAttemptResult {
  attempt_id: number
  mode: string
  total_items: number
  correct_items: number
  score_percent: number
  error_counts: Record<string, number>
  dominant_error_type: string | null
  dominant_error_label?: string | null
  item_results: GradedQuestionResult[]
}

export interface TopicProfileSummary {
  topic: { id: number; code: string; title: string } | null
  mastery: {
    theory_m: number
    code_m: number
    raw_m: number
    effective_m: number
    confidence_c: number
    progress_p: number
    mastery_status: string
    mastery_status_label: string
  } | null
  gap: {
    gap_type: string
    gap_type_label: string
    explanation_vi: string
    blocking_factor: number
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

export interface ExerciseBrief {
  id: number
  topic_id: number
  title: string
  difficulty_weight: number
  difficulty_label: string
  primary_error_type: string
  primary_error_short: string
}

export interface AssessmentSessionData {
  assessment_mode: AssessmentMode
  course: { id: number; code: string; title: string }
  topic: { id: number; code: string; title: string } | null
  diagnostic_completed?: boolean
  topic_breakdown?: Array<{
    topic_id: number
    code: string
    title: string
    count: number
  }>
  theory_count?: number
  code_count?: number
  topic_profile?: TopicProfileSummary | null
  course_profile?: {
    thresholds: Record<string, number>
    summary: Record<string, number>
    topics: TopicProfileSummary[]
  } | null
  starting_point?: {
    topic_id: number | null
    topic_code: string | null
    topic_title: string | null
    reason_vi: string
    action_url?: string | null
  } | null
  coding_exercises?: ExerciseBrief[]
  available_error_types?: Array<{
    key: string
    short_label: string
    label: string
  }>
  package_meta?: {
    unseen_question_count?: number
    fallback_question_count?: number
    total_bank_questions?: number
    bank_exhausted?: boolean
    exercises_exhausted?: boolean
    theory_count?: number
    code_count?: number
    warning_message?: string | null
    unseen_exercises?: ExerciseBrief[]
    fallback_exercises?: ExerciseBrief[]
    target_error_type?: string | null
    target_error_label?: string | null
    target_error_short?: string | null
    detected_dominant_error?: string | null
    matched_error_count?: number
    recommended_exercises?: ExerciseBrief[]
  }
  selected_question_ids?: number[]
  quiz_result?: QuizAttemptResult
  recommendations?: RecommendationItem[]
  questions: QuestionCardItem[]
}

export function buildAssessmentEndpoint(
  mode: AssessmentMode,
  courseId: number,
  topicId?: number,
  errorType?: string | null,
): string {
  if (mode === 'diagnostic') {
    return `/api/v1/courses/${courseId}/diagnostic`
  }
  if (!topicId) {
    throw new Error('Thiếu mã chủ đề cho bài đánh giá.')
  }
  if (mode === 'mini_check') {
    return `/api/v1/courses/${courseId}/topics/${topicId}/mini-check`
  }
  if (mode === 'topic_quiz') {
    return `/api/v1/courses/${courseId}/topics/${topicId}/quiz`
  }
  if (mode === 'reassessment') {
    return `/api/v1/courses/${courseId}/topics/${topicId}/reassessment`
  }
  const qs = errorType ? `?error_type=${encodeURIComponent(errorType)}` : ''
  return `/api/v1/courses/${courseId}/topics/${topicId}/smart-practice${qs}`
}

export function useAssessmentSession(
  mode: AssessmentMode,
  courseId: number,
  topicId?: number,
  errorType?: string | null,
) {
  return useQuery({
    queryKey: ['assessment', mode, courseId, topicId ?? 'course', errorType ?? 'auto'],
    queryFn: () =>
      apiFetch<AssessmentSessionData>(
        buildAssessmentEndpoint(mode, courseId, topicId, errorType),
      ),
    enabled:
      Number.isFinite(courseId) &&
      courseId > 0 &&
      (mode === 'diagnostic' || (Number.isFinite(topicId) && (topicId ?? 0) > 0)),
  })
}

export function useSubmitAssessmentMutation(
  mode: AssessmentMode,
  courseId: number,
  topicId?: number,
) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: {
      answers: Record<string, string>
      selected_question_ids?: number[]
      target_error_type?: string | null
    }) =>
      apiFetch<AssessmentSessionData>(
        buildAssessmentEndpoint(mode, courseId, topicId, null),
        {
          method: 'POST',
          body: payload,
        },
      ),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['courses', courseId, 'roadmap'] })
      qc.invalidateQueries({ queryKey: ['student'] })
    },
  })
}

export interface ErrorNotebookEntry {
  state_id: number
  item_type: 'question' | 'coding_exercise'
  item_type_label: string
  course_id: number
  course_code: string
  course_title: string
  topic_id: number
  topic_code: string
  topic_title: string
  question_id: number | null
  exercise_id: number | null
  title: string
  prompt_md: string
  code_snippet: string | null
  question_type_label: string
  difficulty_label: string
  correct_answer: string | null
  explanation_md: string
  last_submitted_answer: string
  last_submitted_code: string | null
  best_pass_rate: number
  fail_count: number
  fail_symbol: string
  attempt_count: number
  effective_evidence: number
  last_is_correct: boolean
  error_type: string
  error_label: string
  error_short_label: string
  leitner_box: number
  leitner_interval_days: number
  next_review_at: string | null
  is_due_for_review: boolean
  updated_at: string | null
  retry_url: string
  retry_label: string
  secondary_url: string
  secondary_label: string
}

export interface ErrorNotebookData {
  entries: ErrorNotebookEntry[]
  summary: {
    total_errors: number
    quiz_error_count: number
    coding_error_count: number
    active_unresolved_count: number
    due_count: number
    all_due_count: number
    box_counts: Record<string, number>
    all_box_counts: Record<string, number>
    error_distribution: Record<string, number>
  }
  leitner_boxes_meta: Array<{
    box: number
    label: string
    interval_days: number
    count: number
    all_count: number
  }>
  available_courses: Array<{ id: number; code: string; title: string }>
  available_error_types: Array<{ key: string; short_label: string; label: string }>
  filters: {
    course_id: number | null
    error_type: string | null
    item_type: string | null
    leitner_box: number | null
    due_only: boolean
  }
}

export function useErrorNotebook(filters: {
  courseId?: number | null
  errorType?: string | null
  itemType?: string | null
  leitnerBox?: number | null
  dueOnly?: boolean
}) {
  const params = new URLSearchParams()
  if (filters.courseId) params.set('course_id', String(filters.courseId))
  if (filters.errorType) params.set('error_type', filters.errorType)
  if (filters.itemType) params.set('item_type', filters.itemType)
  if (filters.leitnerBox) params.set('leitner_box', String(filters.leitnerBox))
  if (filters.dueOnly) params.set('due_only', 'true')
  const qs = params.toString()

  return useQuery({
    queryKey: ['student', 'error-notebook', qs],
    queryFn: () =>
      apiFetch<ErrorNotebookData>(
        `/api/v1/student/error-notebook${qs ? `?${qs}` : ''}`,
      ),
  })
}

export interface LeitnerReviewData {
  selected_course_id: number | null
  available_courses: Array<{ id: number; code: string; title: string }>
  leitner_summary: {
    total_items: number
    due_today_count: number
    due_question_count: number
    due_coding_count: number
    box_counts: Record<string, number>
    due_by_box: Record<string, number>
    boxes: Array<{
      box: number
      label: string
      interval_days: number
      count: number
      due_count: number
      next_review_at?: string | null
    }>
    next_upcoming_review_at?: string | null
  }
  total_due_questions: number
  selected_question_ids: number[]
  questions: QuestionCardItem[]
  due_coding_cards: Array<{
    state_id: number
    exercise_id: number
    title: string
    course_id: number
    course_code: string
    topic_id: number
    topic_code: string
    topic_title: string
    difficulty_label: string
    leitner_box: number
    leitner_label: string
    fail_count: number
    best_pass_rate: number
    last_is_correct: boolean
    error_short_label: string
    coding_url: string
  }>
}

export interface LeitnerSubmitResponse {
  review_result: {
    attempt_ids: number[]
    total_items: number
    correct_items: number
    score_percent: number
    promoted_count: number
    reset_to_box1_count: number
    dominant_error_label: string | null
    item_results: GradedQuestionResult[]
  }
  leitner_summary: LeitnerReviewData['leitner_summary']
  questions: QuestionCardItem[]
}

export function useLeitnerReview(courseId?: number | null) {
  const qs = courseId ? `?course_id=${courseId}` : ''
  return useQuery({
    queryKey: ['student', 'leitner-review', courseId ?? 'all'],
    queryFn: () => apiFetch<LeitnerReviewData>(`/api/v1/student/leitner-review${qs}`),
  })
}

export function useSubmitLeitnerMutation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: {
      answers: Record<string, string>
      selected_question_ids: number[]
      course_id?: number | null
    }) =>
      apiFetch<LeitnerSubmitResponse>('/api/v1/student/leitner-review', {
        method: 'POST',
        body: payload,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['student'] })
    },
  })
}

export interface CodingLabDetailData {
  course: { id: number; code: string; title: string }
  topic: { id: number; code: string; title: string }
  exercise: {
    id: number
    title: string
    problem_md: string
    starter_code: string
    difficulty_weight: number
    difficulty_label: string
    hint_level_1: string | null
    hint_level_2: string | null
    primary_error_type: string
    primary_error_short: string
    time_limit_sec: number
  }
  initial_code: string
  sample_cases: Array<{
    id: number
    order_index: number
    description: string
    input_data: string
    expected_output: string
  }>
  hidden_count: number
  total_cases: number
  state: {
    last_is_correct: boolean
    fail_count: number
    attempt_count: number
    best_pass_rate: number
    effective_evidence: number
    leitner_box: number
  } | null
  sibling_exercises: Array<{
    id: number
    title: string
    difficulty_label: string
    is_solved: boolean
  }>
}

export interface CodingTestSuiteData {
  exercise_id: number
  time_limit_sec: number
  test_cases: Array<{
    id: number
    order_index: number
    description: string
    is_hidden: boolean
    input_data: string
    expected_output?: string
  }>
}

export interface CodingGradeResponse {
  attempt_id?: number | null
  exercise_id: number
  all_passed: boolean
  passed_count: number
  total_count: number
  score_percent: number
  best_pass_rate: number
  fail_count: number
  penalty_eta: number
  effective_evidence: number
  detected_error_type: string | null
  detected_error_short: string | null
  detected_error_label: string | null
  diagnostic_message: string
  leitner_box?: number
  mastery_snapshot?: {
    theory_m: number
    code_m: number
    confidence_c: number
    effective_m: number
    mastery_status: string
    gap_type: string
  } | null
  test_results: Array<{
    index: number
    test_case_id: number
    description: string
    is_hidden: boolean
    passed: boolean
    timed_out: boolean
    exception_type: string | null
    exception_message: string | null
    input_data: string | null
    expected_output: string | null
    actual_output: string | null
    runtime_ms: number
  }>
}

export function useTopicCodingEntry(courseId: number, topicId: number) {
  return useQuery({
    queryKey: ['courses', courseId, 'topics', topicId, 'coding-entry'],
    queryFn: () =>
      apiFetch<{
        course_id: number
        topic_id: number
        first_exercise_id: number | null
        exercises: ExerciseBrief[]
      }>(`/api/v1/courses/${courseId}/topics/${topicId}/coding`),
    enabled: Number.isFinite(courseId) && courseId > 0 && Number.isFinite(topicId) && topicId > 0,
  })
}

export function useCodingLabDetail(exerciseId: number) {
  return useQuery({
    queryKey: ['coding', exerciseId, 'detail'],
    queryFn: () => apiFetch<CodingLabDetailData>(`/api/v1/coding/${exerciseId}`),
    enabled: Number.isFinite(exerciseId) && exerciseId > 0,
  })
}

export function fetchCodingTestSuite(exerciseId: number) {
  return apiFetch<CodingTestSuiteData>(`/api/coding/${exerciseId}/test-suite`)
}

export function useSubmitCodingMutation(exerciseId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: {
      code: string
      execution_results: Array<{
        test_case_id: number
        actual_output: string
        exception_type: string | null
        exception_message: string | null
        timed_out: boolean
        runtime_ms: number
      }>
    }) =>
      apiFetch<CodingGradeResponse>(`/api/coding/${exerciseId}/submit`, {
        method: 'POST',
        body: payload,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['coding', exerciseId, 'detail'] })
      qc.invalidateQueries({ queryKey: ['student'] })
      qc.invalidateQueries({ queryKey: ['courses'] })
    },
  })
}
