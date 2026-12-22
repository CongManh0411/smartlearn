import {
  IconAlertCircle,
  IconAlertTriangle,
  IconCircleCheck,
  IconInfoCircle,
} from '@tabler/icons-react'
import type { HTMLAttributes, ReactNode } from 'react'

import { cn } from '@/lib/utils'

export type AlertTone = 'info' | 'success' | 'warning' | 'danger'

const styles: Record<AlertTone, string> = {
  info: 'border-[#9ec5fe] bg-primary-soft text-primary-soft-fg',
  success: 'border-success-border bg-success-soft text-success-fg',
  warning: 'border-warning-border bg-warning-soft text-warning-fg',
  danger: 'border-danger-border bg-danger-soft text-danger-fg',
}

const icons: Record<AlertTone, ReactNode> = {
  info: <IconInfoCircle size={18} aria-hidden="true" className="mt-0.5 shrink-0" />,
  success: <IconCircleCheck size={18} aria-hidden="true" className="mt-0.5 shrink-0" />,
  warning: <IconAlertTriangle size={18} aria-hidden="true" className="mt-0.5 shrink-0" />,
  danger: <IconAlertCircle size={18} aria-hidden="true" className="mt-0.5 shrink-0" />,
}

export interface AlertProps extends HTMLAttributes<HTMLDivElement> {
  tone?: AlertTone
  title?: string
}

export function Alert({
  tone = 'info',
  title,
  children,
  className,
  ...props
}: AlertProps) {
  return (
    <div
      role={tone === 'danger' || tone === 'warning' ? 'alert' : 'status'}
      className={cn('flex items-start gap-2.5 rounded-md border px-3.5 py-2.5 text-sm', styles[tone], className)}
      {...props}
    >
      {icons[tone]}
      <div className="min-w-0 flex-1">
        {title ? <p className="font-semibold">{title}</p> : null}
        <div className={cn(title ? 'mt-0.5' : undefined)}>{children}</div>
      </div>
    </div>
  )
}
