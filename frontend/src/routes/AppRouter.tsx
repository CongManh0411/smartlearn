import { lazy, Suspense } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router'

import { Skeleton } from '@/components/ui/skeleton'
import { ForbiddenPage, NotFoundPage } from '@/features/auth/ErrorPages'
import { ForgotPasswordPage } from '@/features/auth/ForgotPasswordPage'
import { LoginPage } from '@/features/auth/LoginPage'
import { RegisterPage } from '@/features/auth/RegisterPage'
import { ResetPasswordPage } from '@/features/auth/ResetPasswordPage'
import { PrivacyPage, TermsPage } from '@/features/legal/LegalPages'
import { AuthenticatedShell, RequireRoles, RoleIndexRedirect } from '@/routes/ProtectedRoute'

const AccountSettingsPage = lazy(() =>
  import('@/features/auth/AccountSettingsPage').then((m) => ({
    default: m.AccountSettingsPage,
  })),
)

const StudentDashboardPage = lazy(() =>
  import('@/features/student/StudentDashboardPage').then((m) => ({
    default: m.StudentDashboardPage,
  })),
)
const CourseRoadmapPage = lazy(() =>
  import('@/features/learning/CourseRoadmapPage').then((m) => ({
    default: m.CourseRoadmapPage,
  })),
)
const LessonReaderPage = lazy(() =>
  import('@/features/learning/LessonReaderPage').then((m) => ({
    default: m.LessonReaderPage,
  })),
)
const AssessmentSessionPage = lazy(() =>
  import('@/features/assessment/AssessmentSessionPage').then((m) => ({
    default: m.AssessmentSessionPage,
  })),
)
const ErrorNotebookPage = lazy(() =>
  import('@/features/assessment/ErrorNotebookPage').then((m) => ({
    default: m.ErrorNotebookPage,
  })),
)
const LeitnerReviewPage = lazy(() =>
  import('@/features/assessment/LeitnerReviewPage').then((m) => ({
    default: m.LeitnerReviewPage,
  })),
)
const CodingLabPage = lazy(() =>
  import('@/features/assessment/CodingLabPage').then((m) => ({
    default: m.CodingLabPage,
  })),
)
const TopicCodingRedirectPage = lazy(() =>
  import('@/features/assessment/CodingLabPage').then((m) => ({
    default: m.TopicCodingRedirectPage,
  })),
)
const InstructorDashboardPage = lazy(() =>
  import('@/features/instructor/InstructorDashboardPage').then((m) => ({
    default: m.InstructorDashboardPage,
  })),
)
const InstructorCourseDetailPage = lazy(() =>
  import('@/features/instructor/InstructorCourseDetailPage').then((m) => ({
    default: m.InstructorCourseDetailPage,
  })),
)
const InstructorTopicDetailPage = lazy(() =>
  import('@/features/instructor/InstructorTopicDetailPage').then((m) => ({
    default: m.InstructorTopicDetailPage,
  })),
)
const InstructorAnalyticsPage = lazy(() =>
  import('@/features/instructor/InstructorAnalyticsPage').then((m) => ({
    default: m.InstructorAnalyticsPage,
  })),
)
const InstructorImportJsonPage = lazy(() =>
  import('@/features/instructor/InstructorImportJsonPage').then((m) => ({
    default: m.InstructorImportJsonPage,
  })),
)
const AdminDashboardPage = lazy(() =>
  import('@/features/admin/AdminDashboardPage').then((m) => ({
    default: m.AdminDashboardPage,
  })),
)

function PageFallback() {
  return (
    <div role="status" aria-label="Đang tải trang" className="space-y-4">
      <Skeleton className="h-28 w-full" />
      <Skeleton className="h-72 w-full" />
    </div>
  )
}

export function AppRouter() {
  return (
    <BrowserRouter>
      <Suspense fallback={<PageFallback />}>
        <Routes>
          <Route path="/" element={<Navigate to="/app" replace />} />
          <Route path="/login" element={<Navigate to="/app/login" replace />} />
          <Route path="/register" element={<Navigate to="/app/register" replace />} />

          <Route path="/app/login" element={<LoginPage />} />
          <Route path="/app/register" element={<RegisterPage />} />
          <Route path="/app/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/app/reset-password" element={<ResetPasswordPage />} />
          <Route path="/app/terms" element={<TermsPage />} />
          <Route path="/app/privacy" element={<PrivacyPage />} />
          <Route path="/app" element={<RoleIndexRedirect />} />

          <Route element={<AuthenticatedShell />}>
            <Route path="/app/forbidden" element={<ForbiddenPage />} />
            <Route path="/app/account" element={<AccountSettingsPage />} />

            {/* Học tập, Đánh giá & Coding Lab */}
            <Route path="/app/courses/:courseId" element={<CourseRoadmapPage />} />
            <Route
              path="/app/courses/:courseId/lessons/:lessonId"
              element={<LessonReaderPage />}
            />
            <Route
              path="/app/courses/:courseId/diagnostic"
              element={<AssessmentSessionPage mode="diagnostic" />}
            />
            <Route
              path="/app/courses/:courseId/topics/:topicId/mini-check"
              element={<AssessmentSessionPage mode="mini_check" />}
            />
            <Route
              path="/app/courses/:courseId/topics/:topicId/quiz"
              element={<AssessmentSessionPage mode="topic_quiz" />}
            />
            <Route
              path="/app/courses/:courseId/topics/:topicId/reassessment"
              element={<AssessmentSessionPage mode="reassessment" />}
            />
            <Route
              path="/app/courses/:courseId/topics/:topicId/smart-practice"
              element={<AssessmentSessionPage mode="smart_practice" />}
            />
            <Route
              path="/app/courses/:courseId/topics/:topicId/coding"
              element={<TopicCodingRedirectPage />}
            />
            <Route
              path="/app/courses/:courseId/topics/:topicId/coding/:exerciseId"
              element={<CodingLabPage />}
            />
            <Route path="/app/coding/:exerciseId" element={<CodingLabPage />} />

            {/* Sinh viên */}
            <Route element={<RequireRoles allowedRoles={['student', 'admin']} />}>
              <Route path="/app/student" element={<StudentDashboardPage />} />
              <Route path="/app/student/error-notebook" element={<ErrorNotebookPage />} />
              <Route path="/app/student/leitner-review" element={<LeitnerReviewPage />} />
            </Route>

            {/* Giảng viên */}
            <Route element={<RequireRoles allowedRoles={['instructor', 'admin']} />}>
              <Route path="/app/instructor" element={<InstructorDashboardPage />} />
              <Route path="/app/instructor/import-json" element={<InstructorImportJsonPage />} />
              <Route
                path="/app/instructor/courses/:courseId"
                element={<InstructorCourseDetailPage />}
              />
              <Route
                path="/app/instructor/courses/:courseId/analytics"
                element={<InstructorAnalyticsPage />}
              />
              <Route
                path="/app/instructor/topics/:topicId"
                element={<InstructorTopicDetailPage />}
              />
            </Route>

            {/* Quản trị viên */}
            <Route element={<RequireRoles allowedRoles={['admin']} />}>
              <Route path="/app/admin" element={<AdminDashboardPage />} />
            </Route>
          </Route>

          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </Suspense>
    </BrowserRouter>
  )
}
