import { zodResolver } from '@hookform/resolvers/zod'
import { IconArrowLeft, IconCode, IconKey } from '@tabler/icons-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link, useNavigate, useSearchParams } from 'react-router'
import { toast } from 'sonner'
import { z } from 'zod'

import { useResetPasswordMutation } from '@/api/auth'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

const resetSchema = z
  .object({
    new_password: z.string().min(8, 'Mật khẩu mới phải có ít nhất 8 ký tự.'),
    confirm_password: z.string().min(1, 'Vui lòng nhập lại mật khẩu mới.'),
  })
  .refine((data) => data.new_password === data.confirm_password, {
    path: ['confirm_password'],
    message: 'Mật khẩu xác nhận không khớp.',
  })

type ResetValues = z.infer<typeof resetSchema>

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token') ?? ''
  const navigate = useNavigate()
  const mutation = useResetPasswordMutation()
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ResetValues>({
    resolver: zodResolver(resetSchema),
    defaultValues: { new_password: '', confirm_password: '' },
  })

  const onSubmit = async (values: ResetValues) => {
    setServerError(null)
    if (!token.trim()) {
      setServerError('Liên kết đặt lại mật khẩu thiếu mã xác thực. Vui lòng yêu cầu lại.')
      return
    }
    try {
      const res = await mutation.mutateAsync({
        token,
        new_password: values.new_password,
        confirm_password: values.confirm_password,
      })
      toast.success(res.message)
      navigate('/app/login', { replace: true })
    } catch (err) {
      setServerError(
        err instanceof ApiError ? err.message : 'Không thể đặt lại mật khẩu. Vui lòng thử lại.',
      )
    }
  }

  return (
    <main className="grid min-h-dvh place-items-center bg-background px-6 py-10">
      <div className="w-full max-w-md space-y-6 rounded-2xl border border-border bg-surface p-7 shadow-xs">
        <div className="flex items-center gap-2.5">
          <span className="grid size-9 place-items-center rounded-xl bg-primary text-primary-foreground">
            <IconCode size={20} aria-hidden="true" />
          </span>
          <span className="text-lg font-extrabold text-foreground">
            Smart<span className="text-primary">Learn</span>
          </span>
        </div>

        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
            Đặt lại mật khẩu
          </h1>
          <p className="mt-1.5 text-sm text-muted">
            Tạo mật khẩu mới có ít nhất 8 ký tự cho tài khoản SmartLearn của bạn.
          </p>
        </div>

        {!token.trim() ? (
          <Alert tone="warning">
            Liên kết không hợp lệ hoặc thiếu mã xác thực. Hãy quay lại trang{' '}
            <Link to="/app/forgot-password" className="font-semibold underline">
              Quên mật khẩu
            </Link>{' '}
            để nhận liên kết mới.
          </Alert>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
            {serverError ? <Alert tone="danger">{serverError}</Alert> : null}

            <div className="space-y-1.5">
              <Label htmlFor="reset-new-pw">Mật khẩu mới</Label>
              <Input
                id="reset-new-pw"
                type="password"
                autoComplete="new-password"
                placeholder="Tối thiểu 8 ký tự"
                className="h-11 text-sm"
                aria-invalid={Boolean(errors.new_password)}
                {...register('new_password')}
              />
              {errors.new_password ? (
                <p role="alert" className="text-sm font-medium text-danger-fg">
                  {errors.new_password.message}
                </p>
              ) : null}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="reset-confirm-pw">Nhập lại mật khẩu mới</Label>
              <Input
                id="reset-confirm-pw"
                type="password"
                autoComplete="new-password"
                placeholder="Nhập lại mật khẩu mới"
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

            <Button type="submit" size="lg" className="w-full" isLoading={mutation.isPending}>
              <IconKey size={18} aria-hidden="true" />
              <span>Cập nhật mật khẩu mới</span>
            </Button>
          </form>
        )}

        <div className="text-center text-sm">
          <Link
            to="/app/login"
            className="inline-flex items-center gap-1.5 font-semibold text-primary underline-offset-4 hover:underline"
          >
            <IconArrowLeft size={16} aria-hidden="true" />
            <span>Quay lại đăng nhập</span>
          </Link>
        </div>
      </div>
    </main>
  )
}
