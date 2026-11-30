import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, apiRequest } from './api'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('apiRequest', () => {
  it('returns parsed JSON for a successful response', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ value: 42 }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      ),
    )

    await expect(apiRequest<{ value: number }>('/api/test')).resolves.toEqual({
      value: 42,
    })
  })

  it('surfaces FastAPI validation detail for an error response', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            detail: [{ loc: ['body', 'setpoint_c'], msg: 'Input should be less than 30' }],
          }),
          { status: 422, headers: { 'Content-Type': 'application/json' } },
        ),
      ),
    )

    await expect(apiRequest('/api/scenarios/ac-setpoint')).rejects.toMatchObject({
      name: 'ApiError',
      message: 'body.setpoint_c: Input should be less than 30',
      status: 422,
    })
  })

  it('reports network errors with a backend connection hint', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('connection refused')))

    await expect(apiRequest('/api/summary')).rejects.toMatchObject({
      name: 'ApiError',
      message: 'Unable to reach the backend: connection refused',
      status: 0,
    })
  })

  it('keeps abort errors distinguishable from backend failures', async () => {
    const abortError = new DOMException('Request aborted', 'AbortError')
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(abortError))

    await expect(apiRequest('/api/summary')).rejects.toBe(abortError)
  })

  it('rejects invalid JSON returned by a successful response', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('not-json')))

    await expect(apiRequest('/api/summary')).rejects.toBeInstanceOf(ApiError)
  })
})
