import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

/** Gộp className kiểu shadcn/ui: xử lý điều kiện + loại bỏ class Tailwind trùng. */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
