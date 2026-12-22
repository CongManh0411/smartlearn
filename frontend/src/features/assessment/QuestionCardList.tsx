import { IconAlertCircle, IconCircleCheck } from '@tabler/icons-react'

import type { QuestionCardItem } from '@/api/assessment'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { MarkdownContent } from '@/components/ui/markdown'
import {
  formatBoxTransition,
  formatDifficultyLabel,
  formatErrorTypeLabel,
  formatQuestionTypeLabel,
} from '@/lib/learner-copy'
import { cn } from '@/lib/utils'

export interface QuestionCardListProps {
  questions: QuestionCardItem[]
  answers: Record<string, string>
  onChangeAnswer: (questionId: number, value: string) => void
  readOnly?: boolean
}

export function QuestionCardList({
  questions,
  answers,
  onChangeAnswer,
  readOnly = false,
}: QuestionCardListProps) {
  return (
    <div className="space-y-4">
      {questions.map((q) => {
        const currentAnswer = answers[String(q.question_id)] ?? q.graded?.submitted_answer ?? ''
        const graded = q.graded
        const codeLines = q.code_snippet
          ? q.code_snippet.replace(/\r\n/g, '\n').replace(/\n$/, '').split('\n')
          : []
        const transitionText = graded
          ? formatBoxTransition(graded.previous_leitner_box, graded.leitner_box, graded.is_correct)
          : null

        return (
          <Card
            key={q.question_id}
            className={cn(
              'overflow-hidden rounded-xl',
              graded
                ? graded.is_correct
                  ? 'border-l-4 border-l-success'
                  : 'border-l-4 border-l-danger'
                : undefined,
            )}
          >
            <CardContent className="space-y-4 p-5 sm:p-6">
              {/* Nhãn tối giản, không lộ ký hiệu kỹ thuật */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-md bg-subtle px-2.5 py-0.5 text-sm font-bold text-foreground">
                    Câu {q.index}
                  </span>
                  <Badge variant="outline">
                    {formatQuestionTypeLabel(q.question_type, q.type_label)}
                  </Badge>
                  <Badge variant="neutral">
                    {formatDifficultyLabel(q.difficulty_weight, q.difficulty_label)}
                  </Badge>
                </div>

                {graded ? (
                  <div className="flex flex-wrap items-center gap-1.5">
                    {graded.is_correct ? (
                      <Badge variant="success">
                        <IconCircleCheck size={14} aria-hidden="true" />
                        <span>Chính xác</span>
                      </Badge>
                    ) : (
                      <Badge variant="danger">
                        <IconAlertCircle size={14} aria-hidden="true" />
                        <span>
                          {graded.detected_error_type || graded.detected_error_label
                            ? formatErrorTypeLabel(
                                graded.detected_error_type ?? graded.detected_error_label,
                              )
                            : 'Chưa chính xác'}
                        </span>
                      </Badge>
                    )}
                    {transitionText ? <Badge variant="primary">{transitionText}</Badge> : null}
                  </div>
                ) : null}
              </div>

              {/* Đề bài Markdown */}
              <MarkdownContent content={q.prompt_md} />

              {/* Đoạn mã đính kèm có đánh số dòng */}
              {codeLines.length > 0 ? (
                <div className="overflow-x-auto rounded-lg border border-border bg-subtle/50 p-3.5 font-mono text-sm leading-relaxed">
                  {codeLines.map((lineText, idx) => (
                    <div key={idx} className="flex gap-3">
                      <span
                        aria-hidden="true"
                        className="w-6 shrink-0 text-right select-none text-muted"
                      >
                        {idx + 1}
                      </span>
                      <pre className="m-0 whitespace-pre text-foreground">{lineText || ' '}</pre>
                    </div>
                  ))}
                </div>
              ) : null}

              {/* Vùng chọn phương án hoặc điền đáp án */}
              {q.is_mcq ? (
                <fieldset disabled={readOnly} className="space-y-2.5">
                  <legend className="sr-only">Chọn đáp án cho câu {q.index}</legend>
                  {q.options.map((opt) => {
                    const isChecked = currentAnswer.toUpperCase() === opt.key.toUpperCase()
                    const isCorrectOpt =
                      graded && graded.correct_answer.toUpperCase() === opt.key.toUpperCase()
                    const isWrongSelected = graded && isChecked && !graded.is_correct

                    return (
                      <label
                        key={opt.key}
                        className={cn(
                          'flex min-h-12 cursor-pointer items-start gap-3 rounded-lg border px-4 py-3 text-sm transition-colors',
                          isCorrectOpt
                            ? 'border-success bg-success-soft text-foreground'
                            : isWrongSelected
                              ? 'border-danger bg-danger-soft text-foreground'
                              : isChecked
                                ? 'border-primary bg-primary-soft/70 text-foreground'
                                : 'border-border bg-surface hover:bg-subtle/60',
                          readOnly && 'cursor-default',
                        )}
                      >
                        <input
                          type="radio"
                          name={`question-${q.question_id}`}
                          value={opt.key}
                          checked={isChecked}
                          disabled={readOnly}
                          onChange={() => onChangeAnswer(q.question_id, opt.key)}
                          className="mt-1 size-4 shrink-0 accent-primary"
                        />
                        <span className="font-mono font-bold text-foreground">{opt.key}.</span>
                        <MarkdownContent
                          content={opt.text}
                          inline
                          className="min-w-0 flex-1 text-foreground"
                        />
                      </label>
                    )
                  })}
                </fieldset>
              ) : (
                <div className="space-y-1.5">
                  <Label htmlFor={`fill-q-${q.question_id}`}>
                    Nhập câu trả lời hoặc biểu thức Python
                  </Label>
                  <Input
                    id={`fill-q-${q.question_id}`}
                    value={currentAnswer}
                    readOnly={readOnly}
                    disabled={readOnly}
                    onChange={(e) => onChangeAnswer(q.question_id, e.target.value)}
                    placeholder="Ví dụ: return total"
                    className="h-11 font-mono text-sm"
                  />
                </div>
              )}

              {/* Lời giải & chẩn đoán sau khi nộp */}
              {graded ? (
                <div
                  className={cn(
                    'rounded-lg border p-4 text-sm',
                    graded.is_correct
                      ? 'border-success-border bg-success-soft/60'
                      : 'border-danger-border bg-danger-soft/55',
                  )}
                >
                  <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5">
                    <span>
                      <strong>Đáp án đúng:</strong>{' '}
                      <code className="rounded bg-surface px-1.5 py-0.5 font-mono font-semibold">
                        {graded.correct_answer}
                      </code>
                      {graded.correct_option_text ? (
                        <>
                          {' — '}
                          <MarkdownContent content={graded.correct_option_text} inline />
                        </>
                      ) : null}
                    </span>
                    {!graded.is_correct ? (
                      <span>
                        <strong>Bạn đã chọn:</strong>{' '}
                        <code className="rounded bg-surface px-1.5 py-0.5 font-mono">
                          {graded.is_blank ? '(Bỏ trống)' : graded.submitted_answer}
                        </code>
                      </span>
                    ) : null}
                  </div>

                  {graded.explanation_md ? (
                    <div className="mt-2.5 border-t border-border/70 pt-2.5">
                      <MarkdownContent content={graded.explanation_md} />
                    </div>
                  ) : null}
                </div>
              ) : null}
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
