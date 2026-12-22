import { cva, type VariantProps } from 'class-variance-authority'

export const buttonVariants = cva(
  'inline-flex cursor-pointer items-center justify-center gap-2 rounded-lg text-sm font-semibold leading-snug transition-colors duration-150 disabled:pointer-events-none disabled:opacity-55',
  {
    variants: {
      variant: {
        primary: 'bg-primary text-primary-foreground shadow-2xs hover:bg-primary-hover',
        secondary:
          'bg-primary-soft text-primary-soft-fg border border-primary-soft-border hover:bg-primary-soft/80',
        outline:
          'border border-border-strong bg-surface text-foreground hover:bg-subtle',
        ghost: 'text-foreground hover:bg-subtle',
        success: 'bg-success text-white shadow-2xs hover:bg-success-hover',
        warning: 'bg-warning-soft text-warning-fg border border-warning-border hover:bg-warning-soft/80',
        destructive: 'bg-danger text-white shadow-2xs hover:bg-danger-hover',
      },
      size: {
        sm: 'min-h-9 px-3.5 py-1.5 text-sm',
        md: 'min-h-10 px-4 py-2 text-sm',
        lg: 'min-h-11 px-5 py-2.5 text-sm',
        icon: 'size-9 shrink-0 p-0',
      },
    },
    defaultVariants: {
      variant: 'primary',
      size: 'md',
    },
  },
)

export type ButtonVariantProps = VariantProps<typeof buttonVariants>
