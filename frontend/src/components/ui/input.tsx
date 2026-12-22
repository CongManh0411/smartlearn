import { forwardRef, type InputHTMLAttributes } from 'react'

import { cn } from '@/lib/utils'

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {}

export const Input = forwardRef<HTMLInputElement, InputProps>(function Input(
  { className, type = 'text', ...props },
  ref,
) {
  return (
    <input
      ref={ref}
      type={type}
      className={cn(
        'flex h-9 w-full rounded-md border border-border-strong bg-surface px-3 py-1.5 text-sm text-foreground placeholder:text-muted/75 transition-colors disabled:cursor-not-allowed disabled:bg-subtle disabled:opacity-65 aria-[invalid=true]:border-danger',
        className,
      )}
      {...props}
    />
  )
})
