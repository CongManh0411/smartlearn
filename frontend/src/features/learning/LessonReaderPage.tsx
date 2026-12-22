import {
  IconArrowLeft,
  IconArrowRight,
  IconBook2,
  IconCheck,
  IconChecklist,
  IconChevronDown,
  IconCircle,
  IconCircleCheck,
  IconClock,
  IconCode,
  IconEdit,
  IconList,
  IconLock,
  IconRotate2,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { toast } from 'sonner'

import { useCurrentUser } from '@/api/auth'
import { ApiError } from '@/api/client'
import {
  useCourseRoadmap,
  useLessonReader,
  useUpdateLessonProgressMutation,
} from '@/api/learning'
import { ActionMenu, type ActionMenuItem } from '@/components/ui/action-menu'
import { Alert } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { buttonVariants } from '@/components/ui/button-variants'
import { Card, CardContent, CardFooter, CardHeader } from '@/components/ui/card'
import { MarkdownContent } from '@/components/ui/markdown'
import { ProgressBar } from '@/components/ui/progress'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

export function LessonReaderPage() {
  const params = useParams()
  const navigate = useNavigate()
  const courseId = Number(params.courseId)
  const lessonId = Number(params.lessonId)

  const { data: user } = useCurrentUser()
  const { data, isLoading, error } = useLessonReader(courseId, lessonId)
  const { data: roadmapData, isLoading: isRoadmapLoading } = useCourseRoadmap(courseId)
  const progressMutation = useUpdateLessonProgressMutation(courseId, lessonId)

  const [mobileOutlineOpen, setMobileOutlineOpen] = useState(false)
  const [expandedOutlineTopicId, setExpandedOutlineTopicId] = useState<number | null>(null)

  const handleMarkCompleted = async (goNextLessonId?: number | null) => {
    try {
      const res = await progressMutation.mutateAsync(true)
      toast.success(res.message)
      if (goNextLessonId) {
        navigate(`/app/courses/${courseId}/lessons/${goNextLessonId}`)
      }
    } catch (err) {
      toast.error(
        err instanceof ApiError ? err.message : 'Không thể cập nhật tiến độ bài giảng.',
      )
    }
  }

  const handleResetCompleted = async () => {
    try {
      const res = await progressMutation.mutateAsync(false)
      toast.success(res.message)
    } catch (err) {
      toast.error(
        err instanceof ApiError ? err.message : 'Không thể đặt lại trạng thái bài giảng.',
      )
    }
  }

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải bài giảng" className="grid gap-5 lg:grid-cols-12">
        <Skeleton className="hidden h-96 lg:col-span-4 lg:block xl:col-span-3" />
        <Skeleton className="h-[520px] lg:col-span-8 xl:col-span-9" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải bài giảng">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  const {
    course,
    topic,
    lesson,
    is_completed,
    topic_progress,
    course_progress,
    topic_question_count,
    topic_exercise_count,
    first_exercise_id,
    outline,
    prev_lesson,
    next_lesson,
  } = data

  const isStaff = user?.role === 'instructor' || user?.role === 'admin'
  const canTrackProgress = user?.role === 'student' || user?.role === 'admin'
  const activeOutlineTopicId = expandedOutlineTopicId ?? topic.id

  const quizPath = `/app/courses/${course.id}/topics/${topic.id}/quiz`
  const codingPath =
    topic_exercise_count > 0 && first_exercise_id
      ? `/app/courses/${course.id}/topics/${topic.id}/coding/${first_exercise_id}`
      : null

  const hasPracticeInTopic = topic_question_count > 0 || Boolean(codingPath)

  // Lấy trạng thái làm bài tập thực tế của chương từ dữ liệu roadmap
  const topicCard = roadmapData?.topics.find((t) => t.topic.id === topic.id)
  const solvedQuizCount = topicCard?.solved_question_count ?? 0
  const solvedCodingCount = topicCard?.solved_exercise_count ?? 0

  const hasQuiz = topic_question_count > 0
  const hasCoding = Boolean(codingPath)
  const quizDone = !hasQuiz || solvedQuizCount > 0
  const codingDone = !hasCoding || solvedCodingCount > 0
  const requiredParts = (hasQuiz ? 1 : 0) + (hasCoding ? 1 : 0)
  const completedParts = (hasQuiz && quizDone ? 1 : 0) + (hasCoding && codingDone ? 1 : 0)

  // Phải làm đủ cả Trắc nghiệm và Viết code (nếu chương có cả hai) mới mở khóa nút Hoàn thành
  const hasDoneAllPractice = quizDone && codingDone

  const completionLocked =
    canTrackProgress &&
    !is_completed &&
    hasPracticeInTopic &&
    (isRoadmapLoading || !hasDoneAllPractice)

  const lockedReasonText =
    !quizDone && !codingDone
      ? 'Cần làm Trắc nghiệm & Viết code'
      : !quizDone
        ? 'Cần làm thêm Trắc nghiệm'
        : 'Cần làm thêm bài Viết code'

  // Kiểm tra xem bài tiếp theo có thuộc cùng chương không
  const currentOutlineTopic = outline.find((t) => t.id === topic.id)
  const currentLessonIdx = currentOutlineTopic
    ? currentOutlineTopic.lessons.findIndex((item) => item.id === lesson.id)
    : -1
  const nextLessonInSameTopic =
    currentOutlineTopic && currentLessonIdx >= 0
      ? (currentOutlineTopic.lessons[currentLessonIdx + 1] ?? null)
      : null

  const secondaryItems: ActionMenuItem[] = []
  if (canTrackProgress && is_completed) {
    secondaryItems.push({
      label: 'Đặt lại chưa hoàn thành',
      icon: <IconRotate2 size={16} aria-hidden="true" />,
      onClick: () => void handleResetCompleted(),
    })
  }
  if (isStaff) {
    secondaryItems.push({
      label: 'Biên tập bài giảng này',
      icon: <IconEdit size={16} aria-hidden="true" />,
      to: `/app/instructor/topics/${topic.id}`,
    })
  }

  const outlineContent = (
    <div className="divide-y divide-border text-sm">
      {outline.map((t, idx) => {
        const isExpanded = activeOutlineTopicId === t.id
        const isCurrentTopic = t.id === topic.id
        return (
          <div key={t.id}>
            <button
              type="button"
              aria-expanded={isExpanded}
              onClick={() => setExpandedOutlineTopicId(isExpanded ? -1 : t.id)}
              className="flex w-full cursor-pointer items-start justify-between gap-2 bg-subtle/60 px-4 py-3 text-left transition-colors hover:bg-subtle"
            >
              <span className="min-w-0 flex-1 break-words text-sm font-semibold leading-snug text-foreground">
                Chương {idx + 1}: {t.title}
                {t.is_optional ? (
                  <span className="ml-1.5 inline-block rounded border border-dashed border-indigo-400/70 px-1.5 py-0.2 text-[10px] font-semibold text-indigo-700 dark:text-indigo-300">
                    Mở rộng
                  </span>
                ) : null}
              </span>
              <span className="mt-0.5 flex shrink-0 items-center gap-1.5">
                <span className="font-mono text-xs text-muted">
                  {t.done_count}/{t.total_count}
                </span>
                <IconChevronDown
                  size={16}
                  aria-hidden="true"
                  className={cn(
                    'text-muted transition-transform duration-150',
                    isExpanded && 'rotate-180',
                  )}
                />
              </span>
            </button>

            {isExpanded ? (
              <ul className="divide-y divide-border/60">
                {t.lessons.map((item) => {
                  const isActive = item.id === lesson.id
                  return (
                    <li key={item.id}>
                      <Link
                        to={`/app/courses/${course.id}/lessons/${item.id}`}
                        aria-current={isActive ? 'page' : undefined}
                        onClick={() => setMobileOutlineOpen(false)}
                        className={cn(
                          'flex items-start gap-2.5 px-4 py-2.5 text-sm transition-colors',
                          isActive
                            ? 'bg-primary-soft font-semibold text-primary-soft-fg'
                            : 'text-foreground hover:bg-subtle/50',
                        )}
                      >
                        {item.is_completed ? (
                          <IconCircleCheck
                            size={16}
                            aria-hidden="true"
                            className="mt-0.5 shrink-0 text-success"
                          />
                        ) : (
                          <IconCircle
                            size={16}
                            aria-hidden="true"
                            className="mt-0.5 shrink-0 text-muted"
                          />
                        )}
                        <span className="min-w-0 flex-1 break-words leading-snug">
                          {item.title}
                        </span>
                      </Link>
                    </li>
                  )
                })}

                {isCurrentTopic && topic_question_count > 0 ? (
                  <li>
                    <Link
                      to={quizPath}
                      onClick={() => setMobileOutlineOpen(false)}
                      className="flex items-center justify-between gap-2 px-4 py-2.5 text-sm font-medium text-primary hover:bg-primary-soft/50"
                    >
                      <span className="inline-flex min-w-0 items-center gap-2">
                        {quizDone ? (
                          <IconCircleCheck
                            size={16}
                            aria-hidden="true"
                            className="shrink-0 text-success"
                          />
                        ) : (
                          <IconChecklist size={16} aria-hidden="true" className="shrink-0" />
                        )}
                        <span className="break-words leading-snug">
                          Trắc nghiệm ({topic_question_count} câu)
                        </span>
                      </span>
                      {quizDone ? (
                        <span className="shrink-0 font-mono text-xs text-success-fg">
                          Đúng {solvedQuizCount}/{topic_question_count}
                        </span>
                      ) : null}
                    </Link>
                  </li>
                ) : null}

                {isCurrentTopic && codingPath ? (
                  <li>
                    <Link
                      to={codingPath}
                      onClick={() => setMobileOutlineOpen(false)}
                      className="flex items-center justify-between gap-2 px-4 py-2.5 text-sm font-medium text-primary hover:bg-primary-soft/50"
                    >
                      <span className="inline-flex min-w-0 items-center gap-2">
                        {codingDone ? (
                          <IconCircleCheck
                            size={16}
                            aria-hidden="true"
                            className="shrink-0 text-success"
                          />
                        ) : (
                          <IconCode size={16} aria-hidden="true" className="shrink-0" />
                        )}
                        <span className="break-words leading-snug">
                          Viết code ({topic_exercise_count} bài)
                        </span>
                      </span>
                      {codingDone ? (
                        <span className="shrink-0 font-mono text-xs text-success-fg">
                          Đạt {solvedCodingCount}/{topic_exercise_count}
                        </span>
                      ) : null}
                    </Link>
                  </li>
                ) : null}
              </ul>
            ) : null}
          </div>
        )
      })}
    </div>
  )

  return (
    <div className="space-y-4">
      {/* Breadcrumb gọn */}
      <nav
        aria-label="Đường dẫn trang"
        className="flex flex-wrap items-center gap-1.5 text-sm text-muted"
      >
        <Link
          to={isStaff ? '/app/instructor' : '/app/student'}
          className="hover:text-primary hover:underline"
        >
          {isStaff ? 'Khóa học của tôi' : 'Trang học'}
        </Link>
        <span aria-hidden="true">/</span>
        <Link to={`/app/courses/${course.id}`} className="hover:text-primary hover:underline">
          {course.title}
        </Link>
      </nav>

      {/* Nút mở mục lục gọn trên mobile 375px */}
      <div className="lg:hidden">
        <Button
          variant="outline"
          className="w-full justify-between"
          aria-expanded={mobileOutlineOpen}
          onClick={() => setMobileOutlineOpen((v) => !v)}
        >
          <span className="inline-flex items-center gap-2">
            <IconList size={17} aria-hidden="true" />
            <span>Mục lục khóa học ({course_progress.course_progress_p}%)</span>
          </span>
          <IconChevronDown
            size={17}
            aria-hidden="true"
            className={cn('transition-transform duration-150', mobileOutlineOpen && 'rotate-180')}
          />
        </Button>

        {mobileOutlineOpen ? (
          <Card className="mt-2 overflow-hidden rounded-xl">{outlineContent}</Card>
        ) : null}
      </div>

      <div className="grid items-start gap-6 lg:grid-cols-12">
        {/* Cột trái Desktop: Mục lục có đủ Lý thuyết + Trắc nghiệm + Viết code */}
        <Card className="hidden overflow-hidden rounded-xl lg:sticky lg:top-20 lg:col-span-4 lg:block xl:col-span-3">
          <CardHeader className="space-y-2.5">
            <div className="flex items-center justify-between gap-2">
              <Link
                to={`/app/courses/${course.id}`}
                className="inline-flex min-w-0 items-start gap-1.5 text-sm font-semibold leading-snug text-foreground hover:text-primary"
              >
                <IconArrowLeft size={16} aria-hidden="true" className="mt-0.5 shrink-0" />
                <span className="break-words">{course.title}</span>
              </Link>
              <span className="shrink-0 font-mono text-xs font-bold text-primary">
                {course_progress.course_progress_p}%
              </span>
            </div>
            <ProgressBar
              value={course_progress.course_progress_p}
              label="Tiến độ đọc toàn khóa"
            />
          </CardHeader>

          <div className="max-h-[68dvh] overflow-y-auto">{outlineContent}</div>
        </Card>

        {/* Cột phải: Nội dung bài giảng + Yêu cầu làm bài tập trước khi hoàn thành */}
        <Card className="min-w-0 overflow-hidden rounded-xl lg:col-span-8 xl:col-span-9">
          <CardHeader className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="primary">{topic.title}</Badge>
                {topic.is_optional ? (
                  <Badge variant="outline" className="border-dashed border-indigo-400/70 text-indigo-700 dark:text-indigo-300">
                    Chương mở rộng
                  </Badge>
                ) : null}
                <span className="inline-flex items-center gap-1 text-sm text-muted">
                  <IconClock size={15} aria-hidden="true" />
                  <span>{lesson.estimated_minutes} phút đọc & chạy ví dụ</span>
                </span>
                <Badge variant={is_completed ? 'success' : 'warning'}>
                  {is_completed ? (
                    <>
                      <IconCircleCheck size={14} aria-hidden="true" />
                      <span>Đã hoàn thành</span>
                    </>
                  ) : (
                    <span>Chưa hoàn thành</span>
                  )}
                </Badge>
              </div>

              <span className="text-sm text-muted">
                Bài đọc {topic_progress.done_count}/{topic_progress.total_count} trong chương
              </span>
            </div>

            <h1 className="text-xl font-extrabold leading-snug tracking-tight text-foreground sm:text-2xl">
              {lesson.title}
            </h1>

            {/* Thanh 3 bước học trong chương */}
            {hasPracticeInTopic ? (
              <div
                aria-label="Các bước học trong chương"
                className="flex flex-wrap items-center gap-2 pt-1 text-xs"
              >
                <span className="inline-flex items-center gap-1.5 rounded-full bg-primary px-3 py-1 font-semibold text-primary-foreground">
                  <IconBook2 size={14} aria-hidden="true" />
                  <span>1. Đọc lý thuyết</span>
                </span>

                {topic_question_count > 0 ? (
                  <>
                    <span aria-hidden="true" className="text-muted">
                      →
                    </span>
                    <Link
                      to={quizPath}
                      className={cn(
                        'inline-flex items-center gap-1.5 rounded-full border px-3 py-1 font-semibold transition-colors',
                        quizDone
                          ? 'border-success-border bg-success-soft text-success-fg'
                          : 'border-border bg-surface text-foreground hover:border-primary hover:text-primary',
                      )}
                    >
                      {quizDone ? (
                        <IconCircleCheck size={14} aria-hidden="true" />
                      ) : (
                        <IconChecklist size={14} aria-hidden="true" />
                      )}
                      <span>
                        2. Trắc nghiệm (Đã đúng {solvedQuizCount}/{topic_question_count})
                      </span>
                    </Link>
                  </>
                ) : null}

                {codingPath ? (
                  <>
                    <span aria-hidden="true" className="text-muted">
                      →
                    </span>
                    <Link
                      to={codingPath}
                      className={cn(
                        'inline-flex items-center gap-1.5 rounded-full border px-3 py-1 font-semibold transition-colors',
                        codingDone
                          ? 'border-success-border bg-success-soft text-success-fg'
                          : 'border-border bg-surface text-foreground hover:border-primary hover:text-primary',
                      )}
                    >
                      {codingDone ? (
                        <IconCircleCheck size={14} aria-hidden="true" />
                      ) : (
                        <IconCode size={14} aria-hidden="true" />
                      )}
                      <span>
                        {topic_question_count > 0 ? '3.' : '2.'} Viết code (Đã đạt{' '}
                        {solvedCodingCount}/{topic_exercise_count})
                      </span>
                    </Link>
                  </>
                ) : null}
              </div>
            ) : null}
          </CardHeader>

          <CardContent className="min-w-0 space-y-6 p-5 sm:p-7">
            <MarkdownContent content={lesson.content_md} className="max-w-3xl" />

            {/* Khối bài tập bắt buộc làm đủ cả 2 phần (Trắc nghiệm & Viết code) trước khi mở khóa nút Hoàn thành */}
            {hasPracticeInTopic ? (
              <section
                aria-label="Bài tập thực hành của chương"
                className={cn(
                  'rounded-xl border p-5',
                  hasDoneAllPractice
                    ? 'border-success-border bg-success-soft/50'
                    : 'border-primary-soft-border bg-primary-soft/45',
                )}
              >
                <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      {hasDoneAllPractice ? (
                        <IconCircleCheck
                          size={18}
                          aria-hidden="true"
                          className="shrink-0 text-success"
                        />
                      ) : (
                        <IconLock
                          size={18}
                          aria-hidden="true"
                          className="shrink-0 text-primary"
                        />
                      )}
                      <h2 className="text-base font-bold text-foreground">
                        {hasDoneAllPractice
                          ? `Đã hoàn thành đủ ${completedParts}/${requiredParts} phần thực hành`
                          : `Hoàn thành đủ ${completedParts}/${requiredParts} phần thực hành để mở khóa`}
                      </h2>
                    </div>
                    <p className="text-sm text-muted">
                      {hasDoneAllPractice
                        ? 'Bạn đã làm đủ cả Trắc nghiệm và Viết code, có thể bấm Hoàn thành bên dưới.'
                        : hasQuiz && hasCoding
                          ? !quizDone && !codingDone
                            ? 'Hãy làm cả Trắc nghiệm và bài Viết code của chương này để mở khóa nút Hoàn thành.'
                            : !codingDone
                              ? 'Bạn đã xong phần Trắc nghiệm — hãy hoàn thành tiếp bài Viết code để mở khóa.'
                              : 'Bạn đã xong phần Viết code — hãy làm tiếp bài Trắc nghiệm để mở khóa.'
                          : 'Hãy hoàn thành bài tập của chương này để mở khóa nút Hoàn thành.'}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-2.5">
                    {hasQuiz ? (
                      <Link
                        to={quizPath}
                        className={buttonVariants({
                          variant: !quizDone ? 'primary' : 'outline',
                          size: 'md',
                          className: quizDone ? 'bg-surface' : undefined,
                        })}
                      >
                        {quizDone ? (
                          <IconCircleCheck size={17} aria-hidden="true" className="text-success" />
                        ) : (
                          <IconChecklist size={17} aria-hidden="true" />
                        )}
                        <span>
                          Làm trắc nghiệm (Đã đúng {solvedQuizCount}/{topic_question_count} câu)
                        </span>
                      </Link>
                    ) : null}

                    {codingPath ? (
                      <Link
                        to={codingPath}
                        className={buttonVariants({
                          variant: !codingDone && quizDone ? 'primary' : 'outline',
                          size: 'md',
                          className: !codingDone && quizDone ? undefined : 'bg-surface',
                        })}
                      >
                        {codingDone ? (
                          <IconCircleCheck size={17} aria-hidden="true" className="text-success" />
                        ) : (
                          <IconCode size={17} aria-hidden="true" />
                        )}
                        <span>
                          Viết code (Đã đạt {solvedCodingCount}/{topic_exercise_count} bài)
                        </span>
                      </Link>
                    ) : null}
                  </div>
                </div>
              </section>
            ) : null}
          </CardContent>

          {/* Footer: Nút Hoàn thành bị khóa (disabled) nếu chưa làm đủ cả 2 phần bài tập */}
          <CardFooter className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2">
              {prev_lesson ? (
                <Link
                  to={`/app/courses/${course.id}/lessons/${prev_lesson.id}`}
                  className={buttonVariants({ variant: 'outline', size: 'sm' })}
                >
                  <IconArrowLeft size={16} aria-hidden="true" />
                  <span>Bài trước</span>
                </Link>
              ) : (
                <Link
                  to={`/app/courses/${course.id}`}
                  className={buttonVariants({ variant: 'outline', size: 'sm' })}
                >
                  <IconArrowLeft size={16} aria-hidden="true" />
                  <span>Về lộ trình</span>
                </Link>
              )}

              {secondaryItems.length > 0 ? (
                <ActionMenu label="Tùy chọn khác" items={secondaryItems} align="left" />
              ) : null}
            </div>

            <div className="flex flex-wrap items-center gap-3">
              {nextLessonInSameTopic && !is_completed ? (
                <Link
                  to={`/app/courses/${course.id}/lessons/${nextLessonInSameTopic.id}`}
                  className="inline-flex items-center gap-1 text-sm font-medium text-muted underline-offset-4 transition-colors hover:text-foreground hover:underline"
                >
                  <span>Đọc bài tiếp trong chương</span>
                  <IconArrowRight size={14} aria-hidden="true" />
                </Link>
              ) : null}

              {canTrackProgress ? (
                !is_completed ? (
                  <Button
                    variant={completionLocked ? 'outline' : 'success'}
                    size="md"
                    disabled={completionLocked}
                    title={
                      completionLocked
                        ? 'Hãy hoàn thành cả Trắc nghiệm và Viết code của chương này trước khi bấm Hoàn thành'
                        : undefined
                    }
                    isLoading={progressMutation.isPending}
                    onClick={() => void handleMarkCompleted(next_lesson?.id)}
                  >
                    {completionLocked ? (
                      <>
                        <IconLock size={16} aria-hidden="true" />
                        <span>{lockedReasonText}</span>
                      </>
                    ) : (
                      <>
                        <IconCheck size={16} aria-hidden="true" />
                        <span>
                          {next_lesson ? 'Hoàn thành & Sang bài tiếp' : 'Đánh dấu hoàn thành'}
                        </span>
                      </>
                    )}
                  </Button>
                ) : next_lesson ? (
                  <Link
                    to={`/app/courses/${course.id}/lessons/${next_lesson.id}`}
                    className={buttonVariants({ variant: 'primary', size: 'md' })}
                  >
                    <span>Sang bài tiếp theo</span>
                    <IconArrowRight size={16} aria-hidden="true" />
                  </Link>
                ) : (
                  <Link
                    to={`/app/courses/${course.id}`}
                    className={buttonVariants({ variant: 'primary', size: 'md' })}
                  >
                    <span>Về lộ trình khóa học</span>
                  </Link>
                )
              ) : next_lesson ? (
                <Link
                  to={`/app/courses/${course.id}/lessons/${next_lesson.id}`}
                  className={buttonVariants({ variant: 'primary', size: 'md' })}
                >
                  <span>Bài tiếp theo</span>
                  <IconArrowRight size={16} aria-hidden="true" />
                </Link>
              ) : null}
            </div>
          </CardFooter>
        </Card>
      </div>
    </div>
  )
}
