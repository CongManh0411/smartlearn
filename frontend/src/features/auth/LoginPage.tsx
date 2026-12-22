import { zodResolver } from '@hookform/resolvers/zod'
import {
  IconCheck,
  IconCode,
  IconEye,
  IconEyeOff,
  IconLogin2,
} from '@tabler/icons-react'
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
    <main className="grid min-h-dvh lg:grid-cols-12">
      {/* Cột trái: Giới thiệu ngắn gọn, dễ hiểu */}
      <section className="hidden flex-col justify-between bg-gradient-to-br from-hero-navy via-navy-banner to-navy-card p-10 text-white lg:col-span-6 lg:flex xl:p-14">
        <div className="flex items-center gap-3">
          <span className="grid size-10 place-items-center rounded-xl bg-white/15 text-white">
            <IconCode size={22} stroke={2.3} aria-hidden="true" />
          </span>
          <span className="text-xl font-extrabold tracking-tight">SmartLearn</span>
        </div>

        <div className="max-w-lg space-y-6">
          <h1 className="text-3xl font-extrabold leading-tight tracking-tight xl:text-4xl">
            Học lập trình rõ lộ trình, biết ngay bước tiếp theo
          </h1>
          <p className="text-base leading-relaxed text-slate-200">
            Thực hành viết code trực tiếp trên trình duyệt, tự động phát hiện phần kiến thức cần học lại và gợi ý bài tập phù hợp với bạn.
          </p>

          <ul className="space-y-3.5 text-sm text-slate-100">
            <li className="flex items-start gap-3">
              <span className="mt-0.5 grid size-5 shrink-0 place-items-center rounded-full bg-emerald-400/20 text-emerald-300">
                <IconCheck size={14} aria-hidden="true" />
              </span>
              <span>Chạy và chấm bài Python trực tiếp ngay trong trình duyệt</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="mt-0.5 grid size-5 shrink-0 place-items-center rounded-full bg-emerald-400/20 text-emerald-300">
                <IconCheck size={14} aria-hidden="true" />
              </span>
              <span>Theo dõi riêng phần Lý thuyết và kỹ năng Viết code</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="mt-0.5 grid size-5 shrink-0 place-items-center rounded-full bg-emerald-400/20 text-emerald-300">
                <IconCheck size={14} aria-hidden="true" />
              </span>
              <span>Lưu lỗi hay gặp và nhắc ôn tập định kỳ để nhớ lâu</span>
            </li>
          </ul>
        </div>

        <p className="text-sm text-slate-300">SmartLearn • Nền tảng học lập trình cá nhân hóa</p>
      </section>

      {/* Cột phải: Form đăng nhập */}
      <section className="grid place-items-center bg-surface px-6 py-10 lg:col-span-6">
        <div className="w-full max-w-md space-y-6">
          <div>
            <div className="mb-5 flex items-center gap-2.5 lg:hidden">
              <span className="grid size-9 place-items-center rounded-xl bg-primary text-primary-foreground">
                <IconCode size={20} aria-hidden="true" />
              </span>
              <span className="text-lg font-extrabold text-foreground">
                Smart<span className="text-primary">Learn</span>
              </span>
            </div>
            <h2 className="text-2xl font-extrabold tracking-tight text-foreground">Đăng nhập</h2>
            <p className="mt-1.5 text-sm text-muted">
              Nhập tài khoản để tiếp tục lộ trình học của bạn.
            </p>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
            {serverError ? <Alert tone="danger">{serverError}</Alert> : null}

            <div className="space-y-1.5">
              <Label htmlFor="login-username">Tên đăng nhập hoặc Email</Label>
              <Input
                id="login-username"
                autoComplete="username"
                placeholder="Nhập tên đăng nhập hoặc email"
                className="h-11 text-sm"
                aria-invalid={Boolean(errors.username)}
                aria-describedby={errors.username ? 'login-username-error' : undefined}
                {...register('username')}
              />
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
                <Input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  placeholder="Nhập mật khẩu"
                  className="h-11 pr-11 text-sm"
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
              className="w-full"
              isLoading={loginMutation.isPending}
            >
              <IconLogin2 size={18} aria-hidden="true" />
              <span>Đăng nhập</span>
            </Button>
          </form>

          {showDemoAccounts && demoAccounts.length > 0 ? (
            <div className="rounded-xl border border-border bg-subtle/60 p-4">
              <p className="text-sm font-medium text-muted">Điền nhanh tài khoản dùng thử:</p>
              <div className="mt-2.5 grid grid-cols-3 gap-2">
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

          <p className="text-center text-sm text-muted">
            Chưa có tài khoản?{' '}
            <Link
              to="/app/register"
              className="font-semibold text-primary underline-offset-4 hover:underline"
            >
              Đăng ký miễn phí
            </Link>
          </p>

          <p className="text-center text-xs text-muted">
            <Link to="/app/terms" className="underline-offset-4 hover:underline">
              Điều khoản sử dụng
            </Link>
            {' · '}
            <Link to="/app/privacy" className="underline-offset-4 hover:underline">
              Chính sách bảo mật
            </Link>
          </p>
        </div>
      </section>
    </main>
  )
}
