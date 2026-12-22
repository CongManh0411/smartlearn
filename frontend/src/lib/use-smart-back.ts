import { useCallback } from 'react'
import { useNavigate } from 'react-router'

/**
 * Quay lại đúng màn hình trước đó trong lịch sử ứng dụng (navigate(-1)).
 * Nếu người dùng mở trực tiếp link ở tab mới (không có lịch sử trong app),
 * sẽ chuyển an toàn về `fallbackTo` để không bao giờ bị kẹt hoặc thoát khỏi web.
 */
export function useSmartBack(fallbackTo = '/app') {
  const navigate = useNavigate()

  return useCallback(() => {
    const historyState = window.history.state as { idx?: number } | null
    if (typeof historyState?.idx === 'number' && historyState.idx > 0) {
      navigate(-1)
      return
    }
    navigate(fallbackTo)
  }, [fallbackTo, navigate])
}
