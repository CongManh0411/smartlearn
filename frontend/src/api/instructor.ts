import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { apiFetch } from '@/api/client'

export interface InstructorCourseCard {
  id: number
  code: string
  title: string
  description: string | null
  is_published: boolean
  instructor_id: number
  topic_count: number
  lesson_count: number
  question_count: number
  exercise_count: number
  enrollment_count: number
  student_count: number
  avg_progress_p: number
  diagnostic_rate: number
  root_gap_students: number
  highest_gap_topic: {
    topic_code: string
    topic_title: string
    combined_gap_rate: number
    recommendation_vi: string
  } | null
}

export interface InstructorAnalyticsPayload {
  course: {
    course_id: number
    code: string
    title: string
    instructor_id: number
    is_published: boolean
    topic_count: number
  }
  thresholds: Record<string, number>
  overview: {
    student_count: number
    enrolled_count: number
    avg_progress_p: number
    diagnostic_completed_count: number
    diagnostic_completion_rate: number
    avg_theory_m: number
    avg_code_m: number
    avg_effective_m: number
    students_with_root_gap_count: number
    students_with_any_gap_count: number
    total_error_items: number
    total_error_occurrences: number
    dominant_error_type: string | null
    dominant_error_short: string | null
    dominant_error_label: string | null
    teaching_advice_vi: string
  }
  topics: Array<{
    topic_id: number
    topic_code: string
    topic_title: string
    topo_rank: number
    blocking_factor: number
    avg_progress_p: number
    avg_theory_m: number
    avg_code_m: number
    avg_effective_m: number
    mastered_count: number
    root_gap_count: number
    root_gap_rate: number
    local_gap_count: number
    local_gap_rate: number
    blocked_student_count: number
  }>
  gap_alerts: Array<{
    topic_id: number
    topic_code: string
    topic_title: string
    alert_type: string
    root_gap_rate: number
    local_gap_rate: number
    blocked_student_count: number
    recommendation_vi: string
  }>
  error_distribution: {
    keys: string[]
    labels: string[]
    full_labels: string[]
    values: number[]
    item_values: number[]
    total_error_items: number
    total_occurrences: number
    dominant_error_label: string | null
    teaching_advice_vi: string
  }
  students: Array<{
    student_id: number
    username: string
    full_name: string
    email: string
    diagnostic_completed: boolean
    progress_p: number
    done_lessons: number
    total_lessons: number
    avg_theory_m: number
    avg_code_m: number
    avg_effective_m: number
    mastered_topics: number
    total_topics: number
    root_gap_count: number
    root_gap_codes: string[]
    local_gap_count: number
    local_gap_codes: string[]
    dominant_error_short: string | null
    leitner_due_count: number
    risk_level: 'high' | 'medium' | 'low'
    risk_label: string
  }>
}

export interface InstructorDashboardData {
  summary: {
    course_count: number
    published_count: number
    topic_count: number
    lesson_count: number
    enrollment_count: number
  }
  courses: InstructorCourseCard[]
  selected_course_id: number | null
  selected_analytics: InstructorAnalyticsPayload | null
}

export interface InstructorCourseDetailData {
  course: {
    id: number
    code: string
    title: string
    description: string | null
    is_published: boolean
    instructor_id: number
  }
  topics: Array<{
    topo_rank: number
    id: number
    code: string
    title: string
    description: string | null
    order_index: number
    blocking_b: number
    lesson_count: number
    question_count: number
    exercise_count: number
    prerequisites: Array<{
      edge_id: number
      topic_id: number
      code: string
      title: string
      label: string
      is_external: boolean
    }>
  }>
  candidate_prereq_topics: Array<{
    id: number
    course_id: number
    course_code: string
    is_same_course: boolean
    display: string
  }>
  dag: {
    nodes: Array<{
      id: string
      topic_id: number
      course_id: number
      code: string
      title: string
      topo_rank: number
      blocking_b?: number
      is_external: boolean
    }>
    edges: Array<{
      id: string
      edge_id: number
      source: string
      target: string
      is_external: boolean
    }>
  }
  next_order_index: number
}

