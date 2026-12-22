import {
  IconAlarm,
  IconAlertCircle,
  IconArrowRight,
  IconCircleCheck,
  IconCode,
  IconFilterOff,
} from '@tabler/icons-react'
import { Link, useSearchParams } from 'react-router'

import { useErrorNotebook } from '@/api/assessment'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { buttonVariants } from '@/components/ui/button-variants'
import { Card, CardContent } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { MarkdownContent } from '@/components/ui/markdown'
import { Select } from '@/components/ui/select'
import { Skeleton } from '@/components/ui/skeleton'
import { WhyDisclosure } from '@/components/ui/why-disclosure'
import {
  formatDifficultyLabel,
  formatErrorTypeLabel,
  formatMemoryStage,
  formatQuestionTypeLabel,
} from '@/lib/learner-copy'
import { toSpaPath } from '@/lib/paths'

export function ErrorNotebookPage() {
  const [searchParams, setSearchParams] = useSearchParams()

  const rawCourse = searchParams.get('course_id')
  const courseId = rawCourse && /^\d+$/.test(rawCourse) ? Number(rawCourse) : null
  const errorType = searchParams.get('error_type') || null
  const itemType = searchParams.get('item_type') || null
  const rawBox = searchParams.get('leitner_box')
  const leitnerBox = rawBox && /^[1-4]$/.test(rawBox) ? Number(rawBox) : null
  const dueOnly = searchParams.get('due_only') === 'true'

  const { data, isLoading, error } = useErrorNotebook({
    courseId,
    errorType,
    itemType,
    leitnerBox,
    dueOnly,
  })

  const updateFilter = (key: string, val: string | null) => {
    const next = new URLSearchParams(searchParams)
    if (!val) {
      next.delete(key)
    } else {
      next.set(key, val)
    }
    setSearchParams(next)
  }

  const resetFilters = () => setSearchParams({})

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải sổ tay lỗi sai" className="space-y-4">
        <Skeleton className="h-28 w-full rounded-xl" />
        <Skeleton className="h-52 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải Sổ tay lỗi sai">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  const hasActiveFilter = Boolean(courseId || errorType || itemType || leitnerBox || dueOnly)

  return (
    <div className="space-y-6">
      {/* Tiêu đề & 1 nút hành động chính */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
            Sổ tay lỗi sai
          </h1>
          <p className="mt-1 text-sm text-muted">
            Lưu lại những câu hỏi và bài code bạn từng làm sai để ôn lại cho đến khi vững.
          </p>
        </div>

        <Link
          to={
            courseId
              ? `/app/student/leitner-review?course_id=${courseId}`
              : '/app/student/leitner-review'
          }
          className={buttonVariants({
            variant: data.summary.all_due_count > 0 ? 'primary' : 'outline',
            size: 'md',
          })}
        >
          <IconAlarm size={17} aria-hidden="true" />
          <span>
            {data.summary.all_due_count > 0
              ? `Ôn ngay ${data.summary.all_due_count} câu đến hạn`
              : 'Mở ôn tập định kỳ'}
          </span>
        </Link>
      </div>

      {/* 4 mức ghi nhớ (không dùng thuật ngữ Leitner / Hộp kỹ thuật) */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {data.leitner_boxes_meta.map((b) => {
          const active = leitnerBox === b.box
          const stage = formatMemoryStage(b.box)
          return (
            <button
              key={b.box}
              type="button"
              aria-pressed={active}
              onClick={() => updateFilter('leitner_box', active ? null : String(b.box))}
              className={`cursor-pointer rounded-xl border p-4 text-left transition-colors ${
                active
                  ? 'border-primary bg-primary-soft/65 ring-1 ring-primary/20'
                  : 'border-border bg-surface hover:bg-subtle/60'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-sm font-bold text-foreground">{stage.title}</span>
                <span className="text-xs text-muted">{stage.intervalText}</span>
              </div>
              <p className="mt-2 font-mono text-2xl font-extrabold text-foreground">
                {b.all_count}{' '}
                <span className="font-sans text-sm font-normal text-muted">mục</span>
              </p>
            </button>
          )
        })}
      </div>

      {/* Bộ lọc gọn */}
      <Card className="rounded-xl">
        <CardContent className="grid gap-3 p-4 sm:grid-cols-2 lg:grid-cols-5">
          <div className="space-y-1">
            <Label htmlFor="nb-course">Khóa học</Label>
            <Select
              id="nb-course"
              value={courseId ? String(courseId) : ''}
              onChange={(e) => updateFilter('course_id', e.target.value || null)}
            >
              <option value="">Tất cả khóa học</option>
              {data.available_courses.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.title}
                </option>
              ))}
            </Select>
          </div>

          <div className="space-y-1">
            <Label htmlFor="nb-error">Dạng lỗi</Label>
            <Select
              id="nb-error"
              value={errorType ?? ''}
              onChange={(e) => updateFilter('error_type', e.target.value || null)}
            >
              <option value="">Tất cả dạng lỗi</option>
              {data.available_error_types.map((et) => (
                <option key={et.key} value={et.key}>
                  {formatErrorTypeLabel(et.key)}
                </option>
              ))}
            </Select>
          </div>

          <div className="space-y-1">
            <Label htmlFor="nb-item">Loại bài</Label>
            <Select
              id="nb-item"
              value={itemType ?? ''}
              onChange={(e) => updateFilter('item_type', e.target.value || null)}
            >
              <option value="">Tất cả</option>
              <option value="question">Trắc nghiệm</option>
              <option value="coding_exercise">Viết code</option>
            </Select>
          </div>

          <div className="flex items-end">
            <Button
              variant={dueOnly ? 'primary' : 'outline'}
              className="w-full"
              aria-pressed={dueOnly}
              onClick={() => updateFilter('due_only', dueOnly ? null : 'true')}
            >
              Đến hạn hôm nay ({data.summary.due_count})
            </Button>
          </div>

          <div className="flex items-end">
            <Button
              variant="ghost"
              className="w-full"
              disabled={!hasActiveFilter}
              onClick={resetFilters}
            >
              <IconFilterOff size={16} aria-hidden="true" />
              <span>Xóa bộ lọc</span>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Danh sách mục lỗi — gọn, không lặp đề bài 2 lần */}
      {data.entries.length > 0 ? (
        <div className="space-y-4">
          {data.entries.map((entry) => {
            const stage = formatMemoryStage(entry.leitner_box)
            const isCoding = entry.item_type === 'coding_exercise'
            const ctaLabel = isCoding ? 'Mở khung sửa code' : 'Luyện lại dạng này'

            return (
              <Card key={entry.state_id} className="rounded-xl">
                <CardContent className="space-y-3.5 p-5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge variant="neutral">
                        {entry.course_code} • {entry.topic_code}
                      </Badge>
                      <Badge variant="danger">
                        <IconAlertCircle size={13} aria-hidden="true" />
                        <span>{formatErrorTypeLabel(entry.error_type)}</span>
                      </Badge>
                      <Badge variant={entry.last_is_correct ? 'success' : 'warning'}>
                        {entry.last_is_correct ? (
                          <>
                            <IconCircleCheck size={13} aria-hidden="true" />
                            <span>Đã làm đúng lại</span>
                          </>
                        ) : (
                          <span>Cần ôn lại</span>
                        )}
                      </Badge>
                      {entry.is_due_for_review ? (
                        <Badge variant="primary">Đến hạn ôn hôm nay</Badge>
                      ) : null}
                    </div>

                    <span className="text-xs text-muted">
                      {stage.title} • Sai {entry.fail_count} lần •{' '}
                      {formatDifficultyLabel(null, entry.difficulty_label)}
                    </span>
                  </div>

                  {/* Không lặp tiêu đề và đề bài giống nhau */}
                  {isCoding ? (
                    <div className="space-y-1">
                      <h2 className="text-base font-bold text-foreground">{entry.title}</h2>
                      <p className="text-sm text-muted">
                        Bài tập viết code • Mức đạt cao nhất: {entry.best_pass_rate}%
                      </p>
                    </div>
                  ) : (
                    <div className="space-y-1">
                      <p className="text-xs font-medium text-muted">
                        {formatQuestionTypeLabel(null, entry.question_type_label)}
                      </p>
                      <MarkdownContent content={entry.prompt_md} />
                    </div>
                  )}

                  {/* Chi tiết bài làm trước & giải thích đặt trong mục mở rộng */}
                  <WhyDisclosure label="Xem bài làm trước & giải thích">
                    <div className="space-y-3">
                      {isCoding ? (
                        <>
                          <MarkdownContent content={entry.prompt_md} />
                          {entry.last_submitted_code ? (
                            <div>
                              <p className="mb-1 text-xs font-semibold text-muted">
                                Code bạn đã nộp gần nhất:
                              </p>
                              <pre className="overflow-x-auto rounded-md border border-border bg-surface p-3 font-mono text-xs">
                                {entry.last_submitted_code}
                              </pre>
                            </div>
                          ) : null}
                        </>
                      ) : (
                        <div className="flex flex-wrap gap-4 rounded-md bg-surface p-3 text-sm">
                          <span>
                            <strong>Bạn đã chọn:</strong>{' '}
                            <code className="font-mono">
                              {entry.last_submitted_answer || '(Bỏ trống)'}
                            </code>
                          </span>
                          {entry.correct_answer ? (
                            <span>
                              <strong>Đáp án đúng:</strong>{' '}
                              <code className="font-mono font-semibold text-success-fg">
                                {entry.correct_answer}
                              </code>
                            </span>
                          ) : null}
                        </div>
                      )}

                      {entry.explanation_md ? (
                        <div className="border-t border-border pt-2.5">
                          <p className="mb-1 text-xs font-semibold text-muted">Gợi ý khắc phục:</p>
                          <MarkdownContent content={entry.explanation_md} />
                        </div>
                      ) : null}
                    </div>
                  </WhyDisclosure>

                  {/* 1 nút hành động chính duy nhất trên mỗi thẻ */}
                  <div className="pt-1">
                    <Link
                      to={toSpaPath(entry.retry_url)}
                      className={buttonVariants({ variant: 'primary', size: 'sm' })}
                    >
                      {isCoding ? <IconCode size={16} aria-hidden="true" /> : null}
                      <span>{ctaLabel}</span>
                      <IconArrowRight size={15} aria-hidden="true" />
                    </Link>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
      ) : (
        <Card className="rounded-xl">
          <CardContent className="space-y-3 py-12 text-center">
            <p className="text-sm text-muted">Không có mục lỗi nào khớp với bộ lọc hiện tại.</p>
            {hasActiveFilter ? (
              <Button variant="outline" size="sm" onClick={resetFilters}>
                Xem tất cả lỗi sai
              </Button>
            ) : null}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
