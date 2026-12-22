import {
  IconAlertTriangle,
  IconArrowRight,
  IconBook2,
  IconCircleCheck,
  IconClock,
  IconCode,
  IconRefresh,
  IconSparkles,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { toast } from 'sonner'

import { ApiError } from '@/api/client'
import {
  type CourseCardData,
  useEnrollCourseMutation,
  useStudentDashboard,
} from '@/api/learning'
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
import { CourseCoverArt } from '@/components/ui/course-cover-art'
import { ProgressBar } from '@/components/ui/progress'
import { Skeleton } from '@/components/ui/skeleton'
import { WhyDisclosure } from '@/components/ui/why-disclosure'
import {
  formatErrorTypeLabel,
  formatRecommendationCopy,
  formatStudentTopicPrimaryAction,
  formatTopicStatus,
} from '@/lib/learner-copy'
import { toSpaPath } from '@/lib/paths'
import { cn } from '@/lib/utils'

type PortalTab = 'courses' | 'enrolled' | 'progress'

const colorLeftBorder = {
  green: 'border-l-4 border-l-success',
  yellow: 'border-l-4 border-l-warning',
  red: 'border-l-4 border-l-danger',
  gray: 'border-l-4 border-l-border-strong',
} as const

function renderStatusIcon(color: 'red' | 'yellow' | 'green' | 'gray') {
  if (color === 'green') return <IconCircleCheck size={14} aria-hidden="true" />
  if (color === 'red') return <IconAlertTriangle size={14} aria-hidden="true" />
  if (color === 'yellow') return <IconClock size={14} aria-hidden="true" />
  return <IconBook2 size={14} aria-hidden="true" />
}

function CourseCard({
  course,
  onEnroll,
  isEnrolling,
}: {
  course: CourseCardData
  onEnroll: (courseId: number) => void
  isEnrolling: boolean
}) {
  const exCount = course.exercise_count ?? 0
  const totalHours = course.study_time?.total_hours ?? 0
  const optionalCount = course.optional_topic_count ?? 0

  return (
    <article className="group flex flex-col overflow-hidden rounded-xl border border-border bg-surface shadow-2xs transition-shadow hover:shadow-md">
      <Link to={`/app/courses/${course.id}`} className="block overflow-hidden">
        <CourseCoverArt
          code={course.code}
          title={course.title}
          badgeText={course.is_enrolled ? 'Đang học' : course.code}
        />
      </Link>

      <div className="flex flex-1 flex-col justify-between gap-4 p-5">
        <div className="space-y-2">
          <Link
            to={`/app/courses/${course.id}`}
            className="line-clamp-2 block text-base font-bold leading-snug text-foreground hover:text-primary"
          >
            {course.title}
          </Link>

          <p className="text-sm text-muted">
            {course.topic_count} chương
            {optionalCount > 0 ? ` (${optionalCount} mở rộng)` : ''} • {course.total_lessons} bài đọc
            {exCount > 0 ? ` • ${exCount} bài code` : ''}
            {totalHours > 0 ? ` • ~${totalHours} giờ thực học` : ''}
          </p>

          {!course.is_enrolled && course.description ? (
            <p className="line-clamp-2 text-sm text-muted">{course.description}</p>
          ) : null}
        </div>

        <div className="space-y-3 border-t border-border pt-3.5">
          {course.is_enrolled ? (
            <div>
              <div className="mb-1.5 flex items-center justify-between text-sm">
                <span className="text-muted">
                  Đã đọc {course.done_lessons}/{course.total_lessons} bài
                </span>
                <span className="font-mono font-bold text-primary">{course.progress_p}%</span>
              </div>
              <ProgressBar value={course.progress_p} label={`Tiến độ ${course.title}`} />
            </div>
          ) : null}

          {course.is_enrolled ? (
            <Link
              to={`/app/courses/${course.id}`}
              className={buttonVariants({
                variant: 'outline',
                size: 'md',
                className: 'w-full',
              })}
            >
              <span>Tiếp tục học</span>
              <IconArrowRight size={16} aria-hidden="true" />
            </Link>
          ) : (
            <Button
              variant="primary"
              size="md"
              className="w-full"
              isLoading={isEnrolling}
              onClick={() => onEnroll(course.id)}
            >
              <span>Đăng ký học</span>
              <IconArrowRight size={16} aria-hidden="true" />
            </Button>
          )}
        </div>
      </div>
    </article>
  )
}

export function StudentDashboardPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const navigate = useNavigate()
  const [activeTab, setActiveTab] = useState<PortalTab>('courses')

  const rawCourseId = searchParams.get('course_id')
  const selectedCourseId =
    rawCourseId && /^\d+$/.test(rawCourseId) ? Number(rawCourseId) : null

  const { data, isLoading, error } = useStudentDashboard(selectedCourseId)
  const enrollMutation = useEnrollCourseMutation()

  const handleFilterCourse = (courseId: number | null) => {
    if (courseId === null) {
      setSearchParams({})
    } else {
      setSearchParams({ course_id: String(courseId) })
    }
  }

  const handleEnroll = async (courseId: number) => {
    try {
      const res = await enrollMutation.mutateAsync(courseId)
      toast.success(res.message)
      navigate(`/app/courses/${courseId}`)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể ghi danh khóa học.')
    }
  }

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải trang học" className="space-y-6">
        <Skeleton className="h-48 w-full rounded-none" />
        <div className="mx-auto max-w-7xl space-y-5 px-4 lg:px-6">
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            <Skeleton className="h-72 rounded-xl" />
            <Skeleton className="h-72 rounded-xl" />
            <Skeleton className="h-72 rounded-xl" />
          </div>
        </div>
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-7xl p-6">
        <Alert tone="danger" title="Không thể tải trang học">
          {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
        </Alert>
      </div>
    )
  }

  const { kpis, analytics, top_recommendations, enrolled_courses, catalog_courses } = data
  const allCourses = [...enrolled_courses, ...catalog_courses]
  const displayedCourses = activeTab === 'enrolled' ? enrolled_courses : allCourses

  const primaryRec = top_recommendations[0] ?? null
  const primaryRecCopy = primaryRec ? formatRecommendationCopy(primaryRec) : null
  const secondaryRecs = top_recommendations.slice(1, 3)

  const theoryPct = Math.round(kpis.observed_theory_pct ?? 0)
  const codePct = Math.round(kpis.observed_code_pct ?? 0)

  const errorChartData = analytics.error_distribution.keys.map((key, idx) => ({
    name: formatErrorTypeLabel(key),
    items: analytics.error_distribution.values[idx] ?? 0,
  }))

  return (
    <div className="pb-12">
      {/* Khối đầu trang: Nổi bật 1 việc nên làm tiếp theo + Tóm tắt tiến độ gọn */}
      <section
        aria-label="Việc nên học tiếp theo và tiến độ tổng quan"
        className="w-full bg-gradient-to-br from-hero-navy via-navy-banner to-navy-card py-7 text-white"
      >
        <div className="mx-auto grid max-w-7xl items-stretch gap-6 px-4 lg:grid-cols-12 lg:px-6">
          {/* Cột trái: 1 hành động chính nổi bật duy nhất */}
          <div className="flex flex-col justify-between gap-5 rounded-2xl border border-white/15 bg-white/8 p-6 lg:col-span-8">
            {primaryRec && primaryRecCopy ? (
              <>
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-400/20 px-3 py-1 text-xs font-bold text-amber-200">
                      {primaryRecCopy.badgeTone === 'danger' ? (
                        <IconAlertTriangle size={14} aria-hidden="true" />
                      ) : primaryRecCopy.badgeTone === 'warning' ? (
                        <IconRefresh size={14} aria-hidden="true" />
                      ) : (
                        <IconSparkles size={14} aria-hidden="true" />
                      )}
                      <span>Nên làm ngay • {primaryRecCopy.badgeLabel}</span>
                    </span>
                    <span className="rounded-full bg-white/10 px-2.5 py-0.5 font-mono text-xs text-sky-200">
                      {primaryRec.course_code}
                    </span>
                  </div>

                  <h1 className="text-xl font-extrabold leading-snug tracking-tight sm:text-2xl">
                    {primaryRec.topic_title}
                  </h1>

                  <p className="max-w-2xl text-sm leading-relaxed text-slate-200 sm:text-base">
                    {primaryRecCopy.shortDescription}
                  </p>
                </div>

                <div className="space-y-3">
                  <div className="flex flex-wrap items-center gap-3">
                    <Link
                      to={toSpaPath(primaryRecCopy.actionUrl)}
                      className={buttonVariants({
                        variant: 'primary',
                        size: 'lg',
                        className: 'bg-primary text-white shadow-sm hover:bg-primary-hover',
                      })}
                    >
                      <span>{primaryRecCopy.ctaLabel}</span>
                      <IconArrowRight size={17} aria-hidden="true" />
                    </Link>
                  </div>

                  <WhyDisclosure
                    variant="inverted"
                    label="Vì sao nên học phần này trước?"
                    points={primaryRecCopy.whyPoints}
                  />
                </div>
              </>
            ) : (
              <div className="space-y-4">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-400/20 px-3 py-1 text-xs font-bold text-emerald-200">
                  <IconSparkles size={14} aria-hidden="true" />
                  <span>Sẵn sàng bắt đầu</span>
                </span>
                <h1 className="text-xl font-extrabold leading-snug sm:text-2xl">
                  Chọn một khóa học bên dưới để bắt đầu hành trình lập trình
                </h1>
                <p className="text-sm text-slate-200 sm:text-base">
                  Hệ thống sẽ theo dõi kết quả học tập và gợi ý bài cần ôn phù hợp với bạn.
                </p>
                {allCourses[0] ? (
                  <div>
                    <Link
                      to={`/app/courses/${allCourses[0].id}`}
                      className={buttonVariants({ variant: 'primary', size: 'lg' })}
                    >
                      <span>Mở khóa học {allCourses[0].title}</span>
                      <IconArrowRight size={17} aria-hidden="true" />
                    </Link>
                  </div>
                ) : null}
              </div>
            )}
          </div>

          {/* Cột phải: Tiến độ học tập tóm tắt trực quan */}
          <div className="flex flex-col justify-between gap-4 rounded-2xl border border-white/10 bg-navy-banner/70 p-6 lg:col-span-4">
            <div className="space-y-4">
              <h2 className="text-sm font-bold text-sky-200">Tiến độ của bạn</h2>

              <div className="space-y-1.5">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-200">Bài giảng đã đọc</span>
                  <span className="font-mono font-bold text-white">
                    {kpis.total_done_lessons}/{kpis.total_enrolled_lessons}
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-white/15">
                  <div
                    className="h-full rounded-full bg-emerald-400 transition-all"
                    style={{ width: `${Math.max(0, kpis.overall_progress_p)}%` }}
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-200">Lý thuyết</span>
                  <span className="font-mono font-bold text-emerald-300">{theoryPct}%</span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-white/15">
                  <div
                    className="h-full rounded-full bg-emerald-400 transition-all"
                    style={{ width: `${theoryPct}%` }}
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-slate-200">Viết code</span>
                  <span className="font-mono font-bold text-sky-300">{codePct}%</span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-white/15">
                  <div
                    className="h-full rounded-full bg-sky-400 transition-all"
                    style={{ width: `${codePct}%` }}
                  />
                </div>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-3.5 text-sm text-slate-200">
              <span>
                Đã vững{' '}
                <strong className="font-mono text-white">
                  {analytics.overview.green_mastered_count}/{analytics.overview.total_topics}
                </strong>{' '}
                chương
              </span>
              {analytics.leitner.due_today_count > 0 ? (
                <Link
                  to="/app/student/leitner-review"
                  className="font-semibold text-amber-300 underline-offset-4 hover:underline"
                >
                  Cần ôn: {analytics.leitner.due_today_count} câu
                </Link>
              ) : (
                <Link
                  to="/app/student/error-notebook"
                  className="text-sky-200 underline-offset-4 hover:underline"
                >
                  Sổ lỗi: {kpis.error_notebook_count} mục
                </Link>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* Khu vực nội dung chính */}
      <div className="mx-auto mt-7 max-w-7xl space-y-8 px-4 lg:px-6">
        {/* Thanh Tab gọn, cuộn ngang mượt trên 375px */}
        <div className="border-b border-border">
          <div
            role="tablist"
            aria-label="Mục trang học"
            className="flex gap-6 overflow-x-auto pb-0"
          >
            {(
              [
                { id: 'courses', label: `Khóa học (${allCourses.length})` },
                { id: 'enrolled', label: `Đang học (${enrolled_courses.length})` },
                {
                  id: 'progress',
                  label: `Tiến độ chi tiết (${analytics.overview.total_topics})`,
                },
              ] as const
            ).map((tab) => {
              const isSelected = activeTab === tab.id
              return (
                <button
                  key={tab.id}
                  role="tab"
                  type="button"
                  aria-selected={isSelected}
                  onClick={() => setActiveTab(tab.id)}
                  className={cn(
                    'relative shrink-0 cursor-pointer pb-3.5 text-sm font-bold whitespace-nowrap transition-colors sm:text-[15px]',
                    isSelected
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

        {activeTab !== 'progress' ? (
          <div className="space-y-10">
            {/* Danh sách khóa học */}
            {displayedCourses.length > 0 ? (
              <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
                {displayedCourses.map((course) => (
                  <CourseCard
                    key={course.id}
                    course={course}
                    onEnroll={(cid) => void handleEnroll(cid)}
                    isEnrolling={enrollMutation.isPending}
                  />
                ))}
              </div>
            ) : (
              <Card>
                <CardContent className="py-12 text-center text-sm text-muted">
                  Bạn chưa ghi danh khóa học nào. Hãy chuyển sang mục &ldquo;Khóa học&rdquo; để bắt đầu.
                </CardContent>
              </Card>
            )}

            {/* Gợi ý tiếp theo (nhẹ nhàng, không tranh spotlight với việc số 1) */}
            {secondaryRecs.length > 0 ? (
              <section aria-labelledby="next-suggestions-heading" className="space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2
                      id="next-suggestions-heading"
                      className="text-lg font-bold text-foreground"
                    >
                      Gợi ý tiếp theo sau khi xong mục ưu tiên
                    </h2>
                    <p className="text-sm text-muted">
                      Bạn có thể làm lần lượt theo thứ tự bên dưới.
                    </p>
                  </div>
                  <Button variant="ghost" size="sm" onClick={() => setActiveTab('progress')}>
                    <span>Xem tiến độ từng chương</span>
                    <IconArrowRight size={15} aria-hidden="true" />
                  </Button>
                </div>

                <div className="grid gap-4 md:grid-cols-2">
                  {secondaryRecs.map((rec) => {
                    const copy = formatRecommendationCopy(rec)
                    return (
                      <Card key={`${rec.topic_id}-${rec.category}`} className="rounded-xl">
                        <CardContent className="flex h-full flex-col justify-between gap-4 p-5">
                          <div className="space-y-2.5">
                            <div className="flex flex-wrap items-center gap-2">
                              <Badge variant={copy.badgeTone}>{copy.badgeLabel}</Badge>
                              <span className="font-mono text-xs text-muted">
                                {rec.course_code}
                              </span>
                            </div>

                            <h3 className="text-base font-bold text-foreground">
                              {rec.topic_title}
                            </h3>

                            <p className="text-sm leading-relaxed text-muted">
                              {copy.shortDescription}
                            </p>

                            <WhyDisclosure points={copy.whyPoints} />
                          </div>

                          <div>
                            <Link
                              to={toSpaPath(copy.actionUrl)}
                              className={buttonVariants({
                                variant: 'outline',
                                size: 'sm',
                                className: 'w-full sm:w-auto',
                              })}
                            >
                              <span>{copy.ctaLabel}</span>
                              <IconArrowRight size={15} aria-hidden="true" />
                            </Link>
                          </div>
                        </CardContent>
                      </Card>
                    )
                  })}
                </div>
              </section>
            ) : null}
          </div>
        ) : (
          /* TAB TIẾN ĐỘ CHI TIẾT */
          <div className="space-y-6">
            <Card className="rounded-xl">
              <CardHeader className="flex-row flex-wrap items-center justify-between gap-3">
                <div className="space-y-1">
                  <CardTitle>Tiến độ theo từng chương học</CardTitle>
                  <CardDescription>
                    Theo dõi riêng phần Lý thuyết và kỹ năng Viết code để biết chương nào cần ôn thêm.
                  </CardDescription>
                </div>

                <div role="group" aria-label="Lọc theo khóa học" className="flex flex-wrap gap-1.5">
                  <Button
                    variant={selectedCourseId === null ? 'primary' : 'outline'}
                    size="sm"
                    onClick={() => handleFilterCourse(null)}
                  >
                    Tất cả
                  </Button>
                  {analytics.available_courses.map((ac) => (
                    <Button
                      key={ac.course_id}
                      variant={selectedCourseId === ac.course_id ? 'primary' : 'outline'}
                      size="sm"
                      onClick={() => handleFilterCourse(ac.course_id)}
                    >
                      {ac.code}
                    </Button>
                  ))}
                </div>
              </CardHeader>

              <CardContent className="space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border pb-4">
                  <div className="flex flex-wrap gap-2">
                    <Badge variant="danger">
                      <IconAlertTriangle size={13} aria-hidden="true" />
                      <span>Cần củng cố: {analytics.overview.red_alert_count}</span>
                    </Badge>
                    <Badge variant="warning">
                      <IconClock size={13} aria-hidden="true" />
                      <span>Đang tiến bộ: {analytics.overview.yellow_in_progress_count}</span>
                    </Badge>
                    <Badge variant="success">
                      <IconCircleCheck size={13} aria-hidden="true" />
                      <span>Đã vững: {analytics.overview.green_mastered_count}</span>
                    </Badge>
                    <Badge variant="neutral">
                      <IconBook2 size={13} aria-hidden="true" />
                      <span>Chưa kiểm tra: {analytics.overview.gray_not_started_count}</span>
                    </Badge>
                  </div>

                  <WhyDisclosure
                    label="Cách tính mức Đã vững?"
                    points={[
                      `Bạn cần đạt ít nhất ${analytics.thresholds.mastery_threshold ?? 75}% mức nắm vững tổng hợp.`,
                      `Cả hai phần đều phải đạt yêu cầu: Lý thuyết từ ${analytics.thresholds.theory_floor ?? 60}% và Viết code từ ${analytics.thresholds.code_floor ?? 65}%.`,
                      'Hoàn thành đủ số câu hỏi và bài tập code khác nhau để hệ thống xác nhận kết quả.',
                    ]}
                  />
                </div>

                {analytics.topic_map.length > 0 ? (
                  <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                    {analytics.topic_map.map((t) => {
                      const status = formatTopicStatus(t.color, t.gap_type)
                      const primaryAction = formatStudentTopicPrimaryAction(t)
                      return (
                        <div
                          key={`${t.course_id}-${t.topic_id}`}
                          className={cn(
                            'flex flex-col justify-between gap-4 rounded-xl border border-border bg-surface p-4 shadow-2xs',
                            colorLeftBorder[t.color],
                          )}
                        >
                          <div className="space-y-3">
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-mono text-xs font-semibold text-muted">
                                {t.course_code} • {t.topic_code}
                              </span>
                              <Badge variant={status.tone}>
                                {renderStatusIcon(t.color)}
                                <span>{status.label}</span>
                              </Badge>
                            </div>

                            <Link
                              to={`/app/courses/${t.course_id}`}
                              className="line-clamp-2 block text-sm font-bold text-foreground hover:text-primary"
                            >
                              {t.topic_title}
                            </Link>

                            <div className="space-y-2.5">
                              <div>
                                <div className="mb-1 flex justify-between text-xs">
                                  <span className="text-muted">Lý thuyết</span>
                                  <span className="font-mono font-semibold text-foreground">
                                    {Math.round(t.theory_m)}%
                                  </span>
                                </div>
                                <ProgressBar
                                  value={t.theory_m}
                                  label={`Lý thuyết ${t.topic_title}`}
                                  tone="primary"
                                />
                              </div>
                              <div>
                                <div className="mb-1 flex justify-between text-xs">
                                  <span className="text-muted">Viết code</span>
                                  <span className="font-mono font-semibold text-foreground">
                                    {Math.round(t.code_m)}%
                                  </span>
                                </div>
                                <ProgressBar
                                  value={t.code_m}
                                  label={`Viết code ${t.topic_title}`}
                                  tone="success"
                                />
                              </div>
                            </div>
                          </div>

                          <Link
                            to={toSpaPath(primaryAction.url)}
                            className={buttonVariants({
                              variant: t.color === 'red' ? 'primary' : 'outline',
                              size: 'sm',
                              className: 'w-full',
                            })}
                          >
                            {primaryAction.label.includes('code') ? (
                              <IconCode size={15} aria-hidden="true" />
                            ) : null}
                            <span>{primaryAction.label}</span>
                          </Link>
                        </div>
                      )
                    })}
                  </div>
                ) : (
                  <p className="py-8 text-center text-sm text-muted">
                    Hãy đăng ký khóa học để xem tiến độ từng chương.
                  </p>
                )}
              </CardContent>
            </Card>

            <div className="grid gap-5 lg:grid-cols-12">
              <Card className="rounded-xl lg:col-span-7">
                <CardHeader>
                  <CardTitle>Tiến bộ qua các lần làm bài</CardTitle>
                  <CardDescription>
                    So sánh kết quả Lý thuyết, Viết code và Mức nắm vững theo thời gian
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {analytics.timeline.length > 0 ? (
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={analytics.timeline}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#dfe5ef" />
                          <XAxis dataKey="label" tick={{ fontSize: 12, fill: '#4a5568' }} />
                          <YAxis domain={[0, 100]} tick={{ fontSize: 12, fill: '#4a5568' }} unit="%" />
                          <Tooltip />
                          <Legend wrapperStyle={{ fontSize: 13 }} />
                          <Line
                            type="monotone"
                            dataKey="effective_m"
                            name="Mức nắm vững"
                            stroke="#169c53"
                            strokeWidth={2.5}
                            isAnimationActive={false}
                          />
                          <Line
                            type="monotone"
                            dataKey="theory_m"
                            name="Lý thuyết"
                            stroke="#3b49df"
                            strokeWidth={2}
                            isAnimationActive={false}
                          />
                          <Line
                            type="monotone"
                            dataKey="code_m"
                            name="Viết code"
                            stroke="#d97706"
                            strokeWidth={2}
                            isAnimationActive={false}
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <p className="py-12 text-center text-sm text-muted">
                      Chưa có lịch sử làm bài. Hãy thử làm trắc nghiệm hoặc viết code nhé.
                    </p>
                  )}
                </CardContent>
              </Card>

              <Card className="rounded-xl lg:col-span-5">
                <CardHeader>
                  <CardTitle>Các lỗi bạn hay gặp</CardTitle>
                  <CardDescription>
                    Tổng hợp từ bài trắc nghiệm và bài tập viết code đã làm
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {analytics.error_distribution.total_error_items > 0 ? (
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={errorChartData}
                          layout="vertical"
                          margin={{ top: 4, right: 16, left: 12, bottom: 4 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="#dfe5ef" />
                          <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
                          <YAxis
                            type="category"
                            dataKey="name"
                            width={132}
                            tick={{ fontSize: 12, fill: '#162033' }}
                          />
                          <Tooltip />
                          <Bar
                            dataKey="items"
                            name="Số câu lỗi"
                            fill="#d62839"
                            radius={[0, 4, 4, 0]}
                            isAnimationActive={false}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <p className="py-12 text-center text-sm text-muted">
                      Chưa ghi nhận lỗi sai nào.
                    </p>
                  )}
                </CardContent>
              </Card>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
