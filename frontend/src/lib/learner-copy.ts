import type { RecommendationItem, RoadmapTopicCard, TopicMapItem } from '@/api/learning'
import type { InstructorAnalyticsPayload } from '@/api/instructor'

/**
 * Lớp định dạng tiếng Việt tự nhiên cho giao diện người dùng (Frontend-only).
 * Không thay đổi API hay chuỗi explanation_vi ở backend để bảo toàn pytest và Jinja2.
 */

export const ERROR_TYPE_FRIENDLY: Record<string, { short: string; detail: string }> = {
  concept: {
    short: 'Hiểu khái niệm',
    detail: 'Cần nắm chắc ý nghĩa khái niệm và quy tắc cơ bản trước khi làm bài.',
  },
  syntax: {
    short: 'Lỗi cú pháp',
    detail: 'Thường do thiếu dấu hai chấm, sai thụt lề, sai tên từ khóa hoặc cách viết lệnh.',
  },
  logic: {
    short: 'Lỗi logic',
    detail: 'Sai ở điều kiện rẽ nhánh, cận vòng lặp hoặc vị trí trả về kết quả.',
  },
  code_tracing: {
    short: 'Đọc hiểu luồng chạy',
    detail: 'Cần rèn cách theo dõi giá trị biến thay đổi qua từng dòng lệnh.',
  },
  application: {
    short: 'Áp dụng viết code',
    detail: 'Cần thực hành ghép các bước để viết hoàn chỉnh hàm hoặc lớp theo đề bài.',
  },
}

export function formatErrorTypeLabel(raw?: string | null): string {
  if (!raw) return 'Chưa xác định'
  const lower = raw.trim().toLowerCase()
  if (lower in ERROR_TYPE_FRIENDLY) {
    return ERROR_TYPE_FRIENDLY[lower].short
  }
  if (lower.includes('concept')) return ERROR_TYPE_FRIENDLY.concept.short
  if (lower.includes('syntax')) return ERROR_TYPE_FRIENDLY.syntax.short
  if (lower.includes('tracing')) return ERROR_TYPE_FRIENDLY.code_tracing.short
  if (lower.includes('logic')) return ERROR_TYPE_FRIENDLY.logic.short
  if (lower.includes('application')) return ERROR_TYPE_FRIENDLY.application.short
  return raw
}

export function formatDifficultyLabel(weight?: number | null, fallback?: string): string {
  if (weight === 1) return 'Cơ bản'
  if (weight === 2) return 'Trung bình'
  if (weight && weight >= 3) return 'Nâng cao'
  if (!fallback) return 'Cơ bản'
  const cleaned = fallback.replace(/\s*\(w=\d+\)/gi, '').trim()
  if (cleaned === 'Nhận biết') return 'Cơ bản'
  if (cleaned === 'Thông hiểu') return 'Trung bình'
  if (cleaned === 'Vận dụng') return 'Nâng cao'
  return cleaned || 'Cơ bản'
}

export function formatQuestionTypeLabel(questionType?: string | null, fallback?: string): string {
  switch (questionType) {
    case 'concept_mcq':
      return 'Chọn đáp án'
    case 'code_tracing':
      return 'Đoán kết quả'
    case 'find_bug':
      return 'Tìm lỗi sai'
    case 'fill_in_code':
      return 'Điền code'
    default:
      if (!fallback) return 'Trắc nghiệm'
      if (fallback.toLowerCase().includes('coding') || fallback.toLowerCase().includes('pyodide')) {
        return 'Viết code'
      }
      return fallback
        .replace(/Concept MCQ\s*\(([^)]+)\)/i, 'Chọn đáp án')
        .replace(/Code Tracing\s*\(([^)]+)\)/i, 'Đoán kết quả')
        .replace(/Find Bug\s*\(([^)]+)\)/i, 'Tìm lỗi sai')
        .replace(/Fill-in-the-Code\s*\(([^)]+)\)/i, 'Điền code')
  }
}

export function formatSkillLabel(skill?: string | null): string {
  if (!skill) return 'Lý thuyết'
  const lower = skill.toLowerCase()
  if (lower === 'code' || lower.includes('m_code') || lower.includes('thực hành')) {
    return 'Viết code'
  }
  return 'Lý thuyết'
}

