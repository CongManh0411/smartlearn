import { cva, type VariantProps } from 'class-variance-authority'
import type { HTMLAttributes } from 'react'

import { cn } from '@/lib/utils'

const badgeVariants = cva(
  'inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap',
  {
    variants: {
      variant: {
        neutral: 'border-border bg-subtle text-foreground',
        primary: 'border-primary-soft-border bg-primary-soft text-primary-soft-fg',
        success: 'border-success-border bg-success-soft text-success-fg',
        warning: 'border-warning-border bg-warning-soft text-warning-fg',
        danger: 'border-danger-border bg-danger-soft text-danger-fg',
        outline: 'border-border-strong bg-surface text-muted',
      },
    },
    defaultVariants: {
      variant: 'neutral',
    },
  },
)

export interface BadgeProps
  extends HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />
}
