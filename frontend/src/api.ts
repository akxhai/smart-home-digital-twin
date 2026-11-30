const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')

export class ApiError extends Error {
  readonly status: number

  constructor(
    message: string,
    status: number,
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function getErrorMessage(payload: unknown, fallback: string): string {
  if (typeof payload === 'string' && payload.trim()) {
    return payload
  }

  if (typeof payload === 'object' && payload !== null) {
    const body = payload as { detail?: unknown; message?: unknown; error?: unknown }
    const detail = body.detail
    if (typeof detail === 'string' && detail.trim()) {
      return detail
    }
    if (Array.isArray(detail)) {
      const messages = detail
        .map((item: unknown) => {
          if (typeof item !== 'object' || item === null) return ''
          const issue = item as { loc?: unknown[]; msg?: unknown }
          const location = Array.isArray(issue.loc) ? issue.loc.join('.') : ''
          const message = typeof issue.msg === 'string' ? issue.msg : ''
          return [location, message].filter(Boolean).join(': ')
        })
        .filter(Boolean)
      if (messages.length) return messages.join('; ')
    }
    for (const candidate of [body.message, body.error]) {
      if (typeof candidate === 'string' && candidate.trim()) return candidate
    }
  }

  return fallback
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, options)
  } catch (error: unknown) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw error
    }
    const reason = error instanceof Error ? error.message : 'Network request failed.'
    throw new ApiError(`Unable to reach the backend: ${reason}`, 0)
  }

  const responseText = await response.text()
  let payload: unknown = null
  if (responseText) {
    try {
      payload = JSON.parse(responseText) as unknown
    } catch {
      if (response.ok) {
        throw new ApiError('The backend returned an invalid JSON response.', response.status)
      }
      payload = responseText
    }
  }

  if (!response.ok) {
    throw new ApiError(
      getErrorMessage(payload, `Request failed (${response.status}).`),
      response.status,
    )
  }

  return payload as T
}
