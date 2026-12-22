import { zodResolver } from '@hookform/resolvers/zod'
import { IconDeviceFloppy, IconKey, IconUser } from '@tabler/icons-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'

import {
  getRoleHomePath,
  ROLE_LABELS,
  useChangePasswordMutation,
  useCurrentUser,
  useUpdateProfileMutation,
} from '@/api/auth'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { BackButton } from '@/components/ui/back-button'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

const profileSchema = z.object({
  full_name: z.string().trim().min(1, 'Họ và tên không được để trống.').max(120),
  email: z.string().trim().email('Địa chỉ email không hợp lệ.'),
})

const passwordSchema = z
  .object({
    current_password: z.string().min(1, 'Vui lòng nhập mật khẩu hiện tại.'),
    new_password: z.string().min(8, 'Mật khẩu mới phải có ít nhất 8 ký tự.'),
    confirm_password: z.string().min(1, 'Vui lòng nhập lại mật khẩu mới.'),
  })
  .refine((d) => d.new_password === d.confirm_password, {
    path: ['confirm_password'],
    message: 'Mật khẩu xác nhận không khớp.',
  })

type ProfileFormValues = z.infer<typeof profileSchema>
type PasswordFormValues = z.infer<typeof passwordSchema>

export function AccountSettingsPage() {
  const { data: user } = useCurrentUser()
  const updateProfile = useUpdateProfileMutation()
  const changePassword = useChangePasswordMutation()
  const [profileErr, setProfileErr] = useState<string | null>(null)
  const [pwErr, setPwErr] = useState<string | null>(null)

  const profileForm = useForm<ProfileFormValues>({
    resolver: zodResolver(profileSchema),
    values: {
      full_name: user?.full_name ?? '',
      email: user?.email ?? '',
    },
  })

  const pwForm = useForm<PasswordFormValues>({
    resolver: zodResolver(passwordSchema),
    defaultValues: {
      current_password: '',
      new_password: '',
      confirm_password: '',
    },
  })

  if (!user) return null

  const onSaveProfile = async (values: ProfileFormValues) => {
    setProfileErr(null)
    try {
      const res = await updateProfile.mutateAsync(values)
      toast.success(res.message)
    } catch (err) {
      setProfileErr(err instanceof ApiError ? err.message : 'Không thể cập nhật thông tin.')
    }
  }

  const onChangePassword = async (values: PasswordFormValues) => {
    setPwErr(null)
    try {
      const res = await changePassword.mutateAsync(values)
      toast.success(res.message)
      pwForm.reset()
    } catch (err) {
      setPwErr(err instanceof ApiError ? err.message : 'Không thể đổi mật khẩu.')
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <BackButton
          fallbackTo={getRoleHomePath(user.role)}
          label="Quay lại màn hình trước"
          variant="subtle"
        />
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
            Tài khoản của tôi
          </h1>
          <p className="mt-1 text-sm text-muted">
            Quản lý thông tin cá nhân và bảo mật mật khẩu đăng nhập.
          </p>
        </div>
        <Badge variant="primary">{ROLE_LABELS[user.role]}</Badge>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <IconUser size={18} aria-hidden="true" />
            <span>Thông tin cá nhân</span>
          </CardTitle>
          <CardDescription>
            Tên đăng nhập: <code className="font-semibold text-foreground">{user.username}</code>
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={profileForm.handleSubmit(onSaveProfile)} noValidate className="space-y-4">
            {profileErr ? <Alert tone="danger">{profileErr}</Alert> : null}

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="acc-fullname">Họ và tên</Label>
                <Input
                  id="acc-fullname"
                  autoComplete="name"
                  {...profileForm.register('full_name')}
                />
                {profileForm.formState.errors.full_name ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {profileForm.formState.errors.full_name.message}
                  </p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="acc-email">Email</Label>
                <Input
                  id="acc-email"
                  type="email"
                  autoComplete="email"
                  {...profileForm.register('email')}
                />
                {profileForm.formState.errors.email ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {profileForm.formState.errors.email.message}
                  </p>
                ) : null}
              </div>
            </div>

            <Button type="submit" isLoading={updateProfile.isPending}>
              <IconDeviceFloppy size={16} aria-hidden="true" />
              <span>Lưu thay đổi</span>
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <IconKey size={18} aria-hidden="true" />
            <span>Đổi mật khẩu</span>
          </CardTitle>
          <CardDescription>
            Sử dụng mật khẩu tối thiểu 8 ký tự để bảo vệ tài khoản học tập của bạn.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={pwForm.handleSubmit(onChangePassword)} noValidate className="space-y-4">
            {pwErr ? <Alert tone="danger">{pwErr}</Alert> : null}

            <div className="space-y-1.5">
              <Label htmlFor="acc-curr-pw">Mật khẩu hiện tại</Label>
              <Input
                id="acc-curr-pw"
                type="password"
                autoComplete="current-password"
                {...pwForm.register('current_password')}
              />
              {pwForm.formState.errors.current_password ? (
                <p role="alert" className="text-sm font-medium text-danger-fg">
                  {pwForm.formState.errors.current_password.message}
                </p>
              ) : null}
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="acc-new-pw">Mật khẩu mới</Label>
                <Input
                  id="acc-new-pw"
                  type="password"
                  autoComplete="new-password"
                  placeholder="Tối thiểu 8 ký tự"
                  {...pwForm.register('new_password')}
                />
                {pwForm.formState.errors.new_password ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {pwForm.formState.errors.new_password.message}
                  </p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="acc-confirm-pw">Nhập lại mật khẩu mới</Label>
                <Input
                  id="acc-confirm-pw"
                  type="password"
                  autoComplete="new-password"
                  {...pwForm.register('confirm_password')}
                />
                {pwForm.formState.errors.confirm_password ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {pwForm.formState.errors.confirm_password.message}
                  </p>
                ) : null}
              </div>
            </div>

            <Button type="submit" variant="outline" isLoading={changePassword.isPending}>
              <IconKey size={16} aria-hidden="true" />
              <span>Cập nhật mật khẩu</span>
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