export interface InstructorTopicDetailData {
  course: { id: number; code: string; title: string }
  topic: {
    id: number
    code: string
    title: string
    description: string | null
    order_index: number
  }
  prerequisites: Array<{ id: number; code: string; title: string }>
  meta_options: {
    question_types: Array<{ key: string; label: string }>
    skill_dimensions: Array<{ key: string; label: string }>
    error_types: Array<{ key: string; short_label: string; label: string }>
    difficulties: Array<{ weight: number; label: string }>
  }
  lessons: Array<{
    id: number
    title: string
    content_md: string
    order_index: number
    estimated_minutes: number
  }>
  questions: Array<{
    id: number
    question_type: string
    question_type_label: string
    skill_dimension: string
    skill_label: string
    difficulty_weight: number
    difficulty_label: string
    primary_error_type: string
    primary_error_short: string
    prompt_md: string
    code_snippet: string | null
    options: Array<{
      key: string
      text: string
      distractor_error_type?: string | null
    }>
    correct_answer: string
    explanation_md: string | null
  }>
  exercises: Array<{
    id: number
    title: string
    problem_md: string
    starter_code: string
    solution_code: string
    difficulty_weight: number
    difficulty_label: string
    primary_error_type: string
    primary_error_short: string
    time_limit_sec: number
    hint_level_1: string
    hint_level_2: string
    test_cases: Array<{
      id: number
      input_data: string
      expected_output: string
      description: string
      is_hidden: boolean
      order_index: number
    }>
  }>
}

export function useInstructorDashboard(courseId?: number | null) {
  const qs = courseId ? `?course_id=${courseId}` : ''
  return useQuery({
    queryKey: ['instructor', 'dashboard', courseId ?? 'default'],
    queryFn: () => apiFetch<InstructorDashboardData>(`/api/v1/instructor/dashboard${qs}`),
  })
}

export function useInstructorCourseDetail(courseId: number) {
  return useQuery({
    queryKey: ['instructor', 'courses', courseId],
    queryFn: () =>
      apiFetch<InstructorCourseDetailData>(`/api/v1/instructor/courses/${courseId}`),
    enabled: Number.isFinite(courseId) && courseId > 0,
  })
}

export function useInstructorCourseAnalytics(courseId: number) {
  return useQuery({
    queryKey: ['instructor', 'courses', courseId, 'analytics'],
    queryFn: () =>
      apiFetch<{
        course: { id: number; code: string; title: string; is_published: boolean }
        sibling_courses: Array<{ id: number; code: string; title: string }>
        analytics: InstructorAnalyticsPayload
      }>(`/api/v1/instructor/courses/${courseId}/analytics`),
    enabled: Number.isFinite(courseId) && courseId > 0,
  })
}

export function useInstructorTopicDetail(topicId: number) {
  return useQuery({
    queryKey: ['instructor', 'topics', topicId],
    queryFn: () =>
      apiFetch<InstructorTopicDetailData>(`/api/v1/instructor/topics/${topicId}`),
    enabled: Number.isFinite(topicId) && topicId > 0,
  })
}

export function useImportTemplate() {
  return useQuery({
    queryKey: ['instructor', 'import-template'],
    queryFn: () =>
      apiFetch<{ sample_json_str: string }>('/api/v1/instructor/import/template'),
  })
}

