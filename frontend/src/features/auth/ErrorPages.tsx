import { IconArrowLeft, IconCompass, IconLock } from '@tabler/icons-react'
import { Link } from 'react-router'

import { getRoleHomePath, useCurrentUser } from '@/api/auth'
import { buttonVariants } from '@/components/ui/button-variants'
import { Card, CardContent } from '@/components/ui/card'

export function ForbiddenPage() {
  const { data: user } = useCurrentUser()
  const homePath = user ? getRoleHomePath(user.role) : '/app/login'

  return (
    <div className="grid min-h-[70dvh] place-items-center px-4 py-12">
      <Card className="w-full max-w-md">
        <CardContent className="flex flex-col items-center p-8 text-center">
          <span className="grid size-12 place-items-center rounded-full bg-danger-soft text-danger-fg">
            <IconLock size={24} aria-hidden="true" />
          </span>
          <p className="mt-4 font-mono text-xs font-semibold text-danger-fg">HTTP 403</p>
          <h1 className="mt-1 text-lg font-semibold text-foreground">
            Bạn không có quyền truy cập trang này
          </h1>
          <p className="mt-2 text-sm text-muted">
            Tài khoản hiện tại không thuộc nhóm vai trò được cấp phép cho chức năng này.
          </p>
          <Link to={homePath} className={buttonVariants({ variant: 'primary', className: 'mt-6' })}>
            <IconArrowLeft size={17} aria-hidden="true" />
            <span>Quay về trang chính</span>
          </Link>
        </CardContent>
      </Card>
    </div>
  )
}

export function NotFoundPage() {
  const { data: user } = useCurrentUser()
  const homePath = user ? getRoleHomePath(user.role) : '/app/login'

  return (
    <div className="grid min-h-dvh place-items-center bg-background px-4 py-12">
      <Card className="w-full max-w-md">
        <CardContent className="flex flex-col items-center p-8 text-center">
          <span className="grid size-12 place-items-center rounded-full bg-primary-soft text-primary-soft-fg">
            <IconCompass size={24} aria-hidden="true" />
          </span>
          <p className="mt-4 font-mono text-xs font-semibold text-primary-soft-fg">HTTP 404</p>
          <h1 className="mt-1 text-lg font-semibold text-foreground">
            Không tìm thấy trang yêu cầu
          </h1>
          <p className="mt-2 text-sm text-muted">
            Đường dẫn có thể đã thay đổi hoặc không tồn tại trong hệ thống SmartLearn.
          </p>
          <Link to={homePath} className={buttonVariants({ variant: 'primary', className: 'mt-6' })}>
            <IconArrowLeft size={17} aria-hidden="true" />
            <span>Về bảng điều khiển</span>
          </Link>
        </CardContent>
      </Card>
    </div>
  )
}
