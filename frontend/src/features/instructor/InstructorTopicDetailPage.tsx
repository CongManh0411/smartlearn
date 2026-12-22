import {
  IconArrowLeft,
  IconBook,
  IconChecklist,
  IconCode,
  IconEdit,
  IconPlus,
  IconTrash,
} from '@tabler/icons-react'
import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { toast } from 'sonner'

import { ApiError } from '@/api/client'
import {
  type InstructorTopicDetailData,
  useInstructorMutations,
  useInstructorTopicDetail,
} from '@/api/instructor'
import { Alert } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog, DialogContent } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { MarkdownContent } from '@/components/ui/markdown'
import { Select } from '@/components/ui/select'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Textarea } from '@/components/ui/textarea'
import {
  formatDifficultyLabel,
  formatErrorTypeLabel,
  formatQuestionTypeLabel,
  formatSkillLabel,
} from '@/lib/learner-copy'

interface OptionSlot {
  key: 'A' | 'B' | 'C' | 'D'
  text: string
  distractor_error_type: string
}

interface TestCaseRow {
  input_data: string
  expected_output: string
  description: string
  is_hidden: boolean
}

const DEFAULT_SLOTS: OptionSlot[] = [
  { key: 'A', text: '', distractor_error_type: '' },
  { key: 'B', text: '', distractor_error_type: '' },
  { key: 'C', text: '', distractor_error_type: '' },
  { key: 'D', text: '', distractor_error_type: '' },
]

export function InstructorTopicDetailPage() {
  const params = useParams()
  const topicId = Number(params.topicId)
  const { data, isLoading, error } = useInstructorTopicDetail(topicId)

  if (isLoading) {
    return (
      <div role="status" aria-label="Đang tải nội dung chương" className="space-y-4">
        <Skeleton className="h-28 w-full rounded-xl" />
        <Skeleton className="h-80 w-full rounded-xl" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <Alert tone="danger" title="Không thể tải chi tiết chương học">
        {error instanceof ApiError ? error.message : 'Đã xảy ra lỗi kết nối máy chủ.'}
      </Alert>
    )
  }

  return <TopicContentWorkspace data={data} />
}

