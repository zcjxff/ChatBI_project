import {
  behaviorDistribution,
  dailyTrends,
  dataset,
  getCategoryRanking,
  hourlyTrends,
  overview,
  userSummary,
} from '../../worker/demo-data'
import { chatResult } from '../../worker/index'

function parseBody(options?: RequestInit): { question?: unknown } {
  if (typeof options?.body !== 'string') return {}
  try {
    return JSON.parse(options.body) as { question?: unknown }
  } catch {
    return {}
  }
}

export async function requestStaticDemo<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  const url = new URL(path, window.location.origin)

  if (url.pathname === '/api/health') {
    return {
      status: 'ok',
      service: 'commerce-lens-github-pages',
      database: 'snapshot-connected',
    } as T
  }
  if (url.pathname === '/api/dataset') return dataset as T
  if (url.pathname === '/api/overview') return overview as T
  if (url.pathname === '/api/trends/daily') return dailyTrends as T
  if (url.pathname === '/api/behaviors/distribution') {
    return behaviorDistribution as T
  }
  if (url.pathname === '/api/trends/hourly') return hourlyTrends as T
  if (url.pathname === '/api/categories/top') {
    const metric = url.searchParams.get('metric') ?? 'buy_count'
    const limit = Number(url.searchParams.get('limit') ?? 10)
    return getCategoryRanking(metric, limit) as T
  }
  if (url.pathname === '/api/users/summary') return userSummary as T
  if (url.pathname === '/api/chat' && options?.method === 'POST') {
    const payload = parseBody(options)
    const question =
      typeof payload.question === 'string' ? payload.question.trim() : ''
    return chatResult(question) as T
  }

  throw new Error('在线演示接口不存在')
}
