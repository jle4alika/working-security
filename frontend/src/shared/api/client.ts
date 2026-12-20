const TOKEN_STORAGE_KEY = 'ws_access_token'

export type ApiErrorBody = {
  detail?: string | { msg: string }[] | Record<string, unknown>
}

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export function getAccessToken(): string | null {
  return sessionStorage.getItem(TOKEN_STORAGE_KEY)
}

export function setAccessToken(token: string): void {
  sessionStorage.setItem(TOKEN_STORAGE_KEY, token)
}

export function clearAccessToken(): void {
  sessionStorage.removeItem(TOKEN_STORAGE_KEY)
}

function resolveApiBase(): string {
  const fromEnv = import.meta.env.VITE_API_BASE
  if (typeof fromEnv === 'string' && fromEnv.trim() !== '') {
    return fromEnv.replace(/\/$/, '')
  }
  return '/api/v1'
}

const SESSION_EXPIRED_EVENT = 'ws:session-expired'

const KNOWN_ERROR_DETAILS: Record<string, string> = {
  LOGIN_BAD_CREDENTIALS: 'Неверный логин или пароль.',
  LOGIN_USER_NOT_VERIFIED: 'Учётная запись не подтверждена. Проверьте почту.',
  REGISTER_USER_ALREADY_EXISTS: 'Пользователь с таким адресом уже есть.',
  RESET_PASSWORD_BAD_TOKEN: 'Ссылка для сброса пароля недействительна.',
  Unauthorized: 'Сессия истекла. Войдите снова.',
  'Not authenticated': 'Сессия истекла. Войдите снова.',
}

function hasCyrillic(value: string): boolean {
  return /[А-Яа-яЁё]/.test(value)
}

function parseDetail(body: ApiErrorBody): string {
  const { detail } = body
  if (typeof detail === 'string' && detail.trim()) {
    return detail.trim()
  }
  if (Array.isArray(detail)) {
    const parts = detail
      .map((item) => (typeof item?.msg === 'string' ? item.msg : null))
      .filter(Boolean)
    if (parts.length > 0) {
      return parts.join('; ')
    }
  }
  if (detail && typeof detail === 'object') {
    const text = JSON.stringify(detail)
    return text === '{}' ? '' : text
  }
  return ''
}

export function localizeHttpMessage(status: number, raw: string): string {
  const trimmed = raw.trim()
  if (KNOWN_ERROR_DETAILS[trimmed]) {
    return KNOWN_ERROR_DETAILS[trimmed]
  }
  if (trimmed && hasCyrillic(trimmed)) {
    return trimmed
  }
  if (status === 401) return 'Сессия истекла. Войдите снова.'
  if (status === 403) return 'Недостаточно прав для этого действия.'
  if (status === 404) return 'Запись не найдена или ссылка устарела.'
  if (status === 400 || status === 422) return 'Проверьте заполненные поля и повторите отправку.'
  if (status === 503) return 'Сервис временно недоступен. Повторите позже.'
  return 'Не удалось выполнить запрос. Повторите попытку.'
}

export function expireSession(): void {
  clearAccessToken()
  if (typeof window !== 'undefined') {
    window.dispatchEvent(new CustomEvent(SESSION_EXPIRED_EVENT))
  }
}

export function onSessionExpired(listener: () => void): () => void {
  window.addEventListener(SESSION_EXPIRED_EVENT, listener)
  return () => window.removeEventListener(SESSION_EXPIRED_EVENT, listener)
}

export async function messageFromFailedResponse(response: Response): Promise<string> {
  let raw = ''
  try {
    raw = parseDetail((await response.json()) as ApiErrorBody)
  } catch {
    raw = ''
  }
  return localizeHttpMessage(response.status, raw)
}

function buildUrl(path: string): string {
  if (/^https?:\/\//i.test(path)) {
    return path
  }
  const base = resolveApiBase()
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  return `${base}${normalizedPath}`
}

export type ApiRequestInit = Omit<RequestInit, 'body'> & {
  body?: RequestInit['body'] | unknown
  skipAuth?: boolean
}

export async function apiRequest<T>(path: string, init: ApiRequestInit = {}): Promise<T> {
  const { skipAuth = false, body, headers: initHeaders, ...rest } = init
  const headers = new Headers(initHeaders)

  if (body !== undefined && body !== null && !(body instanceof FormData)) {
    if (!headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json')
    }
  }

  if (!skipAuth) {
    const token = getAccessToken()
    if (token) {
      headers.set('Authorization', `Bearer ${token}`)
    }
  }

  const response = await fetch(buildUrl(path), {
    ...rest,
    headers,
    body:
      body instanceof FormData || typeof body === 'string' || body == null
        ? (body as BodyInit | null | undefined)
        : JSON.stringify(body),
  })

  if (!response.ok) {
    if (response.status === 401 && !skipAuth) {
      expireSession()
    }
    throw new ApiError(response.status, await messageFromFailedResponse(response))
  }

  if (response.status === 204) {
    return undefined as T
  }

  const contentType = response.headers.get('content-type') ?? ''
  if (contentType.includes('application/json')) {
    return (await response.json()) as T
  }

  return (await response.text()) as T
}