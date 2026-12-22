import {
  IconAdjustments,
  IconBook2,
  IconDeviceFloppy,
  IconLock,
  IconLockOpen,
  IconUserPlus,
  IconUsers,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link } from 'react-router'
import { toast } from 'sonner'

import { type AdminDashboardData, useAdminDashboard, useAdminMutations } from '@/api/admin'
import { ROLE_LABELS, type UserRole } from '@/api/auth'
import { ApiError } from '@/api/client'
import { useInstructorMutations } from '@/api/instructor'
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
import { getFriendlySettingMeta } from '@/lib/learner-copy'

const SETTING_GROUPS = [
  { id: 'threshold', title: 'Ngưỡng đạt mức thành thạo' },
  { id: 'weight', title: 'Tỷ trọng chấm điểm Lý thuyết & Viết code' },
  { id: 'minimum', title: 'Số lượng bài làm tối thiểu để đánh giá' },
] as const

export function AdminDashboardPage() {
  const [page, setPage] = useState(1)
  const [roleFilter, setRoleFilter] = useState<string>('all')
  const [searchText, setSearchText] = useState('')

  const { data, isLoading, error } = useAdminDashboard({
    page,
    page_size: 25,
    role: roleFilter,
    q: searchText,
  })

  if (isLoading && !data) {
    return (
      <div role="status" aria-label="Đang tải trang quản trị" className="space-y-4">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
        </div>
        <Skeleton className="h-80 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải trang quản trị">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  return (
    <AdminWorkspace
      data={data}
      roleFilter={roleFilter}
      searchText={searchText}
      onRoleFilterChange={(val) => {
        setRoleFilter(val)
        setPage(1)
      }}
      onSearchTextChange={(val) => {
        setSearchText(val)
        setPage(1)
      }}
      onPageChange={setPage}
    />
  )
}

function AdminWorkspace({
  data,
  roleFilter,
  searchText,
  onRoleFilterChange,
  onSearchTextChange,
  onPageChange,
}: {
  data: AdminDashboardData
  roleFilter: string
  searchText: string
  onRoleFilterChange: (value: string) => void
  onSearchTextChange: (value: string) => void
  onPageChange: (page: number) => void
}) {
  const { createUser, toggleActive, changeRole, updateSettings } = useAdminMutations()
  const { togglePublishCourse } = useInstructorMutations()

  const [createOpen, setCreateOpen] = useState(false)
  const [uFullName, setUFullName] = useState('')
  const [uUsername, setUUsername] = useState('')
  const [uEmail, setUEmail] = useState('')
  const [uPassword, setUPassword] = useState('')
  const [uRole, setURole] = useState<UserRole>('instructor')

  const [draftSettings, setDraftSettings] = useState<Record<string, string>>(() =>
    Object.fromEntries(data.settings.map((s) => [s.setting_key, s.setting_value])),
  )

  const filteredUsers = data.users
  const pagination = data.pagination ?? {
    page: 1,
    page_size: 25,
    total: data.users.length,
    total_pages: 1,
  }

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await createUser.mutateAsync({
        username: uUsername,
        email: uEmail,
        full_name: uFullName,
        password: uPassword,
        role: uRole,
      })
      toast.success(res.message)
      setCreateOpen(false)
      setUFullName('')
      setUUsername('')
      setUEmail('')
      setUPassword('')
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể tạo tài khoản.')
    }
  }

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await updateSettings.mutateAsync(draftSettings)
      toast.success(res.message)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể lưu cấu hình.')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
            Quản trị hệ thống
          </h1>
          <p className="mt-1 text-sm text-muted">
            Quản lý tài khoản người dùng, khóa học và các ngưỡng đánh giá kết quả học tập.
          </p>
        </div>

        <Button size="md" onClick={() => setCreateOpen(true)}>
          <IconUserPlus size={17} aria-hidden="true" />
          <span>Tạo tài khoản mới</span>
        </Button>
      </div>

      {/* 4 Số liệu tổng quan lên đầu */}
      <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Tổng tài khoản</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-foreground">
              {data.role_counts.total}
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Đang hoạt động</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-success-fg">
              {data.role_counts.active}
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Giảng viên</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-primary">
              {data.role_counts.instructor}
            </p>
          </CardContent>
        </Card>
        <Card className="rounded-xl">
          <CardContent className="p-4">
            <p className="text-sm text-muted">Sinh viên</p>
            <p className="mt-1.5 font-mono text-2xl font-extrabold text-foreground">
              {data.role_counts.student}
            </p>
          </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="users">
        <TabsList>
          <TabsTrigger value="users">
            <IconUsers size={16} aria-hidden="true" />
            <span>Người dùng ({data.role_counts.total})</span>
          </TabsTrigger>
          <TabsTrigger value="settings">
            <IconAdjustments size={16} aria-hidden="true" />
            <span>Cấu hình đánh giá ({data.settings.length})</span>
          </TabsTrigger>
          <TabsTrigger value="courses">
            <IconBook2 size={16} aria-hidden="true" />
            <span>Khóa học ({data.courses.length})</span>
          </TabsTrigger>
        </TabsList>

        {/* TAB 1: Người dùng */}
        <TabsContent value="users">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader className="flex-row flex-wrap items-center justify-between gap-3">
              <div>
                <CardTitle>Danh sách tài khoản</CardTitle>
                <CardDescription>
                  Thay đổi vai trò hoặc khóa tạm thời tài khoản khi cần.
                </CardDescription>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <Input
                  aria-label="Tìm kiếm người dùng"
                  value={searchText}
                  onChange={(e) => onSearchTextChange(e.target.value)}
                  placeholder="Tìm theo tên hoặc email..."
                  className="w-56"
                />
                <Select
                  aria-label="Lọc theo vai trò"
                  value={roleFilter}
                  onChange={(e) => onRoleFilterChange(e.target.value)}
                  className="w-40"
                >
                  <option value="all">Tất cả vai trò</option>
                  <option value="admin">Quản trị viên</option>
                  <option value="instructor">Giảng viên</option>
                  <option value="student">Sinh viên</option>
                </Select>
              </div>
            </CardHeader>

            <CardContent className="p-0">
              {/* Mobile cards (< md) */}
              <div className="divide-y divide-border md:hidden">
                {filteredUsers.map((u) => {
                  const isSelf = u.id === data.current_admin_id
                  return (
                    <div key={u.id} className="space-y-3 p-4">
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0">
                          <p className="font-bold text-foreground">{u.full_name}</p>
                          <p className="truncate text-xs text-muted">
                            @{u.username} • {u.email}
                          </p>
                        </div>
                        <Badge variant={u.is_active ? 'success' : 'danger'}>
                          {u.is_active ? 'Hoạt động' : 'Đã khóa'}
                        </Badge>
                      </div>

                      <div className="flex items-center gap-2">
                        <Select
                          aria-label={`Đổi vai trò của ${u.username}`}
                          value={u.role}
                          disabled={isSelf || changeRole.isPending}
                          onChange={async (e) => {
                            const nextRole = e.target.value as UserRole
                            try {
                              const res = await changeRole.mutateAsync({
                                userId: u.id,
                                role: nextRole,
                              })
                              toast.success(res.message)
                            } catch (err) {
                              toast.error(
                                err instanceof ApiError
                                  ? err.message
                                  : 'Không thể cập nhật vai trò.',
                              )
                            }
                          }}
                          className="flex-1 text-sm"
                        >
                          {(['student', 'instructor', 'admin'] as const).map((r) => (
                            <option key={r} value={r}>
                              {ROLE_LABELS[r]}
                            </option>
                          ))}
                        </Select>

                        <Button
                          variant="outline"
                          size="sm"
                          disabled={isSelf || toggleActive.isPending}
                          onClick={async () => {
                            try {
                              const res = await toggleActive.mutateAsync(u.id)
                              toast.success(res.message)
                            } catch (err) {
                              toast.error(
                                err instanceof ApiError
                                  ? err.message
                                  : 'Không thể thay đổi trạng thái khóa.',
                              )
                            }
                          }}
                        >
                          {u.is_active ? (
                            <>
                              <IconLock size={15} aria-hidden="true" />
                              <span>Khóa</span>
                            </>
                          ) : (
                            <>
                              <IconLockOpen size={15} aria-hidden="true" />
                              <span>Mở</span>
                            </>
                          )}
                        </Button>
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
                      <th className="px-4 py-3">Người dùng</th>
                      <th className="px-4 py-3">Email</th>
                      <th className="px-4 py-3">Vai trò</th>
                      <th className="px-4 py-3">Trạng thái</th>
                      <th className="px-4 py-3 text-right">Thao tác</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {filteredUsers.map((u) => {
                      const isSelf = u.id === data.current_admin_id
                      return (
                        <tr key={u.id} className="hover:bg-subtle/35">
                          <td className="px-4 py-3">
                            <p className="font-semibold text-foreground">{u.full_name}</p>
                            <p className="font-mono text-xs text-muted">@{u.username}</p>
                          </td>
                          <td className="px-4 py-3 text-sm text-muted">{u.email}</td>
                          <td className="px-4 py-3">
                            <Select
                              aria-label={`Đổi vai trò của ${u.username}`}
                              value={u.role}
                              disabled={isSelf || changeRole.isPending}
                              onChange={async (e) => {
                                const nextRole = e.target.value as UserRole
                                try {
                                  const res = await changeRole.mutateAsync({
                                    userId: u.id,
                                    role: nextRole,
                                  })
                                  toast.success(res.message)
                                } catch (err) {
                                  toast.error(
                                    err instanceof ApiError
                                      ? err.message
                                      : 'Không thể cập nhật vai trò.',
                                  )
                                }
                              }}
                              className="h-9 w-40 text-sm"
                            >
                              {(['student', 'instructor', 'admin'] as const).map((r) => (
                                <option key={r} value={r}>
                                  {ROLE_LABELS[r]}
                                </option>
                              ))}
                            </Select>
                          </td>
                          <td className="px-4 py-3">
                            <Badge variant={u.is_active ? 'success' : 'danger'}>
                              {u.is_active ? 'Hoạt động' : 'Đã khóa'}
                            </Badge>
                          </td>
                          <td className="px-4 py-3 text-right">
                            <Button
                              variant="outline"
                              size="sm"
                              disabled={isSelf || toggleActive.isPending}
                              onClick={async () => {
                                try {
                                  const res = await toggleActive.mutateAsync(u.id)
                                  toast.success(res.message)
                                } catch (err) {
                                  toast.error(
                                    err instanceof ApiError
                                      ? err.message
                                      : 'Không thể thay đổi trạng thái khóa.',
                                  )
                                }
                              }}
                            >
                              {u.is_active ? (
                                <>
                                  <IconLock size={15} aria-hidden="true" />
                                  <span>Khóa</span>
                                </>
                              ) : (
                                <>
                                  <IconLockOpen size={15} aria-hidden="true" />
                                  <span>Mở khóa</span>
                                </>
                              )}
                            </Button>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {pagination.total_pages > 1 ? (
                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border px-4 py-3 text-sm">
                  <span className="text-muted">
                    Trang <strong className="text-foreground">{pagination.page}</strong> /{' '}
                    {pagination.total_pages} ({pagination.total} tài khoản)
                  </span>
                  <div className="flex items-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={pagination.page <= 1}
                      onClick={() => onPageChange(pagination.page - 1)}
                    >
                      Trang trước
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={pagination.page >= pagination.total_pages}
                      onClick={() => onPageChange(pagination.page + 1)}
                    >
                      Trang sau
                    </Button>
                  </div>
                </div>
              ) : null}
            </CardContent>
          </Card>
        </TabsContent>

        {/* TAB 2: Cấu hình đánh giá — Nhãn tiếng Việt dễ hiểu theo từng nhóm */}
        <TabsContent value="settings">
          <Card className="rounded-xl">
            <CardHeader>
              <CardTitle>Cấu hình chuẩn đánh giá học tập</CardTitle>
              <CardDescription>
                Điều chỉnh điểm đạt, tỷ trọng giữa Lý thuyết và Viết code, cũng như số bài tối thiểu cần hoàn thành.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSaveSettings} className="space-y-6">
                {SETTING_GROUPS.map((group) => {
                  const groupItems = data.settings.filter(
                    (s) => getFriendlySettingMeta(s.setting_key, s.description).group === group.id,
                  )
                  if (groupItems.length === 0) return null
                  return (
                    <div key={group.id} className="space-y-2.5">
                      <h3 className="text-sm font-bold text-foreground">{group.title}</h3>
                      <div className="divide-y divide-border rounded-xl border border-border">
                        {groupItems.map((s) => {
                          const meta = getFriendlySettingMeta(s.setting_key, s.description)
                          return (
                            <div
                              key={s.setting_key}
                              className="grid items-center gap-3 px-4 py-3.5 sm:grid-cols-12"
                            >
                              <div className="sm:col-span-8">
                                <Label
                                  htmlFor={`setting-${s.setting_key}`}
                                  className="text-sm font-semibold text-foreground"
                                >
                                  {meta.label}
                                </Label>
                                <p className="mt-0.5 text-sm text-muted">{meta.description}</p>
                              </div>
                              <div className="flex items-center gap-2 sm:col-span-4">
                                <Input
                                  id={`setting-${s.setting_key}`}
                                  value={draftSettings[s.setting_key] ?? s.setting_value}
                                  onChange={(e) =>
                                    setDraftSettings((prev) => ({
                                      ...prev,
                                      [s.setting_key]: e.target.value,
                                    }))
                                  }
                                  className="font-mono text-sm"
                                />
                                {meta.unit ? (
                                  <span className="w-8 shrink-0 text-sm text-muted">
                                    {meta.unit}
                                  </span>
                                ) : null}
                              </div>
                            </div>
                          )
                        })}
                      </div>
                    </div>
                  )
                })}

                <div className="flex justify-end">
                  <Button type="submit" size="lg" isLoading={updateSettings.isPending}>
                    <IconDeviceFloppy size={17} aria-hidden="true" />
                    <span>Lưu cấu hình</span>
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </TabsContent>

        {/* TAB 3: Toàn bộ khóa học */}
        <TabsContent value="courses">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader>
              <CardTitle>Toàn bộ khóa học trong hệ thống</CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto p-0">
              <table className="w-full border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-border bg-subtle text-xs font-semibold text-muted">
                    <th className="px-4 py-3">Khóa học</th>
                    <th className="px-4 py-3">Giảng viên</th>
                    <th className="px-4 py-3">Quy mô</th>
                    <th className="px-4 py-3">Trạng thái</th>
                    <th className="px-4 py-3 text-right">Thao tác</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {data.courses.map((c) => (
                    <tr key={c.id} className="hover:bg-subtle/35">
                      <td className="px-4 py-3">
                        <p className="font-semibold text-foreground">{c.title}</p>
                        <p className="font-mono text-xs text-muted">{c.code}</p>
                      </td>
                      <td className="px-4 py-3 text-sm text-muted">{c.instructor_name}</td>
                      <td className="px-4 py-3 text-sm whitespace-nowrap text-muted">
                        {c.topic_count} chương • {c.lesson_count} bài giảng
                      </td>
                      <td className="px-4 py-3">
                        <Badge variant={c.is_published ? 'success' : 'warning'}>
                          {c.is_published ? 'Đang xuất bản' : 'Bản nháp'}
                        </Badge>
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex justify-end gap-2">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={async () => {
                              try {
                                const res = await togglePublishCourse.mutateAsync(c.id)
                                toast.success(res.message)
                              } catch {
                                toast.error('Không thể đổi trạng thái xuất bản.')
                              }
                            }}
                          >
                            {c.is_published ? 'Ẩn về nháp' : 'Xuất bản'}
                          </Button>
                          <Link
                            to={`/app/instructor/courses/${c.id}`}
                            className={buttonVariants({ variant: 'primary', size: 'sm' })}
                          >
                            Quản lý
                          </Link>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Dialog tạo người dùng mới */}
      <Dialog open={createOpen} onOpenChange={setCreateOpen}>
        <DialogContent
          title="Tạo tài khoản mới"
          description="Cấp tài khoản Sinh viên, Giảng viên hoặc Quản trị viên."
        >
          <form onSubmit={handleCreateUser} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="adm-fullname">Họ và tên</Label>
              <Input
                id="adm-fullname"
                required
                value={uFullName}
                onChange={(e) => setUFullName(e.target.value)}
                placeholder="TS. Lê Văn B"
              />
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="adm-username">Tên đăng nhập</Label>
                <Input
                  id="adm-username"
                  required
                  minLength={3}
                  value={uUsername}
                  onChange={(e) => setUUsername(e.target.value)}
                  placeholder="gv_levanb"
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="adm-email">Email</Label>
                <Input
                  id="adm-email"
                  type="email"
                  required
                  value={uEmail}
                  onChange={(e) => setUEmail(e.target.value)}
                  placeholder="levanb@smartlearn.edu.vn"
                />
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="adm-pw">Mật khẩu khởi tạo</Label>
                <Input
                  id="adm-pw"
                  type="password"
                  required
                  minLength={6}
                  value={uPassword}
                  onChange={(e) => setUPassword(e.target.value)}
                  placeholder="Tối thiểu 6 ký tự"
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="adm-role">Vai trò</Label>
                <Select
                  id="adm-role"
                  value={uRole}
                  onChange={(e) => setURole(e.target.value as UserRole)}
                >
                  <option value="student">Sinh viên</option>
                  <option value="instructor">Giảng viên</option>
                  <option value="admin">Quản trị viên</option>
                </Select>
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <Button variant="outline" onClick={() => setCreateOpen(false)}>
                Hủy
              </Button>
              <Button type="submit" isLoading={createUser.isPending}>
                Tạo tài khoản
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
