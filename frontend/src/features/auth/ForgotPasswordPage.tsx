import { zodResolver } from '@hookform/resolvers/zod'
import { IconArrowLeft, IconCode, IconMailForward } from '@tabler/icons-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link } from 'react-router'
import { z } from 'zod'

import { useForgotPasswordMutation } from '@/api/auth'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

const forgotSchema = z.object({
  email: z.string().trim().email('Vui lòng nhập địa chỉ email hợp lệ.'),
})

type ForgotValues = z.infer<typeof forgotSchema>

export function ForgotPasswordPage() {
  const mutation = useForgotPasswordMutation()
  const [serverError, setServerError] = useState<string | null>(null)
  const [successMsg, setSuccessMsg] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotValues>({
    resolver: zodResolver(forgotSchema),
    defaultValues: { email: '' },
  })

  const onSubmit = async (values: ForgotValues) => {
    setServerError(null)
    setSuccessMsg(null)
    try {
      const res = await mutation.mutateAsync(values.email)
      setSuccessMsg(res.message)
    } catch (err) {
      setServerError(
        err instanceof ApiError ? err.message : 'Không thể gửi yêu cầu. Vui lòng thử lại.',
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
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">Quên mật khẩu</h1>
          <p className="mt-1.5 text-sm text-muted">
            Nhập email bạn đã dùng khi đăng ký tài khoản để nhận liên kết đặt lại mật khẩu.
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
          {serverError ? <Alert tone="danger">{serverError}</Alert> : null}
          {successMsg ? <Alert tone="success">{successMsg}</Alert> : null}

          <div className="space-y-1.5">
            <Label htmlFor="forgot-email">Địa chỉ Email</Label>
            <Input
              id="forgot-email"
              type="email"
              autoComplete="email"
              placeholder="ban@example.com"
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

          <Button type="submit" size="lg" className="w-full" isLoading={mutation.isPending}>
            <IconMailForward size={18} aria-hidden="true" />
            <span>Gửi liên kết đặt lại mật khẩu</span>
          </Button>
        </form>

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
