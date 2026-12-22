import {
  IconArrowRight,
  IconCircleCheck,
  IconClock,
  IconCode,
  IconNotebook,
  IconRefresh,
  IconSend,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { toast } from 'sonner'

import {
  type LeitnerSubmitResponse,
  useLeitnerReview,
  useSubmitLeitnerMutation,
} from '@/api/assessment'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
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
import { Skeleton } from '@/components/ui/skeleton'
import { QuestionCardList } from '@/features/assessment/QuestionCardList'
import { formatErrorTypeLabel, formatMemoryStage } from '@/lib/learner-copy'
import { toSpaPath } from '@/lib/paths'

function formatReviewDate(iso?: string | null, withYear = false): string | null {
  if (!iso) return null
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return null
  const dd = String(d.getDate()).padStart(2, '0')
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  return withYear ? `${dd}/${mm}/${d.getFullYear()}` : `${dd}/${mm}`
}

export function LeitnerReviewPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const rawCourse = searchParams.get('course_id')
  const courseId = rawCourse && /^\d+$/.test(rawCourse) ? Number(rawCourse) : null

  const { data, isLoading, error, refetch } = useLeitnerReview(courseId)
  const submitMutation = useSubmitLeitnerMutation()

  const sessionKey = String(courseId ?? 'all')
  const [answersBySession, setAnswersBySession] = useState<
    Record<string, Record<string, string>>
  >({})
  const [submittedBySession, setSubmittedBySession] = useState<
    Record<string, LeitnerSubmitResponse | null>
  >({})

  const answers = answersBySession[sessionKey] ?? {}
  const submitted = submittedBySession[sessionKey] ?? null

  const setAnswers = (
    updater: (prev: Record<string, string>) => Record<string, string>,
  ) => {
    setAnswersBySession((prev) => ({
      ...prev,
      [sessionKey]: updater(prev[sessionKey] ?? {}),
    }))
  }

  const setSubmitted = (val: LeitnerSubmitResponse | null) => {
    setSubmittedBySession((prev) => ({ ...prev, [sessionKey]: val }))
  }

  const handleSubmit = async () => {
    if (!data) return
    try {
      const res = await submitMutation.mutateAsync({
        answers,
        selected_question_ids: data.selected_question_ids,
        course_id: courseId,
      })
      setSubmitted(res)
      toast.success(
        `Đã hoàn thành ôn tập! ${res.review_result.promoted_count} câu đã nhớ chắc hơn, ${res.review_result.reset_to_box1_count} câu cần ôn lại sớm.`,
      )
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể nộp bài ôn tập.')
    }
  }

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải lịch ôn tập định kỳ" className="mx-auto max-w-4xl space-y-4">
        <Skeleton className="h-40 w-full rounded-2xl" />
        <Skeleton className="h-56 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-4xl">
        <Alert tone="danger" title="Không thể tải ôn tập định kỳ">
          {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
        </Alert>
      </div>
    )
  }

  const summary = submitted ? submitted.leitner_summary : data.leitner_summary
  const activeQuestions = submitted ? submitted.questions : data.questions
  const dueTotal = summary.due_today_count
  const nextUpcomingText = formatReviewDate(summary.next_upcoming_review_at, true)

  return (
    <div className="mx-auto max-w-4xl space-y-6 pb-10">
      {/* Khối nổi bật đầu trang: Trực quan số câu cần ôn hôm nay + 1 nút bắt đầu ngay */}
      <section className="rounded-2xl bg-gradient-to-br from-hero-navy via-navy-banner to-navy-card p-6 text-white shadow-sm sm:p-8">
        <div className="flex flex-wrap items-center justify-between gap-6">
          <div className="space-y-2.5">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-sky-200">
              {dueTotal > 0 ? (
                <IconClock size={14} aria-hidden="true" />
              ) : (
                <IconCircleCheck size={14} aria-hidden="true" />
              )}
              <span>Ôn tập định kỳ</span>
            </span>

            <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">
              {dueTotal > 0
                ? `Hôm nay có ${dueTotal} mục cần ôn lại`
                : summary.total_items > 0
                  ? 'Hôm nay chưa có mục nào đến hạn ôn'
                  : 'Chưa có mục nào cần ôn tập'}
            </h1>

            <p className="max-w-xl text-sm text-slate-200 sm:text-base">
              {dueTotal > 0
                ? `Gồm ${summary.due_question_count} câu trắc nghiệm và ${summary.due_coding_count} bài viết code từng làm sai.`
                : summary.total_items > 0
                  ? `Hiện còn ${summary.total_items} mục đang theo lịch ôn tập định kỳ.${
                      nextUpcomingText ? ` Ngày ôn kế tiếp: ${nextUpcomingText}.` : ''
                    }`
                  : 'Bạn chưa có lỗi sai nào cần ôn. Hệ thống sẽ tự động lên lịch nhắc khi có câu cần củng cố.'}
            </p>
          </div>

          <div className="flex flex-col items-stretch gap-2 sm:items-end">
            {activeQuestions.length > 0 && !submitted ? (
              <Button
                size="lg"
                onClick={() =>
                  document
                    .getElementById('review-questions-section')
                    ?.scrollIntoView({ behavior: 'smooth', block: 'start' })
                }
              >
                <span>Bắt đầu ôn ngay ({activeQuestions.length} câu)</span>
                <IconArrowRight size={17} aria-hidden="true" />
              </Button>
            ) : data.due_coding_cards.length > 0 ? (
              <Link
                to={toSpaPath(data.due_coding_cards[0].coding_url)}
                className={buttonVariants({ variant: 'primary', size: 'lg' })}
              >
                <IconCode size={17} aria-hidden="true" />
                <span>Làm bài code cần ôn</span>
              </Link>
            ) : (
              <Link
                to="/app/student"
                className={buttonVariants({ variant: 'primary', size: 'lg' })}
              >
                <span>Quay lại học bài mới</span>
                <IconArrowRight size={17} aria-hidden="true" />
              </Link>
            )}

            <Link
              to={
                courseId
                  ? `/app/student/error-notebook?course_id=${courseId}`
                  : '/app/student/error-notebook'
              }
              className="inline-flex items-center justify-center gap-1.5 text-sm font-medium text-sky-200 hover:text-white hover:underline"
            >
              <IconNotebook size={15} aria-hidden="true" />
              <span>Xem Sổ tay lỗi sai ({summary.total_items} mục)</span>
            </Link>
          </div>
        </div>
      </section>

      {/* Bộ lọc khóa học */}
      {data.available_courses.length > 1 ? (
        <div role="group" aria-label="Lọc theo khóa học" className="flex flex-wrap gap-2">
          <Button
            variant={courseId === null ? 'primary' : 'outline'}
            size="sm"
            onClick={() => setSearchParams({})}
          >
            Tất cả khóa học
          </Button>
          {data.available_courses.map((c) => (
            <Button
              key={c.id}
              variant={courseId === c.id ? 'primary' : 'outline'}
              size="sm"
              onClick={() => setSearchParams({ course_id: String(c.id) })}
            >
              {c.title}
            </Button>
          ))}
        </div>
      ) : null}

      {/* Tổng quan 4 mức ghi nhớ (tiếng Việt tự nhiên) */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {summary.boxes.map((b) => {
          const stage = formatMemoryStage(b.box)
          const boxNextDate = formatReviewDate(b.next_review_at)
          return (
            <Card key={b.box} className="rounded-xl">
              <CardContent className="space-y-2 p-4">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold text-foreground">{stage.title}</span>
                  <span className="text-xs text-muted">{stage.intervalText}</span>
                </div>
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <span className="font-mono text-2xl font-extrabold text-foreground">
                    {b.count}
                  </span>
                  {b.due_count > 0 ? (
                    <Badge variant="danger">Cần ôn: {b.due_count}</Badge>
                  ) : b.count > 0 ? (
                    <Badge variant="neutral">
                      {boxNextDate ? `Ôn tiếp: ${boxNextDate}` : 'Chưa đến hạn'}
                    </Badge>
                  ) : (
                    <Badge variant="success">Trống</Badge>
                  )}
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Kết quả phiên vừa nộp */}
      {submitted ? (
        <Card className="rounded-xl border-l-4 border-l-primary">
          <CardContent className="flex flex-wrap items-center justify-between gap-4 p-5">
            <div className="space-y-1">
              <p className="text-base font-bold text-foreground">
                Kết quả ôn tập: {submitted.review_result.score_percent}% (
                {submitted.review_result.correct_items}/{submitted.review_result.total_items} câu đúng)
              </p>
              <p className="text-sm text-muted">
                Nhớ chắc hơn: <strong>{submitted.review_result.promoted_count}</strong> câu • Cần ôn
                lại sớm: <strong>{submitted.review_result.reset_to_box1_count}</strong> câu
              </p>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setAnswers(() => ({}))
                setSubmitted(null)
                void refetch()
              }}
            >
              <IconRefresh size={16} aria-hidden="true" />
              <span>Kiểm tra lượt ôn tiếp</span>
            </Button>
          </CardContent>
        </Card>
      ) : null}

      {/* Bài tập viết code cần ôn */}
      {data.due_coding_cards.length > 0 ? (
        <Card className="rounded-xl">
          <CardHeader>
            <CardTitle>Bài viết code cần ôn ({data.due_coding_cards.length})</CardTitle>
            <CardDescription>
              Vượt qua toàn bộ kiểm thử để đánh dấu bạn đã nắm vững bài tập này.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-3 md:grid-cols-2">
            {data.due_coding_cards.map((cc) => (
              <div
                key={cc.state_id}
                className="flex flex-col justify-between gap-3 rounded-xl border border-border bg-subtle/40 p-4"
              >
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <Badge variant="neutral">
                      {cc.course_code} • {cc.topic_code}
                    </Badge>
                    <Badge variant="danger">{formatErrorTypeLabel(cc.error_short_label)}</Badge>
                  </div>
                  <p className="text-base font-bold text-foreground">{cc.title}</p>
                  <p className="text-xs text-muted">
                    Đạt cao nhất {cc.best_pass_rate}% • Sai {cc.fail_count} lần
                  </p>
                </div>
                <Link
                  to={toSpaPath(cc.coding_url)}
                  className={buttonVariants({ variant: 'primary', size: 'sm', className: 'w-full' })}
                >
                  <IconCode size={16} aria-hidden="true" />
                  <span>Mở khung viết code</span>
                </Link>
              </div>
            ))}
          </CardContent>
        </Card>
      ) : null}

      {/* Câu hỏi trắc nghiệm đến hạn */}
      {activeQuestions.length > 0 ? (
        <div id="review-questions-section" className="scroll-mt-20 space-y-4">
          <QuestionCardList
            questions={activeQuestions}
            answers={answers}
            onChangeAnswer={(qid, val) =>
              setAnswers((prev) => ({ ...prev, [String(qid)]: val }))
            }
            readOnly={Boolean(submitted)}
          />

          {!submitted ? (
            <Card className="rounded-xl border-primary/25 shadow-sm">
              <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4 sm:p-5">
                <p className="text-sm text-muted">
                  Phiên ôn tập gồm{' '}
                  <strong className="font-mono text-foreground">{activeQuestions.length}</strong> câu
                </p>
                <Button
                  size="lg"
                  isLoading={submitMutation.isPending}
                  onClick={handleSubmit}
                  className="w-full sm:w-auto"
                >
                  <IconSend size={17} aria-hidden="true" />
                  <span>Nộp bài ôn tập</span>
                </Button>
              </CardContent>
            </Card>
          ) : null}
        </div>
      ) : null}
    </div>
  )
}
