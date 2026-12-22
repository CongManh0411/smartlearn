import { forwardRef, type SelectHTMLAttributes } from 'react'

import { cn } from '@/lib/utils'

export interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(function Select(
  { className, children, ...props },
  ref,
) {
  return (
    <select
      ref={ref}
      className={cn(
        'flex h-9 w-full cursor-pointer rounded-md border border-border-strong bg-surface px-3 py-1.5 text-sm text-foreground transition-colors disabled:cursor-not-allowed disabled:bg-subtle disabled:opacity-65 aria-[invalid=true]:border-danger',
        className,
      )}
      {...props}
    >
      {children}
    </select>
  )
})
