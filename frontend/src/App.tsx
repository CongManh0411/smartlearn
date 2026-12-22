import { Toaster } from 'sonner'

import { ErrorBoundary } from '@/components/ui/error-boundary'
import { AppRouter } from '@/routes/AppRouter'

export default function App() {
  return (
    <ErrorBoundary>
      <AppRouter />
      <Toaster position="top-right" richColors closeButton />
    </ErrorBoundary>
  )
}
