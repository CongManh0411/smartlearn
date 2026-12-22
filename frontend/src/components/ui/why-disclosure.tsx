import { IconChevronDown, IconHelpCircle } from '@tabler/icons-react'
import { type ReactNode, useState } from 'react'

import { cn } from '@/lib/utils'

export interface WhyDisclosureProps {
  label?: string
  points?: string[]
  children?: ReactNode
  className?: string
  variant?: 'default' | 'inverted'
}

/**
 * Mục mở rộng "Vì sao?" giúp giữ thẻ gọn 1 câu mô tả, chỉ hiện giải thích chi tiết khi người học muốn xem.
 */
export function WhyDisclosure({
  label = 'Vì sao?',
  points,
  children,
  className,
  variant = 'default',
}: WhyDisclosureProps) {
  const [open, setOpen] = useState(false)
  const isInverted = variant === 'inverted'

  return (
    <div className={cn('text-sm', className)}>
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className={cn(
          'inline-flex cursor-pointer items-center gap-1.5 rounded-md px-1 py-0.5 text-sm font-medium transition-colors',
          isInverted
            ? 'text-sky-200 hover:text-white'
            : 'text-muted hover:text-primary',
        )}
      >
        <IconHelpCircle size={16} aria-hidden="true" />
        <span>{label}</span>
        <IconChevronDown
          size={15}
          aria-hidden="true"
          className={cn('transition-transform duration-150', open && 'rotate-180')}
        />
      </button>

      {open ? (
        <div
          className={cn(
            'mt-2 rounded-lg border px-3.5 py-2.5 text-sm leading-relaxed',
            isInverted
              ? 'border-white/15 bg-white/10 text-slate-100'
              : 'border-border bg-subtle/60 text-foreground',
          )}
        >
          {points && points.length > 0 ? (
            <ul className="space-y-1.5">
              {points.map((pt, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span
                    aria-hidden="true"
                    className={cn(
                      'mt-2 size-1.5 shrink-0 rounded-full',
                      isInverted ? 'bg-sky-300' : 'bg-primary',
                    )}
                  />
                  <span>{pt}</span>
                </li>
              ))}
            </ul>
          ) : null}
          {children}
        </div>
      ) : null}
    </div>
  )
}