export function useInstructorMutations() {
  const qc = useQueryClient()
  const invalidateAll = () => {
    void qc.invalidateQueries({ queryKey: ['instructor'] })
    void qc.invalidateQueries({ queryKey: ['courses'] })
    void qc.invalidateQueries({ queryKey: ['student'] })
  }

  const createCourse = useMutation({
    mutationFn: (body: {
      code: string
      title: string
      description?: string
      is_published: boolean
    }) =>
      apiFetch<{ message: string; course: { id: number; code: string } }>(
        '/api/v1/instructor/courses',
        { method: 'POST', body },
      ),
    onSuccess: invalidateAll,
  })

  const updateCourse = useMutation({
    mutationFn: ({
      courseId,
      ...body
    }: {
      courseId: number
      code: string
      title: string
      description?: string
      is_published: boolean
    }) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/courses/${courseId}`, {
        method: 'PUT',
        body,
      }),
    onSuccess: invalidateAll,
  })

  const togglePublishCourse = useMutation({
    mutationFn: (courseId: number) =>
      apiFetch<{ message: string; is_published: boolean }>(
        `/api/v1/instructor/courses/${courseId}/toggle-publish`,
        { method: 'POST' },
      ),
    onSuccess: invalidateAll,
  })

  const deleteCourse = useMutation({
    mutationFn: (courseId: number) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/courses/${courseId}`, {
        method: 'DELETE',
      }),
    onSuccess: invalidateAll,
  })

  const createTopic = useMutation({
    mutationFn: ({
      courseId,
      ...body
    }: {
      courseId: number
      code: string
      title: string
      description?: string
      order_index: number
      prerequisite_ids: number[]
    }) =>
      apiFetch<{ message: string; topic: { id: number } }>(
        `/api/v1/instructor/courses/${courseId}/topics`,
        { method: 'POST', body },
      ),
    onSuccess: invalidateAll,
  })

  const updateTopic = useMutation({
    mutationFn: ({
      topicId,
      ...body
    }: {
      topicId: number
      code: string
      title: string
      description?: string
      order_index: number
    }) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/topics/${topicId}`, {
        method: 'PUT',
        body,
      }),
    onSuccess: invalidateAll,
  })

  const deleteTopic = useMutation({
    mutationFn: (topicId: number) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/topics/${topicId}`, {
        method: 'DELETE',
      }),
    onSuccess: invalidateAll,
  })

  const addPrereqEdge = useMutation({
    mutationFn: ({
      courseId,
      prerequisite_topic_id,
      topic_id,
    }: {
      courseId: number
      prerequisite_topic_id: number
      topic_id: number
    }) =>
      apiFetch<{ message: string; edge_id: number }>(
        `/api/v1/instructor/courses/${courseId}/prerequisites`,
        {
          method: 'POST',
          body: { prerequisite_topic_id, topic_id },
        },
      ),
    onSuccess: invalidateAll,
  })

  const deletePrereqEdge = useMutation({
    mutationFn: ({ courseId, edgeId }: { courseId: number; edgeId: number }) =>
      apiFetch<{ message: string }>(
        `/api/v1/instructor/courses/${courseId}/prerequisites/${edgeId}`,
        { method: 'DELETE' },
      ),
    onSuccess: invalidateAll,
  })

  const createLesson = useMutation({
    mutationFn: ({
      topicId,
      ...body
    }: {
      topicId: number
      title: string
      content_md: string
      order_index: number
      estimated_minutes: number
    }) =>
      apiFetch<{ message: string; lesson_id: number }>(
        `/api/v1/instructor/topics/${topicId}/lessons`,
        { method: 'POST', body },
      ),
    onSuccess: invalidateAll,
  })

  const updateLesson = useMutation({
    mutationFn: ({
      lessonId,
      ...body
    }: {
      lessonId: number
      title: string
      content_md: string
      order_index: number
      estimated_minutes: number
    }) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/lessons/${lessonId}`, {
        method: 'PUT',
        body,
      }),
    onSuccess: invalidateAll,
  })

  const deleteLesson = useMutation({
    mutationFn: (lessonId: number) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/lessons/${lessonId}`, {
        method: 'DELETE',
      }),
    onSuccess: invalidateAll,
  })

  const createQuestion = useMutation({
    mutationFn: ({
      topicId,
      ...body
    }: {
      topicId: number
      question_type: string
      skill_dimension: string
      difficulty_weight: number
      primary_error_type: string
      prompt_md: string
      code_snippet?: string
      options: Array<{ key: string; text: string; distractor_error_type?: string | null }>
      correct_answer: string
      explanation_md?: string
    }) =>
      apiFetch<{ message: string; question_id: number }>(
        `/api/v1/instructor/topics/${topicId}/questions`,
        { method: 'POST', body },
      ),
    onSuccess: invalidateAll,
  })

  const updateQuestion = useMutation({
    mutationFn: ({
      questionId,
      ...body
    }: {
      questionId: number
      question_type: string
      skill_dimension: string
      difficulty_weight: number
      primary_error_type: string
      prompt_md: string
      code_snippet?: string
      options: Array<{ key: string; text: string; distractor_error_type?: string | null }>
      correct_answer: string
      explanation_md?: string
    }) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/questions/${questionId}`, {
        method: 'PUT',
        body,
      }),
    onSuccess: invalidateAll,
  })

  const deleteQuestion = useMutation({
    mutationFn: (questionId: number) =>
      apiFetch<{ message: string }>(`/api/v1/instructor/questions/${questionId}`, {
        method: 'DELETE',
      }),
    onSuccess: invalidateAll,
  })

  const createExercise = useMutation({
    mutationFn: ({
      topicId,
      ...body
    }: {
      topicId: number
      title: string
      problem_md: string
      starter_code: string
      solution_code?: string
      difficulty_weight: number
      primary_error_type: string
      time_limit_sec: number
      hint_level_1?: string
      hint_level_2?: string
      test_cases: Array<{
        input_data: string
        expected_output: string
        description: string
        is_hidden: boolean
      }>
    }) =>
      apiFetch<{ message: string; exercise_id: number }>(
        `/api/v1/instructor/topics/${topicId}/coding-exercises`,
        { method: 'POST', body },
      ),
    onSuccess: invalidateAll,
  })

  const updateExercise = useMutation({
    mutationFn: ({
      exerciseId,
      ...body
    }: {
      exerciseId: number
      title: string
      problem_md: string
      starter_code: string
      solution_code?: string
      difficulty_weight: number
      primary_error_type: string
      time_limit_sec: number
      hint_level_1?: string
      hint_level_2?: string
      test_cases: Array<{
        input_data: string
        expected_output: string
        description: string
        is_hidden: boolean
      }>
    }) =>
      apiFetch<{ message: string }>(
        `/api/v1/instructor/coding-exercises/${exerciseId}`,
        { method: 'PUT', body },
      ),
    onSuccess: invalidateAll,
  })

  const deleteExercise = useMutation({
    mutationFn: (exerciseId: number) =>
      apiFetch<{ message: string }>(
        `/api/v1/instructor/coding-exercises/${exerciseId}`,
        { method: 'DELETE' },
      ),
    onSuccess: invalidateAll,
  })

  const importJson = useMutation({
    mutationFn: (json_text: string) =>
      apiFetch<{ message: string; stats: Record<string, number> }>(
        '/api/v1/instructor/import',
        { method: 'POST', body: { json_text } },
      ),
    onSuccess: invalidateAll,
  })

  const importBuiltinSample = useMutation({
    mutationFn: () =>
      apiFetch<{ message: string; stats: Record<string, number> }>(
        '/api/v1/instructor/import/sample',
        { method: 'POST' },
      ),
    onSuccess: invalidateAll,
  })

  return {
    createCourse,
    updateCourse,
    togglePublishCourse,
    deleteCourse,
    createTopic,
    updateTopic,
    deleteTopic,
    addPrereqEdge,
    deletePrereqEdge,
    createLesson,
    updateLesson,
    deleteLesson,
    createQuestion,
    updateQuestion,
    deleteQuestion,
    createExercise,
    updateExercise,
    deleteExercise,
    importJson,
    importBuiltinSample,
  }
}

export async function downloadCourseExportJson(courseId: number) {
  const data = await apiFetch<{ filename: string; curriculum: unknown }>(
    `/api/v1/instructor/courses/${courseId}/export`,
  )
  const blob = new Blob([JSON.stringify(data.curriculum, null, 2)], {
    type: 'application/json;charset=utf-8',
  })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = data.filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}