export function formatTopicStatus(
  color: 'red' | 'yellow' | 'green' | 'gray',
  gapType?: string | null,
): {
  label: string
  tone: 'danger' | 'warning' | 'success' | 'neutral'
} {
  if (color === 'green') {
    return { label: 'Đã vững', tone: 'success' }
  }
  if (color === 'gray') {
    return { label: 'Chưa kiểm tra', tone: 'neutral' }
  }
  if (color === 'red') {
    if (gapType === 'root_gap') {
      return { label: 'Học lại phần gốc', tone: 'danger' }
    }
    return { label: 'Cần củng cố', tone: 'danger' }
  }
  if (gapType === 'skill_imbalance') {
    return { label: 'Lệch kỹ năng', tone: 'warning' }
  }
  return { label: 'Đang tiến bộ', tone: 'warning' }
}

export function formatMemoryStage(box: number): {
  title: string
  hint: string
  intervalText: string
} {
  switch (box) {
    case 1:
      return { title: 'Cần ôn sớm', hint: 'Ôn lại sau 1 ngày', intervalText: '1 ngày' }
    case 2:
      return { title: 'Đang nhớ', hint: 'Ôn lại sau 3 ngày', intervalText: '3 ngày' }
    case 3:
      return { title: 'Khá vững', hint: 'Ôn lại sau 7 ngày', intervalText: '7 ngày' }
    default:
      return { title: 'Đã nhớ lâu', hint: 'Ôn lại sau 14 ngày', intervalText: '14 ngày' }
  }
}

export function formatBoxTransition(
  prevBox?: number | null,
  nextBox?: number | null,
  isCorrect?: boolean,
): string | null {
  if (!nextBox) return null
  if (isCorrect) {
    return `Chuyển sang mức: ${formatMemoryStage(nextBox).title}`
  }
  if (prevBox && prevBox > 1) {
    return 'Đưa về mức: Cần ôn sớm'
  }
  return 'Giữ ở mức: Cần ôn sớm'
}

