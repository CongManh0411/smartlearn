import { zodResolver } from '@hookform/resolvers/zod'
import { IconEye, IconEyeOff, IconLock, IconLogin2, IconUser } from '@tabler/icons-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link, Navigate, useLocation, useNavigate } from 'react-router'
import { toast } from 'sonner'
import { z } from 'zod'

import {
  getRoleHomePath,
  useAuthConfig,
  useCurrentUser,
  useDemoAccounts,
  useLoginMutation,
} from '@/api/auth'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { AuthSplitLayout } from '@/features/auth/AuthSplitLayout'

const loginSchema = z.object({
  username: z.string().trim().min(1, 'Vui lòng nhập tên đăng nhập hoặc email.'),
  password: z.string().min(1, 'Vui lòng nhập mật khẩu.'),
})

type LoginFormValues = z.infer<typeof loginSchema>

export function LoginPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { data: currentUser, isLoading: isCheckingSession } = useCurrentUser()
  const { data: authConfig } = useAuthConfig()
  const showDemoAccounts = authConfig?.show_demo_accounts === true
  const { data: demoData } = useDemoAccounts(showDemoAccounts)
  const demoAccounts = demoData?.accounts ?? []
  const loginMutation = useLoginMutation()
  const [showPassword, setShowPassword] = useState(false)
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { username: '', password: '' },
  })

  if (!isCheckingSession && currentUser) {
    return <Navigate to={getRoleHomePath(currentUser.role)} replace />
  }

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null)
    try {
      const res = await loginMutation.mutateAsync(values)
      toast.success(res.message)
      const from = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname
      const destination =
        from && from.startsWith('/app') && from !== '/app/login'
          ? from
          : getRoleHomePath(res.user.role)
      navigate(destination, { replace: true })
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'Đăng nhập thất bại. Vui lòng thử lại.'
      setServerError(msg)
    }
  }

  const fillDemo = (username: string, password: string) => {
    setServerError(null)
    setValue('username', username, { shouldValidate: true })
    setValue('password', password, { shouldValidate: true })
  }

  return (
    <AuthSplitLayout
      mode="login"
      heading="Chào mừng trở lại"
      subheading="Đăng nhập để tiếp tục lộ trình và bài tập đang học dở."
    >
      <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
        {serverError ? <Alert tone="danger">{serverError}</Alert> : null}

        <div className="space-y-1.5">
          <Label htmlFor="login-username">Tên đăng nhập hoặc Email</Label>
          <div className="relative">
            <span className="pointer-events-none absolute inset-y-0 left-0 flex w-10 items-center justify-center text-muted">
              <IconUser size={17} aria-hidden="true" />
            </span>
            <Input
              id="login-username"
              autoComplete="username"
              placeholder="Nhập tên đăng nhập hoặc email"
              className="h-11 pl-10 text-sm"
              aria-invalid={Boolean(errors.username)}
              aria-describedby={errors.username ? 'login-username-error' : undefined}
              {...register('username')}
            />
          </div>
          {errors.username ? (
            <p
              id="login-username-error"
              role="alert"
              className="text-sm font-medium text-danger-fg"
            >
              {errors.username.message}
            </p>
          ) : null}
        </div>

        <div className="space-y-1.5">
          <div className="flex items-center justify-between gap-2">
            <Label htmlFor="login-password">Mật khẩu</Label>
            <Link
              to="/app/forgot-password"
              className="text-xs font-semibold text-primary underline-offset-4 hover:underline"
            >
              Quên mật khẩu?
            </Link>
          </div>
          <div className="relative">
            <span className="pointer-events-none absolute inset-y-0 left-0 flex w-10 items-center justify-center text-muted">
              <IconLock size={17} aria-hidden="true" />
            </span>
            <Input
              id="login-password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="current-password"
              placeholder="Nhập mật khẩu"
              className="h-11 pr-11 pl-10 text-sm"
              aria-invalid={Boolean(errors.password)}
              aria-describedby={errors.password ? 'login-password-error' : undefined}
              {...register('password')}
            />
            <button
              type="button"
              onClick={() => setShowPassword((prev) => !prev)}
              aria-label={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
              className="absolute inset-y-0 right-0 flex w-11 cursor-pointer items-center justify-center text-muted hover:text-foreground"
            >
              {showPassword ? (
                <IconEyeOff size={18} aria-hidden="true" />
              ) : (
                <IconEye size={18} aria-hidden="true" />
              )}
            </button>
          </div>
          {errors.password ? (
            <p
              id="login-password-error"
              role="alert"
              className="text-sm font-medium text-danger-fg"
            >
              {errors.password.message}
            </p>
          ) : null}
        </div>

        <Button
          type="submit"
          size="lg"
          className="mt-1 w-full shadow-xs"
          isLoading={loginMutation.isPending}
        >
          <IconLogin2 size={18} aria-hidden="true" />
          <span>Đăng nhập</span>
        </Button>
      </form>

      {showDemoAccounts && demoAccounts.length > 0 ? (
        <div className="mt-5 rounded-xl border border-border bg-subtle/70 p-3.5">
          <p className="text-xs font-medium text-muted">Điền nhanh tài khoản dùng thử:</p>
          <div className="mt-2 grid grid-cols-3 gap-2">
            {demoAccounts.map((acc) => (
              <Button
                key={acc.username}
                variant="outline"
                size="sm"
                onClick={() => fillDemo(acc.username, acc.password)}
                className="bg-surface"
              >
                {acc.label}
              </Button>
            ))}
          </div>
        </div>
      ) : null}
    </AuthSplitLayout>
  )
}
