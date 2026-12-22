import {
  IconBook2,
  IconCards,
  IconCode,
  IconFileImport,
  IconLogout,
  IconMenu2,
  IconNotebook,
  IconSchool,
  IconSettings,
  IconShieldCheck,
  IconUser,
  IconX,
} from '@tabler/icons-react'
import { Dialog as RadixDialog } from 'radix-ui'
import { type ReactNode, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router'
import { toast } from 'sonner'

import { type AuthUser, getRoleHomePath, ROLE_LABELS, useLogoutMutation, type UserRole } from '@/api/auth'
import { BackButton } from '@/components/ui/back-button'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'

interface TopNavItem {
  to: string
  label: string
  icon: ReactNode
  end?: boolean
}

function getNavItems(role: UserRole): TopNavItem[] {
  if (role === 'student') {
    return [
      {
        to: '/app/student',
        label: 'Trang học',
        icon: <IconBook2 size={18} aria-hidden="true" />,
        end: true,
      },
      {
        to: '/app/student/leitner-review',
        label: 'Ôn tập định kỳ',
        icon: <IconCards size={18} aria-hidden="true" />,
      },
      {
        to: '/app/student/error-notebook',
        label: 'Sổ tay lỗi sai',
        icon: <IconNotebook size={18} aria-hidden="true" />,
      },
    ]
  }

  if (role === 'instructor') {
    return [
      {
        to: '/app/instructor',
        label: 'Khóa học của tôi',
        icon: <IconBook2 size={18} aria-hidden="true" />,
        end: true,
      },
      {
        to: '/app/instructor/import-json',
        label: 'Nhập học liệu',
        icon: <IconFileImport size={18} aria-hidden="true" />,
      },
    ]
  }

  return [
    {
      to: '/app/admin',
      label: 'Quản trị',
      icon: <IconSettings size={18} aria-hidden="true" />,
      end: true,
    },
    {
      to: '/app/instructor',
      label: 'Giảng viên',
      icon: <IconCode size={18} aria-hidden="true" />,
      end: true,
    },
    {
      to: '/app/student',
      label: 'Góc học viên',
      icon: <IconBook2 size={18} aria-hidden="true" />,
      end: true,
    },
  ]
}

function getRoleIcon(role: UserRole) {
  if (role === 'admin') return <IconShieldCheck size={14} aria-hidden="true" />
  if (role === 'instructor') return <IconSchool size={14} aria-hidden="true" />
  return <IconUser size={14} aria-hidden="true" />
}

export interface DashboardLayoutProps {
  user: AuthUser
}

export function DashboardLayout({ user }: DashboardLayoutProps) {
  const [mobileOpen, setMobileOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const logoutMutation = useLogoutMutation()

  const navItems = getNavItems(user.role)

  const isCodingIde =
    location.pathname.includes('/coding/') || /^\/app\/coding\/\d+/.test(location.pathname)
  const isFullBleedPage = isCodingIde || location.pathname === '/app/student'
  const isTopLevelHome =
    location.pathname === '/app/student' ||
    location.pathname === '/app/instructor' ||
    location.pathname === '/app/admin'
  const roleHome = getRoleHomePath(user.role)

  const handleLogout = async () => {
    try {
      const res = await logoutMutation.mutateAsync()
      toast.success(res.message)
      navigate('/app/login', { replace: true })
    } catch {
      toast.error('Không thể đăng xuất, vui lòng thử lại.')
    }
  }

  const initials = user.full_name
    .trim()
    .split(/\s+/)
    .slice(-2)
    .map((w) => w[0]?.toUpperCase() ?? '')
    .join('')

  return (
    <div className="flex min-h-dvh flex-col bg-background text-foreground">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-md focus:bg-primary focus:px-3.5 focus:py-2 focus:text-sm focus:font-semibold focus:text-white"
      >
        Chuyển đến nội dung chính
      </a>

      <header className="sticky top-0 z-30 h-16 border-b border-border bg-surface">
        <div className="mx-auto flex h-full max-w-7xl items-center justify-between gap-4 px-4 lg:px-6">
          <div className="flex h-full items-center gap-6">
            <div className="flex items-center gap-2.5">
              <Button
                variant="ghost"
                size="icon"
                aria-label="Mở menu điều hướng"
                onClick={() => setMobileOpen(true)}
                className="md:hidden"
              >
                <IconMenu2 size={20} aria-hidden="true" />
              </Button>

              <Link
                to="/app"
                className="flex items-center gap-2.5 text-foreground transition-opacity hover:opacity-90"
              >
                <span className="grid size-9 place-items-center rounded-xl bg-primary text-primary-foreground shadow-2xs">
                  <IconCode size={20} stroke={2.3} aria-hidden="true" />
                </span>
                <span className="text-lg font-extrabold tracking-tight text-foreground">
                  Smart<span className="text-primary">Learn</span>
                </span>
              </Link>

              {!isTopLevelHome ? (
                <BackButton
                  fallbackTo={roleHome}
                  label="Quay lại"
                  className="ml-1 h-8 px-2.5 text-xs sm:h-9 sm:px-3 sm:text-sm"
                />
              ) : null}
            </div>

            <nav aria-label="Điều hướng chính" className="hidden h-full items-stretch md:flex">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    cn(
                      'relative inline-flex items-center gap-2 px-3.5 text-sm font-semibold transition-colors',
                      isActive
                        ? 'text-primary after:absolute after:inset-x-3 after:bottom-0 after:h-[3px] after:rounded-t-full after:bg-primary'
                        : 'text-muted hover:text-foreground',
                    )
                  }
                >
                  {item.icon}
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </nav>
          </div>

          <div className="flex items-center gap-2.5">
            <span
              title={`Vai trò: ${ROLE_LABELS[user.role]}`}
              className="hidden items-center gap-1.5 rounded-full border border-primary-soft-border bg-primary-soft px-3 py-1 text-xs font-semibold text-primary-soft-fg sm:inline-flex"
            >
              {getRoleIcon(user.role)}
              <span>{ROLE_LABELS[user.role]}</span>
            </span>

            <Link
              to="/app/account"
              title="Cài đặt tài khoản & Đổi mật khẩu"
              className="flex items-center gap-2 rounded-full border border-border bg-subtle/60 py-1 pr-3 pl-1 transition-colors hover:border-primary/40 hover:bg-subtle"
            >
              <span
                aria-hidden="true"
                className="grid size-7 place-items-center rounded-full bg-primary text-xs font-bold text-primary-foreground"
              >
                {initials || 'SL'}
              </span>
              <span className="hidden max-w-40 truncate text-sm font-medium text-foreground lg:inline">
                {user.full_name}
              </span>
            </Link>

            <Button
              variant="outline"
              size="sm"
              aria-label="Đăng xuất"
              isLoading={logoutMutation.isPending}
              onClick={handleLogout}
            >
              <IconLogout size={16} aria-hidden="true" />
              <span className="hidden sm:inline">Đăng xuất</span>
            </Button>
          </div>
        </div>
      </header>

      {/* Menu di động */}
      <RadixDialog.Root open={mobileOpen} onOpenChange={setMobileOpen}>
        <RadixDialog.Portal>
          <RadixDialog.Overlay className="fixed inset-0 z-40 bg-slate-950/50 md:hidden" />
          <RadixDialog.Content
            aria-describedby={undefined}
            className="fixed inset-y-0 left-0 z-50 flex w-72 flex-col bg-surface p-5 shadow-xl md:hidden"
          >
            <div className="flex items-center justify-between border-b border-border pb-4">
              <RadixDialog.Title className="flex items-center gap-2 text-lg font-extrabold text-foreground">
                <span className="grid size-8 place-items-center rounded-lg bg-primary text-primary-foreground">
                  <IconCode size={18} aria-hidden="true" />
                </span>
                <span>
                  Smart<span className="text-primary">Learn</span>
                </span>
              </RadixDialog.Title>
              <button
                type="button"
                aria-label="Đóng menu"
                onClick={() => setMobileOpen(false)}
                className="inline-flex size-9 cursor-pointer items-center justify-center rounded-lg text-muted hover:bg-subtle"
              >
                <IconX size={18} aria-hidden="true" />
              </button>
            </div>

            <nav aria-label="Menu di động" className="mt-4 flex-1 space-y-1.5">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-semibold',
                      isActive
                        ? 'bg-primary-soft text-primary'
                        : 'text-foreground hover:bg-subtle',
                    )
                  }
                >
                  {item.icon}
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </nav>

            <div className="space-y-3 border-t border-border pt-4">
              <div className="flex items-center justify-between gap-2 text-sm text-muted">
                <div>
                  <p className="font-semibold text-foreground">{user.full_name}</p>
                  <p className="text-xs">{ROLE_LABELS[user.role]}</p>
                </div>
                <Link
                  to="/app/account"
                  onClick={() => setMobileOpen(false)}
                  className="text-xs font-semibold text-primary hover:underline"
                >
                  Tài khoản
                </Link>
              </div>
              <Button
                variant="outline"
                className="w-full"
                isLoading={logoutMutation.isPending}
                onClick={() => {
                  setMobileOpen(false)
                  void handleLogout()
                }}
              >
                <IconLogout size={16} aria-hidden="true" />
                <span>Đăng xuất</span>
              </Button>
            </div>
          </RadixDialog.Content>
        </RadixDialog.Portal>
      </RadixDialog.Root>

      <main
        id="main-content"
        tabIndex={-1}
        className={cn(
          'flex-1 outline-none',
          isFullBleedPage ? 'p-0' : 'mx-auto w-full max-w-7xl px-4 py-6 lg:px-6',
        )}
      >
        <Outlet />
      </main>

      {!isCodingIde ? (
        <footer className="border-t border-border bg-surface py-4 text-xs text-muted">
          <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 lg:px-6">
            <span>SmartLearn · Nền tảng học lập trình Python &amp; AI miễn phí</span>
            <div className="flex items-center gap-4">
              <Link to="/app/account" className="hover:text-foreground hover:underline">
                Tài khoản
              </Link>
              <Link to="/app/terms" className="hover:text-foreground hover:underline">
                Điều khoản sử dụng
              </Link>
              <Link to="/app/privacy" className="hover:text-foreground hover:underline">
                Chính sách bảo mật
              </Link>
            </div>
          </div>
        </footer>
      ) : null}
    </div>
  )
}