export function formatRecommendationCopy(rec: RecommendationItem): {
  badgeLabel: string
  badgeTone: 'danger' | 'warning' | 'primary' | 'success'
  shortDescription: string
  ctaLabel: string
  actionUrl: string
  whyPoints: string[]
} {
  const errName = rec.dominant_error_short ? formatErrorTypeLabel(rec.dominant_error_short) : null
  const th = Math.round(rec.theory_m)
  const cd = Math.round(rec.code_m)
  const eff = Math.round(rec.effective_m)
  const cat = (rec.category || '').toLowerCase()
  const rawAction = (rec.action_label || '').toLowerCase()
  const url = rec.action_url || ''

  let badgeLabel = 'Nên học tiếp'
  let badgeTone: 'danger' | 'warning' | 'primary' | 'success' = 'primary'
  let shortDescription = `Tiếp tục học và luyện tập chủ đề "${rec.topic_title}" để giữ nhịp tiến bộ.`
  let ctaLabel = 'Bắt đầu học ngay'
  let actionUrl = url
  const whyPoints: string[] = []

  if (url.includes('/mini-check') || cat.includes('mini_check')) {
    badgeLabel = 'Kiểm tra nền tảng'
    badgeTone = 'warning'
    shortDescription = `Làm nhanh 4 câu để chắc chắn bạn đã vững kiến thức nền của chương "${rec.topic_title}".`
    ctaLabel = 'Làm bài kiểm tra nhanh'
    whyPoints.push('Chủ đề này là kiến thức nền cho bài bạn đang học nhưng hệ thống chưa có đủ dữ liệu kiểm tra.')
  } else if (rec.tier === 1 || cat.includes('root_gap')) {
    badgeLabel = 'Học lại phần gốc'
    badgeTone = 'danger'
    shortDescription = `Củng cố lại "${rec.topic_title}" trước để học dễ dàng hơn ở các chương tiếp theo.`
    whyPoints.push('Đây là kiến thức nền ảnh hưởng trực tiếp tới các chương học phía sau.')
  } else if (rec.tier === 2 || cat.includes('reassessment')) {
    badgeLabel = 'Kiểm tra lại đề mới'
    badgeTone = 'warning'
    shortDescription = `Làm một lượt câu hỏi mới để xác nhận bạn đã thực sự nắm vững "${rec.topic_title}".`
    ctaLabel = 'Làm bài kiểm tra mới'
    whyPoints.push('Bạn đã làm khá tốt nhưng cần thêm câu hỏi mới để chắc chắn không chỉ nhớ đáp án cũ.')
  } else if (rec.tier === 3 || cat.includes('imbalance') || cat.includes('local')) {
    const needsCoding = cd < th
    badgeLabel = needsCoding ? 'Cần luyện viết code' : 'Cần củng cố lý thuyết'
    badgeTone = 'warning'
    shortDescription = needsCoding
      ? `Bạn hiểu lý thuyết khá ổn, hãy thực hành viết code thêm ở chương "${rec.topic_title}".`
      : `Ôn lại phần lý thuyết của chương "${rec.topic_title}" để cân bằng với kỹ năng viết code.`
    if (needsCoding) {
      ctaLabel = 'Luyện viết code'
      if (!url.includes('/coding')) {
        if (rec.secondary_url && rec.secondary_url.includes('/coding')) {
          actionUrl = rec.secondary_url
        } else {
          actionUrl = `/courses/${rec.course_id}/topics/${rec.topic_id}/coding`
        }
      }
    }
  } else {
    badgeLabel = 'Sẵn sàng học tiếp'
    badgeTone = 'success'
    shortDescription = `Các kiến thức nền đã sẵn sàng, bạn có thể chuyển sang "${rec.topic_title}".`
  }

  // Chuẩn hóa nhãn nút hành động ngắn gọn, rõ việc làm và khớp với gợi ý
  if (badgeLabel === 'Cần luyện viết code') {
    ctaLabel = 'Luyện viết code'
  } else if (actionUrl.includes('/coding')) {
    ctaLabel = 'Luyện viết code'
  } else if (actionUrl.includes('/lessons/')) {
    ctaLabel = 'Đọc lại bài giảng'
  } else if (actionUrl.includes('/reassessment')) {
    ctaLabel = 'Làm đề mới ngay'
  } else if (actionUrl.includes('/mini-check')) {
    ctaLabel = 'Kiểm tra nhanh (4 câu)'
  } else if (actionUrl.includes('/smart-practice')) {
    ctaLabel = 'Luyện phần hay sai'
  } else if (actionUrl.includes('/quiz')) {
    ctaLabel = 'Làm trắc nghiệm ngay'
  } else if (rawAction.includes('coding') || rawAction.includes('gõ code')) {
    ctaLabel = 'Luyện viết code'
  }

  whyPoints.push(`Kết quả hiện tại: Lý thuyết ${th}% • Viết code ${cd}% • Mức nắm vững ${eff}%.`)
  if (errName) {
    whyPoints.push(`Lỗi hay gặp nhất ở chủ đề này: ${errName}.`)
  }
  if (rec.blocking_factor >= 0.4) {
    whyPoints.push('Chủ đề này là nền tảng quan trọng, học vững phần này sẽ giúp mở khóa nhiều chương sau.')
  }

  return { badgeLabel, badgeTone, shortDescription, ctaLabel, actionUrl, whyPoints }
}

export function formatTopicGapCopy(card: RoadmapTopicCard): {
  title: string
  shortSummary: string
  whyPoints: string[]
  tone: 'danger' | 'warning' | 'info'
} | null {
  const g = card.gap
  if (!g || (g.gap_type === 'none' && !g.is_root_gap_source)) return null

  const m = card.mastery
  const th = m ? Math.round(m.theory_m) : 0
  const cd = m ? Math.round(m.code_m) : 0
  const whyPoints: string[] = []

  if (m && m.total_unique_items > 0) {
    whyPoints.push(`Hiện tại ở chương này: Lý thuyết ${th}% và Viết code ${cd}%.`)
  }

  if (g.is_root_gap_source) {
    whyPoints.push('Khi hoàn thiện chương này, việc học các chương tiếp theo sẽ thuận lợi hơn nhiều.')
    return {
      title: 'Cần ưu tiên học lại phần gốc',
      shortSummary: `Chương "${card.topic.title}" là nền tảng quan trọng cho các bài sau và hiện chưa đủ vững.`,
      whyPoints,
      tone: 'danger',
    }
  }

  if (g.gap_type === 'root_gap' && card.root_gap_topic) {
    whyPoints.push(`Bạn nên ôn lại chương "${card.root_gap_topic.title}" trước khi tiếp tục luyện chương này.`)
    return {
      title: 'Cần ôn lại kiến thức nền trước',
      shortSummary: `Bạn đang gặp khó ở chương này do kiến thức ở "${card.root_gap_topic.title}" chưa thật sự vững.`,
      whyPoints,
      tone: 'danger',
    }
  }

  if (g.gap_type === 'skill_imbalance') {
    const codeWeak = cd < th
    whyPoints.push(
      codeWeak
        ? 'Điểm lý thuyết đang cao hơn điểm thực hành viết code khá rõ.'
        : 'Bạn viết code khá tốt nhưng phần khái niệm lý thuyết vẫn còn hổng.',
    )
    return {
      title: 'Lệch giữa lý thuyết và viết code',
      shortSummary: codeWeak
        ? 'Hãy tập trung làm thêm bài tập viết code ở chương này.'
        : 'Hãy xem lại bài giảng và làm thêm trắc nghiệm lý thuyết ở chương này.',
      whyPoints,
      tone: 'warning',
    }
  }

  whyPoints.push('Các kiến thức nền phía trước đều đã ổn, bạn chỉ cần luyện tập thêm ngay tại chương này.')
  return {
    title: 'Cần luyện thêm chương này',
    shortSummary: `Kiến thức nền phía trước đã ổn, hãy luyện thêm bài tập của "${card.topic.title}".`,
    whyPoints,
    tone: 'warning',
  }
}

