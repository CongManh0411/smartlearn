import {
  IconAdjustments,
  IconArrowLeft,
  IconChartBar,
  IconDownload,
  IconEdit,
  IconEye,
  IconHierarchy2,
  IconLinkPlus,
  IconList,
  IconPlus,
  IconTrash,
  IconX,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { toast } from 'sonner'

import { ApiError } from '@/api/client'
import {
  downloadCourseExportJson,
  type InstructorCourseDetailData,
  useInstructorCourseDetail,
  useInstructorMutations,
} from '@/api/instructor'
import { ActionMenu, type ActionMenuItem } from '@/components/ui/action-menu'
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
import { Dialog, DialogContent } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Textarea } from '@/components/ui/textarea'
import { InstructorDagEditor } from '@/features/instructor/InstructorDagEditor'
import { formatBlockingImportance } from '@/lib/learner-copy'

export function InstructorCourseDetailPage() {
  const params = useParams()
  const courseId = Number(params.courseId)
  const { data, isLoading, error } = useInstructorCourseDetail(courseId)

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải cấu trúc khóa học" className="space-y-4">
        <Skeleton className="h-36 w-full rounded-xl" />
        <Skeleton className="h-80 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải chi tiết khóa học">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  return <CourseDetailWorkspace key={data.course.id} data={data} />
}

