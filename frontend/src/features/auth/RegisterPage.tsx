import { zodResolver } from '@hookform/resolvers/zod'
import { IconCheck, IconCode, IconUserPlus } from '@tabler/icons-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link, Navigate, useNavigate } from 'react-router'
import { toast } from 'sonner'
import { z } from 'zod'

import { getRoleHomePath, useCurrentUser, useRegisterMutation } from '@/api/auth'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

const registerSchema = z
  .object({
    full_name: z.string().trim().min(1, 'Họ và tên không được để trống.'),
    username: z.string().trim().min(3, 'Tên đăng nhập phải có ít nhất 3 ký tự.'),
    email: z.string().trim().email('Địa chỉ email không hợp lệ.'),
    password: z.string().min(8, 'Mật khẩu phải có ít nhất 8 ký tự.'),
    confirm_password: z.string().min(6, 'Vui lòng nhập lại mật khẩu xác nhận.'),
  })
  .refine((data) => data.password === data.confirm_password, {
    path: ['confirm_password'],
    message: 'Mật khẩu xác nhận không khớp.',
  })

type RegisterFormValues = z.infer<typeof registerSchema>

export function RegisterPage() {
  const navigate = useNavigate()
  const { data: currentUser, isLoading: isCheckingSession } = useCurrentUser()
  const registerMutation = useRegisterMutation()
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      full_name: '',
      username: '',
      email: '',
      password: '',
      confirm_password: '',
    },
  })

  if (!isCheckingSession && currentUser) {
    return <Navigate to={getRoleHomePath(currentUser.role)} replace />
  }

  const onSubmit = async (values: RegisterFormValues) => {
    setServerError(null)
    try {
      const res = await registerMutation.mutateAsync(values)
      toast.success(res.message)
      navigate(getRoleHomePath(res.user.role), { replace: true })
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'Đăng ký thất bại. Vui lòng thử lại.'
      setServerError(msg)
    }
  }

  return (
    <main className="grid min-h-dvh lg:grid-cols-12">
      <section className="hidden flex-col justify-between bg-gradient-to-br from-hero-navy via-navy-banner to-navy-card p-10 text-white lg:col-span-6 lg:flex xl:p-14">
        <div className="flex items-center gap-3">
          <span className="grid size-10 place-items-center rounded-xl bg-white/15 text-white">
            <IconCode size={22} stroke={2.3} aria-hidden="true" />
          </span>
          <span className="text-xl font-extrabold tracking-tight">SmartLearn</span>
        </div>

        <div className="max-w-lg space-y-6">
          <h1 className="text-3xl font-extrabold leading-tight tracking-tight xl:text-4xl">
            Bắt đầu hành trình học lập trình của riêng bạn
          </h1>
          <p className="text-base leading-relaxed text-slate-200">
            Làm bài kiểm tra đầu vào để bỏ qua phần đã vững và tập trung ngay vào các kỹ năng bạn cần rèn luyện.
          </p>
          <ul className="space-y-3.5 text-sm text-slate-100">
            <li className="flex items-start gap-3">
              <span className="mt-0.5 grid size-5 shrink-0 place-items-center rounded-full bg-emerald-400/20 text-emerald-300">
                <IconCheck size={14} aria-hidden="true" />
              </span>
              <span>Khóa học Python từ cơ bản đến hướng đối tượng</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="mt-0.5 grid size-5 shrink-0 place-items-center rounded-full bg-emerald-400/20 text-emerald-300">
                <IconCheck size={14} aria-hidden="true" />
              </span>
              <span>Chấm bài viết code tự động ngay trên trình duyệt</span>
            </li>
          </ul>
        </div>

        <p className="text-sm text-slate-300">SmartLearn • Nền tảng học lập trình cá nhân hóa</p>
      </section>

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
            <h2 className="text-2xl font-extrabold tracking-tight text-foreground">
              Tạo tài khoản mới
            </h2>
            <p className="mt-1.5 text-sm text-muted">
              Điền thông tin bên dưới để bắt đầu học ngay.
            </p>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
            {serverError ? <Alert tone="danger">{serverError}</Alert> : null}

            <div className="space-y-1.5">
              <Label htmlFor="reg-fullname">Họ và tên</Label>
              <Input
                id="reg-fullname"
                autoComplete="name"
                placeholder="Nguyễn Văn A"
                className="h-11 text-sm"
                aria-invalid={Boolean(errors.full_name)}
                {...register('full_name')}
              />
              {errors.full_name ? (
                <p role="alert" className="text-sm font-medium text-danger-fg">
                  {errors.full_name.message}
                </p>
              ) : null}
            </div>

            <div className="grid gap-3.5 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="reg-username">Tên đăng nhập</Label>
                <Input
                  id="reg-username"
                  autoComplete="username"
                  placeholder="nguyenvana"
                  className="h-11 text-sm"
                  aria-invalid={Boolean(errors.username)}
                  {...register('username')}
                />
                {errors.username ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {errors.username.message}
                  </p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="reg-email">Email</Label>
                <Input
                  id="reg-email"
                  type="email"
                  autoComplete="email"
                  placeholder="sv@edu.vn"
                  className="h-11 text-sm"
                  aria-invalid={Boolean(errors.email)}
                  {...register('email')}
                />
                {errors.email ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {errors.email.message}
                  </p>
                ) : null}
              </div>
            </div>

            <div className="grid gap-3.5 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="reg-password">Mật khẩu</Label>
                <Input
                  id="reg-password"
                  type="password"
                  autoComplete="new-password"
                  placeholder="Tối thiểu 8 ký tự"
                  className="h-11 text-sm"
                  aria-invalid={Boolean(errors.password)}
                  {...register('password')}
                />
                {errors.password ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {errors.password.message}
                  </p>
                ) : null}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="reg-confirm">Nhập lại mật khẩu</Label>
                <Input
                  id="reg-confirm"
                  type="password"
                  autoComplete="new-password"
                  placeholder="Nhập lại mật khẩu"
                  className="h-11 text-sm"
                  aria-invalid={Boolean(errors.confirm_password)}
                  {...register('confirm_password')}
                />
                {errors.confirm_password ? (
                  <p role="alert" className="text-sm font-medium text-danger-fg">
                    {errors.confirm_password.message}
                  </p>
                ) : null}
              </div>
            </div>

            <Button
              type="submit"
              size="lg"
              className="w-full"
              isLoading={registerMutation.isPending}
            >
              <IconUserPlus size={18} aria-hidden="true" />
              <span>Tạo tài khoản miễn phí</span>
            </Button>

            <p className="text-center text-xs leading-relaxed text-muted">
              Bằng việc đăng ký, bạn đồng ý với{' '}
              <Link to="/app/terms" className="font-medium text-primary hover:underline">
                Điều khoản sử dụng
              </Link>{' '}
              và{' '}
              <Link to="/app/privacy" className="font-medium text-primary hover:underline">
                Chính sách bảo mật
              </Link>{' '}
              của SmartLearn.
            </p>
          </form>

          <p className="text-center text-sm text-muted">
            Đã có tài khoản?{' '}
            <Link
              to="/app/login"
              className="font-semibold text-primary underline-offset-4 hover:underline"
            >
              Đăng nhập
            </Link>
          </p>
        </div>
      </section>
    </main>
  )
}