function TopicContentWorkspace({ data }: { data: InstructorTopicDetailData }) {
  const { course, topic, prerequisites, meta_options, lessons, questions, exercises } = data
  const {
    createLesson,
    updateLesson,
    deleteLesson,
    createQuestion,
    updateQuestion,
    deleteQuestion,
    createExercise,
    updateExercise,
    deleteExercise,
  } = useInstructorMutations()

  // --- Bài giảng ---
  const [lessonModalOpen, setLessonModalOpen] = useState(false)
  const [editingLessonId, setEditingLessonId] = useState<number | null>(null)
  const [lTitle, setLTitle] = useState('')
  const [lOrder, setLOrder] = useState(1)
  const [lMinutes, setLMinutes] = useState(10)
  const [lContent, setLContent] = useState('')

  const openNewLesson = () => {
    setEditingLessonId(null)
    setLTitle('')
    setLOrder(lessons.length + 1)
    setLMinutes(10)
    setLContent(`# ${topic.title}\n\nNội dung bài giảng kèm ví dụ Python...`)
    setLessonModalOpen(true)
  }

  const openEditLesson = (l: InstructorTopicDetailData['lessons'][number]) => {
    setEditingLessonId(l.id)
    setLTitle(l.title)
    setLOrder(l.order_index)
    setLMinutes(l.estimated_minutes)
    setLContent(l.content_md)
    setLessonModalOpen(true)
  }

  const handleSaveLesson = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      if (editingLessonId) {
        const res = await updateLesson.mutateAsync({
          lessonId: editingLessonId,
          title: lTitle,
          content_md: lContent,
          order_index: Number(lOrder) || 1,
          estimated_minutes: Number(lMinutes) || 10,
        })
        toast.success(res.message)
      } else {
        const res = await createLesson.mutateAsync({
          topicId: topic.id,
          title: lTitle,
          content_md: lContent,
          order_index: Number(lOrder) || 1,
          estimated_minutes: Number(lMinutes) || 10,
        })
        toast.success(res.message)
      }
      setLessonModalOpen(false)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể lưu bài giảng.')
    }
  }

  // --- Câu hỏi ---
  const [qModalOpen, setQModalOpen] = useState(false)
  const [editingQId, setEditingQId] = useState<number | null>(null)
  const [qType, setQType] = useState('concept_mcq')
  const [qSkill, setQSkill] = useState('theory')
  const [qWeight, setQWeight] = useState(1)
  const [qPrimaryErr, setQPrimaryErr] = useState('concept')
  const [qPrompt, setQPrompt] = useState('')
  const [qCodeSnippet, setQCodeSnippet] = useState('')
  const [qSlots, setQSlots] = useState<OptionSlot[]>(DEFAULT_SLOTS)
  const [qCorrect, setQCorrect] = useState('A')
  const [qExplanation, setQExplanation] = useState('')

  const openNewQuestion = () => {
    setEditingQId(null)
    setQType('concept_mcq')
    setQSkill('theory')
    setQWeight(1)
    setQPrimaryErr('concept')
    setQPrompt('')
    setQCodeSnippet('')
    setQSlots(DEFAULT_SLOTS.map((s) => ({ ...s })))
    setQCorrect('A')
    setQExplanation('')
    setQModalOpen(true)
  }

  const openEditQuestion = (q: InstructorTopicDetailData['questions'][number]) => {
    setEditingQId(q.id)
    setQType(q.question_type)
    setQSkill(q.skill_dimension)
    setQWeight(q.difficulty_weight)
    setQPrimaryErr(q.primary_error_type)
    setQPrompt(q.prompt_md)
    setQCodeSnippet(q.code_snippet ?? '')
    const map = new Map(q.options.map((o) => [o.key.toUpperCase(), o]))
    setQSlots(
      (['A', 'B', 'C', 'D'] as const).map((k) => ({
        key: k,
        text: map.get(k)?.text ?? '',
        distractor_error_type: map.get(k)?.distractor_error_type ?? '',
      })),
    )
    setQCorrect(q.correct_answer)
    setQExplanation(q.explanation_md ?? '')
    setQModalOpen(true)
  }

  const handleSaveQuestion = async (e: React.FormEvent) => {
    e.preventDefault()
    const body = {
      question_type: qType,
      skill_dimension: qSkill,
      difficulty_weight: Number(qWeight) || 1,
      primary_error_type: qPrimaryErr,
      prompt_md: qPrompt,
      code_snippet: qCodeSnippet || undefined,
      options: qSlots.map((s) => ({
        key: s.key,
        text: s.text,
        distractor_error_type: s.distractor_error_type || null,
      })),
      correct_answer: qCorrect,
      explanation_md: qExplanation || undefined,
    }
    try {
      if (editingQId) {
        const res = await updateQuestion.mutateAsync({ questionId: editingQId, ...body })
        toast.success(res.message)
      } else {
        const res = await createQuestion.mutateAsync({ topicId: topic.id, ...body })
        toast.success(res.message)
      }
      setQModalOpen(false)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể lưu câu hỏi.')
    }
  }

  // --- Bài tập viết code ---
  const [exModalOpen, setExModalOpen] = useState(false)
  const [editingExId, setEditingExId] = useState<number | null>(null)
  const [exTitle, setExTitle] = useState('')
  const [exProblem, setExProblem] = useState('')
  const [exStarter, setExStarter] = useState('')
  const [exSolution, setExSolution] = useState('')
  const [exWeight, setExWeight] = useState(2)
  const [exErr, setExErr] = useState('application')
  const [exTimeLimit, setExTimeLimit] = useState(3)
  const [exHint1, setExHint1] = useState('')
  const [exHint2, setExHint2] = useState('')
  const [exCases, setExCases] = useState<TestCaseRow[]>([
    {
      input_data: 'print(solve(10))',
      expected_output: '20',
      description: 'Kiểm thử cơ bản',
      is_hidden: false,
    },
  ])

  const openNewExercise = () => {
    setEditingExId(null)
    setExTitle('')
    setExProblem('')
    setExStarter('def solve(x):\n    pass\n')
    setExSolution('')
    setExWeight(2)
    setExErr('application')
    setExTimeLimit(3)
    setExHint1('')
    setExHint2('')
    setExCases([
      {
        input_data: 'print(solve(10))',
        expected_output: '20',
        description: 'Trường hợp mẫu',
        is_hidden: false,
      },
      {
        input_data: 'print(solve(0))',
        expected_output: '0',
        description: 'Giá trị biên ẩn',
        is_hidden: true,
      },
    ])
    setExModalOpen(true)
  }

  const openEditExercise = (ex: InstructorTopicDetailData['exercises'][number]) => {
    setEditingExId(ex.id)
    setExTitle(ex.title)
    setExProblem(ex.problem_md)
    setExStarter(ex.starter_code)
    setExSolution(ex.solution_code)
    setExWeight(ex.difficulty_weight)
    setExErr(ex.primary_error_type)
    setExTimeLimit(ex.time_limit_sec)
    setExHint1(ex.hint_level_1)
    setExHint2(ex.hint_level_2)
    setExCases(
      ex.test_cases.map((tc) => ({
        input_data: tc.input_data,
        expected_output: tc.expected_output,
        description: tc.description,
        is_hidden: tc.is_hidden,
      })),
    )
    setExModalOpen(true)
  }

  const handleSaveExercise = async (e: React.FormEvent) => {
    e.preventDefault()
    const body = {
      title: exTitle,
      problem_md: exProblem,
      starter_code: exStarter,
      solution_code: exSolution || undefined,
      difficulty_weight: Number(exWeight) || 2,
      primary_error_type: exErr,
      time_limit_sec: Number(exTimeLimit) || 3,
      hint_level_1: exHint1 || undefined,
      hint_level_2: exHint2 || undefined,
      test_cases: exCases,
    }
    try {
      if (editingExId) {
        const res = await updateExercise.mutateAsync({ exerciseId: editingExId, ...body })
        toast.success(res.message)
      } else {
        const res = await createExercise.mutateAsync({ topicId: topic.id, ...body })
        toast.success(res.message)
      }
      setExModalOpen(false)
    } catch (err) {
      toast.error(err instanceof ApiError ? err.message : 'Không thể lưu bài tập viết code.')
    }
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Link
          to={`/app/instructor/courses/${course.id}`}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-primary"
        >
          <IconArrowLeft size={16} aria-hidden="true" />
          <span>{course.title}</span>
        </Link>

        <div className="flex flex-wrap items-center gap-2.5">
          <Badge variant="neutral" className="font-mono">
            {topic.code}
          </Badge>
          <h1 className="text-2xl font-extrabold tracking-tight text-foreground">{topic.title}</h1>
        </div>

        {topic.description ? <p className="text-sm text-muted">{topic.description}</p> : null}
        {prerequisites.length > 0 ? (
          <p className="text-sm text-muted">
            Học sau chương: {prerequisites.map((p) => p.title).join(', ')}
          </p>
        ) : null}
      </div>

      {/* 3 Tab nội dung gọn gàng */}
      <Tabs defaultValue="lessons">
        <TabsList>
          <TabsTrigger value="lessons">
            <IconBook size={16} aria-hidden="true" />
            <span>Bài giảng ({lessons.length})</span>
          </TabsTrigger>
          <TabsTrigger value="questions">
            <IconChecklist size={16} aria-hidden="true" />
            <span>Câu hỏi trắc nghiệm ({questions.length})</span>
          </TabsTrigger>
          <TabsTrigger value="exercises">
            <IconCode size={16} aria-hidden="true" />
            <span>Bài tập viết code ({exercises.length})</span>
          </TabsTrigger>
        </TabsList>

        {/* TAB 1: Bài giảng */}
        <TabsContent value="lessons">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader className="flex-row flex-wrap items-center justify-between gap-2">
              <CardTitle>Danh sách bài giảng</CardTitle>
              <Button size="sm" onClick={openNewLesson}>
                <IconPlus size={16} aria-hidden="true" />
                <span>Thêm bài giảng</span>
              </Button>
            </CardHeader>
            <CardContent className="divide-y divide-border p-0">
              {lessons.length > 0 ? (
                lessons.map((l) => (
                  <div
                    key={l.id}
                    className="flex flex-wrap items-center justify-between gap-3 px-5 py-4"
                  >
                    <div>
                      <p className="text-sm font-bold text-foreground">
                        {l.order_index}. {l.title}
                      </p>
                      <p className="text-xs text-muted">Thời lượng đọc: {l.estimated_minutes} phút</p>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <Button variant="outline" size="sm" onClick={() => openEditLesson(l)}>
                        <IconEdit size={15} aria-hidden="true" />
                        <span>Chỉnh sửa</span>
                      </Button>
                      <Button
                        variant="outline"
                        size="icon"
                        className="text-danger-fg hover:bg-danger-soft"
                        aria-label={`Xóa bài giảng ${l.title}`}
                        onClick={async () => {
                          if (!window.confirm(`Xóa bài giảng '${l.title}'?`)) return
                          try {
                            const res = await deleteLesson.mutateAsync(l.id)
                            toast.success(res.message)
                          } catch {
                            toast.error('Không thể xóa bài giảng.')
                          }
                        }}
                      >
                        <IconTrash size={15} aria-hidden="true" />
                      </Button>
                    </div>
                  </div>
                ))
              ) : (
                <p className="p-6 text-center text-sm text-muted">
                  Chưa có bài giảng nào trong chương này.
                </p>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* TAB 2: Câu hỏi */}
        <TabsContent value="questions">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader className="flex-row flex-wrap items-center justify-between gap-2">
              <CardTitle>Ngân hàng câu hỏi</CardTitle>
              <Button size="sm" onClick={openNewQuestion}>
                <IconPlus size={16} aria-hidden="true" />
                <span>Thêm câu hỏi</span>
              </Button>
            </CardHeader>
            <CardContent className="divide-y divide-border p-0">
              {questions.length > 0 ? (
                questions.map((q) => (
                  <div
                    key={q.id}
                    className="flex flex-wrap items-start justify-between gap-3 px-5 py-4"
                  >
                    <div className="min-w-0 flex-1 space-y-1.5">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <Badge variant="primary">
                          {formatQuestionTypeLabel(q.question_type, q.question_type_label)}
                        </Badge>
                        <Badge variant="neutral">{formatSkillLabel(q.skill_dimension)}</Badge>
                        <Badge variant="outline">
                          {formatDifficultyLabel(q.difficulty_weight, q.difficulty_label)}
                        </Badge>
                        <Badge variant="danger">
                          {formatErrorTypeLabel(q.primary_error_type)}
                        </Badge>
                      </div>
                      <p className="line-clamp-2 text-sm text-foreground">{q.prompt_md}</p>
                      <p className="font-mono text-xs text-muted">Đáp án đúng: {q.correct_answer}</p>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <Button variant="outline" size="sm" onClick={() => openEditQuestion(q)}>
                        <IconEdit size={15} aria-hidden="true" />
                        <span>Sửa</span>
                      </Button>
                      <Button
                        variant="outline"
                        size="icon"
                        className="text-danger-fg hover:bg-danger-soft"
                        aria-label={`Xóa câu hỏi #${q.id}`}
                        onClick={async () => {
                          if (!window.confirm(`Xóa câu hỏi #${q.id}?`)) return
                          try {
                            const res = await deleteQuestion.mutateAsync(q.id)
                            toast.success(res.message)
                          } catch {
                            toast.error('Không thể xóa câu hỏi.')
                          }
                        }}
                      >
                        <IconTrash size={15} aria-hidden="true" />
                      </Button>
                    </div>
                  </div>
                ))
              ) : (
                <p className="p-6 text-center text-sm text-muted">
                  Chưa có câu hỏi nào trong chương này.
                </p>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* TAB 3: Bài tập viết code */}
        <TabsContent value="exercises">
          <Card className="overflow-hidden rounded-xl">
            <CardHeader className="flex-row flex-wrap items-center justify-between gap-2">
              <CardTitle>Bài tập viết code</CardTitle>
              <Button size="sm" onClick={openNewExercise}>
                <IconPlus size={16} aria-hidden="true" />
                <span>Thêm bài tập code</span>
              </Button>
            </CardHeader>
            <CardContent className="divide-y divide-border p-0">
              {exercises.length > 0 ? (
                exercises.map((ex) => {
                  const hiddenCnt = ex.test_cases.filter((t) => t.is_hidden).length
                  return (
                    <div
                      key={ex.id}
                      className="flex flex-wrap items-center justify-between gap-3 px-5 py-4"
                    >
                      <div className="space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-sm font-bold text-foreground">{ex.title}</span>
                          <Badge variant="outline">
                            {formatDifficultyLabel(ex.difficulty_weight, ex.difficulty_label)}
                          </Badge>
                          <Badge variant="danger">
                            {formatErrorTypeLabel(ex.primary_error_type)}
                          </Badge>
                        </div>
                        <p className="text-xs text-muted">
                          {ex.test_cases.length} bộ kiểm thử ({ex.test_cases.length - hiddenCnt}{' '}
                          mẫu, {hiddenCnt} ẩn) • Tối đa {ex.time_limit_sec} giây
                        </p>
                      </div>
                      <div className="flex items-center gap-1.5">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => openEditExercise(ex)}
                        >
                          <IconEdit size={15} aria-hidden="true" />
                          <span>Sửa bài</span>
                        </Button>
                        <Button
                          variant="outline"
                          size="icon"
                          className="text-danger-fg hover:bg-danger-soft"
                          aria-label={`Xóa bài tập ${ex.title}`}
                          onClick={async () => {
                            if (!window.confirm(`Xóa bài tập '${ex.title}'?`)) return
                            try {
                              const res = await deleteExercise.mutateAsync(ex.id)
                              toast.success(res.message)
                            } catch {
                              toast.error('Không thể xóa bài tập.')
                            }
                          }}
                        >
                          <IconTrash size={15} aria-hidden="true" />
                        </Button>
                      </div>
                    </div>
                  )
                })
              ) : (
                <p className="p-6 text-center text-sm text-muted">
                  Chưa có bài tập viết code nào trong chương này.
                </p>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Dialog Bài giảng */}
      <Dialog open={lessonModalOpen} onOpenChange={setLessonModalOpen}>
        <DialogContent
          title={editingLessonId ? 'Chỉnh sửa bài giảng' : 'Thêm bài giảng mới'}
          className="max-w-4xl"
        >
          <form onSubmit={handleSaveLesson} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-4">
              <div className="space-y-1 sm:col-span-2">
                <Label htmlFor="les-title">Tiêu đề bài giảng</Label>
                <Input
                  id="les-title"
                  required
                  value={lTitle}
                  onChange={(e) => setLTitle(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="les-order">Thứ tự</Label>
                <Input
                  id="les-order"
                  type="number"
                  min={1}
                  value={lOrder}
                  onChange={(e) => setLOrder(Number(e.target.value))}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="les-min">Thời lượng (phút)</Label>
                <Input
                  id="les-min"
                  type="number"
                  min={1}
                  value={lMinutes}
                  onChange={(e) => setLMinutes(Number(e.target.value))}
                />
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="les-md">Nội dung bài giảng</Label>
                <Textarea
                  id="les-md"
                  required
                  value={lContent}
                  onChange={(e) => setLContent(e.target.value)}
                  className="min-h-72 font-mono text-xs"
                />
              </div>
              <div className="space-y-1">
                <Label>Xem trước hiển thị</Label>
                <div className="max-h-72 overflow-y-auto rounded-lg border border-border bg-subtle/35 p-3">
                  <MarkdownContent content={lContent} />
                </div>
              </div>
            </div>

            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setLessonModalOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                isLoading={createLesson.isPending || updateLesson.isPending}
              >
                Lưu bài giảng
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Dialog Câu hỏi */}
      <Dialog open={qModalOpen} onOpenChange={setQModalOpen}>
        <DialogContent
          title={editingQId ? `Chỉnh sửa câu hỏi #${editingQId}` : 'Thêm câu hỏi mới'}
          className="max-w-3xl"
        >
          <form onSubmit={handleSaveQuestion} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <div className="space-y-1">
                <Label htmlFor="q-type">Dạng câu hỏi</Label>
                <Select id="q-type" value={qType} onChange={(e) => setQType(e.target.value)}>
                  {meta_options.question_types.map((qt) => (
                    <option key={qt.key} value={qt.key}>
                      {formatQuestionTypeLabel(qt.key, qt.label)}
                    </option>
                  ))}
                </Select>
              </div>

              <div className="space-y-1">
                <Label htmlFor="q-skill">Kỹ năng đánh giá</Label>
                <Select id="q-skill" value={qSkill} onChange={(e) => setQSkill(e.target.value)}>
                  {meta_options.skill_dimensions.map((sd) => (
                    <option key={sd.key} value={sd.key}>
                      {formatSkillLabel(sd.key)}
                    </option>
                  ))}
                </Select>
              </div>

              <div className="space-y-1">
                <Label htmlFor="q-diff">Độ khó</Label>
                <Select
                  id="q-diff"
                  value={qWeight}
                  onChange={(e) => setQWeight(Number(e.target.value))}
                >
                  {meta_options.difficulties.map((d) => (
                    <option key={d.weight} value={d.weight}>
                      {formatDifficultyLabel(d.weight, d.label)}
                    </option>
                  ))}
                </Select>
              </div>

              <div className="space-y-1">
                <Label htmlFor="q-err">Dạng lỗi liên quan</Label>
                <Select
                  id="q-err"
                  value={qPrimaryErr}
                  onChange={(e) => setQPrimaryErr(e.target.value)}
                >
                  {meta_options.error_types.map((et) => (
                    <option key={et.key} value={et.key}>
                      {formatErrorTypeLabel(et.key)}
                    </option>
                  ))}
                </Select>
              </div>
            </div>

            <div className="space-y-1">
              <Label htmlFor="q-prompt">Nội dung câu hỏi</Label>
              <Textarea
                id="q-prompt"
                required
                value={qPrompt}
                onChange={(e) => setQPrompt(e.target.value)}
              />
            </div>

            <div className="space-y-1">
              <Label htmlFor="q-code">Đoạn code Python đính kèm (tùy chọn)</Label>
              <Textarea
                id="q-code"
                value={qCodeSnippet}
                onChange={(e) => setQCodeSnippet(e.target.value)}
                className="min-h-20 font-mono text-xs"
              />
            </div>

            {qType !== 'fill_in_code' ? (
              <div className="space-y-2">
                <Label>Các phương án trả lời</Label>
                {qSlots.map((slot, idx) => (
                  <div key={slot.key} className="grid items-center gap-2 sm:grid-cols-12">
                    <span className="font-mono text-xs font-bold sm:col-span-1">
                      {slot.key}.
                    </span>
                    <Input
                      value={slot.text}
                      placeholder={`Nội dung đáp án ${slot.key}`}
                      onChange={(e) =>
                        setQSlots((prev) =>
                          prev.map((s, i) => (i === idx ? { ...s, text: e.target.value } : s)),
                        )
                      }
                      className="sm:col-span-7"
                    />
                    <Select
                      value={slot.distractor_error_type}
                      onChange={(e) =>
                        setQSlots((prev) =>
                          prev.map((s, i) =>
                            i === idx ? { ...s, distractor_error_type: e.target.value } : s,
                          ),
                        )
                      }
                      className="sm:col-span-4"
                    >
                      <option value="">(Mặc định / Đáp án đúng)</option>
                      {meta_options.error_types.map((et) => (
                        <option key={et.key} value={et.key}>
                          Lỗi nếu chọn: {formatErrorTypeLabel(et.key)}
                        </option>
                      ))}
                    </Select>
                  </div>
                ))}
              </div>
            ) : null}

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="q-correct">
                  {qType !== 'fill_in_code'
                    ? 'Đáp án đúng (A, B, C hoặc D)'
                    : 'Đáp án đúng (ngăn cách biến thể bằng ||)'}
                </Label>
                <Input
                  id="q-correct"
                  required
                  value={qCorrect}
                  onChange={(e) => setQCorrect(e.target.value)}
                  className="font-mono"
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="q-exp">Giải thích sau khi nộp (tùy chọn)</Label>
                <Input
                  id="q-exp"
                  value={qExplanation}
                  onChange={(e) => setQExplanation(e.target.value)}
                />
              </div>
            </div>

            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setQModalOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                isLoading={createQuestion.isPending || updateQuestion.isPending}
              >
                Lưu câu hỏi
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Dialog Bài tập viết code */}
      <Dialog open={exModalOpen} onOpenChange={setExModalOpen}>
        <DialogContent
          title={editingExId ? 'Chỉnh sửa bài tập viết code' : 'Thêm bài tập viết code'}
          className="max-w-4xl"
        >
          <form onSubmit={handleSaveExercise} className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-4">
              <div className="space-y-1 sm:col-span-2">
                <Label htmlFor="ex-title">Tiêu đề bài tập</Label>
                <Input
                  id="ex-title"
                  required
                  value={exTitle}
                  onChange={(e) => setExTitle(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="ex-diff">Độ khó</Label>
                <Select
                  id="ex-diff"
                  value={exWeight}
                  onChange={(e) => setExWeight(Number(e.target.value))}
                >
                  {meta_options.difficulties.map((d) => (
                    <option key={d.weight} value={d.weight}>
                      {formatDifficultyLabel(d.weight, d.label)}
                    </option>
                  ))}
                </Select>
              </div>
              <div className="space-y-1">
                <Label htmlFor="ex-err">Dạng lỗi trọng tâm</Label>
                <Select id="ex-err" value={exErr} onChange={(e) => setExErr(e.target.value)}>
                  {meta_options.error_types.map((et) => (
                    <option key={et.key} value={et.key}>
                      {formatErrorTypeLabel(et.key)}
                    </option>
                  ))}
                </Select>
              </div>
            </div>

            <div className="space-y-1">
              <Label htmlFor="ex-prob">Đề bài chi tiết</Label>
              <Textarea
                id="ex-prob"
                required
                value={exProblem}
                onChange={(e) => setExProblem(e.target.value)}
              />
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="ex-starter">Khung code ban đầu cho sinh viên</Label>
                <Textarea
                  id="ex-starter"
                  value={exStarter}
                  onChange={(e) => setExStarter(e.target.value)}
                  className="min-h-28 font-mono text-xs"
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="ex-sol">Lời giải mẫu (chỉ giảng viên thấy)</Label>
                <Textarea
                  id="ex-sol"
                  value={exSolution}
                  onChange={(e) => setExSolution(e.target.value)}
                  className="min-h-28 font-mono text-xs"
                />
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-3">
              <div className="space-y-1">
                <Label htmlFor="ex-tl">Giới hạn chạy (giây)</Label>
                <Input
                  id="ex-tl"
                  type="number"
                  min={1}
                  max={15}
                  value={exTimeLimit}
                  onChange={(e) => setExTimeLimit(Number(e.target.value))}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="ex-h1">Gợi ý 1</Label>
                <Input
                  id="ex-h1"
                  value={exHint1}
                  onChange={(e) => setExHint1(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="ex-h2">Gợi ý 2</Label>
                <Input
                  id="ex-h2"
                  value={exHint2}
                  onChange={(e) => setExHint2(e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-2 border-t border-border pt-3">
              <div className="flex items-center justify-between">
                <Label>Danh sách bộ kiểm thử ({exCases.length})</Label>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() =>
                    setExCases((prev) => [
                      ...prev,
                      {
                        input_data: '',
                        expected_output: '',
                        description: `Kiểm thử #${prev.length + 1}`,
                        is_hidden: true,
                      },
                    ])
                  }
                >
                  <IconPlus size={15} aria-hidden="true" />
                  <span>Thêm kiểm thử</span>
                </Button>
              </div>

              {exCases.map((tc, idx) => (
                <div
                  key={idx}
                  className="grid gap-2 rounded-lg border border-border bg-subtle/40 p-2.5 sm:grid-cols-12"
                >
                  <Input
                    value={tc.input_data}
                    placeholder="Đầu vào (VD: print(solve(5)))"
                    onChange={(e) =>
                      setExCases((prev) =>
                        prev.map((item, i) =>
                          i === idx ? { ...item, input_data: e.target.value } : item,
                        ),
                      )
                    }
                    className="font-mono text-xs sm:col-span-4"
                  />
                  <Input
                    value={tc.expected_output}
                    placeholder="Kết quả mong đợi"
                    onChange={(e) =>
                      setExCases((prev) =>
                        prev.map((item, i) =>
                          i === idx ? { ...item, expected_output: e.target.value } : item,
                        ),
                      )
                    }
                    className="font-mono text-xs sm:col-span-3"
                  />
                  <Input
                    value={tc.description}
                    placeholder="Mô tả"
                    onChange={(e) =>
                      setExCases((prev) =>
                        prev.map((item, i) =>
                          i === idx ? { ...item, description: e.target.value } : item,
                        ),
                      )
                    }
                    className="text-xs sm:col-span-3"
                  />
                  <div className="flex items-center justify-between gap-1 sm:col-span-2">
                    <label className="flex cursor-pointer items-center gap-1 text-xs">
                      <input
                        type="checkbox"
                        checked={tc.is_hidden}
                        onChange={(e) =>
                          setExCases((prev) =>
                            prev.map((item, i) =>
                              i === idx ? { ...item, is_hidden: e.target.checked } : item,
                            ),
                          )
                        }
                        className="size-3.5 accent-primary"
                      />
                      <span>Ẩn</span>
                    </label>
                    {exCases.length > 1 ? (
                      <Button
                        variant="ghost"
                        size="icon"
                        className="size-7 text-danger-fg"
                        aria-label={`Xóa kiểm thử ${idx + 1}`}
                        onClick={() =>
                          setExCases((prev) => prev.filter((_, i) => i !== idx))
                        }
                      >
                        <IconTrash size={14} aria-hidden="true" />
                      </Button>
                    ) : null}
                  </div>
                </div>
              ))}
            </div>

            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={() => setExModalOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                isLoading={createExercise.isPending || updateExercise.isPending}
              >
                Lưu bài tập
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
