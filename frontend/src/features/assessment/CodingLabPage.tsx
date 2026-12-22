import { python } from '@codemirror/lang-python'
import {
  IconArrowsMaximize,
  IconArrowsMinimize,
  IconBulb,
  IconCheck,
  IconCircleCheck,
  IconCircleX,
  IconCloudUpload,
  IconCode,
  IconFileDescription,
  IconHelp,
  IconHistory,
  IconLock,
  IconPlayerPlay,
  IconRotate2,
  IconTerminal2,
} from '@tabler/icons-react'
import CodeMirror from '@uiw/react-codemirror'
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, Navigate, useParams } from 'react-router'
import { toast } from 'sonner'

import {
  type CodingGradeResponse,
  type CodingLabDetailData,
  type CodingTestSuiteData,
  fetchCodingTestSuite,
  useCodingLabDetail,
  useSubmitCodingMutation,
  useTopicCodingEntry,
} from '@/api/assessment'
import { ApiError } from '@/api/client'
import { Alert } from '@/components/ui/alert'
import { BackButton } from '@/components/ui/back-button'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { MarkdownContent } from '@/components/ui/markdown'
import { Skeleton } from '@/components/ui/skeleton'
import { Textarea } from '@/components/ui/textarea'
import { WhyDisclosure } from '@/components/ui/why-disclosure'
import {
  formatCodingDiagnosticFriendly,
  formatDifficultyLabel,
} from '@/lib/learner-copy'
import { cn } from '@/lib/utils'

interface WorkerSingleResult {
  actual_output: string
  exception_type: string | null
  exception_message: string | null
  runtime_ms: number
  timed_out: boolean
}

type LeftRailTab = 'problem' | 'hints' | 'progress' | 'help'
type BenchTab = 'tests' | 'console'
type MobilePane = 'problem' | 'code'

function normalizeOutput(text: string | null | undefined): string {
  if (!text) return ''
  const lines = String(text)
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n')
    .split('\n')
    .map((l) => l.replace(/[ \t]+$/g, ''))
  while (lines.length > 0 && lines[0] === '') lines.shift()
  while (lines.length > 0 && lines[lines.length - 1] === '') lines.pop()
  return lines.join('\n')
}

function summarizePythonError(
  exceptionType: string | null,
  exceptionMessage: string | null,
  timedOut: boolean,
  timeLimitSec: number,
): string {
  if (timedOut) {
    return `Code chạy quá ${timeLimitSec} giây — hãy kiểm tra xem vòng lặp có bị chạy mãi không.`
  }
  if (!exceptionType) return ''
  if (exceptionType === 'SyntaxError' || exceptionType === 'IndentationError') {
    return `Lỗi cú pháp (${exceptionType}): kiểm tra dấu hai chấm (:), ngoặc hoặc khoảng trắng thụt lề.`
  }
  if (exceptionType === 'NameError') {
    return `Chưa khai báo tên biến hoặc hàm (${exceptionMessage ?? ''}).`
  }
  if (exceptionType === 'TypeError') {
    return `Sai kiểu dữ liệu hoặc thiếu tham số khi gọi hàm (${exceptionMessage ?? ''}).`
  }
  return `${exceptionType}: ${exceptionMessage ?? 'Phát sinh lỗi khi chạy chương trình.'}`
}

export function TopicCodingRedirectPage() {
  const params = useParams()
  const courseId = Number(params.courseId)
  const topicId = Number(params.topicId)
  const { data, isLoading, error } = useTopicCodingEntry(courseId, topicId)

  if (isLoading) {
    return (
      <div className="p-6">
        <Skeleton className="h-96 w-full" />
      </div>
    )
  }
  if (error || !data) {
    return (
      <div className="p-6">
        <Alert tone="danger">
          {error instanceof ApiError ? error.message : 'Không thể mở bài tập viết code.'}
        </Alert>
      </div>
    )
  }
  if (!data.first_exercise_id) {
    return (
      <div className="p-6">
        <Alert tone="info">
          Chương này chưa có bài tập viết code.{' '}
          <Link to={`/app/courses/${courseId}`} className="font-semibold underline">
            Quay lại lộ trình khóa học
          </Link>
        </Alert>
      </div>
    )
  }
  return (
    <Navigate
      to={`/app/courses/${courseId}/topics/${topicId}/coding/${data.first_exercise_id}`}
      replace
    />
  )
}

export function CodingLabPage() {
  const params = useParams()
  const exerciseId = Number(params.exerciseId)
  const { data, isLoading, error } = useCodingLabDetail(exerciseId)

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải khung viết code" className="space-y-0">
        <Skeleton className="h-12 w-full rounded-none" />
        <div className="grid h-[calc(100dvh-112px)] grid-cols-1 lg:grid-cols-12">
          <Skeleton className="h-full rounded-none lg:col-span-5" />
          <Skeleton className="h-full rounded-none lg:col-span-7" />
        </div>
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-4xl p-6">
        <Alert tone="danger" title="Không thể tải bài tập viết code">
          {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
        </Alert>
      </div>
    )
  }

  return <CodingLabWorkspace key={data.exercise.id} data={data} />
}

