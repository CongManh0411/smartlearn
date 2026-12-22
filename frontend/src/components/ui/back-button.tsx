import { IconArrowLeft } from '@tabler/icons-react'

import { useSmartBack } from '@/lib/use-smart-back'
import { cn } from '@/lib/utils'

export interface BackButtonProps {
  fallbackTo?: string
  label?: string
  className?: string
  variant?: 'default' | 'subtle' | 'dark'
}

export function BackButton({
  fallbackTo = '/app',
  label = 'Quay lại',
  className,
  variant = 'default',
}: BackButtonProps) {
  const goBack = useSmartBack(fallbackTo)

  return (
    <button
      type="button"
      onClick={goBack}
      aria-label={label}
      className={cn(
        'inline-flex cursor-pointer items-center gap-1.5 rounded-lg text-sm font-semibold transition-colors',
        variant === 'default' &&
          'h-9 border border-border bg-surface px-3 text-foreground hover:border-primary/40 hover:bg-subtle',
        variant === 'subtle' && 'px-1.5 py-1 text-muted hover:text-primary',
        variant === 'dark' && 'px-2.5 py-1.5 text-slate-200 hover:bg-white/10 hover:text-white',
        className,
      )}
    >
      <IconArrowLeft size={16} aria-hidden="true" className="shrink-0" />
      <span>{label}</span>
    </button>
  )
}
