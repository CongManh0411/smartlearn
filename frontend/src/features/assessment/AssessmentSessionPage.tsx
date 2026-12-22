import {
  IconArrowRight,
  IconCircleCheck,
  IconCode,
  IconDeviceFloppy,
  IconRefresh,
  IconSend,
  IconTrash,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import { toast } from 'sonner'

import {
  type AssessmentMode,
  type AssessmentSessionData,
  useAssessmentSession,
  useSubmitAssessmentMutation,
} from '@/api/assessment'
import { ApiError } from '@/api/client'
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
import { ProgressBar } from '@/components/ui/progress'
import { Skeleton } from '@/components/ui/skeleton'
import { WhyDisclosure } from '@/components/ui/why-disclosure'
import { QuestionCardList } from '@/features/assessment/QuestionCardList'
import {
  formatErrorTypeLabel,
  formatRecommendationCopy,
  formatStartingPointCopy,
} from '@/lib/learner-copy'
import { toSpaPath } from '@/lib/paths'

const MODE_TITLES: Record<AssessmentMode, { title: string; subtitle: string }> = {
  diagnostic: {
    title: 'Kiểm tra đầu vào khóa học',
    subtitle: 'Giúp xác định chương nên bắt đầu và bỏ qua phần kiến thức bạn đã vững.',
  },
  mini_check: {
    title: 'Kiểm tra nhanh kiến thức nền',
    subtitle: '4 câu ngắn giúp xác nhận bạn đã sẵn sàng học chương tiếp theo.',
  },
  topic_quiz: {
    title: 'Trắc nghiệm chương học',
    subtitle: 'Kiểm tra hiểu bài và khả năng đọc hiểu code trong chương này.',
  },
  reassessment: {
    title: 'Kiểm tra lại bằng đề mới',
    subtitle: 'Bộ câu hỏi mới giúp xác nhận bạn đã thực sự nắm vững kiến thức.',
  },
  smart_practice: {
    title: 'Luyện tập phần hay sai',
    subtitle: 'Tập trung vào dạng lỗi bạn thường gặp để cải thiện nhanh hơn.',
  },
}

const DRAFT_STORAGE_PREFIX = 'smartlearn_assessment_draft_v1:'

function loadDraftAnswers(storageKey: string): Record<string, string> {
  try {
    const raw = window.localStorage.getItem(storageKey)
    if (!raw) return {}
    const parsed = JSON.parse(raw)
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
      const cleaned: Record<string, string> = {}
      for (const [k, v] of Object.entries(parsed as Record<string, unknown>)) {
        if (typeof v === 'string') cleaned[k] = v
      }
      return cleaned
    }
  } catch {
    // Bỏ qua lỗi đọc localStorage (chế độ ẩn danh / đầy bộ nhớ)
  }
  return {}
}

function saveDraftAnswers(storageKey: string, answers: Record<string, string>) {
  try {
    const hasAny = Object.values(answers).some((v) => v.trim().length > 0)
    if (hasAny) {
      window.localStorage.setItem(storageKey, JSON.stringify(answers))
    } else {
      window.localStorage.removeItem(storageKey)
    }
  } catch {
    // Bỏ qua lỗi ghi localStorage
  }
}

function clearDraftAnswers(storageKey: string) {
  try {
    window.localStorage.removeItem(storageKey)
  } catch {
    // Bỏ qua
  }
}

export interface AssessmentSessionPageProps {
  mode: AssessmentMode
}

