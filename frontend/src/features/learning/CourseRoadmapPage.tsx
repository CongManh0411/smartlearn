import {
  IconAlertTriangle,
  IconArrowRight,
  IconBolt,
  IconBook2,
  IconChecklist,
  IconChevronDown,
  IconCircleCheck,
  IconClock,
  IconCode,
  IconCompass,
  IconEdit,
  IconPlayerPlay,
  IconRefresh,
  IconSettings,
  IconTargetArrow,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { toast } from 'sonner'

import { getRoleHomePath, useCurrentUser } from '@/api/auth'
import { ApiError } from '@/api/client'
import { useCourseRoadmap, useEnrollCourseMutation } from '@/api/learning'
import { ActionMenu, type ActionMenuItem } from '@/components/ui/action-menu'
import { Alert } from '@/components/ui/alert'
import { BackButton } from '@/components/ui/back-button'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { buttonVariants } from '@/components/ui/button-variants'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { CourseCoverArt } from '@/components/ui/course-cover-art'
import { ProgressBar } from '@/components/ui/progress'
import { Skeleton } from '@/components/ui/skeleton'
import { WhyDisclosure } from '@/components/ui/why-disclosure'
import { CourseDagFlow } from '@/features/learning/CourseDagFlow'
import {
  formatRecommendationCopy,
  formatTopicGapCopy,
  formatTopicStatus,
} from '@/lib/learner-copy'
import { toSpaPath } from '@/lib/paths'
import { cn } from '@/lib/utils'

type CourseDetailTab = 'curriculum' | 'suggestions' | 'order'
type TopicTierFilter = 'all' | 'core' | 'optional'

function renderTopicIcon(color: 'red' | 'yellow' | 'green' | 'gray') {
  if (color === 'green') return <IconCircleCheck size={14} aria-hidden="true" />
  if (color === 'red') return <IconAlertTriangle size={14} aria-hidden="true" />
  if (color === 'yellow') return <IconClock size={14} aria-hidden="true" />
  return <IconBook2 size={14} aria-hidden="true" />
}

export function CourseRoadmapPage() {
  const params = useParams()
  const navigate = useNavigate()
  const courseId = Number(params.courseId)
  const { data: user } = useCurrentUser()
  const { data, isLoading, error } = useCourseRoadmap(courseId)
  const enrollMutation = useEnrollCourseMutation()
  const [activeTab, setActiveTab] = useState<CourseDetailTab>('curriculum')
  const [tierFilter, setTierFilter] = useState<TopicTierFilter>('all')
  const [userToggledTopicId, setUserToggledTopicId] = useState<number | 'none' | null>(null)

  const handleEnrollAndStart = async () => {
    try {
      const res = await enrollMutation.mutateAsync(courseId)
      toast.success(res.message)
      if (data?.resume_lesson) {
        navigate(`/app/courses/${courseId}/lessons/${data.resume_lesson.id}`)
      }
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể ghi danh khóa học.')
    }
  }

  const handleSelectDiagramTopic = (topicId: number, targetCourseId: number) => {
    if (targetCourseId !== courseId) {
      navigate(`/app/courses/${targetCourseId}`)
      return
    }
    setActiveTab('curriculum')
    setUserToggledTopicId(topicId)
    setTimeout(() => {
      document
        .getElementById(`topic-card-${topicId}`)
        ?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }, 60)
  }

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải khóa học" className="space-y-5">
        <Skeleton className="h-56 w-full rounded-2xl" />
        <Skeleton className="h-12 w-full rounded-xl" />
        <Skeleton className="h-64 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải thông tin khóa học">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  const {
    course,
    core_topic_count,
    optional_topic_count,
    course_study_time,
    is_enrolled,
    diagnostic_completed,
    course_progress,
    course_gap_summary,
    recommendations,
    resume_lesson,
    dag,
    topics,
  } = data

  const isStaff = user?.role === 'instructor' || user?.role === 'admin'
  const canEnroll = (user?.role === 'student' || user?.role === 'admin') && !is_enrolled

  const totalExercises = topics.reduce((acc, t) => acc + t.coding_exercises.length, 0)
  const totalQuestions = topics.reduce((acc, t) => acc + t.question_count, 0)
  const coreCount = core_topic_count ?? topics.filter((t) => !t.topic.is_optional).length
  const optionalCount = optional_topic_count ?? topics.filter((t) => t.topic.is_optional).length
  const visibleTopics = topics.filter((card) => {
    if (tierFilter === 'core') return !card.topic.is_optional
    if (tierFilter === 'optional') return Boolean(card.topic.is_optional)
    return true
  })

  // Mặc định chỉ mở đúng 1 chương đang học (ưu tiên chương có cảnh báo cần củng cố hoặc bài đọc dang dở)
  const defaultOpenTopicId =
    topics.find((t) => t.color === 'red')?.topic.id ??
    resume_lesson?.topic_id ??
    topics.find((t) => t.color !== 'green')?.topic.id ??
    topics[0]?.topic.id ??
    null

  const expandedTopicId =
    userToggledTopicId === 'none'
      ? null
      : (userToggledTopicId ?? defaultOpenTopicId)

  const toggleTopic = (topicId: number) => {
    setUserToggledTopicId((prev) => {
      const current = prev === 'none' ? null : (prev ?? defaultOpenTopicId)
      return current === topicId ? 'none' : topicId
    })
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <BackButton
          fallbackTo={user ? getRoleHomePath(user.role) : '/app'}
          label="Quay lại màn hình trước"
          variant="subtle"
        />
      </div>

      {!course.is_published ? (
        <Alert tone="warning" title="Khóa học đang ở chế độ bản nháp">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span>Khóa học này chưa xuất bản công khai cho học viên.</span>
            {isStaff ? (
              <Link
                to={`/app/instructor/courses/${course.id}`}
                className={buttonVariants({ variant: 'outline', size: 'sm' })}
              >
                Quản lý khóa học
              </Link>
            ) : null}
          </div>
        </Alert>
      ) : null}

      {/* Khối Hero gọn gàng, 1 nút hành động chính nổi bật */}
      <section className="overflow-hidden rounded-2xl bg-gradient-to-br from-hero-navy via-navy-banner to-navy-card text-white shadow-sm">
        <div className="grid items-center gap-6 p-6 lg:grid-cols-12 lg:p-8">
          <div className="space-y-4 lg:col-span-8">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-white/15 px-3 py-0.5 font-mono text-xs font-semibold text-sky-200">
                {course.code}
              </span>
              {is_enrolled ? (
                <span className="rounded-full bg-emerald-400/20 px-3 py-0.5 text-xs font-semibold text-emerald-200">
                  Đã vững {course_gap_summary.mastered_count}/{topics.length} chương
                </span>
              ) : null}
            </div>

            <h1 className="text-2xl font-extrabold leading-tight tracking-tight lg:text-3xl">
              {course.title}
            </h1>

            {course.description ? (
              <p className="max-w-2xl text-sm leading-relaxed text-slate-200 sm:text-base">
                {course.description}
              </p>
            ) : null}

            <div className="flex flex-wrap items-center gap-x-5 gap-y-2 text-sm text-sky-100">
              <span>
                {topics.length} chương
                {optionalCount > 0 ? ` (${coreCount} bắt buộc • ${optionalCount} mở rộng)` : ''}
              </span>
              <span>{course_progress.course_total_lessons} bài đọc</span>
              <span>{totalExercises} bài viết code</span>
              <span>{totalQuestions} câu trắc nghiệm</span>
              {course_study_time && course_study_time.total_hours > 0 ? (
                <span
                  className="inline-flex items-center gap-1 rounded-full bg-white/12 px-2.5 py-0.5 text-xs font-semibold text-white"
                  title={`Đọc & ví dụ: ${course_study_time.reading_minutes} phút • Tự viết code: ${course_study_time.coding_minutes} phút • Trắc nghiệm & ôn tập: ${course_study_time.review_minutes} phút`}
                >
                  <IconClock size={13} aria-hidden="true" />
                  <span>~{course_study_time.total_hours} giờ thực học</span>
                </span>
              ) : null}
            </div>
            {course_study_time && course_study_time.total_minutes > 0 ? (
              <p className="text-xs text-sky-200/90">
                Phân bổ thời gian dự kiến: Đọc & ví dụ ({Math.round(course_study_time.reading_minutes / 6) / 10}g) •
                Tự viết code & bài tập ({Math.round(course_study_time.coding_minutes / 6) / 10}g) •
                Trắc nghiệm & ôn tập ({Math.round(course_study_time.review_minutes / 6) / 10}g)
              </p>
            ) : null}

            {is_enrolled ? (
              <div className="max-w-md space-y-1.5 pt-1">
                <div className="flex justify-between text-xs text-sky-200">
                  <span>
                    Đã đọc {course_progress.course_done_lessons}/{course_progress.course_total_lessons} bài
                  </span>
                  <span className="font-mono font-bold text-white">
                    {course_progress.course_progress_p}%
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-white/15">
                  <div
                    className="h-full rounded-full bg-emerald-400 transition-all"
                    style={{ width: `${Math.max(0, course_progress.course_progress_p)}%` }}
                  />
                </div>
              </div>
            ) : null}

            <div className="flex flex-wrap items-center gap-3 pt-2">
              {canEnroll ? (
                <Button
                  size="lg"
                  isLoading={enrollMutation.isPending}
                  onClick={() => void handleEnrollAndStart()}
                >
                  <span>Đăng ký và bắt đầu học</span>
                  <IconArrowRight size={17} aria-hidden="true" />
                </Button>
              ) : resume_lesson ? (
                <Link
                  to={`/app/courses/${course.id}/lessons/${resume_lesson.id}`}
                  className={buttonVariants({ variant: 'primary', size: 'lg' })}
                >
                  <span>Tiếp tục học</span>
                  <IconArrowRight size={17} aria-hidden="true" />
                </Link>
              ) : null}

              <Link
                to={`/app/courses/${course.id}/diagnostic`}
                className="inline-flex min-h-10 items-center gap-2 rounded-lg border border-white/25 bg-white/10 px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-white/20"
              >
                <IconCompass size={16} aria-hidden="true" />
                <span>
                  {diagnostic_completed ? 'Xem kiểm tra đầu vào' : 'Làm kiểm tra đầu vào'}
                </span>
              </Link>

              {isStaff ? (
                <Link
                  to={`/app/instructor/courses/${course.id}`}
                  className="inline-flex min-h-10 items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-semibold text-amber-200 hover:bg-white/10"
                >
                  <IconSettings size={16} aria-hidden="true" />
                  <span>Biên tập khóa học</span>
                </Link>
              ) : null}
            </div>
          </div>

          <div className="hidden lg:col-span-4 lg:block">
            <CourseCoverArt
              code={course.code}
              title={course.title}
              className="rounded-xl border border-white/15 shadow-lg"
            />
            <p className="mt-2.5 text-center text-xs text-slate-300">
              Giảng viên: <strong className="text-white">{course.instructor_name}</strong>
            </p>
          </div>
        </div>
      </section>

      {/* Thanh Tab gọn, cuộn ngang trên mobile */}
      <div className="border-b border-border bg-surface px-4 rounded-xl border">
        <div
          role="tablist"
          aria-label="Nội dung khóa học"
          className="flex gap-6 overflow-x-auto"
        >
          {(
            [
              { id: 'curriculum', label: `Chương trình học (${topics.length})` },
              {
                id: 'suggestions',
                label: `Gợi ý học tiếp (${recommendations.length})`,
              },
              { id: 'order', label: 'Thứ tự học trước – sau' },
            ] as const
          ).map((tab) => {
            const active = activeTab === tab.id
            return (
              <button
                key={tab.id}
                role="tab"
                type="button"
                aria-selected={active}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  'relative shrink-0 cursor-pointer py-3.5 text-sm font-bold whitespace-nowrap transition-colors',
                  active
                    ? 'text-primary after:absolute after:inset-x-0 after:bottom-0 after:h-[3px] after:rounded-t-full after:bg-primary'
                    : 'text-muted hover:text-foreground',
                )}
              >
                {tab.label}
              </button>
            )
          })}
        </div>
      </div>

      {/* TAB 1: CHƯƠNG TRÌNH HỌC (ACCORDION — CHỈ MỞ CHƯƠNG ĐANG HỌC) */}
      {activeTab === 'curriculum' ? (
        <div className="space-y-3">
          {optionalCount > 0 ? (
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-surface px-4 py-3 text-xs">
              <p className="text-muted">
                Lớp này tách rõ <strong className="text-foreground">chương Bắt buộc</strong> (đi thẳng sang lớp tiếp theo) và{' '}
                <strong className="text-foreground">chương Mở rộng</strong> (nhánh chuyên sâu, không chặn tiến trình lên Data Science/ML).
              </p>
              <div className="flex flex-wrap items-center gap-1.5">
                {(
                  [
                    { id: 'all', label: `Tất cả (${topics.length})` },
                    { id: 'core', label: `Bắt buộc (${coreCount})` },
                    { id: 'optional', label: `Mở rộng (${optionalCount})` },
                  ] as const
                ).map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => setTierFilter(item.id)}
                    className={cn(
                      'cursor-pointer rounded-full px-3 py-1 font-semibold transition-colors',
                      tierFilter === item.id
                        ? 'bg-primary text-white'
                        : 'bg-subtle text-muted hover:text-foreground',
                    )}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
            </div>
          ) : null}

          {visibleTopics.map((card) => {
            const t = card.topic
            const isOpen = expandedTopicId === t.id
            const status = formatTopicStatus(card.color, card.gap?.gap_type)
            const gapCopy = formatTopicGapCopy(card)

            const secondaryItems: ActionMenuItem[] = [
              {
                label: 'Luyện phần hay sai',
                icon: <IconTargetArrow size={16} aria-hidden="true" />,
                to: `/app/courses/${course.id}/topics/${t.id}/smart-practice`,
              },
              {
                label: 'Kiểm tra lại (đề mới)',
                icon: <IconRefresh size={16} aria-hidden="true" />,
                to: `/app/courses/${course.id}/topics/${t.id}/reassessment`,
              },
            ]
            if (isStaff) {
              secondaryItems.push({
                label: `Biên tập chương (${t.code})`,
                icon: <IconEdit size={16} aria-hidden="true" />,
                to: `/app/instructor/topics/${t.id}`,
              })
            }

            return (
              <Card
                key={t.id}
                id={`topic-card-${t.id}`}
                className={cn(
                  'scroll-mt-20 overflow-hidden rounded-xl transition-shadow',
                  isOpen && 'ring-1 ring-primary/25 shadow-sm',
                )}
              >
                {/* Header chương — bấm để mở/thu gọn */}
                <button
                  type="button"
                  aria-expanded={isOpen}
                  onClick={() => toggleTopic(t.id)}
                  className="flex w-full cursor-pointer items-center justify-between gap-4 bg-surface px-5 py-4 text-left transition-colors hover:bg-subtle/50"
                >
                  <div className="min-w-0 flex-1 space-y-1.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-md bg-subtle px-2 py-0.5 text-xs font-bold text-foreground">
                        Chương {card.topo_rank}
                      </span>
                      {t.is_optional ? (
                        <Badge variant="outline" className="border-dashed border-indigo-400/70 text-indigo-700 dark:text-indigo-300">
                          Mở rộng
                        </Badge>
                      ) : optionalCount > 0 ? (
                        <Badge variant="primary">Bắt buộc</Badge>
                      ) : null}
                      <Badge variant={status.tone}>
                        {renderTopicIcon(card.color)}
                        <span>{status.label}</span>
                      </Badge>
                      {card.study_time && card.study_time.total_hours > 0 ? (
                        <span
                          className="inline-flex items-center gap-1 text-xs font-medium text-muted"
                          title={`Đọc & ví dụ: ${card.study_time.reading_minutes} phút • Viết code: ${card.study_time.coding_minutes} phút • Trắc nghiệm & ôn tập: ${card.study_time.review_minutes} phút`}
                        >
                          <IconClock size={13} aria-hidden="true" />
                          <span>~{card.study_time.total_hours} giờ học</span>
                        </span>
                      ) : null}
                      {card.prerequisites.length > 0 ? (
                        <span
                          className="text-xs text-muted"
                          title={card.prerequisites
                            .map((p) =>
                              !p.is_external && p.topo_rank
                                ? `Chương ${p.topo_rank}: ${p.title}`
                                : `${p.title} (${p.course_code ?? p.code_label})`,
                            )
                            .join(', ')}
                        >
                          Cần học trước:{' '}
                          {card.prerequisites
                            .map((p) =>
                              !p.is_external && p.topo_rank
                                ? `Chương ${p.topo_rank}`
                                : p.is_external
                                  ? `${p.title} (${p.course_code ?? p.code_label})`
                                  : p.title || p.code_label,
                            )
                            .join(', ')}
                        </span>
                      ) : null}
                    </div>

                    <h2 className="text-base font-bold text-foreground">{t.title}</h2>
                  </div>

                  <div className="flex shrink-0 items-center gap-4">
                    <div className="hidden w-36 sm:block">
                      <div className="mb-1 flex justify-between text-xs text-muted">
                        <span>
                          {card.done_count}/{card.total_count} bài đọc
                        </span>
                        <span className="font-mono font-semibold text-foreground">
                          {card.progress_p}%
                        </span>
                      </div>
                      <ProgressBar
                        value={card.progress_p}
                        label={`Tiến độ chương ${t.title}`}
                        tone={card.progress_p >= 100 ? 'success' : 'primary'}
                      />
                    </div>

                    <span
                      aria-hidden="true"
                      className={cn(
                        'grid size-8 place-items-center rounded-full bg-subtle text-muted transition-transform duration-150',
                        isOpen && 'rotate-180 bg-primary-soft text-primary',
                      )}
                    >
                      <IconChevronDown size={18} />
                    </span>
                  </div>
                </button>

                {isOpen ? (
                  <CardContent className="space-y-4 border-t border-border p-5">
                    {card.study_time && card.study_time.total_minutes > 0 ? (
                      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 rounded-lg bg-subtle/60 px-3.5 py-2 text-xs text-muted">
                        <span className="font-semibold text-foreground">
                          Thời lượng thực học (~{card.study_time.total_hours} giờ):
                        </span>
                        <span>Đọc hiểu & ví dụ: {card.study_time.reading_minutes} phút</span>
                        <span>• Tự viết code: {card.study_time.coding_minutes} phút</span>
                        <span>• Trắc nghiệm & ôn tập: {card.study_time.review_minutes} phút</span>
                      </div>
                    ) : null}
                    {/* Cảnh báo gọn 1 câu + Vì sao? */}
                    {gapCopy ? (
                      <Alert tone={gapCopy.tone} title={gapCopy.title}>
                        <div className="space-y-2.5">
                          <p className="text-sm">{gapCopy.shortSummary}</p>
                          <div className="flex flex-wrap items-center gap-3">
                            {card.root_gap_topic ? (
                              <Link
                                to={`/app/courses/${card.root_gap_topic.course_id}/topics/${card.root_gap_topic.topic_id}/quiz`}
                                className={buttonVariants({ variant: 'destructive', size: 'sm' })}
                              >
                                <span>Ôn lại phần gốc: {card.root_gap_topic.title}</span>
                                <IconArrowRight size={15} aria-hidden="true" />
                              </Link>
                            ) : null}
                            {card.mini_check_targets.slice(0, 1).map((mc) => (
                              <Link
                                key={`${mc.course_id}-${mc.topic_id}`}
                                to={`/app/courses/${mc.course_id}/topics/${mc.topic_id}/mini-check`}
                                className={buttonVariants({ variant: 'warning', size: 'sm' })}
                              >
                                <IconBolt size={15} aria-hidden="true" />
                                <span>Kiểm tra nhanh 4 câu ({mc.code})</span>
                              </Link>
                            ))}
                            <WhyDisclosure points={gapCopy.whyPoints} />
                          </div>
                        </div>
                      </Alert>
                    ) : null}

                    {/* Danh sách bài đọc & bài tập viết code */}
                    <div className="divide-y divide-border rounded-xl border border-border">
                      {card.lessons.map((l, idx) => (
                        <Link
                          key={l.id}
                          to={`/app/courses/${course.id}/lessons/${l.id}`}
                          className="flex items-start justify-between gap-3 px-4 py-3.5 text-sm transition-colors hover:bg-primary-soft/45 sm:items-center"
                        >
                          <div className="flex min-w-0 flex-1 items-start gap-3 sm:items-center">
                            <span
                              className={cn(
                                'grid size-8 shrink-0 place-items-center rounded-full font-mono text-xs font-bold',
                                l.is_completed
                                  ? 'bg-success text-white'
                                  : 'bg-primary-soft text-primary',
                              )}
                            >
                              {l.is_completed ? (
                                <IconCircleCheck size={17} aria-hidden="true" />
                              ) : (
                                idx + 1
                              )}
                            </span>
                            <div className="min-w-0 flex-1">
                              <p className="break-words font-semibold leading-snug text-foreground">
                                {l.title}
                              </p>
                              <p className="mt-0.5 text-xs text-muted">
                                Bài đọc • {l.estimated_minutes} phút
                              </p>
                            </div>
                          </div>

                          <span className="mt-1 inline-flex shrink-0 items-center gap-1 text-sm font-semibold text-primary sm:mt-0">
                            <span>{l.is_completed ? 'Xem lại' : 'Đọc bài'}</span>
                            <IconPlayerPlay size={15} aria-hidden="true" />
                          </span>
                        </Link>
                      ))}

                      {card.coding_exercises.map((ex) => (
                        <Link
                          key={ex.id}
                          to={`/app/courses/${course.id}/topics/${t.id}/coding/${ex.id}`}
                          className="flex items-start justify-between gap-3 px-4 py-3.5 text-sm transition-colors hover:bg-primary-soft/45 sm:items-center"
                        >
                          <div className="flex min-w-0 flex-1 items-start gap-3 sm:items-center">
                            <span
                              className={cn(
                                'grid size-8 shrink-0 place-items-center rounded-full',
                                ex.is_solved
                                  ? 'bg-success text-white'
                                  : 'bg-primary-soft text-primary',
                              )}
                            >
                              <IconCode size={16} aria-hidden="true" />
                            </span>
                            <div className="min-w-0 flex-1">
                              <p className="break-words font-semibold leading-snug text-foreground">
                                {ex.title}
                              </p>
                              <p className="mt-0.5 text-xs text-muted">Bài tập viết code</p>
                            </div>
                          </div>

                          <Badge variant={ex.is_solved ? 'success' : 'primary'} className="shrink-0">
                            {ex.is_solved ? (
                              <>
                                <IconCircleCheck size={13} aria-hidden="true" />
                                <span>Đã đạt</span>
                              </>
                            ) : (
                              <span>Viết code</span>
                            )}
                          </Badge>
                        </Link>
                      ))}
                    </div>

                    {/* 1 nút luyện tập chính + 1 menu gom các nút phụ */}
                    <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                      <Link
                        to={`/app/courses/${course.id}/topics/${t.id}/quiz`}
                        className={buttonVariants({
                          variant: 'primary',
                          size: 'sm',
                        })}
                      >
                        <IconChecklist size={16} aria-hidden="true" />
                        <span>
                          Làm trắc nghiệm (Đã đúng {card.solved_question_count}/
                          {card.question_count} câu)
                        </span>
                      </Link>

                      <ActionMenu label="Thêm tùy chọn" items={secondaryItems} />
                    </div>
                  </CardContent>
                ) : null}
              </Card>
            )
          })}
        </div>
      ) : null}

      {/* TAB 2: GỢI Ý HỌC TIẾP */}
      {activeTab === 'suggestions' ? (
        <div className="space-y-4">
          {recommendations.length > 0 ? (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {recommendations.map((rec, idx) => {
                const copy = formatRecommendationCopy(rec)
                return (
                  <Card
                    key={`${rec.topic_id}-${rec.category}`}
                    className={cn(
                      'flex flex-col justify-between rounded-xl',
                      idx === 0 && 'border-primary/40 ring-1 ring-primary/15',
                    )}
                  >
                    <CardContent className="flex h-full flex-col justify-between gap-4 p-5">
                      <div className="space-y-2.5">
                        <Badge variant={copy.badgeTone}>{copy.badgeLabel}</Badge>
                        <h3 className="text-base font-bold text-foreground">
                          {rec.topic_title}
                        </h3>
                        <p className="text-sm leading-relaxed text-muted">
                          {copy.shortDescription}
                        </p>
                        <WhyDisclosure points={copy.whyPoints} />
                      </div>
                      <Link
                        to={toSpaPath(copy.actionUrl)}
                        className={buttonVariants({
                          variant: idx === 0 ? 'primary' : 'outline',
                          size: 'sm',
                          className: 'w-full',
                        })}
                      >
                        <span>{copy.ctaLabel}</span>
                        <IconArrowRight size={15} aria-hidden="true" />
                      </Link>
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          ) : (
            <Card>
              <CardContent className="py-10 text-center text-sm text-muted">
                Hiện chưa có gợi ý riêng. Hãy bắt đầu đọc bài giảng hoặc làm kiểm tra đầu vào.
              </CardContent>
            </Card>
          )}
        </div>
      ) : null}

      {/* TAB 3: THỨ TỰ HỌC TRƯỚC – SAU */}
      {activeTab === 'order' ? (
        <Card className="rounded-xl">
          <CardHeader>
            <CardTitle>Sơ đồ thứ tự học trước – sau</CardTitle>
            <CardDescription>
              Mũi tên chỉ chương cần nắm vững trước khi học chương tiếp theo. Nhấn vào từng ô để mở chương đó.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <CourseDagFlow
              nodes={dag.nodes}
              edges={dag.edges}
              onSelectTopic={handleSelectDiagramTopic}
            />
          </CardContent>
        </Card>
      ) : null}
    </div>
  )
}
