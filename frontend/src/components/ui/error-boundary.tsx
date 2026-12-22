import { IconAlertTriangle, IconHome, IconRefresh } from '@tabler/icons-react'
import { Component, type ErrorInfo, type ReactNode } from 'react'

interface ErrorBoundaryProps {
  children: ReactNode
}

interface ErrorBoundaryState {
  hasError: boolean
  errorMessage: string | null
}

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props)
    this.state = { hasError: false, errorMessage: null }
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return {
      hasError: true,
      errorMessage: error?.message || 'Đã xảy ra lỗi hiển thị không mong muốn.',
    }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    if (import.meta.env.DEV) {
      console.error('SmartLearn UI ErrorBoundary:', error, info)
    }
  }

  handleReload = () => {
    window.location.reload()
  }

  handleGoHome = () => {
    window.location.href = '/app'
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="grid min-h-dvh place-items-center bg-background px-6 py-12 text-foreground">
          <div className="w-full max-w-md rounded-2xl border border-border bg-surface p-7 text-center shadow-sm">
            <div className="mx-auto mb-4 grid size-12 place-items-center rounded-full bg-danger-soft text-danger-fg">
              <IconAlertTriangle size={24} aria-hidden="true" />
            </div>
            <h1 className="text-xl font-extrabold tracking-tight text-foreground">
              Đã xảy ra lỗi ngoài ý muốn
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-muted">
              Trang hiện tại gặp sự cố hiển thị tạm thời. Dữ liệu học tập của bạn vẫn an toàn —
              hãy tải lại trang hoặc quay về trang chính.
            </p>
            <div className="mt-6 flex flex-wrap justify-center gap-3">
              <button
                type="button"
                onClick={this.handleReload}
                className="inline-flex h-10 cursor-pointer items-center gap-2 rounded-lg bg-primary px-4 text-sm font-semibold text-primary-foreground transition hover:opacity-90"
              >
                <IconRefresh size={16} aria-hidden="true" />
                <span>Tải lại trang</span>
              </button>
              <button
                type="button"
                onClick={this.handleGoHome}
                className="inline-flex h-10 cursor-pointer items-center gap-2 rounded-lg border border-border bg-surface px-4 text-sm font-semibold text-foreground transition hover:bg-subtle"
              >
                <IconHome size={16} aria-hidden="true" />
                <span>Về trang chính</span>
              </button>
            </div>
          </div>
        </main>
      )
    }

    return this.props.children
  }
}
