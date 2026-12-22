import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import type { AuthUser, UserRole } from '@/api/auth'
import { apiFetch } from '@/api/client'

export interface SystemSettingItem {
  setting_key: string
  setting_value: string
  description: string
  updated_at: string | null
}

export interface AdminCourseRow {
  id: number
  code: string
  title: string
  is_published: boolean
  instructor_id: number
  instructor_name: string
  topic_count: number
  lesson_count: number
}

export interface AdminPaginationMeta {
  page: number
  page_size: number
  total: number
  total_pages: number
}

export interface AdminDashboardData {
  current_admin_id: number
  role_counts: {
    total: number
    admin: number
    instructor: number
    student: number
    active: number
  }
  users: AuthUser[]
  pagination: AdminPaginationMeta
  settings: SystemSettingItem[]
  courses: AdminCourseRow[]
}

export interface AdminDashboardParams {
  page?: number
  page_size?: number
  role?: string
  q?: string
}

export function useAdminDashboard(params: AdminDashboardParams = {}) {
  const page = params.page ?? 1
  const pageSize = params.page_size ?? 25
  const role = params.role && params.role !== 'all' ? params.role : undefined
  const q = params.q?.trim() || undefined

  const search = new URLSearchParams()
  search.set('page', String(page))
  search.set('page_size', String(pageSize))
  if (role) search.set('role', role)
  if (q) search.set('q', q)

  return useQuery({
    queryKey: ['admin', 'dashboard', { page, pageSize, role: role ?? 'all', q: q ?? '' }],
    queryFn: () => apiFetch<AdminDashboardData>(`/api/v1/admin/dashboard?${search.toString()}`),
    placeholderData: (prev) => prev,
  })
}

export function useAdminMutations() {
  const qc = useQueryClient()
  const invalidateAdmin = () => {
    void qc.invalidateQueries({ queryKey: ['admin'] })
    void qc.invalidateQueries({ queryKey: ['instructor'] })
  }

  const createUser = useMutation({
    mutationFn: (body: {
      username: string
      email: string
      full_name: string
      password: string
      role: UserRole
    }) =>
      apiFetch<{ message: string; user: AuthUser }>('/api/v1/admin/users', {
        method: 'POST',
        body,
      }),
    onSuccess: invalidateAdmin,
  })

  const toggleActive = useMutation({
    mutationFn: (userId: number) =>
      apiFetch<{ message: string; user_id: number; is_active: boolean }>(
        `/api/v1/admin/users/${userId}/toggle-active`,
        { method: 'POST' },
      ),
    onSuccess: invalidateAdmin,
  })

  const changeRole = useMutation({
    mutationFn: ({ userId, role }: { userId: number; role: UserRole }) =>
      apiFetch<{ message: string; user_id: number; role: UserRole }>(
        `/api/v1/admin/users/${userId}/role`,
        { method: 'PUT', body: { role } },
      ),
    onSuccess: invalidateAdmin,
  })

  const updateSettings = useMutation({
    mutationFn: (settings: Record<string, string>) =>
      apiFetch<{ message: string; updated_count: number }>('/api/v1/admin/settings', {
        method: 'PUT',
        body: { settings },
      }),
    onSuccess: invalidateAdmin,
  })

  return {
    createUser,
    toggleActive,
    changeRole,
    updateSettings,
  }
}
