/**
 * Chuyển đổi URL hành động từ backend (ví dụ '/courses/1/topics/2/quiz')
 * sang đường dẫn SPA tương ứng ('/app/courses/1/topics/2/quiz').
 */
export function toSpaPath(url: string | null | undefined): string {
  if (!url) return '/app'
  if (url.startsWith('/app/') || url === '/app') return url
  if (url.startsWith('http://') || url.startsWith('https://')) return url
  return `/app${url.startsWith('/') ? url : `/${url}`}`
}
