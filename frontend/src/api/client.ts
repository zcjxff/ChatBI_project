import { requestStaticDemo } from './static-demo'

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export async function requestJson<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  if (import.meta.env.VITE_STATIC_DEMO === 'true') {
    return requestStaticDemo<T>(path, options)
  }

  const response = await fetch(path, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    const payload = (await response.json()) as {
      detail?: string
      message?: string
    }
    throw new ApiError(
      response.status,
      payload.message ?? payload.detail ?? '接口请求失败',
    )
  }

  return (await response.json()) as T
}
