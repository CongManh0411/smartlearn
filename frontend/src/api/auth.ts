import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { ApiError, apiFetch } from '@/api/client'

export type UserRole = 'admin' | 'instructor' | 'student'

export interface AuthUser {
  id: number
  username: string
  email: string
  full_name: string
  role: UserRole
  is_active: boolean
  created_at: string
}

export interface AuthResponse {
  user: AuthUser
  message: string
}

export interface LoginPayload {
  username: string
  password: string
}

export interface RegisterPayload {
  username: string
  email: string
  full_name: string
  password: string
  confirm_password: string
}

export interface UpdateProfilePayload {
  full_name: string
  email: string
}

export interface ChangePasswordPayload {
  current_password: string
  new_password: string
  confirm_password: string
}

export interface ResetPasswordPayload {
  token: string
  new_password: string
  confirm_password: string
}

export interface DemoAccountItem {
  label: string
  username: string
  password: string
}

export const ROLE_LABELS: Record<UserRole, string> = {
  admin: 'Quản trị viên',
  instructor: 'Giảng viên',
  student: 'Học viên',
}

export function getRoleHomePath(role: UserRole): string {
  if (role === 'admin') return '/app/admin'
  if (role === 'instructor') return '/app/instructor'
  return '/app/student'
}

export const authKeys = {
  me: ['auth', 'me'] as const,
  config: ['auth', 'config'] as const,
  demoAccounts: ['auth', 'demo-accounts'] as const,
}

export interface AuthConfig {
  show_demo_accounts: boolean
}

export function useAuthConfig() {
  return useQuery({
    queryKey: authKeys.config,
    queryFn: () => apiFetch<AuthConfig>('/api/v1/auth/config'),
    staleTime: 300_000,
    retry: false,
  })
}

export function useDemoAccounts(enabled: boolean) {
  return useQuery({
    queryKey: authKeys.demoAccounts,
    queryFn: () => apiFetch<{ accounts: DemoAccountItem[] }>('/api/v1/auth/demo-accounts'),
    enabled,
    staleTime: 300_000,
    retry: false,
  })
}

export async function fetchCurrentUser(): Promise<AuthUser | null> {
  try {
    return await apiFetch<AuthUser>('/api/v1/auth/me')
  } catch (err) {
    if (err instanceof ApiError && err.status === 401) {
      return null
    }
    throw err
  }
}

export function useCurrentUser() {
  return useQuery({
    queryKey: authKeys.me,
    queryFn: fetchCurrentUser,
    staleTime: 60_000,
    retry: false,
  })
}

export function useLoginMutation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: LoginPayload) =>
      apiFetch<AuthResponse>('/api/v1/auth/login', {
        method: 'POST',
        body: payload,
      }),
    onSuccess: (data) => {
      qc.setQueryData(authKeys.me, data.user)
    },
  })
}

export function useRegisterMutation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: RegisterPayload) =>
      apiFetch<AuthResponse>('/api/v1/auth/register', {
        method: 'POST',
        body: payload,
      }),
    onSuccess: (data) => {
      qc.setQueryData(authKeys.me, data.user)
    },
  })
}

export function useUpdateProfileMutation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: UpdateProfilePayload) =>
      apiFetch<AuthResponse>('/api/v1/auth/profile', {
        method: 'PUT',
        body: payload,
      }),
    onSuccess: (data) => {
      qc.setQueryData(authKeys.me, data.user)
    },
  })
}

export function useChangePasswordMutation() {
  return useMutation({
    mutationFn: (payload: ChangePasswordPayload) =>
      apiFetch<{ message: string }>('/api/v1/auth/change-password', {
        method: 'POST',
        body: payload,
      }),
  })
}

export function useForgotPasswordMutation() {
  return useMutation({
    mutationFn: (email: string) =>
      apiFetch<{ message: string }>('/api/v1/auth/forgot-password', {
        method: 'POST',
        body: { email },
      }),
  })
}

export function useResetPasswordMutation() {
  return useMutation({
    mutationFn: (payload: ResetPasswordPayload) =>
      apiFetch<{ message: string }>('/api/v1/auth/reset-password', {
        method: 'POST',
        body: payload,
      }),
  })
}

export function useLogoutMutation() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () =>
      apiFetch<{ message: string }>('/api/v1/auth/logout', {
        method: 'POST',
      }),
    onSuccess: () => {
      qc.setQueryData(authKeys.me, null)
      qc.removeQueries({
        predicate: (query) => query.queryKey[0] !== 'auth',
      })
    },
  })
}
