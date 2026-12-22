import {
  IconAlertTriangle,
  IconArrowLeft,
  IconChartBar,
  IconEdit,
  IconUsers,
} from '@tabler/icons-react'
import { Link, useNavigate, useParams } from 'react-router'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { ApiError } from '@/api/client'
import { useInstructorCourseAnalytics } from '@/api/instructor'
import { Alert } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { buttonVariants } from '@/components/ui/button-variants'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Select } from '@/components/ui/select'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  formatErrorTypeLabel,
  formatInstructorGapAlert,
  formatStudentRiskLabel,
  stripMarkdownBackticks,
} from '@/lib/learner-copy'

export function InstructorAnalyticsPage() {
  const params = useParams()
  const navigate = useNavigate()
  const courseId = Number(params.courseId)
  const { data, isLoading, error } = useInstructorCourseAnalytics(courseId)

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải phân tích lớp học" className="space-y-4">
        <Skeleton className="h-28 w-full rounded-xl" />
        <Skeleton className="h-80 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải dữ liệu phân tích lớp học">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  const { course, sibling_courses, analytics } = data
  const { overview, topics, gap_alerts, error_distribution, students } = analytics

  const errorChartData = error_distribution.keys.map((key, idx) => ({
    name: formatErrorTypeLabel(key),
    occurrences: error_distribution.values[idx] ?? 0,
  }))

  return (
    <div className="space-y-6">
      {/* Đầu trang & chuyển đổi khóa học */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link
            to="/app/instructor"
            className="inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-primary"
          >
            <IconArrowLeft size={16} aria-hidden="true" />
            <span>Khóa học của tôi</span>
          </Link>
          <h1 className="mt-1 text-2xl font-extrabold tracking-tight text-foreground">
            Phân tích lớp học • {course.title}
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {sibling_courses.length > 1 ? (
            <Select
              aria-label="Chọn khóa học cần xem"
              value={String(course.id)}
              onChange={(e) =>
                navigate(`/app/instructor/courses/${e.target.value}/analytics`)
              }
              className="w-60"
            >
              {sibling_courses.map((sc) => (
                <option key={sc.id} value={sc.id}>
                  {sc.title}
                </option>
              ))}
            </Select>
          ) : null}

          <Link
            to={`/app/instructor/courses/${course.id}`}
            className={buttonVariants({ variant: 'outline', size: 'sm' })}
          >
            <IconEdit size={15} aria-hidden="true" />
            <span>Quản lý khóa học</span>
          </Link>
        </div>
      </div>

      {/* 5 Số liệu quan trọng nhất lên đầu */}
      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-5">
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Sĩ số lớp</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-foreground">
              {overview.student_count}
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Đã kiểm tra đầu vào</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-primary">
              {Math.round(overview.diagnostic_completion_rate)}%
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Tiến độ đọc bài TB</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-foreground">
              {Math.round(overview.avg_progress_p)}%
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Mức nắm vững TB</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-success-fg">
              {Math.round(overview.avg_effective_m)}%
            </p>
          </CardContent>
        </Card>
        <Card className="col-span-2 rounded-xl lg:col-span-1">
          <CardContent className="p-4">
            <p className="text-sm text-muted">SV cần hỗ trợ gốc</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-danger-fg">
              {overview.students_with_root_gap_count}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Gợi ý trọng tâm cần chữa trên lớp (không còn raw backticks) */}
      <Alert tone="info" title="Gợi ý phần nên chữa trước giờ lên lớp">
        {stripMarkdownBackticks(overview.teaching_advice_vi)}
      </Alert>

      {/* Chi tiết tổ chức gọn trong 3 Tab */}
      <Tabs defaultValue="charts">
        <TabsList>
          <TabsTrigger value="charts">
            <IconChartBar size={16} aria-hidden="true" />
            <span>Biểu đồ tổng quan</span>
          </TabsTrigger>
          <TabsTrigger value="alerts">
            <IconAlertTriangle size={16} aria-hidden="true" />
            <span>Chủ đề cần lưu ý ({gap_alerts.length})</span>
          </TabsTrigger>
          <TabsTrigger value="students">
            <IconUsers size={16} aria-hidden="true" />
            <span>Danh sách sinh viên ({students.length})</span>
          </TabsTrigger>
        </TabsList>

        {/* TAB 1: Biểu đồ */}
        <TabsContent value="charts">
          <div className="grid gap-5 lg:grid-cols-12">
            <Card className="rounded-xl lg:col-span-7">
              <CardHeader>
                <CardTitle>So sánh Lý thuyết và Viết code theo chương</CardTitle>
                <CardDescription>
                  Giúp nhận biết chương nào sinh viên hiểu lý thuyết nhưng còn yếu viết code
                </CardDescription>
              </CardHeader>
              <CardContent>
                {topics.length > 0 ? (
                  <div className="h-72 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={topics}
                        margin={{ top: 8, right: 16, left: -12, bottom: 8 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="#dfe5ef" />
                        <XAxis dataKey="topic_code" tick={{ fontSize: 12, fill: '#162033' }} />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 12, fill: '#4a5568' }} unit="%" />
                        <Tooltip />
                        <Legend wrapperStyle={{ fontSize: 13 }} />
                        <Bar
                          dataKey="avg_theory_m"
                          name="Lý thuyết"
                          fill="#3b49df"
                          radius={[4, 4, 0, 0]}
                          isAnimationActive={false}
                        />
                        <Bar
                          dataKey="avg_code_m"
                          name="Viết code"
                          fill="#d97706"
                          radius={[4, 4, 0, 0]}
                          isAnimationActive={false}
                        />
                        <Bar
                          dataKey="avg_effective_m"
                          name="Mức nắm vững"
                          fill="#169c53"
                          radius={[4, 4, 0, 0]}
                          isAnimationActive={false}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="py-12 text-center text-sm text-muted">
                    Khóa học chưa có chương nào.
                  </p>
                )}
              </CardContent>
            </Card>

            <Card className="rounded-xl lg:col-span-5">
              <CardHeader>
                <CardTitle>Các lỗi sinh viên hay mắc</CardTitle>
                <CardDescription>
                  Tổng cộng {error_distribution.total_occurrences} lượt lỗi trong toàn lớp
                </CardDescription>
              </CardHeader>
              <CardContent>
                {error_distribution.total_occurrences > 0 ? (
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
                          dataKey="occurrences"
                          name="Lượt lỗi"
                          fill="#d62839"
                          radius={[0, 4, 4, 0]}
                          isAnimationActive={false}
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="py-12 text-center text-sm text-muted">
                    Lớp học chưa phát sinh dữ liệu lỗi sai.
                  </p>
                )}
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* TAB 2: Chủ đề cần lưu ý */}
        <TabsContent value="alerts">
          <Card className="rounded-xl">
            <CardHeader>
              <CardTitle>Các chương nhiều sinh viên đang gặp khó</CardTitle>
              <CardDescription>
                Ưu tiên ôn lại các chương nền tảng để mở khóa tiến độ cho cả lớp.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {gap_alerts.length > 0 ? (
                gap_alerts.map((al) => {
                  const formatted = formatInstructorGapAlert(al)
                  return (
                    <Alert key={al.topic_id} tone={formatted.tone} title={formatted.title}>
                      {formatted.summary}
                    </Alert>
                  )
                })
              ) : (
                <p className="py-8 text-center text-sm text-muted">
                  Hiện chưa có chương nào có tỷ lệ sinh viên gặp khó đáng lo ngại.
                </p>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* TAB 3: Bảng sinh viên (Desktop) + Thẻ gọn (Mobile) */}
        <TabsContent value="students">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader>
              <CardTitle>Kết quả từng sinh viên ({students.length})</CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              {students.length > 0 ? (
                <>
                  {/* Mobile cards (< md) */}
                  <div className="divide-y divide-border md:hidden">
                    {students.map((s) => {
                      const risk = formatStudentRiskLabel(s.risk_level)
                      return (
                        <div key={s.student_id} className="space-y-2.5 p-4">
                          <div className="flex items-start justify-between gap-2">
                            <div>
                              <p className="text-sm font-bold text-foreground">{s.full_name}</p>
                              <p className="font-mono text-xs text-muted">@{s.username}</p>
                            </div>
                            <Badge variant={risk.variant}>{risk.label}</Badge>
                          </div>

                          <div className="grid grid-cols-4 gap-2 rounded-lg bg-subtle/60 p-2.5 text-center text-xs">
                            <div>
                              <p className="font-mono font-bold text-foreground">
                                {Math.round(s.progress_p)}%
                              </p>
                              <p className="text-muted">Đọc bài</p>
                            </div>
                            <div>
                              <p className="font-mono font-bold text-foreground">
                                {Math.round(s.avg_theory_m)}%
                              </p>
                              <p className="text-muted">Lý thuyết</p>
                            </div>
                            <div>
                              <p className="font-mono font-bold text-foreground">
                                {Math.round(s.avg_code_m)}%
                              </p>
                              <p className="text-muted">Viết code</p>
                            </div>
                            <div>
                              <p className="font-mono font-bold text-primary">
                                {Math.round(s.avg_effective_m)}%
                              </p>
                              <p className="text-muted">Tổng hợp</p>
                            </div>
                          </div>

                          <div className="flex flex-wrap gap-1.5">
                            {s.root_gap_codes.length > 0 ? (
                              <Badge variant="danger">
                                Cần ôn gốc: {s.root_gap_codes.join(', ')}
                              </Badge>
                            ) : null}
                            {s.dominant_error_short ? (
                              <Badge variant="outline">
                                {formatErrorTypeLabel(s.dominant_error_short)}
                              </Badge>
                            ) : null}
                          </div>
                        </div>
                      )
                    })}
                  </div>

                  {/* Desktop table (>= md) */}
                  <div className="hidden overflow-x-auto md:block">
                    <table className="w-full border-collapse text-left text-sm">
                      <thead>
                        <tr className="border-b border-border bg-subtle text-xs font-semibold text-muted">
                          <th className="px-4 py-3">Sinh viên</th>
                          <th className="px-4 py-3">Đọc bài</th>
                          <th className="px-4 py-3">Lý thuyết</th>
                          <th className="px-4 py-3">Viết code</th>
                          <th className="px-4 py-3">Tổng hợp</th>
                          <th className="px-4 py-3">Phần gốc cần ôn</th>
                          <th className="px-4 py-3">Lỗi hay gặp</th>
                          <th className="px-4 py-3">Tình trạng</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-border">
                        {students.map((s) => {
                          const risk = formatStudentRiskLabel(s.risk_level)
                          return (
                            <tr key={s.student_id} className="hover:bg-subtle/40">
                              <td className="px-4 py-3">
                                <p className="font-semibold text-foreground">{s.full_name}</p>
                                <p className="font-mono text-xs text-muted">@{s.username}</p>
                              </td>
                              <td className="px-4 py-3 font-mono text-sm">
                                {Math.round(s.progress_p)}%
                              </td>
                              <td className="px-4 py-3 font-mono text-sm">
                                {Math.round(s.avg_theory_m)}%
                              </td>
                              <td className="px-4 py-3 font-mono text-sm">
                                {Math.round(s.avg_code_m)}%
                              </td>
                              <td className="px-4 py-3 font-mono text-sm font-bold text-foreground">
                                {Math.round(s.avg_effective_m)}%
                              </td>
                              <td className="px-4 py-3">
                                {s.root_gap_codes.length > 0 ? (
                                  <Badge variant="danger" className="font-mono">
                                    {s.root_gap_codes.join(', ')}
                                  </Badge>
                                ) : (
                                  <span className="text-muted">Không có</span>
                                )}
                              </td>
                              <td className="px-4 py-3">
                                {s.dominant_error_short ? (
                                  <Badge variant="outline">
                                    {formatErrorTypeLabel(s.dominant_error_short)}
                                  </Badge>
                                ) : (
                                  <span className="text-muted">—</span>
                                )}
                              </td>
                              <td className="px-4 py-3">
                                <Badge variant={risk.variant}>{risk.label}</Badge>
                              </td>
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                  </div>
                </>
              ) : (
                <p className="p-6 text-center text-sm text-muted">
                  Chưa có sinh viên nào đăng ký khóa học này.
                </p>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
