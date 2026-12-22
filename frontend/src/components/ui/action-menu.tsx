import { IconDotsVertical } from '@tabler/icons-react'
import { type ReactNode, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'

import { cn } from '@/lib/utils'

export interface ActionMenuItem {
  label: string
  icon?: ReactNode
  to?: string
  onClick?: () => void
  tone?: 'default' | 'danger'
  disabled?: boolean
}

export interface ActionMenuProps {
  label?: string
  items: ActionMenuItem[]
  align?: 'left' | 'right'
  className?: string
  triggerClassName?: string
}

/**
 * Menu thả xuống gọn gàng để gom các hành động phụ, giữ mỗi màn hình/thẻ chỉ 1 nút chính nổi bật.
 */
export function ActionMenu({
  label = 'Tùy chọn khác',
  items,
  align = 'right',
  className,
  triggerClassName,
}: ActionMenuProps) {
  const [open, setOpen] = useState(false)
  const containerRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    if (!open) return
    const handlePointerDown = (ev: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(ev.target as Node)) {
        setOpen(false)
      }
    }
    const handleKeyDown = (ev: KeyboardEvent) => {
      if (ev.key === 'Escape') setOpen(false)
    }
    document.addEventListener('mousedown', handlePointerDown)
    document.addEventListener('keydown', handleKeyDown)
    return () => {
      document.removeEventListener('mousedown', handlePointerDown)
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [open])

  if (items.length === 0) return null

  return (
    <div ref={containerRef} className={cn('relative inline-block', className)}>
      <button
        type="button"
        aria-haspopup="menu"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className={cn(
          'inline-flex min-h-9 cursor-pointer items-center justify-center gap-1.5 rounded-md border border-border-strong bg-surface px-3 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-subtle',
          triggerClassName,
        )}
      >
        <IconDotsVertical size={16} aria-hidden="true" />
        <span>{label}</span>
      </button>

      {open ? (
        <div
          role="menu"
          className={cn(
            'absolute z-30 mt-1.5 min-w-52 rounded-lg border border-border bg-surface p-1.5 shadow-lg',
            align === 'right' ? 'right-0' : 'left-0',
          )}
        >
          {items.map((item) => {
            const baseCls = cn(
              'flex w-full cursor-pointer items-center gap-2 rounded-md px-3 py-2 text-left text-sm font-medium transition-colors',
              item.tone === 'danger'
                ? 'text-danger-fg hover:bg-danger-soft'
                : 'text-foreground hover:bg-subtle',
              item.disabled && 'pointer-events-none opacity-50',
            )
            if (item.to) {
              return (
                <Link
                  key={item.label}
                  role="menuitem"
                  to={item.to}
                  onClick={() => setOpen(false)}
                  className={baseCls}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </Link>
              )
            }
            return (
              <button
                key={item.label}
                role="menuitem"
                type="button"
                disabled={item.disabled}
                onClick={() => {
                  setOpen(false)
                  item.onClick?.()
                }}
                className={baseCls}
              >
                {item.icon}
                <span>{item.label}</span>
              </button>
            )
          })}
        </div>
      ) : null}
    </div>
  )
}