export function AssessmentSessionPage({ mode }: AssessmentSessionPageProps) {
  const params = useParams()
  const [searchParams, setSearchParams] = useSearchParams()
  const courseId = Number(params.courseId)
  const topicId = params.topicId ? Number(params.topicId) : undefined
  const errorTypeParam = mode === 'smart_practice' ? searchParams.get('error_type') : null

  const { data, isLoading, error, refetch } = useAssessmentSession(
    mode,
    courseId,
    topicId,
    errorTypeParam,
  )
  const submitMutation = useSubmitAssessmentMutation(mode, courseId, topicId)

  const sessionKey = `${mode}-${courseId}-${topicId ?? 'c'}-${errorTypeParam ?? 'auto'}`
  const draftStorageKey = `${DRAFT_STORAGE_PREFIX}${sessionKey}`
  const [answersMap, setAnswersMap] = useState<Record<string, Record<string, string>>>({})
  const [clearedKeys, setClearedKeys] = useState<Record<string, boolean>>({})
  const [submittedMap, setSubmittedMap] = useState<
    Record<string, AssessmentSessionData | null>
  >({})

  const storedDraft =
    answersMap[sessionKey] === undefined && !clearedKeys[sessionKey]
      ? loadDraftAnswers(draftStorageKey)
      : null
  const answers = answersMap[sessionKey] ?? storedDraft ?? {}
  const hasRestoredDraft = storedDraft !== null && Object.keys(storedDraft).length > 0
  const submittedData = submittedMap[sessionKey] ?? null
  const activeData = submittedData ?? data

  const handleAnswerChange = (questionId: number, value: string) => {
    setClearedKeys((prev) => (prev[sessionKey] ? { ...prev, [sessionKey]: false } : prev))
    setAnswersMap((prev) => {
      const base = prev[sessionKey] ?? loadDraftAnswers(draftStorageKey)
      const nextForSession = { ...base, [String(questionId)]: value }
      saveDraftAnswers(draftStorageKey, nextForSession)
      return {
        ...prev,
        [sessionKey]: nextForSession,
      }
    })
  }

  const handleClearDraft = () => {
    clearDraftAnswers(draftStorageKey)
    setClearedKeys((prev) => ({ ...prev, [sessionKey]: true }))
    setAnswersMap((prev) => ({ ...prev, [sessionKey]: {} }))
    toast.info('Đã xóa bài làm nháp.')
  }

  const handleSubmit = async () => {
    if (!data) return
    try {
      const res = await submitMutation.mutateAsync({
        answers,
        selected_question_ids: data.selected_question_ids,
        target_error_type:
          mode === 'smart_practice'
            ? (errorTypeParam ?? data.package_meta?.target_error_type ?? null)
            : undefined,
      })
      clearDraftAnswers(draftStorageKey)
      setClearedKeys((prev) => ({ ...prev, [sessionKey]: true }))
      setSubmittedMap((prev) => ({ ...prev, [sessionKey]: res }))
      const score = res.quiz_result?.score_percent ?? 0
      toast.success(
        `Đã nộp bài! Bạn làm đúng ${res.quiz_result?.correct_items}/${res.quiz_result?.total_items} câu (${score}%).`,
      )
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể nộp bài đánh giá.')
    }
  }

  const handleTryAgain = () => {
    clearDraftAnswers(draftStorageKey)
    setClearedKeys((prev) => ({ ...prev, [sessionKey]: true }))
    setAnswersMap((prev) => ({ ...prev, [sessionKey]: {} }))
    setSubmittedMap((prev) => ({ ...prev, [sessionKey]: null }))
    void refetch()
  }

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải bài làm" className="mx-auto max-w-4xl space-y-4">
        <Skeleton className="h-32 w-full rounded-xl" />
        <Skeleton className="h-48 w-full rounded-xl" />
        <Skeleton className="h-48 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !activeData) {
    return (
      <div className="mx-auto max-w-4xl">
        <Alert tone="danger" title="Không thể tải bài làm">
          {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
        </Alert>
      </div>
    )
  }

  const meta = MODE_TITLES[mode]
  const totalQ = activeData.questions.length
  const answeredCount = activeData.questions.filter(
    (q) => (answers[String(q.question_id)] ?? '').trim().length > 0,
  ).length
  const answeredPct = totalQ > 0 ? Math.round((answeredCount / totalQ) * 100) : 0
  const quizResult = activeData.quiz_result
  const pkgMeta = activeData.package_meta ?? data?.package_meta
  const codingList =
    activeData.coding_exercises ??
    pkgMeta?.unseen_exercises ??
    pkgMeta?.recommended_exercises ??
    []

  const topNextRec = activeData.recommendations?.[0] ?? null
  const topNextRecCopy = topNextRec ? formatRecommendationCopy(topNextRec) : null
  const startPointCopy = activeData.starting_point
    ? formatStartingPointCopy(activeData.starting_point)
    : null

  return (
    <div className="mx-auto max-w-4xl space-y-5 pb-10">
      {/* Đường dẫn gọn */}
      <nav aria-label="Đường dẫn trang" className="flex flex-wrap items-center gap-1.5 text-sm text-muted">
        <BackButton
          fallbackTo={`/app/courses/${activeData.course.id}`}
          label="Quay lại"
          variant="subtle"
        />
        <span aria-hidden="true">·</span>
        <Link to={`/app/courses/${activeData.course.id}`} className="font-medium hover:text-primary">
          {activeData.course.title}
        </Link>
        {activeData.topic ? (
          <>
            <span aria-hidden="true">/</span>
            <span className="font-semibold text-foreground">{activeData.topic.title}</span>
          </>
        ) : null}
      </nav>

      {/* Tiêu đề bài làm & tiến độ */}
      <Card className="rounded-xl">
        <CardHeader className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="primary">{totalQ} câu hỏi</Badge>
                {activeData.topic ? (
                  <span className="text-sm font-medium text-muted">{activeData.topic.title}</span>
                ) : null}
              </div>
              <CardTitle className="text-xl">{meta.title}</CardTitle>
              <CardDescription>{meta.subtitle}</CardDescription>
            </div>
          </div>

          {!quizResult && totalQ > 0 ? (
            <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs text-muted">
              <span className="inline-flex items-center gap-1.5">
                <IconDeviceFloppy size={14} aria-hidden="true" className="text-primary" />
                <span>
                  {hasRestoredDraft && answeredCount > 0
                    ? `Đã khôi phục ${answeredCount} câu trả lời nháp từ trình duyệt.`
                    : 'Đáp án được tự động lưu nháp trên trình duyệt khi bạn làm bài.'}
                </span>
              </span>
              {answeredCount > 0 ? (
                <button
                  type="button"
                  onClick={handleClearDraft}
                  className="inline-flex cursor-pointer items-center gap-1 font-medium text-muted transition-colors hover:text-danger-fg"
                >
                  <IconTrash size={13} aria-hidden="true" />
                  <span>Xóa nháp</span>
                </button>
              ) : null}
            </div>
          ) : null}

          {/* Bộ lọc dạng lỗi cho Luyện tập phần hay sai */}
          {mode === 'smart_practice' && data?.available_error_types ? (
            <div className="flex flex-wrap items-center gap-2 pt-2">
              <span className="text-sm font-medium text-muted">Tập trung lỗi:</span>
              <Button
                variant={!errorTypeParam ? 'primary' : 'outline'}
                size="sm"
                onClick={() => setSearchParams({})}
              >
                Tự động chọn
              </Button>
              {data.available_error_types.map((et) => (
                <Button
                  key={et.key}
                  variant={errorTypeParam === et.key ? 'primary' : 'outline'}
                  size="sm"
                  onClick={() => setSearchParams({ error_type: et.key })}
                >
                  {formatErrorTypeLabel(et.key)}
                </Button>
              ))}
            </div>
          ) : null}

          {pkgMeta?.warning_message ? (
            <Alert tone="warning">{pkgMeta.warning_message}</Alert>
          ) : null}
        </CardHeader>

        {/* Tóm tắt kết quả sau khi nộp */}
        {quizResult ? (
          <CardContent className="space-y-5 border-t border-border bg-subtle/40 p-5">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <span className="grid size-12 place-items-center rounded-xl bg-primary-soft text-primary">
                  <IconCircleCheck size={26} aria-hidden="true" />
                </span>
                <div>
                  <p className="text-sm text-muted">Kết quả của bạn</p>
                  <p className="font-mono text-2xl font-extrabold text-foreground">
                    {quizResult.score_percent}%{' '}
                    <span className="font-sans text-sm font-normal text-muted">
                      ({quizResult.correct_items}/{quizResult.total_items} câu đúng)
                    </span>
                  </p>
                </div>
              </div>

              <Button variant="outline" size="sm" onClick={handleTryAgain}>
                <IconRefresh size={16} aria-hidden="true" />
                <span>Làm lượt mới</span>
              </Button>
            </div>

            {activeData.topic_profile?.mastery ? (
              <div className="grid gap-3 rounded-xl border border-border bg-surface p-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <div className="flex justify-between text-sm">
                    <span className="text-muted">Lý thuyết chương này</span>
                    <span className="font-mono font-bold text-foreground">
                      {Math.round(activeData.topic_profile.mastery.theory_m)}%
                    </span>
                  </div>
                  <ProgressBar
                    value={activeData.topic_profile.mastery.theory_m}
                    label="Lý thuyết"
                    tone="primary"
                  />
                </div>
                <div className="space-y-1.5">
                  <div className="flex justify-between text-sm">
                    <span className="text-muted">Viết code chương này</span>
                    <span className="font-mono font-bold text-foreground">
                      {Math.round(activeData.topic_profile.mastery.code_m)}%
                    </span>
                  </div>
                  <ProgressBar
                    value={activeData.topic_profile.mastery.code_m}
                    label="Viết code"
                    tone="success"
                  />
                </div>
              </div>
            ) : null}

            {/* 1 gợi ý hành động chính tiếp theo — ưu tiên chuyển thẳng sang Viết code cùng chương sau khi xong Trắc nghiệm */}
            {activeData.starting_point && startPointCopy ? (
              <Alert tone="info" title="Gợi ý bắt đầu học">
                <div className="space-y-2.5">
                  <p>{startPointCopy.summary}</p>
                  <div className="flex flex-wrap items-center gap-3">
                    {activeData.starting_point.action_url ? (
                      <Link
                        to={toSpaPath(activeData.starting_point.action_url)}
                        className={buttonVariants({ variant: 'primary', size: 'sm' })}
                      >
                        <span>Bắt đầu ngay</span>
                        <IconArrowRight size={15} aria-hidden="true" />
                      </Link>
                    ) : null}
                    <WhyDisclosure points={[startPointCopy.detail]} />
                  </div>
                </div>
              </Alert>
            ) : mode === 'topic_quiz' && codingList.length > 0 && activeData.topic ? (
              <div className="space-y-3 rounded-xl border border-primary-soft-border bg-primary-soft/50 p-4">
                <div className="space-y-1">
                  <p className="text-sm font-bold text-foreground">
                    Bước tiếp theo: Thực hành viết code cho chương này
                  </p>
                  <p className="text-sm text-muted">
                    Áp dụng ngay kiến thức vừa kiểm tra vào bài tập viết code thực tế.
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <Link
                    to={`/app/courses/${activeData.course.id}/topics/${activeData.topic.id}/coding/${codingList[0].id}`}
                    className={buttonVariants({ variant: 'primary', size: 'md' })}
                  >
                    <IconCode size={16} aria-hidden="true" />
                    <span>Viết code: {codingList[0].title}</span>
                    <IconArrowRight size={15} aria-hidden="true" />
                  </Link>
                  <Link
                    to={`/app/courses/${activeData.course.id}`}
                    className={buttonVariants({ variant: 'outline', size: 'sm', className: 'bg-surface' })}
                  >
                    <span>Về lộ trình khóa học</span>
                  </Link>
                </div>
              </div>
            ) : topNextRec && topNextRecCopy ? (
              <div className="rounded-xl border border-primary/25 bg-surface p-4 space-y-3">
                <div className="flex flex-wrap items-center gap-2">
                  <Badge variant={topNextRecCopy.badgeTone}>{topNextRecCopy.badgeLabel}</Badge>
                  <span className="text-sm font-bold text-foreground">
                    {topNextRec.topic_title}
                  </span>
                </div>
                <p className="text-sm text-muted">{topNextRecCopy.shortDescription}</p>
                <div className="flex flex-wrap items-center gap-3">
                  <Link
                    to={toSpaPath(topNextRecCopy.actionUrl)}
                    className={buttonVariants({ variant: 'primary', size: 'sm' })}
                  >
                    <span>{topNextRecCopy.ctaLabel}</span>
                    <IconArrowRight size={15} aria-hidden="true" />
                  </Link>
                  <WhyDisclosure points={topNextRecCopy.whyPoints} />
                </div>
              </div>
            ) : null}
          </CardContent>
        ) : null}
      </Card>

      {/* Thanh tiến độ dính trên đầu khi đang làm bài dài */}
      {!quizResult && totalQ > 0 ? (
        <div
          role="region"
          aria-label="Tiến độ trả lời"
          className="sticky top-16 z-20 rounded-xl border border-border bg-surface/95 px-4 py-3 shadow-sm backdrop-blur supports-[backdrop-filter]:bg-surface/85"
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="min-w-0 flex-1 space-y-1.5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs sm:text-sm">
                <span className="font-medium text-foreground">
                  Đã trả lời{' '}
                  <strong className="font-mono text-primary">
                    {answeredCount}/{totalQ}
                  </strong>{' '}
                  câu ({answeredPct}%)
                </span>
                <span className="inline-flex items-center gap-1 text-xs text-muted">
                  <IconDeviceFloppy size={13} aria-hidden="true" />
                  <span>{answeredCount > 0 ? 'Đã lưu nháp' : 'Tự động lưu nháp'}</span>
                </span>
              </div>
              <ProgressBar value={answeredPct} label="Số câu đã trả lời" />
            </div>

            <Button
              size="sm"
              variant={answeredCount === totalQ ? 'primary' : 'outline'}
              isLoading={submitMutation.isPending}
              onClick={handleSubmit}
              className="shrink-0"
            >
              <IconSend size={15} aria-hidden="true" />
              <span>Nộp bài</span>
            </Button>
          </div>
        </div>
      ) : null}

      {/* Danh sách câu hỏi — trung tâm màn hình */}
      {totalQ > 0 ? (
        <>
          <QuestionCardList
            questions={activeData.questions}
            answers={answers}
            onChangeAnswer={handleAnswerChange}
            readOnly={Boolean(quizResult)}
          />

          {/* Thanh nộp bài đặt gọn ở chân danh sách (không nổi che câu hỏi) */}
          {!quizResult ? (
            <Card className="rounded-xl border-primary/25 bg-surface shadow-sm">
              <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4 sm:p-5">
                <p className="text-sm text-muted">
                  Bạn đã trả lời{' '}
                  <strong className="font-mono text-foreground">
                    {answeredCount}/{totalQ}
                  </strong>{' '}
                  câu hỏi
                </p>

                <Button
                  size="lg"
                  isLoading={submitMutation.isPending}
                  onClick={handleSubmit}
                  className="w-full sm:w-auto"
                >
                  <IconSend size={17} aria-hidden="true" />
                  <span>Nộp bài</span>
                </Button>
              </CardContent>
            </Card>
          ) : null}
        </>
      ) : (
        <Alert tone="warning">Hiện chưa có câu hỏi nào cho phần này.</Alert>
      )}

      {/* Liên kết phụ sang bài tập viết code cùng chương (đặt dưới cùng, không làm xao nhãng lúc làm bài) */}
      {codingList.length > 0 && activeData.topic ? (
        <Card className="rounded-xl">
          <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4">
            <span className="text-sm font-medium text-muted">
              Muốn luyện viết code cho chương này?
            </span>
            <div className="flex flex-wrap gap-2">
              {codingList.map((ex) => (
                <Link
                  key={ex.id}
                  to={`/app/courses/${activeData.course.id}/topics/${activeData.topic!.id}/coding/${ex.id}`}
                  className={buttonVariants({ variant: 'outline', size: 'sm' })}
                >
                  <IconCode size={15} aria-hidden="true" />
                  <span>{ex.title}</span>
                </Link>
              ))}
            </div>
          </CardContent>
        </Card>
      ) : null}
    </div>
  )
}