export function formatStartingPointCopy(
  startingPoint: {
    topic_id: number | null
    topic_code: string | null
    topic_title: string | null
    reason_vi: string
  },
): {
  summary: string
  detail: string
} {
  if (startingPoint.topic_title) {
    return {
      summary: `Bạn nên bắt đầu từ chương "${startingPoint.topic_title}".`,
      detail:
        'Hệ thống đã đối chiếu kết quả bài kiểm tra đầu vào theo thứ tự học trước – sau để chọn điểm bắt đầu phù hợp nhất, giúp bạn không phải học lại phần đã vững.',
    }
  }
  return {
    summary: 'Bạn đã có nền tảng rất tốt cho khóa học này.',
    detail: 'Bạn có thể chọn bất kỳ chương nào để luyện nâng cao hoặc chuyển sang khóa học tiếp theo.',
  }
}

export function formatStudentTopicPrimaryAction(t: TopicMapItem): {
  label: string
  url: string
} {
  if (t.color === 'gray') {
    return { label: 'Bắt đầu học', url: t.course_url }
  }
  if (t.code_m < t.theory_m) {
    return { label: 'Luyện viết code', url: t.coding_url }
  }
  return { label: 'Làm trắc nghiệm', url: t.quiz_url }
}

export function formatCodingDiagnosticFriendly(
  allPassed: boolean,
  passedCount: number,
  totalCount: number,
  detectedErrorType?: string | null,
): {
  headline: string
  suggestion: string
} {
  if (allPassed) {
    return {
      headline: `Xuất sắc! Đạt toàn bộ ${passedCount}/${totalCount} kiểm thử.`,
      suggestion: 'Bạn đã hoàn thành bài tập này và có thể chuyển sang bài tiếp theo.',
    }
  }
  const errKey = (detectedErrorType || '').toLowerCase()
  if (errKey === 'syntax') {
    return {
      headline: `Còn lỗi cú pháp (${passedCount}/${totalCount} kiểm thử đạt).`,
      suggestion: 'Kiểm tra dấu hai chấm (:), thụt lề, dấu ngoặc hoặc tên hàm/biến theo đúng đề bài.',
    }
  }
  if (errKey === 'logic') {
    return {
      headline: `Kết quả chưa đúng ở một số trường hợp (${passedCount}/${totalCount} đạt).`,
      suggestion: 'Kiểm tra lại điều kiện if/else, giá trị biên hoặc vòng lặp với các bộ dữ liệu đầu vào.',
    }
  }
  return {
    headline: `Chưa vượt qua toàn bộ kiểm thử (${passedCount}/${totalCount} đạt).`,
    suggestion: 'So sánh "Đầu ra thực tế" và "Đầu ra mong đợi" ở từng kiểm thử bên dưới để sửa code.',
  }
}

export function formatBlockingImportance(blockingFactor: number): {
  label: string
  tone: 'danger' | 'warning' | 'neutral'
} {
  if (blockingFactor >= 0.7) {
    return { label: 'Rất quan trọng (nền tảng)', tone: 'danger' }
  }
  if (blockingFactor >= 0.35) {
    return { label: 'Trung bình', tone: 'warning' }
  }
  return { label: 'Ít phụ thuộc sau', tone: 'neutral' }
}