function CourseDetailWorkspace({ data }: { data: InstructorCourseDetailData }) {
  const { course, topics, candidate_prereq_topics, dag, next_order_index } = data
  const {
    updateCourse,
    createTopic,
    updateTopic,
    deleteTopic,
    addPrereqEdge,
    deletePrereqEdge,
  } = useInstructorMutations()

  const [editCourseOpen, setEditCourseOpen] = useState(false)
  const [courseCode, setCourseCode] = useState(course.code)
  const [courseTitle, setCourseTitle] = useState(course.title)
  const [courseDesc, setCourseDesc] = useState(course.description ?? '')
  const [coursePublished, setCoursePublished] = useState(course.is_published)

  const [topicModalOpen, setTopicModalOpen] = useState(false)
  const [editingTopicId, setEditingTopicId] = useState<number | null>(null)
  const [tCode, setTCode] = useState('')
  const [tTitle, setTTitle] = useState('')
  const [tDesc, setTDesc] = useState('')
  const [tOrder, setTOrder] = useState(next_order_index)
  const [tPrereqIds, setTPrereqIds] = useState<number[]>([])

  const [prereqSrc, setPrereqSrc] = useState<string>('')
  const [prereqDst, setPrereqDst] = useState<string>('')

  const openNewTopicModal = () => {
    setEditingTopicId(null)
    setTCode(`T${next_order_index}`)
    setTTitle('')
    setTDesc('')
    setTOrder(next_order_index)
    setTPrereqIds([])
    setTopicModalOpen(true)
  }

  const openEditTopicModal = (t: InstructorCourseDetailData['topics'][number]) => {
    setEditingTopicId(t.id)
    setTCode(t.code)
    setTTitle(t.title)
    setTDesc(t.description ?? '')
    setTOrder(t.order_index)
    setTPrereqIds([])
    setTopicModalOpen(true)
  }

  const handleSaveCourse = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await updateCourse.mutateAsync({
        courseId: course.id,
        code: courseCode,
        title: courseTitle,
        description: courseDesc,
        is_published: coursePublished,
      })
      toast.success(res.message)
      setEditCourseOpen(false)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể lưu khóa học.')
    }
  }

  const handleSaveTopic = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      if (editingTopicId) {
        const res = await updateTopic.mutateAsync({
          topicId: editingTopicId,
          code: tCode,
          title: tTitle,
          description: tDesc,
          order_index: Number(tOrder) || 1,
        })
        toast.success(res.message)
      } else {
        const res = await createTopic.mutateAsync({
          courseId: course.id,
          code: tCode,
          title: tTitle,
          description: tDesc,
          order_index: Number(tOrder) || 1,
          prerequisite_ids: tPrereqIds,
        })
        toast.success(res.message)
      }
      setTopicModalOpen(false)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể lưu chương học.')
    }
  }

  const handleDeleteTopic = async (topicId: number, code: string) => {
    if (!window.confirm(`Xóa chương '${code}' và toàn bộ bài giảng, câu hỏi bên trong?`)) return
    try {
      const res = await deleteTopic.mutateAsync(topicId)
      toast.success(res.message)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể xóa chương học.')
    }
  }

  const handleAddEdge = async (srcId: number, dstId: number) => {
    try {
      const res = await addPrereqEdge.mutateAsync({
        courseId: course.id,
        prerequisite_topic_id: srcId,
        topic_id: dstId,
      })
      toast.success(res.message)
      setPrereqSrc('')
      setPrereqDst('')
    } catch (err) {
      toast.error(
        err instanceof ApiError
          ? err.message
          : 'Không thể tạo liên kết này vì sẽ tạo vòng lặp thứ tự học.',
      )
    }
  }

  const handleDeleteEdge = async (edgeId: number, label: string) => {
    if (!window.confirm(`Gỡ liên kết thứ tự học '${label}'?`)) return
    try {
      const res = await deletePrereqEdge.mutateAsync({ courseId: course.id, edgeId })
      toast.success(res.message)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể gỡ liên kết.')
    }
  }

  const moreCourseActions: ActionMenuItem[] = [
    {
      label: 'Sửa thông tin khóa học',
      icon: <IconEdit size={16} aria-hidden="true" />,
      onClick: () => {
        setCourseCode(course.code)
        setCourseTitle(course.title)
        setCourseDesc(course.description ?? '')
        setCoursePublished(course.is_published)
        setEditCourseOpen(true)
      },
    },
    {
      label: 'Xem giao diện sinh viên',
      icon: <IconEye size={16} aria-hidden="true" />,
      to: `/app/courses/${course.id}`,
    },
    {
      label: 'Xuất tệp JSON',
      icon: <IconDownload size={16} aria-hidden="true" />,
      onClick: () =>
        void downloadCourseExportJson(course.id).catch(() =>
          toast.error('Không thể tải tệp JSON.'),
        ),
    },
  ]

  return (
    <div className="space-y-6">
      {/* Đầu trang gọn + 1 nút chính */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1.5">
          <Link
            to="/app/instructor"
            className="inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-primary"
          >
            <IconArrowLeft size={16} aria-hidden="true" />
            <span>Khóa học của tôi</span>
          </Link>

          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="neutral" className="font-mono">
              {course.code}
            </Badge>
            <Badge variant={course.is_published ? 'success' : 'warning'}>
              {course.is_published ? 'Đang xuất bản' : 'Bản nháp'}
            </Badge>
          </div>

          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">{course.title}</h1>
          {course.description ? (
            <p className="max-w-3xl text-sm text-muted">{course.description}</p>
          ) : null}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            to={`/app/instructor/courses/${course.id}/analytics`}
            className={buttonVariants({ variant: 'outline', size: 'sm' })}
          >
            <IconChartBar size={16} aria-hidden="true" />
            <span>Phân tích lớp học</span>
          </Link>

          <ActionMenu label="Khác" items={moreCourseActions} />

          <Button size="md" onClick={openNewTopicModal}>
            <IconPlus size={17} aria-hidden="true" />
            <span>Thêm chương mới</span>
          </Button>
        </div>
      </div>

      {/* Chi tiết tổ chức trong 2 Tab gọn gàng */}
      <Tabs defaultValue="topics">
        <TabsList>
          <TabsTrigger value="topics">
            <IconList size={16} aria-hidden="true" />
            <span>Danh sách chương ({topics.length})</span>
          </TabsTrigger>
          <TabsTrigger value="order">
            <IconHierarchy2 size={16} aria-hidden="true" />
            <span>Thứ tự học trước – sau</span>
          </TabsTrigger>
        </TabsList>

        {/* TAB 1: Danh sách chương */}
        <TabsContent value="topics">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader>
              <CardTitle>Các chương học theo thứ tự gợi ý ({topics.length})</CardTitle>
              <CardDescription>
                Nhấn &ldquo;Biên tập nội dung&rdquo; để soạn bài giảng, câu hỏi trắc nghiệm và bài tập viết code.
              </CardDescription>
            </CardHeader>
            <CardContent className="p-0">
              {topics.length > 0 ? (
                <>
                  {/* Thẻ mobile (< md) */}
                  <div className="divide-y divide-border md:hidden">
                    {topics.map((t) => {
                      const importance = formatBlockingImportance(t.blocking_b)
                      return (
                        <div key={t.id} className="space-y-3 p-4">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <div className="flex items-center gap-2">
                              <span className="rounded bg-subtle px-2 py-0.5 text-xs font-bold text-foreground">
                                Bước {t.topo_rank}
                              </span>
                              <Badge variant="neutral" className="font-mono">
                                {t.code}
                              </Badge>
                            </div>
                            <Badge variant={importance.tone}>{importance.label}</Badge>
                          </div>

                          <div>
                            <p className="text-base font-bold text-foreground">{t.title}</p>
                            <p className="mt-1 text-sm text-muted">
                              {t.lesson_count} bài giảng • {t.question_count} câu hỏi •{' '}
                              {t.exercise_count} bài code
                            </p>
                          </div>

                          <div className="flex flex-wrap items-center gap-2">
                            <Link
                              to={`/app/instructor/topics/${t.id}`}
                              className={buttonVariants({
                                variant: 'primary',
                                size: 'sm',
                                className: 'flex-1',
                              })}
                            >
                              <IconAdjustments size={15} aria-hidden="true" />
                              <span>Biên tập nội dung</span>
                            </Link>
                            <Button
                              variant="outline"
                              size="icon"
                              aria-label={`Sửa chương ${t.code}`}
                              onClick={() => openEditTopicModal(t)}
                            >
                              <IconEdit size={16} aria-hidden="true" />
                            </Button>
                            <Button
                              variant="outline"
                              size="icon"
                              className="text-danger-fg hover:bg-danger-soft"
                              aria-label={`Xóa chương ${t.code}`}
                              onClick={() => void handleDeleteTopic(t.id, t.code)}
                            >
                              <IconTrash size={16} aria-hidden="true" />
                            </Button>
                          </div>
                        </div>
                      )
                    })}
                  </div>

                  {/* Bảng Desktop (>= md) */}
                  <div className="hidden overflow-x-auto md:block">
                    <table className="w-full border-collapse text-left text-sm">
                      <thead>
                        <tr className="border-b border-border bg-subtle text-xs font-semibold text-muted">
                          <th className="px-4 py-3">Thứ tự</th>
                          <th className="px-4 py-3">Chương học</th>
                          <th className="px-4 py-3">Học trước đó</th>
                          <th className="px-4 py-3">Vai trò nền tảng</th>
                          <th className="px-4 py-3">Nội dung</th>
                          <th className="px-4 py-3 text-right">Thao tác</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-border">
                        {topics.map((t) => {
                          const importance = formatBlockingImportance(t.blocking_b)
                          return (
                            <tr key={t.id} className="hover:bg-subtle/35">
                              <td className="px-4 py-3.5 font-mono text-sm text-muted">
                                #{t.topo_rank}
                              </td>
                              <td className="px-4 py-3.5">
                                <div className="flex items-center gap-2">
                                  <Badge variant="neutral" className="font-mono">
                                    {t.code}
                                  </Badge>
                                  <span className="font-semibold text-foreground">{t.title}</span>
                                </div>
                                {t.description ? (
                                  <p className="mt-1 line-clamp-1 text-xs text-muted">
                                    {t.description}
                                  </p>
                                ) : null}
                              </td>
                              <td className="px-4 py-3.5">
                                {t.prerequisites.length > 0 ? (
                                  <div className="flex flex-wrap gap-1.5">
                                    {t.prerequisites.map((p) => (
                                      <Badge
                                        key={p.edge_id}
                                        variant={p.is_external ? 'warning' : 'outline'}
                                        className="gap-1 pr-1.5"
                                      >
                                        <span className="font-mono">{p.label}</span>
                                        <button
                                          type="button"
                                          aria-label={`Gỡ liên kết ${p.label} khỏi ${t.code}`}
                                          onClick={() =>
                                            void handleDeleteEdge(
                                              p.edge_id,
                                              `${p.label} → ${t.code}`,
                                            )
                                          }
                                          className="cursor-pointer rounded p-0.5 hover:bg-black/10"
                                        >
                                          <IconX size={12} aria-hidden="true" />
                                        </button>
                                      </Badge>
                                    ))}
                                  </div>
                                ) : (
                                  <Badge variant="success">Chương mở đầu</Badge>
                                )}
                              </td>
                              <td className="px-4 py-3.5">
                                <Badge variant={importance.tone}>{importance.label}</Badge>
                              </td>
                              <td className="px-4 py-3.5 text-sm whitespace-nowrap text-muted">
                                {t.lesson_count} bài • {t.question_count} câu • {t.exercise_count}{' '}
                                code
                              </td>
                              <td className="px-4 py-3.5">
                                <div className="flex items-center justify-end gap-1.5">
                                  <Link
                                    to={`/app/instructor/topics/${t.id}`}
                                    className={buttonVariants({
                                      variant: 'primary',
                                      size: 'sm',
                                      className: 'whitespace-nowrap',
                                    })}
                                  >
                                    <IconAdjustments size={15} aria-hidden="true" />
                                    <span>Biên tập</span>
                                  </Link>
                                  <Button
                                    variant="outline"
                                    size="icon"
                                    aria-label={`Sửa chương ${t.code}`}
                                    onClick={() => openEditTopicModal(t)}
                                  >
                                    <IconEdit size={16} aria-hidden="true" />
                                  </Button>
                                  <Button
                                    variant="outline"
                                    size="icon"
                                    className="text-danger-fg hover:bg-danger-soft"
                                    aria-label={`Xóa chương ${t.code}`}
                                    onClick={() => void handleDeleteTopic(t.id, t.code)}
                                  >
                                    <IconTrash size={16} aria-hidden="true" />
                                  </Button>
                                </div>
                              </td>
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                  </div>
                </>
              ) : (
                <p className="p-6 text-center text-sm text-muted">Khóa học chưa có chương nào.</p>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* TAB 2: Sơ đồ thứ tự học trước – sau */}
        <TabsContent value="order">
          <Card className="rounded-xl">
            <CardHeader>
              <CardTitle>Sơ đồ thứ tự học trước – sau</CardTitle>
              <CardDescription>
                Thiết lập chương nào cần học trước chương nào. Hệ thống tự động chặn nếu thứ tự tạo thành vòng lặp.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-5">
              <InstructorDagEditor
                dag={dag}
                onConnectTopics={(src, dst) => void handleAddEdge(src, dst)}
                onDeleteEdge={(edgeId, label) => void handleDeleteEdge(edgeId, label)}
              />

              {topics.length > 0 ? (
                <form
                  onSubmit={(e) => {
                    e.preventDefault()
                    if (prereqSrc && prereqDst) {
                      void handleAddEdge(Number(prereqSrc), Number(prereqDst))
                    }
                  }}
                  className="grid items-end gap-3 rounded-xl border border-border bg-subtle/50 p-4 sm:grid-cols-12"
                >
                  <div className="space-y-1 sm:col-span-5">
                    <Label htmlFor="prereq-src">Chương học trước (có thể chọn từ khóa khác)</Label>
                    <Select
                      id="prereq-src"
                      value={prereqSrc}
                      onChange={(e) => setPrereqSrc(e.target.value)}
                    >
                      <option value="">-- Chọn chương học trước --</option>
                      {candidate_prereq_topics.map((ct) => (
                        <option key={ct.id} value={ct.id}>
                          {ct.display}
                        </option>
                      ))}
                    </Select>
                  </div>

                  <div className="space-y-1 sm:col-span-5">
                    <Label htmlFor="prereq-dst">Chương học sau</Label>
                    <Select
                      id="prereq-dst"
                      value={prereqDst}
                      onChange={(e) => setPrereqDst(e.target.value)}
                    >
                      <option value="">-- Chọn chương học sau --</option>
                      {topics.map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.code} – {t.title}
                        </option>
                      ))}
                    </Select>
                  </div>

                  <div className="sm:col-span-2">
                    <Button
                      type="submit"
                      variant="primary"
                      className="w-full"
                      disabled={!prereqSrc || !prereqDst}
                      isLoading={addPrereqEdge.isPending}
                    >
                      <IconLinkPlus size={16} aria-hidden="true" />
                      <span>Thêm liên kết</span>
                    </Button>
                  </div>
                </form>
              ) : null}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Dialog sửa thông tin khóa học */}
      <Dialog open={editCourseOpen} onOpenChange={setEditCourseOpen}>
        <DialogContent title="Cập nhật thông tin khóa học">
          <form onSubmit={handleSaveCourse} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="space-y-1.5">
                <Label htmlFor="edit-c-code">Mã khóa học</Label>
                <Input
                  id="edit-c-code"
                  required
                  value={courseCode}
                  onChange={(e) => setCourseCode(e.target.value)}
                  className="font-mono uppercase"
                />
              </div>
              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="edit-c-title">Tên khóa học</Label>
                <Input
                  id="edit-c-title"
                  required
                  value={courseTitle}
                  onChange={(e) => setCourseTitle(e.target.value)}
                />
              </div>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="edit-c-desc">Mô tả</Label>
              <Textarea
                id="edit-c-desc"
                value={courseDesc}
                onChange={(e) => setCourseDesc(e.target.value)}
              />
            </div>
            <label className="flex cursor-pointer items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={coursePublished}
                onChange={(e) => setCoursePublished(e.target.checked)}
                className="size-4 accent-primary"
              />
              <span>Xuất bản khóa học cho sinh viên</span>
            </label>
            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setEditCourseOpen(false)}>
                Hủy
              </Button>
              <Button type="submit" isLoading={updateCourse.isPending}>
                Lưu thay đổi
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Dialog tạo / sửa chương học */}
      <Dialog open={topicModalOpen} onOpenChange={setTopicModalOpen}>
        <DialogContent title={editingTopicId ? 'Chỉnh sửa chương học' : 'Thêm chương học mới'}>
          <form onSubmit={handleSaveTopic} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-4">
              <div className="space-y-1.5">
                <Label htmlFor="topic-code">Mã chương</Label>
                <Input
                  id="topic-code"
                  required
                  value={tCode}
                  onChange={(e) => setTCode(e.target.value)}
                  className="font-mono uppercase"
                />
              </div>
              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="topic-title">Tên chương</Label>
                <Input
                  id="topic-title"
                  required
                  value={tTitle}
                  onChange={(e) => setTTitle(e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="topic-order">Thứ tự</Label>
                <Input
                  id="topic-order"
                  type="number"
                  min={0}
                  value={tOrder}
                  onChange={(e) => setTOrder(Number(e.target.value))}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="topic-desc">Mô tả ngắn</Label>
              <Textarea
                id="topic-desc"
                value={tDesc}
                onChange={(e) => setTDesc(e.target.value)}
              />
            </div>

            {!editingTopicId && candidate_prereq_topics.length > 0 ? (
              <div className="space-y-1.5">
                <Label>Chương cần học trước (tùy chọn)</Label>
                <div className="max-h-40 space-y-2 overflow-y-auto rounded-lg border border-border p-3 text-sm">
                  {candidate_prereq_topics.map((ct) => {
                    const checked = tPrereqIds.includes(ct.id)
                    return (
                      <label key={ct.id} className="flex cursor-pointer items-center gap-2">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={(e) =>
                            setTPrereqIds((prev) =>
                              e.target.checked
                                ? [...prev, ct.id]
                                : prev.filter((id) => id !== ct.id),
                            )
                          }
                          className="size-4 accent-primary"
                        />
                        <span>{ct.display}</span>
                      </label>
                    )
                  })}
                </div>
              </div>
            ) : null}

            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setTopicModalOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                isLoading={createTopic.isPending || updateTopic.isPending}
              >
                {editingTopicId ? 'Lưu cập nhật' : 'Thêm chương'}
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
