import {
  IconAlertTriangle,
  IconChartBar,
  IconCircleCheck,
  IconDownload,
  IconEdit,
  IconEye,
  IconEyeOff,
  IconFileImport,
  IconPlus,
  IconTrash,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'
import { toast } from 'sonner'

import { ApiError } from '@/api/client'
import {
  downloadCourseExportJson,
  useInstructorDashboard,
  useInstructorMutations,
} from '@/api/instructor'
import { ActionMenu, type ActionMenuItem } from '@/components/ui/action-menu'
import { Alert } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { buttonVariants } from '@/components/ui/button-variants'
import { Card, CardContent } from '@/components/ui/card'
import { CourseCoverArt } from '@/components/ui/course-cover-art'
import { Dialog, DialogContent } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Skeleton } from '@/components/ui/skeleton'
import { Textarea } from '@/components/ui/textarea'

export function InstructorDashboardPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const rawCid = searchParams.get('course_id')
  const selectedCid = rawCid && /^\d+$/.test(rawCid) ? Number(rawCid) : null

  const { data, isLoading, error } = useInstructorDashboard(selectedCid)
  const { createCourse, togglePublishCourse, deleteCourse } = useInstructorMutations()

  const [createOpen, setCreateOpen] = useState(false)
  const [code, setCode] = useState('')
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [isPublished, setIsPublished] = useState(true)

  const handleCreateCourse = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await createCourse.mutateAsync({
        code,
        title,
        description,
        is_published: isPublished,
      })
      toast.success(res.message)
      setCreateOpen(false)
      setCode('')
      setTitle('')
      setDescription('')
      navigate(`/app/instructor/courses/${res.course.id}`)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể tạo khóa học.')
    }
  }

  const handleTogglePublish = async (courseId: number) => {
    try {
      const res = await togglePublishCourse.mutateAsync(courseId)
      toast.success(res.message)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể đổi trạng thái xuất bản.')
    }
  }

  const handleDeleteCourse = async (courseId: number, courseCode: string) => {
    if (
      !window.confirm(
        `Xác nhận xóa khóa học '${courseCode}' và toàn bộ chương học, bài giảng, câu hỏi bên trong?`,
      )
    ) {
      return
    }
    try {
      const res = await deleteCourse.mutateAsync(courseId)
      toast.success(res.message)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể xóa khóa học.')
    }
  }

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải danh sách khóa học" className="space-y-4">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
        </div>
        <Skeleton className="h-64 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải danh sách khóa học">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
            Khóa học của tôi
          </h1>
          <p className="mt-1 text-sm text-muted">
            Quản lý nội dung giảng dạy, thứ tự học trước – sau và theo dõi tiến độ lớp học.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            to="/app/instructor/import-json"
            className={buttonVariants({ variant: 'outline', size: 'md' })}
          >
            <IconFileImport size={17} aria-hidden="true" />
            <span>Nhập học liệu</span>
          </Link>

          <Button size="md" onClick={() => setCreateOpen(true)}>
            <IconPlus size={17} aria-hidden="true" />
            <span>Tạo khóa học mới</span>
          </Button>
        </div>
      </div>

      {/* 4 Số liệu quan trọng nhất lên đầu */}
      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Tổng khóa học</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-foreground">
              {data.summary.course_count}
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Đang xuất bản</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-success-fg">
              {data.summary.published_count}
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Chương &amp; bài giảng</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-primary">
              {data.summary.topic_count}{' '}
              <span className="font-sans text-sm font-normal text-muted">
                chương • {data.summary.lesson_count} bài
              </span>
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Lượt học viên</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-foreground">
              {data.summary.enrollment_count}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Danh sách khóa học gọn gàng */}
      {data.courses.length > 0 ? (
        <div className="grid gap-5 lg:grid-cols-2">
          {data.courses.map((c) => {
            const menuItems: ActionMenuItem[] = [
              {
                label: 'Xem như sinh viên',
                icon: <IconEye size={16} aria-hidden="true" />,
                to: `/app/courses/${c.id}`,
              },
              {
                label: c.is_published ? 'Chuyển về bản nháp' : 'Xuất bản khóa học',
                icon: c.is_published ? (
                  <IconEyeOff size={16} aria-hidden="true" />
                ) : (
                  <IconCircleCheck size={16} aria-hidden="true" />
                ),
                onClick: () => void handleTogglePublish(c.id),
              },
              {
                label: 'Xuất tệp JSON',
                icon: <IconDownload size={16} aria-hidden="true" />,
                onClick: () =>
                  void downloadCourseExportJson(c.id).catch(() =>
                    toast.error('Không thể xuất tệp JSON.'),
                  ),
              },
              {
                label: 'Xóa khóa học',
                icon: <IconTrash size={16} aria-hidden="true" />,
                tone: 'danger',
                onClick: () => void handleDeleteCourse(c.id, c.code),
              },
            ]

            return (
              <Card key={c.id} className="flex flex-col overflow-hidden rounded-xl">
                <CourseCoverArt
                  code={c.code}
                  title={c.title}
                  badgeText={c.is_published ? 'Đang xuất bản' : 'Bản nháp'}
                  className="aspect-[16/5.5]"
                />

                <CardContent className="flex flex-1 flex-col justify-between gap-4 p-5">
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <Badge variant="neutral" className="font-mono">
                          {c.code}
                        </Badge>
                        <Badge variant={c.is_published ? 'success' : 'warning'}>
                          {c.is_published ? (
                            <>
                              <IconCircleCheck size={13} aria-hidden="true" />
                              <span>Đang xuất bản</span>
                            </>
                          ) : (
                            <span>Bản nháp</span>
                          )}
                        </Badge>
                        {c.root_gap_students > 0 ? (
                          <Badge variant="danger">
                            <IconAlertTriangle size={13} aria-hidden="true" />
                            <span>{c.root_gap_students} SV cần hỗ trợ gốc</span>
                          </Badge>
                        ) : null}
                      </div>

                      <ActionMenu label="Khác" items={menuItems} />
                    </div>

                    <div>
                      <h2 className="text-lg font-bold text-foreground">{c.title}</h2>
                      {c.description ? (
                        <p className="mt-1 line-clamp-2 text-sm text-muted">{c.description}</p>
                      ) : null}
                    </div>

                    <div className="grid grid-cols-4 gap-2 rounded-lg bg-subtle/70 p-3 text-center">
                      <div>
                        <p className="font-mono text-base font-bold text-foreground">
                          {c.topic_count}
                        </p>
                        <p className="text-xs text-muted">Chương</p>
                      </div>
                      <div>
                        <p className="font-mono text-base font-bold text-foreground">
                          {c.lesson_count}
                        </p>
                        <p className="text-xs text-muted">Bài giảng</p>
                      </div>
                      <div>
                        <p className="font-mono text-base font-bold text-foreground">
                          {c.question_count}
                        </p>
                        <p className="text-xs text-muted">Câu hỏi</p>
                      </div>
                      <div>
                        <p className="font-mono text-base font-bold text-foreground">
                          {c.exercise_count}
                        </p>
                        <p className="text-xs text-muted">Bài code</p>
                      </div>
                    </div>

                    <p className="text-sm text-muted">
                      <strong className="text-foreground">{c.student_count}</strong> sinh viên •
                      Đọc bài TB <strong className="font-mono text-foreground">{Math.round(c.avg_progress_p)}%</strong>{' '}
                      • Đã kiểm tra đầu vào{' '}
                      <strong className="font-mono text-foreground">{Math.round(c.diagnostic_rate)}%</strong>
                    </p>

                    {c.highest_gap_topic ? (
                      <Alert tone="warning">
                        Chương cần lưu ý: <strong>{c.highest_gap_topic.topic_title}</strong> (
                        {Math.round(c.highest_gap_topic.combined_gap_rate)}% SV gặp khó).
                      </Alert>
                    ) : null}
                  </div>

                  <div className="flex flex-wrap gap-2.5 border-t border-border pt-4">
                    <Link
                      to={`/app/instructor/courses/${c.id}`}
                      className={buttonVariants({
                        variant: 'primary',
                        size: 'sm',
                        className: 'flex-1',
                      })}
                    >
                      <IconEdit size={16} aria-hidden="true" />
                      <span>Quản lý khóa học</span>
                    </Link>

                    <Link
                      to={`/app/instructor/courses/${c.id}/analytics`}
                      className={buttonVariants({
                        variant: 'outline',
                        size: 'sm',
                        className: 'flex-1',
                      })}
                    >
                      <IconChartBar size={16} aria-hidden="true" />
                      <span>Phân tích lớp học</span>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
      ) : (
        <Alert tone="info">
          Bạn chưa có khóa học nào. Hãy bấm &ldquo;Tạo khóa học mới&rdquo; hoặc nhập học liệu mẫu.
        </Alert>
      )}

      {/* Hộp thoại tạo khóa học mới */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent
          title="Tạo khóa học mới"
          description="Thiết lập thông tin cơ bản trước khi thêm chương học và bài tập."
        >
          <form onSubmit={handleCreateCourse} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="space-y-1.5">
                <Label htmlFor="new-course-code">Mã khóa học</Label>
                <Input
                  id="new-course-code"
                  required
                  minLength={2}
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  placeholder="PY-ALGO"
                  className="font-mono uppercase"
                />
              </div>
              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="new-course-title">Tên khóa học</Label>
                <Input
                  id="new-course-title"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Cấu trúc dữ liệu & Giải thuật với Python"
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="new-course-desc">Mô tả khóa học</Label>
              <Textarea
                id="new-course-desc"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Tóm tắt mục tiêu và kiến thức chính của khóa học..."
              />
            </div>

            <label className="flex cursor-pointer items-center gap-2 text-sm text-foreground">
              <input
                type="checkbox"
                checked={isPublished}
                onChange={(e) => setIsPublished(e.target.checked)}
                className="size-4 accent-primary"
              />
              <span>Xuất bản ngay cho sinh viên đăng ký</span>
            </label>

            <div className="flex justify-end gap-2 pt-2">
              <Button variant="outline" onClick={() => setCreateOpen(false)}>
                Hủy
              </Button>
              <Button type="submit" isLoading={createCourse.isPending}>
                Tạo khóa học
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
