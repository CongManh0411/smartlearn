import { cn } from '@/lib/utils'

export interface ProgressBarProps {
  value: number
  label: string
  tone?: 'primary' | 'success' | 'warning' | 'danger'
  className?: string
}

const toneClasses: Record<NonNullable<ProgressBarProps['tone']>, string> = {
  primary: 'bg-primary',
  success: 'bg-success',
  warning: 'bg-warning',
  danger: 'bg-danger',
}

export function ProgressBar({
  value,
  label,
  tone = 'primary',
  className,
}: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(100, Number.isFinite(value) ? value : 0))
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(clamped)}
      className={cn('h-2 w-full overflow-hidden rounded-full bg-subtle', className)}
    >
      <div
        className={cn('h-full rounded-full transition-all duration-200', toneClasses[tone])}
        style={{ width: `${clamped}%` }}
      />
    </div>
  )
}
