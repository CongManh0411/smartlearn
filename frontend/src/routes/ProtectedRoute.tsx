import type { ReactNode } from 'react'
import { Navigate, Outlet, useLocation } from 'react-router'

import { getRoleHomePath, useCurrentUser, type UserRole } from '@/api/auth'
import { DashboardLayout } from '@/components/layout/DashboardLayout'
import { Skeleton } from '@/components/ui/skeleton'
import { ForbiddenPage } from '@/features/auth/ErrorPages'

function LoadingShell() {
  return (
    <div
      role="status"
      aria-label="Đang kiểm tra phiên đăng nhập"
      className="min-h-dvh bg-background p-6"
    >
      <div className="mx-auto max-w-5xl space-y-4">
        <Skeleton className="h-12 w-full" />
        <div className="grid gap-4 sm:grid-cols-3">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
        <Skeleton className="h-64 w-full" />
      </div>
    </div>
  )
}

export function RoleIndexRedirect() {
  const { data: user, isLoading } = useCurrentUser()
  if (isLoading) return <LoadingShell />
  if (!user) return <Navigate to="/app/login" replace />
  return <Navigate to={getRoleHomePath(user.role)} replace />
}

export function AuthenticatedShell() {
  const location = useLocation()
  const { data: user, isLoading } = useCurrentUser()

  if (isLoading) return <LoadingShell />
  if (!user) {
    return <Navigate to="/app/login" state={{ from: location }} replace />
  }

  return <DashboardLayout user={user} />
}

export interface RequireRolesProps {
  allowedRoles: UserRole[]
  children?: ReactNode
}

export function RequireRoles({ allowedRoles, children }: RequireRolesProps) {
  const { data: user, isLoading } = useCurrentUser()
  if (isLoading) return <LoadingShell />
  if (!user) return <Navigate to="/app/login" replace />
  if (!allowedRoles.includes(user.role)) {
    return <ForbiddenPage />
  }
  return children ? <>{children}</> : <Outlet />
}
