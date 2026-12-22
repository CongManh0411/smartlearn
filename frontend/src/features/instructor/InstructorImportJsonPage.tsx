import {
  IconArrowLeft,
  IconCodeDots,
  IconDatabaseImport,
  IconFileUpload,
} from '@tabler/icons-react'
import { type ChangeEvent, useState } from 'react'
import { Link } from 'react-router'
import { toast } from 'sonner'

import { ApiError } from '@/api/client'
import { useImportTemplate, useInstructorMutations } from '@/api/instructor'
import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'

export function InstructorImportJsonPage() {
  const { data: templateData } = useImportTemplate()
  const { importJson, importBuiltinSample } = useInstructorMutations()

  const [jsonText, setJsonText] = useState('')
  const [lastResult, setLastResult] = useState<{
    message: string
    stats: Record<string, number>
  } | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  const handleFileChange = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    try {
      const text = await file.text()
      setJsonText(text)
      setErrorMsg(null)
      toast.info(`Đã tải tệp '${file.name}' vào khung soạn thảo.`)
    } catch {
      toast.error('Không thể đọc tệp JSON đã chọn.')
    }
  }

  const handleImportText = async () => {
    setErrorMsg(null)
    try {
      const res = await importJson.mutateAsync(jsonText)
      setLastResult(res)
      toast.success('Nhập học liệu thành công!')
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'Lỗi khi nhập tệp học liệu.'
      setErrorMsg(msg)
    }
  }

  const handleSyncSample = async () => {
    setErrorMsg(null)
    try {
      const res = await importBuiltinSample.mutateAsync()
      setLastResult(res)
      toast.success(res.message)
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'Không thể đồng bộ gói học liệu mẫu.'
      setErrorMsg(msg)
    }
  }

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <Link
          to="/app/instructor"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-muted hover:text-primary"
        >
          <IconArrowLeft size={16} aria-hidden="true" />
          <span>Khóa học của tôi</span>
        </Link>
        <h1 className="text-2xl font-extrabold tracking-tight text-foreground">
          Nhập học liệu từ tệp JSON
        </h1>
        <p className="text-sm text-muted">
          Tải lên trọn bộ khóa học gồm thứ tự học trước – sau, bài giảng, câu hỏi và bài tập viết code.
        </p>
      </div>

      {errorMsg ? <Alert tone="danger">{errorMsg}</Alert> : null}

      {lastResult ? (
        <Alert tone="success" title="Kết quả nhập học liệu">
          <p>{lastResult.message}</p>
        </Alert>
      ) : null}

      <div className="grid gap-5 lg:grid-cols-12">
        <Card className="rounded-xl lg:col-span-8">
          <CardHeader>
            <CardTitle>Tải lên hoặc dán nội dung JSON</CardTitle>
            <CardDescription>
              Chọn tệp <code>.json</code> từ máy tính hoặc dán trực tiếp vào khung bên dưới.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div className="space-y-1.5">
                <Label htmlFor="json-file-input">Chọn tệp từ máy tính</Label>
                <input
                  id="json-file-input"
                  type="file"
                  accept=".json,application/json"
                  onChange={handleFileChange}
                  className="block text-sm text-muted file:mr-3 file:cursor-pointer file:rounded-lg file:border file:border-border-strong file:bg-surface file:px-3.5 file:py-1.5 file:text-sm file:font-semibold file:text-foreground hover:file:bg-subtle"
                />
              </div>

              {templateData?.sample_json_str ? (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setJsonText(templateData.sample_json_str)}
                >
                  <IconCodeDots size={16} aria-hidden="true" />
                  <span>Điền mẫu cấu trúc</span>
                </Button>
              ) : null}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="json-editor-textarea">Nội dung JSON</Label>
              <Textarea
                id="json-editor-textarea"
                value={jsonText}
                onChange={(e) => setJsonText(e.target.value)}
                placeholder='{ "code": "PY-ALGO", "title": "...", "topics": [ ... ] }'
                className="min-h-80 font-mono text-xs"
              />
            </div>

            <Button
              size="lg"
              isLoading={importJson.isPending}
              disabled={!jsonText.trim()}
              onClick={handleImportText}
            >
              <IconFileUpload size={17} aria-hidden="true" />
              <span>Nhập học liệu</span>
            </Button>
          </CardContent>
        </Card>

        <Card className="rounded-xl lg:col-span-4">
          <CardHeader>
            <CardTitle>Gói học liệu mẫu có sẵn</CardTitle>
            <CardDescription>
              Đồng bộ nhanh 2 khóa Python Cơ bản và Lập trình Hướng đối tượng.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 text-sm text-muted">
            <p>
              Hệ thống sẽ tự động kiểm tra tính hợp lệ của thứ tự học trước – sau (kể cả liên kết giữa hai khóa học) trước khi lưu.
            </p>
            <Button
              variant="outline"
              className="w-full"
              isLoading={importBuiltinSample.isPending}
              onClick={handleSyncSample}
            >
              <IconDatabaseImport size={17} aria-hidden="true" />
              <span>Đồng bộ gói mẫu hệ thống</span>
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
