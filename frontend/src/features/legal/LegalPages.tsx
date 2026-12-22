import { IconArrowLeft, IconCode, IconFileText, IconShieldLock } from '@tabler/icons-react'
import { type ReactNode } from 'react'
import { Link } from 'react-router'

function LegalShell({
  icon,
  title,
  updatedAt,
  children,
}: {
  icon: ReactNode
  title: string
  updatedAt: string
  children: ReactNode
}) {
  return (
    <div className="min-h-dvh bg-background text-foreground">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-4xl items-center justify-between px-4 lg:px-6">
          <Link to="/app" className="flex items-center gap-2.5 text-foreground">
            <span className="grid size-9 place-items-center rounded-xl bg-primary text-primary-foreground">
              <IconCode size={20} aria-hidden="true" />
            </span>
            <span className="text-lg font-extrabold tracking-tight">
              Smart<span className="text-primary">Learn</span>
            </span>
          </Link>
          <Link
            to="/app/login"
            className="inline-flex items-center gap-1.5 text-sm font-semibold text-primary hover:underline"
          >
            <IconArrowLeft size={16} aria-hidden="true" />
            <span>Quay lại ứng dụng</span>
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-4 py-10 lg:px-6">
        <article className="space-y-6 rounded-2xl border border-border bg-surface p-6 shadow-xs sm:p-8">
          <div className="border-b border-border pb-5">
            <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-primary-soft px-3 py-1 text-xs font-semibold text-primary-soft-fg">
              {icon}
              <span>Tài liệu pháp lý SmartLearn</span>
            </div>
            <h1 className="text-2xl font-extrabold tracking-tight text-foreground sm:text-3xl">
              {title}
            </h1>
            <p className="mt-1 text-sm text-muted">Cập nhật lần cuối: {updatedAt}</p>
          </div>

          <div className="space-y-5 text-sm leading-relaxed text-foreground/90">{children}</div>
        </article>
      </main>
    </div>
  )
}

export function TermsPage() {
  return (
    <LegalShell
      icon={<IconFileText size={14} aria-hidden="true" />}
      title="Điều khoản sử dụng"
      updatedAt="2026"
    >
      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">1. Phạm vi dịch vụ miễn phí</h2>
        <p>
          SmartLearn là nền tảng học lập trình trực tuyến cung cấp miễn phí các bài giảng, bài kiểm
          tra chẩn đoán, bài tập viết code thực hành và công cụ ôn tập định kỳ cho mục đích tự học
          và nghiên cứu cá nhân. Nền tảng không thu phí học viên và không cấp văn bằng/chứng chỉ có
          giá trị pháp lý.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">2. Tài khoản người dùng</h2>
        <p>
          Người dùng có trách nhiệm bảo mật thông tin đăng nhập và chịu trách nhiệm đối với mọi hoạt
          động phát sinh từ tài khoản của mình. Nghiêm cấm hành vi tạo tài khoản tự động hàng loạt,
          tấn công từ chối dịch vụ (DoS/brute-force), khai thác lỗ hổng hệ thống hoặc cố tình can
          thiệp trái phép vào dữ liệu của người dùng khác.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">3. Môi trường thực thi mã nguồn</h2>
        <p>
          Mã nguồn Python do người học viết trong Coding Lab được thực thi cục bộ trên trình duyệt
          thông qua WebAssembly (Pyodide). Kết quả chấm điểm phục vụ mục đích tự rèn luyện và gợi ý
          lộ trình học tập cá nhân hóa.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">4. Quyền sở hữu học liệu &amp; Thay đổi</h2>
        <p>
          Nội dung bài giảng, câu hỏi và bộ bài tập do đội ngũ SmartLearn và giảng viên biên soạn
          được phép sử dụng cho mục đích học tập cá nhân phi thương mại. Chúng tôi có thể cập nhật
          nội dung khóa học hoặc điều khoản này nhằm cải thiện chất lượng nền tảng.
        </p>
      </section>
    </LegalShell>
  )
}

export function PrivacyPage() {
  return (
    <LegalShell
      icon={<IconShieldLock size={14} aria-hidden="true" />}
      title="Chính sách bảo mật dữ liệu cá nhân"
      updatedAt="2026"
    >
      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">1. Dữ liệu chúng tôi thu thập</h2>
        <p>
          Khi bạn đăng ký và sử dụng SmartLearn, hệ thống chỉ thu thập các thông tin tối thiểu cần
          thiết cho việc học tập: họ tên, tên đăng nhập, địa chỉ email, mật khẩu (được mã hóa một
          chiều bằng thuật toán <code>bcrypt</code>) và lịch sử tiến độ học tập (bài giảng đã đọc,
          kết quả trắc nghiệm, bài nộp code, lịch ôn tập Leitner).
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">2. Mục đích sử dụng dữ liệu</h2>
        <p>
          Dữ liệu được dùng duy nhất để xác thực đăng nhập, lưu tiến trình học tập, chẩn đoán năng
          lực, gợi ý lộ trình học cá nhân hóa và hỗ trợ khôi phục mật khẩu khi bạn yêu cầu. Chúng
          tôi <strong>không bán, không cho thuê và không chia sẻ</strong> dữ liệu cá nhân của bạn
          cho bên thứ ba vì mục đích quảng cáo.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">3. Cookie và lưu trữ cục bộ</h2>
        <p>
          SmartLearn sử dụng cookie phiên ký số (<code>smartlearn_session</code>, cờ{' '}
          <code>HttpOnly</code> và <code>SameSite=Lax</code>) để duy trì trạng thái đăng nhập, cùng{' '}
          <code>localStorage</code> trên trình duyệt để tự động lưu nháp bài làm trắc nghiệm tránh
          mất dữ liệu khi tải lại trang.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-base font-bold text-foreground">4. Quyền của chủ thể dữ liệu</h2>
        <p>
          Theo quy định về bảo vệ dữ liệu cá nhân (Nghị định 13/2023/NĐ-CP), bạn có quyền xem, chỉnh
          sửa họ tên/email, đổi mật khẩu trực tiếp trong mục <strong>Tài khoản của tôi</strong> hoặc
          liên hệ Quản trị viên hệ thống để yêu cầu khóa/xóa tài khoản và toàn bộ dữ liệu học tập
          liên quan.
        </p>
      </section>
    </LegalShell>
  )
}
