import { cn } from '@/lib/utils'

interface CoverTheme {
  gradient: string
  accent: string
  gridColor: string
  headline: string
  subheadline: string
}

const THEMES: CoverTheme[] = [
  {
    gradient: 'from-[#0284c7] via-[#0369a1] to-[#1e3a8a]',
    accent: '#38bdf8',
    gridColor: 'rgba(255,255,255,0.12)',
    headline: 'Python',
    subheadline: 'Nền tảng cơ bản',
  },
  {
    gradient: 'from-[#4338ca] via-[#3730a3] to-[#1e1b4b]',
    accent: '#a78bfa',
    gridColor: 'rgba(199,210,254,0.13)',
    headline: 'Python OOP',
    subheadline: 'Hướng đối tượng',
  },
  {
    gradient: 'from-[#0f4c81] via-[#0d3b66] to-[#0a2540]',
    accent: '#2dd4bf',
    gridColor: 'rgba(153,246,228,0.13)',
    headline: 'Thuật toán',
    subheadline: 'Cấu trúc dữ liệu',
  },
  {
    gradient: 'from-[#6d28d9] via-[#4c1d95] to-[#1e1b4b]',
    accent: '#f472b6',
    gridColor: 'rgba(244,114,182,0.13)',
    headline: 'Thực hành',
    subheadline: 'Lập trình Python',
  },
]

const STAGE_THEMES: Record<string, CoverTheme> = {
  'PY-G1': {
    gradient: 'from-[#0284c7] via-[#0369a1] to-[#1e3a8a]',
    accent: '#38bdf8',
    gridColor: 'rgba(255,255,255,0.12)',
    headline: 'Giai đoạn 1',
    subheadline: 'Python Cơ bản',
  },
  'PY-G2': {
    gradient: 'from-[#0d9488] via-[#0f766e] to-[#134e4a]',
    accent: '#2dd4bf',
    gridColor: 'rgba(153,246,228,0.14)',
    headline: 'Giai đoạn 2',
    subheadline: 'Cấu trúc DL & Hàm',
  },
  'PY-G3': {
    gradient: 'from-[#4338ca] via-[#3730a3] to-[#1e1b4b]',
    accent: '#a78bfa',
    gridColor: 'rgba(199,210,254,0.14)',
    headline: 'Giai đoạn 3',
    subheadline: 'Python Trung cấp & OOP',
  },
  'PY-G4': {
    gradient: 'from-[#9333ea] via-[#6b21a8] to-[#3b0764]',
    accent: '#f0abfc',
    gridColor: 'rgba(245,208,254,0.14)',
    headline: 'Giai đoạn 4',
    subheadline: 'Python Nâng cao',
  },
  'PY-G5': {
    gradient: 'from-[#ea580c] via-[#c2410c] to-[#7c2d12]',
    accent: '#fdba74',
    gridColor: 'rgba(254,215,170,0.15)',
    headline: 'Giai đoạn 5',
    subheadline: 'Data Science & EDA',
  },
  'PY-G6': {
    gradient: 'from-[#059669] via-[#047857] to-[#064e3b]',
    accent: '#6ee7b7',
    gridColor: 'rgba(167,243,208,0.15)',
    headline: 'Giai đoạn 6',
    subheadline: 'Machine Learning',
  },
}

function resolveCoverTheme(code: string, title: string): CoverTheme {
  const codeUpper = code.trim().toUpperCase()
  if (STAGE_THEMES[codeUpper]) {
    return STAGE_THEMES[codeUpper]
  }
  const upper = `${code} ${title}`.toUpperCase()
  if (upper.includes('OOP') || upper.includes('ĐỐI TƯỢNG')) {
    return THEMES[1]
  }
  if (upper.includes('BASIC') || upper.includes('CƠ BẢN') || upper.includes('NHẬP MÔN')) {
    return THEMES[0]
  }
  if (upper.includes('ALGO') || upper.includes('THUẬT TOÁN') || upper.includes('DATA')) {
    return THEMES[2]
  }
  let hash = 0
  for (let i = 0; i < code.length; i++) {
    hash = (hash * 31 + code.charCodeAt(i)) >>> 0
  }
  return THEMES[hash % THEMES.length]
}

export interface CourseCoverArtProps {
  code: string
  title: string
  badgeText?: string
  className?: string
}

/**
 * Bìa khóa học vector gọn nhẹ, không có nhãn trang trí giả.
 */
export function CourseCoverArt({
  code,
  title,
  badgeText,
  className,
}: CourseCoverArtProps) {
  const theme = resolveCoverTheme(code, title)

  return (
    <div
      className={cn(
        'relative aspect-[16/8.5] w-full overflow-hidden bg-gradient-to-br select-none',
        theme.gradient,
        className,
      )}
    >
      <svg
        aria-hidden="true"
        viewBox="0 0 360 190"
        className="absolute inset-0 h-full w-full"
        preserveAspectRatio="xMidYMid slice"
      >
        <defs>
          <pattern
            id={`grid-${code}`}
            width="24"
            height="24"
            patternUnits="userSpaceOnUse"
          >
            <path
              d="M 24 0 L 0 0 0 24"
              fill="none"
              stroke={theme.gridColor}
              strokeWidth="1"
            />
          </pattern>
        </defs>
        <rect width="360" height="190" fill={`url(#grid-${code})`} />

        <g transform="translate(212, 34)">
          <rect
            x="14"
            y="14"
            width="112"
            height="86"
            rx="10"
            fill="rgba(15, 23, 42, 0.42)"
            stroke={theme.accent}
            strokeWidth="1.6"
          />
          <circle cx="28" cy="27" r="3" fill="#fb7185" />
          <circle cx="38" cy="27" r="3" fill="#fbbf24" />
          <circle cx="48" cy="27" r="3" fill="#34d399" />
          <rect x="26" y="42" width="44" height="5" rx="2.5" fill={theme.accent} />
          <rect x="26" y="54" width="76" height="4.5" rx="2.25" fill="rgba(255,255,255,0.68)" />
          <rect x="34" y="66" width="62" height="4.5" rx="2.25" fill="rgba(255,255,255,0.45)" />
          <rect x="34" y="78" width="48" height="4.5" rx="2.25" fill="#fbbf24" />
        </g>
      </svg>

      <div className="relative z-10 flex h-full flex-col justify-between p-4 text-white">
        <div>
          {badgeText ? (
            <span className="inline-flex items-center rounded-md bg-white/20 px-2.5 py-0.5 text-xs font-bold tracking-wide text-white backdrop-blur-xs">
              {badgeText}
            </span>
          ) : null}
        </div>

        <div className="max-w-[62%]">
          <p className="text-2xl font-extrabold leading-tight tracking-tight text-white">
            {theme.headline}
          </p>
          <p className="mt-0.5 text-sm font-medium text-white/90">{theme.subheadline}</p>
        </div>
      </div>
    </div>
  )
}
