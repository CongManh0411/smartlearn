export interface ApiFieldError {
  field: string
  message: string
}

export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly fields: ApiFieldError[]

  constructor(params: {
    status: number
    code: string
    message: string
    fields?: ApiFieldError[]
  }) {
    super(params.message)
    this.name = 'ApiError'
    this.status = params.status
    this.code = params.code
    this.fields = params.fields ?? []
  }
}

export interface ApiRequestOptions extends Omit<RequestInit, 'body'> {
  body?: unknown
}

export async function apiFetch<T>(path: string, options: ApiRequestOptions = {}): Promise<T> {
  const { body, headers, ...rest } = options
  const initHeaders = new Headers(headers)

  let serializedBody: BodyInit | undefined
  if (body !== undefined) {
    if (
      body instanceof FormData ||
      body instanceof URLSearchParams ||
      typeof body === 'string' ||
      body instanceof Blob
    ) {
      serializedBody = body
    } else {
      if (!initHeaders.has('Content-Type')) {
        initHeaders.set('Content-Type', 'application/json')
      }
      serializedBody = JSON.stringify(body)
    }
  }

  if (!initHeaders.has('Accept')) {
    initHeaders.set('Accept', 'application/json')
  }

  const response = await fetch(path, {
    credentials: 'same-origin',
    ...rest,
    headers: initHeaders,
    body: serializedBody,
  })

  const contentType = response.headers.get('content-type') ?? ''
  const isJson = contentType.includes('application/json')
  const payload = isJson ? await response.json().catch(() => null) : await response.text()

  if (!response.ok) {
    const structured =
      payload && typeof payload === 'object' && 'error' in payload
        ? (payload as {
            detail?: string
            error?: { code?: string; message?: string; fields?: ApiFieldError[] }
          })
        : null
    const detail =
      structured?.error?.message ??
      structured?.detail ??
      (payload && typeof payload === 'object' && 'detail' in payload
        ? String((payload as { detail: unknown }).detail)
        : null) ??
      `Yêu cầu thất bại (HTTP ${response.status}).`

    throw new ApiError({
      status: response.status,
      code: structured?.error?.code ?? 'HTTP_ERROR',
      message: detail,
      fields: structured?.error?.fields ?? [],
    })
  }

  return payload as T
}