export function formatStudentRiskLabel(riskLevel: 'high' | 'medium' | 'low'): {
  label: string
  variant: 'danger' | 'warning' | 'success'
} {
  if (riskLevel === 'high') {
    return { label: 'Cần hỗ trợ ngay', variant: 'danger' }
  }
  if (riskLevel === 'medium') {
    return { label: 'Cần củng cố', variant: 'warning' }
  }
  return { label: 'Ổn định', variant: 'success' }
}

export function formatInstructorGapAlert(
  al: InstructorAnalyticsPayload['gap_alerts'][number],
): {
  title: string
  summary: string
  tone: 'danger' | 'warning'
} {
  const isRoot = al.alert_type.includes('root')
  const rate = Math.round(isRoot ? al.root_gap_rate : al.local_gap_rate || al.root_gap_rate)
  return {
    title: `${al.topic_code} – ${al.topic_title}`,
    summary: isRoot
      ? `${al.blocked_student_count} sinh viên đang bị chậm ở các bài sau do chưa vững chủ đề nền này (${rate}% lớp). Nên ôn nhanh lại trên lớp trước khi dạy tiếp.`
      : `${rate}% sinh viên đang gặp khó ngay tại chủ đề này (${al.blocked_student_count} SV ảnh hưởng). Nên chữa thêm ví dụ mẫu trên lớp.`,
    tone: isRoot ? 'danger' : 'warning',
  }
}

export function stripMarkdownBackticks(text: string): string {
  return text.replace(/`([^`]+)`/g, '$1')
}

export interface FriendlySettingMeta {
  label: string
  description: string
  unit?: string
  group: 'threshold' | 'weight' | 'minimum'
}

export const ADMIN_SETTING_META: Record<string, FriendlySettingMeta> = {
  mastery_threshold: {
    label: 'Điểm tổng hợp để đạt mức Thành thạo',
    description: 'Mức điểm tối thiểu (thang 100) để công nhận sinh viên đã nắm vững một chủ đề.',
    unit: '%',
    group: 'threshold',
  },
  theory_floor: {
    label: 'Điểm tối thiểu phần Lý thuyết',
    description: 'Sinh viên cần đạt ít nhất mức này ở câu hỏi lý thuyết mới được công nhận thành thạo.',
    unit: '%',
    group: 'threshold',
  },
  code_floor: {
    label: 'Điểm tối thiểu phần Viết code',
    description: 'Sinh viên cần đạt ít nhất mức này ở bài tập viết code mới được công nhận thành thạo.',
    unit: '%',
    group: 'threshold',
  },
  theory_weight: {
    label: 'Tỷ trọng điểm Lý thuyết',
    description: 'Trọng số của phần lý thuyết khi gộp điểm tổng hợp (cùng tỷ trọng Viết code bằng 1.0).',
    group: 'weight',
  },
  code_weight: {
    label: 'Tỷ trọng điểm Viết code',
    description: 'Trọng số của phần thực hành viết code khi gộp điểm tổng hợp.',
    group: 'weight',
  },
  confidence_threshold: {
    label: 'Mức độ kiểm chứng tối thiểu (0 – 1)',
    description: 'Tỷ lệ số câu/bài tối thiểu sinh viên cần hoàn thành để kết quả đánh giá đáng tin cậy.',
    group: 'minimum',
  },
  min_theory_questions: {
    label: 'Số câu lý thuyết tối thiểu mỗi chủ đề',
    description: 'Số câu trắc nghiệm khác nhau cần làm để hệ thống đánh giá đầy đủ phần lý thuyết.',
    unit: 'câu',
    group: 'minimum',
  },
  min_code_exercises: {
    label: 'Số bài viết code tối thiểu mỗi chủ đề',
    description: 'Số bài thực hành code khác nhau cần nộp để hệ thống đánh giá đầy đủ kỹ năng lập trình.',
    unit: 'bài',
    group: 'minimum',
  },
}

export function getFriendlySettingMeta(key: string, fallbackDesc: string): FriendlySettingMeta {
  if (key in ADMIN_SETTING_META) {
    return ADMIN_SETTING_META[key]
  }
  return {
    label: key.replace(/_/g, ' '),
    description: fallbackDesc,
    group: 'threshold',
  }
}