function CodingLabWorkspace({ data }: { data: CodingLabDetailData }) {
  const exerciseId = data.exercise.id
  const timeLimitSec = Math.max(1, data.exercise.time_limit_sec ?? 3)
  const submitMutation = useSubmitCodingMutation(exerciseId)

  const [code, setCode] = useState(data.initial_code)
  const [editorTheme, setEditorTheme] = useState<'dark' | 'light'>('dark')
  const [editorExpanded, setEditorExpanded] = useState(false)
  const [mobilePane, setMobilePane] = useState<MobilePane>('problem')
  const [railTab, setRailTab] = useState<LeftRailTab>('problem')
  const [benchTab, setBenchTab] = useState<BenchTab>('tests')
  const [selectedTestIdx, setSelectedTestIdx] = useState(0)

  const [customStdin, setCustomStdin] = useState('')
  const [showHint1, setShowHint1] = useState(false)
  const [showHint2, setShowHint2] = useState(false)

  const [workerState, setWorkerState] = useState<'loading' | 'ready' | 'running' | 'error'>(
    'loading',
  )
  const [workerLabel, setWorkerLabel] = useState('Đang chuẩn bị Python...')
  const [isBusy, setIsBusy] = useState(false)

  const [sampleResults, setSampleResults] = useState<
    CodingGradeResponse['test_results'] | null
  >(null)
  const [customResult, setCustomResult] = useState<WorkerSingleResult | null>(null)
  const [gradedResult, setGradedResult] = useState<CodingGradeResponse | null>(null)

  const workerRef = useRef<Worker | null>(null)
  const workerReadyRef = useRef(false)
  const reqIdRef = useRef(0)
  const suiteCacheRef = useRef<CodingTestSuiteData | null>(null)
  const resolversRef = useRef<
    Record<
      string,
      {
        resolve: (val: WorkerSingleResult) => void
        reject?: (err: Error) => void
        timer?: ReturnType<typeof setTimeout>
      }
    >
  >({})

  const createWorkerInstance = useCallback(() => {
    if (workerRef.current) {
      try {
        workerRef.current.terminate()
      } catch {
        // Bỏ qua
      }
    }
    workerReadyRef.current = false

    const w = new Worker('/static/js/pyodide_worker.js')
    workerRef.current = w

    w.onmessage = (ev: MessageEvent) => {
      const msg = ev.data ?? {}
      if (msg.type === 'ready') {
        workerReadyRef.current = true
        setWorkerState('ready')
        setWorkerLabel(msg.source === 'local' ? 'Python sẵn sàng (nội bộ)' : 'Python sẵn sàng')
        const initWaiter = resolversRef.current.__init__
        if (initWaiter) {
          delete resolversRef.current.__init__
          initWaiter.resolve({
            actual_output: '',
            exception_type: null,
            exception_message: null,
            runtime_ms: 0,
            timed_out: false,
          })
        }
      } else if (msg.type === 'packages_ready') {
        const waiter = resolversRef.current[msg.requestId]
        if (waiter) {
          if (waiter.timer) clearTimeout(waiter.timer)
          delete resolversRef.current[msg.requestId]
          waiter.resolve({
            actual_output: '',
            exception_type: null,
            exception_message: null,
            runtime_ms: 0,
            timed_out: false,
          })
        }
      } else if (msg.type === 'packages_error') {
        const waiter = resolversRef.current[msg.requestId]
        if (waiter) {
          if (waiter.timer) clearTimeout(waiter.timer)
          delete resolversRef.current[msg.requestId]
          if (waiter.reject) {
            waiter.reject(new Error(msg.error ?? 'Không thể nạp thư viện Python cần thiết.'))
          } else {
            waiter.resolve({
              actual_output: '',
              exception_type: 'ModuleNotFoundError',
              exception_message: msg.error ?? 'Không thể nạp thư viện Python.',
              runtime_ms: 0,
              timed_out: false,
            })
          }
        }
      } else if (msg.type === 'init_error') {
        workerReadyRef.current = false
        setWorkerState('error')
        setWorkerLabel('Không tải được môi trường Python')
        const initWaiter = resolversRef.current.__init__
        if (initWaiter?.reject) {
          delete resolversRef.current.__init__
          initWaiter.reject(new Error(msg.error ?? 'Không thể khởi tạo môi trường chạy Python.'))
        }
      } else if (msg.type === 'single_result') {
        const waiter = resolversRef.current[msg.requestId]
        if (waiter) {
          if (waiter.timer) clearTimeout(waiter.timer)
          delete resolversRef.current[msg.requestId]
          waiter.resolve({
            timed_out: false,
            actual_output: msg.result?.actual_output ?? '',
            exception_type: msg.result?.exception_type ?? null,
            exception_message: msg.result?.exception_message ?? null,
            runtime_ms: msg.result?.runtime_ms ?? 0,
          })
        }
      }
    }

    w.onerror = (err) => {
      workerReadyRef.current = false
      setWorkerState('error')
      setWorkerLabel('Môi trường Python gặp sự cố')
      const initWaiter = resolversRef.current.__init__
      if (initWaiter?.reject) {
        delete resolversRef.current.__init__
        initWaiter.reject(new Error(err.message || 'Lỗi môi trường thực thi.'))
      }
    }

    w.postMessage({ type: 'init' })
  }, [])

  useEffect(() => {
    createWorkerInstance()
    return () => {
      if (workerRef.current) {
        try {
          workerRef.current.terminate()
        } catch {
          // Bỏ qua
        }
      }
    }
  }, [createWorkerInstance])

  const ensureWorkerReady = useCallback(async () => {
    if (workerReadyRef.current && workerRef.current) return
    if (!workerRef.current) {
      setWorkerState('loading')
      setWorkerLabel('Đang khởi động lại Python...')
      createWorkerInstance()
    }
    await new Promise<void>((resolve, reject) => {
      resolversRef.current.__init__ = {
        resolve: () => resolve(),
        reject,
      }
    })
  }, [createWorkerInstance])

  const preparePackagesInWorker = useCallback(
    async (sourceCode: string, extraCode = ''): Promise<void> => {
      await ensureWorkerReady()
      const combined = `${sourceCode}\n${extraCode}`
      const needsPkg = /^\s*(?:import|from)\s+(?:numpy|pandas|sklearn|scipy|sqlite3)\b/m.test(
        combined,
      )
      if (!needsPkg) return

      setWorkerState('loading')
      setWorkerLabel('Đang nạp thư viện Python (NumPy/Pandas/Sklearn)...')
      const requestId = `pkg_${++reqIdRef.current}`

      await new Promise<void>((resolve, reject) => {
        const timer = setTimeout(() => {
          delete resolversRef.current[requestId]
          reject(new Error('Nạp thư viện khoa học dữ liệu quá thời gian cho phép.'))
        }, 60_000)

        resolversRef.current[requestId] = {
          resolve: () => resolve(),
          reject,
          timer,
        }
        workerRef.current?.postMessage({
          type: 'prepare_packages',
          requestId,
          code: sourceCode,
          extraCode,
        })
      })
    },
    [ensureWorkerReady],
  )

  const runSingleInWorker = useCallback(
    async (
      sourceCode: string,
      inputData: string,
      forceStdin: boolean,
    ): Promise<WorkerSingleResult> => {
      await ensureWorkerReady()
      const requestId = `req_${++reqIdRef.current}`
      const limitMs = timeLimitSec * 1000

      return new Promise<WorkerSingleResult>((resolve) => {
        const timer = setTimeout(() => {
          delete resolversRef.current[requestId]
          setWorkerState('loading')
          setWorkerLabel('Đang khởi động lại...')
          createWorkerInstance()
          resolve({
            actual_output: '',
            exception_type: 'TimeoutError',
            exception_message: `Quá thời gian ${timeLimitSec} giây (kiểm tra lại vòng lặp).`,
            timed_out: true,
            runtime_ms: limitMs,
          })
        }, limitMs)

        resolversRef.current[requestId] = { resolve, timer }
        workerRef.current?.postMessage({
          type: 'run_single',
          requestId,
          code: sourceCode,
          inputData,
          forceStdin,
        })
      })
    },
    [createWorkerInstance, ensureWorkerReady, timeLimitSec],
  )

  const getTestSuite = useCallback(async () => {
    if (suiteCacheRef.current && suiteCacheRef.current.exercise_id === exerciseId) {
      return suiteCacheRef.current
    }
    const suite = await fetchCodingTestSuite(exerciseId)
    suiteCacheRef.current = suite
    return suite
  }, [exerciseId])

  const executeSampleWithCode = useCallback(
    async (src: string) => {
      setIsBusy(true)
      setBenchTab('tests')
      setGradedResult(null)
      try {
        const suite = await getTestSuite()
        const samples = suite.test_cases.filter((tc) => !tc.is_hidden)
        await preparePackagesInWorker(
          src,
          samples.map((tc) => tc.input_data || '').join('\n'),
        )
        setWorkerState('running')
        setWorkerLabel('Đang chạy thử...')

        const evaluated: CodingGradeResponse['test_results'] = []
        for (let i = 0; i < samples.length; i++) {
          const tc = samples[i]
          const res = await runSingleInWorker(src, tc.input_data || '', false)
          const actualNorm = normalizeOutput(res.actual_output)
          const expectedNorm = normalizeOutput(tc.expected_output)
          const passed = !res.timed_out && !res.exception_type && actualNorm === expectedNorm
          evaluated.push({
            index: i + 1,
            test_case_id: tc.id,
            description: tc.description || `Kiểm thử ${i + 1}`,
            is_hidden: false,
            passed,
            timed_out: res.timed_out,
            exception_type: res.exception_type,
            exception_message: res.exception_message,
            input_data: tc.input_data,
            expected_output: expectedNorm,
            actual_output: actualNorm,
            runtime_ms: res.runtime_ms,
          })
        }

        setSampleResults(evaluated)
        const firstFail = evaluated.findIndex((r) => !r.passed)
        setSelectedTestIdx(firstFail >= 0 ? firstFail : 0)
        if (workerReadyRef.current) {
          setWorkerState('ready')
          setWorkerLabel('Python sẵn sàng')
        }
      } catch (err) {
        toast.error(err instanceof Error ? err.message : 'Không thể chạy thử.')
      } finally {
        setIsBusy(false)
      }
    },
    [getTestSuite, preparePackagesInWorker, runSingleInWorker],
  )

  const executeSubmitWithCode = useCallback(
    async (src: string) => {
      setIsBusy(true)
      setBenchTab('tests')
      setSampleResults(null)
      try {
        const suite = await getTestSuite()
        await preparePackagesInWorker(
          src,
          suite.test_cases.map((tc) => tc.input_data || '').join('\n'),
        )
        setWorkerState('running')
        setWorkerLabel(`Đang chấm ${suite.test_cases.length} kiểm thử...`)

        const executionResults = []
        for (const tc of suite.test_cases) {
          const res = await runSingleInWorker(src, tc.input_data || '', false)
          executionResults.push({
            test_case_id: tc.id,
            actual_output: res.actual_output || '',
            exception_type: res.exception_type,
            exception_message: res.exception_message,
            timed_out: Boolean(res.timed_out),
            runtime_ms: res.runtime_ms || 0,
          })
        }

        if (workerReadyRef.current) {
          setWorkerState('ready')
          setWorkerLabel('Python sẵn sàng')
        }

        const graded = await submitMutation.mutateAsync({
          code: src,
          execution_results: executionResults,
        })
        setGradedResult(graded)
        const firstFail = graded.test_results.findIndex((r) => !r.passed)
        setSelectedTestIdx(firstFail >= 0 ? firstFail : 0)

        if (graded.all_passed) {
          toast.success(
            `Xuất sắc! Bạn vượt qua toàn bộ ${graded.passed_count}/${graded.total_count} kiểm thử.`,
          )
        } else {
          toast.warning(
            `Đạt ${graded.passed_count}/${graded.total_count} kiểm thử. Xem chi tiết bên dưới để sửa code.`,
          )
        }
      } catch (err) {
        toast.error(err instanceof Error ? err.message : 'Không thể nộp bài.')
      } finally {
        setIsBusy(false)
      }
    },
    [getTestSuite, preparePackagesInWorker, runSingleInWorker, submitMutation],
  )

  const handleRunCustom = async () => {
    setIsBusy(true)
    try {
      await preparePackagesInWorker(code)
      setWorkerState('running')
      setWorkerLabel('Đang chạy thử...')
      const res = await runSingleInWorker(code, customStdin, true)
      setCustomResult(res)
      if (workerReadyRef.current) {
        setWorkerState('ready')
        setWorkerLabel('Python sẵn sàng')
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Lỗi khi chạy code.')
    } finally {
      setIsBusy(false)
    }
  }

  const handleEditorKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault()
      e.stopPropagation()
      if (e.shiftKey) {
        void executeSubmitWithCode(code)
      } else {
        void executeSampleWithCode(code)
      }
    }
  }

  const {
    course,
    topic,
    exercise,
    sample_cases,
    hidden_count,
    state,
    sibling_exercises,
  } = data

  const liveBestRate = gradedResult
    ? Math.round(gradedResult.best_pass_rate * 100)
    : state
      ? Math.round(state.best_pass_rate * 100)
      : 0
  const liveAttemptCount = state?.attempt_count ?? (gradedResult ? 1 : 0)
  const isSolved = gradedResult ? gradedResult.all_passed : Boolean(state?.last_is_correct)

  const evaluatedList = gradedResult?.test_results ?? sampleResults
  const staticInitialTests = sample_cases.map((sc, idx) => ({
    index: idx + 1,
    test_case_id: sc.id,
    description: sc.description || `Kiểm thử ${idx + 1}`,
    is_hidden: false,
    passed: null as boolean | null,
    timed_out: false,
    exception_type: null as string | null,
    exception_message: null as string | null,
    input_data: sc.input_data,
    expected_output: sc.expected_output.trim(),
    actual_output: '' as string | null,
    runtime_ms: 0,
  }))
  const testBenchItems = evaluatedList ?? staticInitialTests
  const activeTest =
    testBenchItems[Math.min(selectedTestIdx, Math.max(0, testBenchItems.length - 1))] ?? null

  const friendlyDiag = gradedResult
    ? formatCodingDiagnosticFriendly(
        gradedResult.all_passed,
        gradedResult.passed_count,
        gradedResult.total_count,
        gradedResult.detected_error_type,
      )
    : null

  return (
    <div className="flex flex-col bg-ide-bg">
      {/* Thanh tiêu đề bài tập */}
      <div className="flex min-h-12 flex-wrap items-center justify-between gap-2 border-b border-slate-800 bg-ide-bar px-4 py-2 text-white">
        <div className="flex min-w-0 items-center gap-2">
          <BackButton
            fallbackTo={`/app/courses/${course.id}`}
            label="Quay lại"
            variant="dark"
            className="shrink-0"
          />
          <span aria-hidden="true" className="text-slate-600">
            /
          </span>
          <Link
            to={`/app/courses/${course.id}`}
            title={`Về lộ trình khóa ${course.title}`}
            className="hidden shrink-0 rounded-md px-2 py-1 text-xs font-medium text-slate-400 transition-colors hover:bg-white/10 hover:text-white sm:inline-flex"
          >
            {course.code}
          </Link>
          <span aria-hidden="true" className="hidden text-slate-600 sm:inline">
            /
          </span>
          <span className="min-w-0 truncate text-sm font-semibold text-white">
            {exercise.title}
          </span>
        </div>

        {/* Danh sách bài tập cùng chương */}
        <nav aria-label="Bài tập cùng chương" className="flex items-center gap-1.5">
          {sibling_exercises.map((sib, idx) => {
            const isCurrent = sib.id === exercise.id
            return (
              <Link
                key={sib.id}
                to={`/app/courses/${course.id}/topics/${topic.id}/coding/${sib.id}`}
                aria-current={isCurrent ? 'page' : undefined}
                title={sib.title}
                className={cn(
                  'grid size-8 place-items-center rounded-md font-mono text-xs font-bold transition-colors',
                  isCurrent
                    ? 'bg-primary text-white shadow-xs'
                    : sib.is_solved
                      ? 'border border-emerald-400/40 bg-ide-control text-emerald-300 hover:bg-slate-700'
                      : 'bg-ide-control text-slate-200 hover:bg-slate-700',
                )}
              >
                {sib.is_solved && !isCurrent ? (
                  <IconCheck size={14} aria-hidden="true" />
                ) : (
                  idx + 1
                )}
              </Link>
            )
          })}
        </nav>
      </div>

      {/* Chuyển đổi Đề bài / Viết code trên mobile (< lg) để không bao giờ bị chật hay cắt nút */}
      <div className="grid grid-cols-2 border-b border-slate-800 bg-ide-bar p-1.5 lg:hidden">
        <button
          type="button"
          onClick={() => setMobilePane('problem')}
          className={cn(
            'inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-lg py-2 text-sm font-semibold transition-colors',
            mobilePane === 'problem' ? 'bg-primary text-white' : 'text-slate-300',
          )}
        >
          <IconFileDescription size={16} aria-hidden="true" />
          <span>Đề bài</span>
        </button>
        <button
          type="button"
          onClick={() => setMobilePane('code')}
          className={cn(
            'inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-lg py-2 text-sm font-semibold transition-colors',
            mobilePane === 'code' ? 'bg-primary text-white' : 'text-slate-300',
          )}
        >
          <IconCode size={16} aria-hidden="true" />
          <span>Viết code &amp; Chạy</span>
        </button>
      </div>

      {/* Khung làm việc 2 cột trên Desktop / 1 cột chọn tab trên Mobile */}
      <div className="grid min-h-[calc(100dvh-116px)] grid-cols-1 lg:h-[calc(100dvh-112px)] lg:grid-cols-12">
        {/* CỘT TRÁI: Đề bài */}
        {!editorExpanded ? (
          <div
            className={cn(
              'min-h-80 overflow-hidden bg-surface lg:col-span-5 lg:flex lg:h-full',
              mobilePane === 'problem' ? 'flex' : 'hidden',
            )}
          >
            <aside
              role="tablist"
              aria-label="Mục bài tập"
              className="flex w-[72px] shrink-0 flex-col items-stretch gap-1.5 border-r border-border bg-subtle/60 px-1.5 py-2.5"
            >
              {(
                [
                  {
                    id: 'problem',
                    label: 'Đề bài',
                    shortLabel: 'Đề bài',
                    icon: <IconFileDescription size={19} aria-hidden="true" />,
                  },
                  {
                    id: 'hints',
                    label: 'Gợi ý',
                    shortLabel: 'Gợi ý',
                    icon: <IconBulb size={19} aria-hidden="true" />,
                  },
                  {
                    id: 'progress',
                    label: 'Kết quả của bạn',
                    shortLabel: 'Kết quả',
                    icon: <IconHistory size={19} aria-hidden="true" />,
                  },
                  {
                    id: 'help',
                    label: 'Phím tắt',
                    shortLabel: 'Phím tắt',
                    icon: <IconHelp size={19} aria-hidden="true" />,
                  },
                ] as const
              ).map((item) => {
                const active = railTab === item.id
                return (
                  <button
                    key={item.id}
                    role="tab"
                    type="button"
                    aria-selected={active}
                    aria-label={item.label}
                    title={item.label}
                    onClick={() => setRailTab(item.id)}
                    className={cn(
                      'flex cursor-pointer flex-col items-center justify-center gap-1 rounded-lg px-1 py-2 text-center transition-colors',
                      active
                        ? 'bg-primary text-primary-foreground shadow-2xs'
                        : 'text-muted hover:bg-subtle hover:text-foreground',
                    )}
                  >
                    {item.icon}
                    <span className="text-[11px] font-medium leading-tight">
                      {item.shortLabel}
                    </span>
                  </button>
                )
              })}
            </aside>

            <div className="min-w-0 flex-1 overflow-y-auto p-5 text-foreground">
              {railTab === 'problem' ? (
                <div className="space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border pb-3">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge variant="primary">
                        {formatDifficultyLabel(
                          exercise.difficulty_weight,
                          exercise.difficulty_label,
                        )}
                      </Badge>
                      {isSolved ? (
                        <Badge variant="success">
                          <IconCircleCheck size={14} aria-hidden="true" />
                          <span>Đã hoàn thành</span>
                        </Badge>
                      ) : null}
                    </div>
                    <span className="text-xs text-muted">
                      Giới hạn {exercise.time_limit_sec} giây
                    </span>
                  </div>

                  <MarkdownContent content={exercise.problem_md} />

                  <div className="border-t border-border pt-3">
                    <WhyDisclosure
                      label="Thông tin chấm bài"
                      points={[
                        `Có ${sample_cases.length} kiểm thử mẫu và ${hidden_count} kiểm thử ẩn.`,
                        `Mỗi lần chạy tối đa ${exercise.time_limit_sec} giây.`,
                        'Bạn có thể bấm "Chạy thử" thoải mái trước khi bấm "Nộp bài".',
                      ]}
                    />
                  </div>

                  <div className="pt-2 lg:hidden">
                    <Button
                      variant="primary"
                      className="w-full"
                      onClick={() => setMobilePane('code')}
                    >
                      <IconCode size={17} aria-hidden="true" />
                      <span>Chuyển sang khung viết code</span>
                    </Button>
                  </div>
                </div>
              ) : null}

              {railTab === 'hints' ? (
                <div className="space-y-4">
                  <h2 className="text-base font-bold text-foreground">Gợi ý làm bài</h2>
                  {exercise.hint_level_1 || exercise.hint_level_2 ? (
                    <div className="space-y-3">
                      {exercise.hint_level_1 ? (
                        <div className="space-y-2">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => setShowHint1((v) => !v)}
                          >
                            <IconBulb size={16} aria-hidden="true" />
                            <span>{showHint1 ? 'Ẩn gợi ý 1' : 'Xem gợi ý 1'}</span>
                          </Button>
                          {showHint1 ? (
                            <Alert tone="info" title="Gợi ý 1">
                              {exercise.hint_level_1}
                            </Alert>
                          ) : null}
                        </div>
                      ) : null}

                      {exercise.hint_level_2 ? (
                        <div className="space-y-2">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => setShowHint2((v) => !v)}
                          >
                            <IconBulb size={16} aria-hidden="true" />
                            <span>{showHint2 ? 'Ẩn gợi ý 2' : 'Xem gợi ý 2'}</span>
                          </Button>
                          {showHint2 ? (
                            <Alert tone="warning" title="Gợi ý 2">
                              {exercise.hint_level_2}
                            </Alert>
                          ) : null}
                        </div>
                      ) : null}
                    </div>
                  ) : (
                    <p className="text-sm text-muted">
                      Bài này chưa có gợi ý thêm. Hãy xem kỹ các kiểm thử mẫu ở khung kết quả.
                    </p>
                  )}
                </div>
              ) : null}

              {railTab === 'progress' ? (
                <div className="space-y-4">
                  <h2 className="text-base font-bold text-foreground">Kết quả bài tập này</h2>
                  <div className="grid grid-cols-3 gap-2.5 text-center">
                    <div className="rounded-lg border border-border bg-subtle/60 p-3">
                      <p className="font-mono text-lg font-bold text-success-fg">
                        {liveBestRate}%
                      </p>
                      <p className="text-xs text-muted">Đạt cao nhất</p>
                    </div>
                    <div className="rounded-lg border border-border bg-subtle/60 p-3">
                      <p className="font-mono text-lg font-bold text-foreground">
                        {liveAttemptCount}
                      </p>
                      <p className="text-xs text-muted">Lần đã nộp</p>
                    </div>
                    <div className="rounded-lg border border-border bg-subtle/60 p-3">
                      <p className="text-sm font-bold text-primary">
                        {isSolved ? 'Đã đạt' : 'Chưa đạt'}
                      </p>
                      <p className="mt-0.5 text-xs text-muted">Trạng thái</p>
                    </div>
                  </div>
                  <p className="text-sm leading-relaxed text-muted">
                    Bấm <strong>Chạy thử</strong> để kiểm tra nhanh trên dữ liệu mẫu. Khi code đã chạy đúng, bấm <strong>Nộp bài</strong> để chấm toàn bộ kiểm thử.
                  </p>
                </div>
              ) : null}

              {railTab === 'help' ? (
                <div className="space-y-3 text-sm">
                  <h2 className="text-base font-bold text-foreground">Phím tắt nhanh</h2>
                  <ul className="space-y-2.5 text-sm text-muted">
                    <li>
                      <code className="rounded bg-subtle px-2 py-0.5 font-mono text-xs text-foreground">
                        Ctrl + Enter
                      </code>{' '}
                      — Chạy thử với dữ liệu mẫu
                    </li>
                    <li>
                      <code className="rounded bg-subtle px-2 py-0.5 font-mono text-xs text-foreground">
                        Ctrl + Shift + Enter
                      </code>{' '}
                      — Nộp bài và chấm toàn bộ kiểm thử
                    </li>
                  </ul>
                </div>
              ) : null}
            </div>
          </div>
        ) : null}

        {/* CỘT PHẢI: Trình soạn thảo Code + Kiểm thử */}
        <div
          className={cn(
            'flex flex-col overflow-hidden bg-ide-editor lg:flex',
            editorExpanded ? 'lg:col-span-12' : 'lg:col-span-7',
            mobilePane === 'code' ? 'flex min-h-[calc(100dvh-160px)]' : 'hidden',
          )}
        >
          {/* Thanh công cụ Editor: min-h-12 tự giãn theo nội dung, KHÔNG bao giờ che nút trên 375px */}
          <div className="flex min-h-12 shrink-0 flex-wrap items-center justify-between gap-2 border-b border-slate-800 bg-ide-bg px-3 py-2 text-xs text-slate-200">
            <div className="flex items-center gap-2">
              <button
                type="button"
                aria-label={editorExpanded ? 'Thu nhỏ khung code' : 'Mở rộng khung code'}
                title={editorExpanded ? 'Hiện lại đề bài' : 'Mở rộng khung code'}
                onClick={() => setEditorExpanded((v) => !v)}
                className="hidden size-8 cursor-pointer place-items-center rounded-md border border-slate-700 bg-ide-control text-slate-200 hover:bg-slate-700 lg:grid"
              >
                {editorExpanded ? (
                  <IconArrowsMinimize size={15} aria-hidden="true" />
                ) : (
                  <IconArrowsMaximize size={15} aria-hidden="true" />
                )}
              </button>

              <span className="inline-flex h-8 items-center rounded-md border border-slate-700 bg-ide-control px-2.5 font-mono text-xs font-semibold text-slate-100">
                Python 3
              </span>

              <button
                type="button"
                disabled={isBusy}
                onClick={() => setCode(exercise.starter_code)}
                title="Đặt lại code mẫu"
                className="inline-flex h-8 cursor-pointer items-center gap-1.5 rounded-md border border-slate-700 bg-ide-control px-2.5 text-xs font-medium text-slate-200 hover:bg-slate-700 disabled:opacity-50"
              >
                <IconRotate2 size={14} aria-hidden="true" />
                <span className="hidden sm:inline">Đặt lại</span>
              </button>

              <select
                aria-label="Màu nền khung code"
                value={editorTheme}
                onChange={(e) => setEditorTheme(e.target.value as 'dark' | 'light')}
                className="h-8 cursor-pointer rounded-md border border-slate-700 bg-ide-control px-2 text-xs text-slate-100"
              >
                <option value="dark">Nền tối</option>
                <option value="light">Nền sáng</option>
              </select>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={isBusy}
                onClick={() => void executeSampleWithCode(code)}
                title="Chạy thử mẫu (Ctrl+Enter)"
                className="inline-flex h-9 cursor-pointer items-center gap-1.5 rounded-lg border border-slate-500 bg-ide-control px-3.5 text-sm font-semibold text-white transition-colors hover:bg-slate-700 disabled:opacity-55"
              >
                <IconPlayerPlay size={15} aria-hidden="true" />
                <span>Chạy thử</span>
              </button>

              <button
                type="button"
                disabled={isBusy || submitMutation.isPending}
                onClick={() => void executeSubmitWithCode(code)}
                title="Nộp bài & chấm toàn bộ kiểm thử (Ctrl+Shift+Enter)"
                className="inline-flex h-9 cursor-pointer items-center gap-1.5 rounded-lg bg-success px-4 text-sm font-semibold text-white shadow-xs transition-colors hover:bg-success-hover disabled:opacity-55"
              >
                <IconCloudUpload size={16} aria-hidden="true" />
                <span>Nộp bài</span>
              </button>
            </div>
          </div>

          {/* Vùng CodeMirror 6 */}
          <div
            onKeyDownCapture={handleEditorKeyDown}
            className={cn(
              'min-h-56 flex-1 overflow-auto',
              editorTheme === 'dark' ? 'bg-ide-editor' : 'bg-white',
            )}
          >
            <CodeMirror
              value={code}
              height="100%"
              className="h-full text-sm"
              theme={editorTheme}
              extensions={[python()]}
              onChange={(val) => setCode(val)}
              basicSetup={{
                lineNumbers: true,
                foldGutter: false,
                highlightActiveLine: true,
                indentOnInput: true,
                bracketMatching: true,
                tabSize: 4,
              }}
            />
          </div>

          {/* Khung Kiểm thử bên dưới */}
          <div className="flex h-64 shrink-0 flex-col border-t border-slate-700 bg-ide-panel text-slate-200">
            <div className="flex min-h-10 shrink-0 flex-wrap items-center justify-between gap-2 border-b border-slate-700/80 bg-ide-bg px-3 py-1 text-xs">
              <div role="tablist" aria-label="Bảng kết quả" className="flex items-center gap-4">
                <button
                  role="tab"
                  type="button"
                  aria-selected={benchTab === 'tests'}
                  onClick={() => setBenchTab('tests')}
                  className={cn(
                    'cursor-pointer py-1.5 text-xs font-bold tracking-wide',
                    benchTab === 'tests'
                      ? 'border-b-2 border-white text-white'
                      : 'text-slate-400 hover:text-slate-200',
                  )}
                >
                  Kiểm thử ({testBenchItems.length})
                </button>
                <button
                  role="tab"
                  type="button"
                  aria-selected={benchTab === 'console'}
                  onClick={() => setBenchTab('console')}
                  className={cn(
                    'cursor-pointer py-1.5 text-xs font-bold tracking-wide',
                    benchTab === 'console'
                      ? 'border-b-2 border-white text-white'
                      : 'text-slate-400 hover:text-slate-200',
                  )}
                >
                  Chạy dữ liệu riêng
                </button>
              </div>

              <span
                className={cn(
                  'inline-flex items-center gap-1.5 text-xs font-medium',
                  workerState === 'ready'
                    ? 'text-emerald-300'
                    : workerState === 'error'
                      ? 'text-rose-300'
                      : 'text-amber-300',
                )}
              >
                <span aria-hidden="true">●</span>
                <span>{workerLabel}</span>
              </span>
            </div>

            {benchTab === 'tests' ? (
              <>
                {/* Thông báo kết quả ngắn gọn, dễ hiểu */}
                <div
                  className={cn(
                    'shrink-0 border-b border-slate-700/70 px-3.5 py-2 text-sm',
                    gradedResult
                      ? gradedResult.all_passed
                        ? 'bg-emerald-950/70 text-emerald-100'
                        : 'bg-rose-950/70 text-rose-100'
                      : sampleResults
                        ? sampleResults.every((r) => r.passed)
                          ? 'bg-emerald-950/60 text-emerald-100'
                          : 'bg-amber-950/60 text-amber-100'
                        : 'bg-ide-control/60 text-slate-200',
                  )}
                >
                  {friendlyDiag ? (
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <p className="font-semibold">{friendlyDiag.headline}</p>
                        <p className="text-xs opacity-90">{friendlyDiag.suggestion}</p>
                      </div>
                      {gradedResult?.all_passed ? (
                        <Link
                          to={`/app/courses/${course.id}`}
                          className="inline-flex items-center gap-1.5 rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-emerald-500"
                        >
                          <span>Về lộ trình học tiếp →</span>
                        </Link>
                      ) : null}
                    </div>
                  ) : sampleResults ? (
                    <p>
                      <strong>
                        Chạy thử: đạt {sampleResults.filter((r) => r.passed).length}/
                        {sampleResults.length} mẫu.
                      </strong>{' '}
                      <span className="text-xs opacity-90">
                        Bấm &ldquo;Nộp bài&rdquo; khi bạn đã sẵn sàng chấm điểm.
                      </span>
                    </p>
                  ) : (
                    <p className="text-xs text-slate-300">
                      Bấm &ldquo;Chạy thử&rdquo; để xem kết quả trên các kiểm thử mẫu.
                    </p>
                  )}
                </div>

                {/* Danh sách kiểm thử & chi tiết */}
                <div className="flex min-h-0 flex-1">
                  <div className="w-32 shrink-0 overflow-y-auto border-r border-slate-700/80 bg-ide-bg sm:w-36">
                    {testBenchItems.map((tc, idx) => {
                      const selected = idx === selectedTestIdx
                      return (
                        <button
                          key={`${tc.test_case_id}-${tc.index}`}
                          type="button"
                          onClick={() => setSelectedTestIdx(idx)}
                          className={cn(
                            'flex w-full cursor-pointer items-center justify-between px-3 py-2.5 text-left text-xs font-medium transition-colors',
                            selected
                              ? 'bg-ide-control font-bold text-white'
                              : 'text-slate-300 hover:bg-white/5',
                          )}
                        >
                          <span className="truncate">Kiểm thử {tc.index}</span>
                          {tc.is_hidden ? (
                            <IconLock
                              size={14}
                              aria-hidden="true"
                              className={
                                tc.passed === true
                                  ? 'text-emerald-400'
                                  : tc.passed === false
                                    ? 'text-rose-400'
                                    : 'text-slate-400'
                              }
                            />
                          ) : tc.passed === true ? (
                            <IconCircleCheck
                              size={15}
                              aria-hidden="true"
                              className="shrink-0 text-emerald-400"
                            />
                          ) : tc.passed === false ? (
                            <IconCircleX
                              size={15}
                              aria-hidden="true"
                              className="shrink-0 text-rose-400"
                            />
                          ) : null}
                        </button>
                      )
                    })}
                  </div>

                  <div className="min-w-0 flex-1 overflow-y-auto p-3.5 text-sm">
                    {activeTest ? (
                      activeTest.is_hidden ? (
                        <div className="space-y-1.5">
                          <p className="font-semibold text-white">
                            Kiểm thử ẩn #{activeTest.index}
                          </p>
                          <p className="text-sm text-slate-200">
                            {activeTest.passed
                              ? 'Đã vượt qua kiểm thử này.'
                              : activeTest.timed_out || activeTest.exception_type
                                ? summarizePythonError(
                                    activeTest.exception_type,
                                    activeTest.exception_message,
                                    activeTest.timed_out,
                                    timeLimitSec,
                                  )
                                : 'Kết quả chưa khớp với trường hợp kiểm thử ẩn. Hãy kiểm tra thêm các giá trị biên.'}
                          </p>
                        </div>
                      ) : (
                        <dl className="grid grid-cols-1 gap-y-2 text-xs sm:grid-cols-12 sm:text-sm">
                          <dt className="text-slate-400 sm:col-span-4">Đầu vào</dt>
                          <dd className="font-mono whitespace-pre-wrap text-slate-100 sm:col-span-8">
                            {activeTest.input_data || '(Không có)'}
                          </dd>

                          <dt className="text-slate-400 sm:col-span-4">Kết quả của bạn</dt>
                          <dd
                            className={cn(
                              'font-mono whitespace-pre-wrap sm:col-span-8',
                              activeTest.passed === false ? 'text-rose-300' : 'text-emerald-300',
                            )}
                          >
                            {activeTest.timed_out || activeTest.exception_type
                              ? summarizePythonError(
                                  activeTest.exception_type,
                                  activeTest.exception_message,
                                  activeTest.timed_out,
                                  timeLimitSec,
                                )
                              : activeTest.actual_output || '(Chưa chạy)'}
                          </dd>

                          <dt className="text-slate-400 sm:col-span-4">Kết quả mong đợi</dt>
                          <dd className="font-mono whitespace-pre-wrap text-slate-100 sm:col-span-8">
                            {activeTest.expected_output ?? ''}
                          </dd>
                        </dl>
                      )
                    ) : (
                      <p className="text-slate-400">Chưa có kiểm thử.</p>
                    )}
                  </div>
                </div>
              </>
            ) : (
              <div className="grid flex-1 grid-cols-1 gap-3 overflow-y-auto p-3 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-300">Dữ liệu nhập vào</span>
                    <button
                      type="button"
                      disabled={isBusy}
                      onClick={() => void handleRunCustom()}
                      className="inline-flex cursor-pointer items-center gap-1 rounded-md bg-primary px-3 py-1 text-xs font-semibold text-white hover:bg-primary-hover disabled:opacity-50"
                    >
                      <IconTerminal2 size={14} aria-hidden="true" />
                      <span>Chạy thử</span>
                    </button>
                  </div>
                  <Textarea
                    value={customStdin}
                    onChange={(e) => setCustomStdin(e.target.value)}
                    placeholder="Nhập dữ liệu đầu vào..."
                    className="min-h-24 border-slate-700 bg-ide-bg font-mono text-xs text-slate-100"
                  />
                </div>
                <div className="space-y-1.5">
                  <span className="text-xs font-semibold text-slate-300">Kết quả in ra</span>
                  <pre className="min-h-24 overflow-auto rounded-md border border-slate-700 bg-ide-bg p-2.5 font-mono text-xs text-slate-100">
                    {customResult
                      ? customResult.timed_out || customResult.exception_type
                        ? summarizePythonError(
                            customResult.exception_type,
                            customResult.exception_message,
                            customResult.timed_out,
                            timeLimitSec,
                          )
                        : customResult.actual_output || '(Không có dữ liệu in ra)'
                      : 'Bấm "Chạy thử" để xem kết quả.'}
                  </pre>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
