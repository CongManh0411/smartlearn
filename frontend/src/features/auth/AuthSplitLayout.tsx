import { IconCheck, IconCode, IconPlayerPlay } from '@tabler/icons-react'
import { type ReactNode } from 'react'
import { Link } from 'react-router'

import { cn } from '@/lib/utils'

interface AuthSplitLayoutProps {
  mode: 'login' | 'register'
  heading: string
  subheading: string
  children: ReactNode
}

const ROADMAP_STEPS = [
  { code: 'PY-G1', label: 'Python cơ bản', state: 'done' as const },
  { code: 'PY-G3', label: 'OOP & Git', state: 'done' as const },
  { code: 'PY-G5', label: 'NumPy & Pandas', state: 'active' as const },
  { code: 'PY-G6', label: 'Machine Learning', state: 'next' as const },
]

export function AuthSplitLayout({ mode, heading, subheading, children }: AuthSplitLayoutProps) {
  return (
    <main className="grid min-h-dvh bg-background lg:grid-cols-12">
      {/* Cột trái: Không gian giới thiệu trực quan mang đúng bản sắc Coding Lab & Lộ trình DAG */}
      <section className="relative hidden overflow-hidden bg-[#0b1324] text-white lg:col-span-7 lg:flex lg:flex-col lg:justify-between lg:p-11 xl:p-14">
        {/* Lưới kỹ thuật mảnh + ánh sáng indigo dịu ở góc trên */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 opacity-35"
          style={{
            backgroundImage:
              'radial-gradient(circle at 18% 12%, rgba(59, 73, 223, 0.45), transparent 46%), radial-gradient(circle at 85% 88%, rgba(14, 165, 233, 0.22), transparent 44%), radial-gradient(rgba(148, 163, 184, 0.22) 1px, transparent 1px)',
            backgroundSize: '100% 100%, 100% 100%, 26px 26px',
          }}
        />

        {/* Thương hiệu */}
        <div className="relative z-10 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="grid size-10 place-items-center rounded-xl bg-primary text-white shadow-sm ring-1 ring-white/15">
              <IconCode size={22} stroke={2.2} aria-hidden="true" />
            </span>
            <div>
              <span className="text-xl font-extrabold tracking-tight text-white">SmartLearn</span>
              <p className="text-xs text-slate-400">Học lập trình Python &amp; AI miễn phí</p>
            </div>
          </div>

          <span className="rounded-full border border-emerald-400/25 bg-emerald-400/10 px-3 py-1 text-xs font-medium text-emerald-300">
            Miễn phí 100%
          </span>
        </div>

        {/* Trung tâm: Tiêu đề + Mô phỏng trực quan cửa sổ Coding Lab & Bản đồ năng lực */}
        <div className="relative z-10 my-auto max-w-xl space-y-7 py-8">
          <div className="space-y-3.5">
            <h1 className="text-3xl font-extrabold leading-[1.18] tracking-tight text-white xl:text-[2.35rem]">
              Học lập trình rõ lộ trình, thực hành ngay trên trình duyệt
            </h1>
            <p className="max-w-lg text-[15px] leading-relaxed text-slate-300">
              Từ Python cơ bản đến phân tích dữ liệu và Machine Learning. Hệ thống tự chẩn đoán
              kiến thức hổng, chấm code tự động và nhắc bạn ôn tập đúng lúc.
            </p>
          </div>

          {/* Điểm nhấn trung tâm: Mini Workspace Preview */}
          <div className="overflow-hidden rounded-2xl border border-slate-700/70 bg-[#111b2e]/95 shadow-2xl">
            {/* Thanh cửa sổ IDE */}
            <div className="flex items-center justify-between border-b border-slate-800 bg-[#0d1627] px-4 py-2.5">
              <div className="flex items-center gap-2">
                <span className="size-2.5 rounded-full bg-rose-400/80" />
                <span className="size-2.5 rounded-full bg-amber-300/80" />
                <span className="size-2.5 rounded-full bg-emerald-400/80" />
                <span className="ml-2 font-mono text-xs text-slate-400">
                  py_g5_numpy_normalize.py
                </span>
              </div>
              <span className="inline-flex items-center gap-1 rounded-md bg-emerald-500/15 px-2 py-0.5 font-mono text-[11px] font-semibold text-emerald-300">
                <IconPlayerPlay size={11} aria-hidden="true" />
                4/4 test đạt
              </span>
            </div>

            {/* Code Python thực tế */}
            <div className="px-4 py-3.5 font-mono text-[12.5px] leading-6 text-slate-200">
              <div>
                <span className="text-sky-300">import</span>{' '}
                <span className="text-slate-100">numpy</span>{' '}
                <span className="text-sky-300">as</span>{' '}
                <span className="text-slate-100">np</span>
              </div>
              <div className="mt-1">
                <span className="text-indigo-300">def</span>{' '}
                <span className="text-amber-200">chuan_hoa</span>(scores):
              </div>
              <div className="pl-5 text-slate-200">
                arr = np.array(scores, dtype=<span className="text-emerald-300">float</span>)
              </div>
              <div className="pl-5 text-slate-200">
                <span className="text-indigo-300">return</span> np.round((arr - arr.mean()) /
                arr.std(), <span className="text-sky-300">2</span>)
              </div>
            </div>

            {/* Thanh tiến trình năng lực kép + Chuỗi lộ trình */}
            <div className="border-t border-slate-800/90 bg-[#0d1627]/80 px-4 py-3.5">
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-slate-300">
                    <span>Năng lực lý thuyết</span>
                    <span className="font-mono font-semibold text-sky-300">86%</span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                    <div className="h-full w-[86%] rounded-full bg-sky-400" />
                  </div>
                </div>
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-slate-300">
                    <span>Kỹ năng viết code</span>
                    <span className="font-mono font-semibold text-emerald-300">92%</span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                    <div className="h-full w-[92%] rounded-full bg-emerald-400" />
                  </div>
                </div>
              </div>

              <div className="mt-3.5 flex flex-wrap items-center gap-1.5">
                {ROADMAP_STEPS.map((step, idx) => (
                  <div key={step.code} className="flex items-center gap-1.5">
                    <span
                      className={cn(
                        'inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium',
                        step.state === 'done' &&
                          'border-emerald-400/30 bg-emerald-400/10 text-emerald-200',
                        step.state === 'active' &&
                          'border-indigo-400/50 bg-indigo-500/20 text-indigo-100',
                        step.state === 'next' && 'border-slate-700 bg-slate-800/70 text-slate-400',
                      )}
                    >
                      {step.state === 'done' ? (
                        <IconCheck size={11} aria-hidden="true" />
                      ) : null}
                      <span>{step.label}</span>
                    </span>
                    {idx < ROADMAP_STEPS.length - 1 ? (
                      <span aria-hidden="true" className="text-xs text-slate-600">
                        ›
                      </span>
                    ) : null}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* 3 giá trị ngắn gọn */}
          <div className="grid grid-cols-3 gap-4 border-t border-slate-800/80 pt-5 text-sm">
            <div>
              <p className="font-bold text-white">6 lớp lộ trình</p>
              <p className="mt-0.5 text-xs text-slate-400">Python đến Machine Learning</p>
            </div>
            <div>
              <p className="font-bold text-white">112 bài viết code</p>
              <p className="mt-0.5 text-xs text-slate-400">Chạy thẳng trong trình duyệt</p>
            </div>
            <div>
              <p className="font-bold text-white">Ôn tập Leitner</p>
              <p className="mt-0.5 text-xs text-slate-400">Lưu lỗi sai &amp; nhắc ôn định kỳ</p>
            </div>
          </div>
        </div>

        {/* Chân cột trái */}
        <p className="relative z-10 text-xs text-slate-400">
          Không cần cài đặt Python trên máy. Bắt đầu học ngay trên trình duyệt.
        </p>
      </section>

      {/* Cột phải: Thẻ biểu mẫu nổi bật, cân đối, chuyển nhanh Đăng nhập / Đăng ký */}
      <section className="flex flex-col items-center justify-center px-5 py-8 sm:px-8 lg:col-span-5 lg:px-10">
        <div className="w-full max-w-[430px] space-y-5">
          {/* Header thương hiệu trên mobile (< lg) */}
          <div className="flex items-center justify-between lg:hidden">
            <div className="flex items-center gap-2.5">
              <span className="grid size-9 place-items-center rounded-xl bg-primary text-primary-foreground shadow-2xs">
                <IconCode size={20} stroke={2.2} aria-hidden="true" />
              </span>
              <div>
                <span className="text-lg font-extrabold tracking-tight text-foreground">
                  Smart<span className="text-primary">Learn</span>
                </span>
                <p className="text-xs text-muted">Học Python &amp; AI miễn phí</p>
              </div>
            </div>
            <span className="rounded-full bg-success-soft px-2.5 py-0.5 text-xs font-semibold text-success-fg">
              Miễn phí
            </span>
          </div>

          {/* Thẻ trắng nổi sạch sẽ */}
          <div className="rounded-2xl border border-border bg-surface p-6 shadow-sm sm:p-8">
            {/* Bộ chuyển nhanh Đăng nhập / Đăng ký */}
            <div
              role="tablist"
              aria-label="Chọn chế độ tài khoản"
              className="mb-6 grid grid-cols-2 rounded-xl bg-subtle p-1"
            >
              <Link
                to="/app/login"
                role="tab"
                aria-selected={mode === 'login'}
                className={cn(
                  'rounded-lg py-2 text-center text-sm font-semibold transition-all',
                  mode === 'login'
                    ? 'bg-surface text-foreground shadow-2xs'
                    : 'text-muted hover:text-foreground',
                )}
              >
                Đăng nhập
              </Link>
              <Link
                to="/app/register"
                role="tab"
                aria-selected={mode === 'register'}
                className={cn(
                  'rounded-lg py-2 text-center text-sm font-semibold transition-all',
                  mode === 'register'
                    ? 'bg-surface text-foreground shadow-2xs'
                    : 'text-muted hover:text-foreground',
                )}
              >
                Đăng ký miễn phí
              </Link>
            </div>

            <div className="mb-5">
              <h2 className="text-2xl font-extrabold tracking-tight text-foreground">{heading}</h2>
              <p className="mt-1 text-sm text-muted">{subheading}</p>
            </div>

            {children}
          </div>

          {/* Liên kết pháp lý tối giản dưới thẻ */}
          <p className="text-center text-xs text-muted">
            <Link to="/app/terms" className="underline-offset-4 hover:text-foreground hover:underline">
              Điều khoản sử dụng
            </Link>
            <span className="mx-2 text-border-strong">/</span>
            <Link
              to="/app/privacy"
              className="underline-offset-4 hover:text-foreground hover:underline"
            >
              Chính sách bảo mật
            </Link>
          </p>
        </div>
      </section>
    </main>
  )
}
