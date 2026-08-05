import {
  behaviorDistribution,
  dailyTrends,
  dataset,
  getCategoryRanking,
  hourlyTrends,
  overview,
  userSummary,
} from './demo-data'

function json(data: unknown, init: ResponseInit = {}): Response {
  const headers = new Headers(init.headers)
  headers.set('Content-Type', 'application/json; charset=utf-8')
  headers.set('Cache-Control', 'public, max-age=60')
  return new Response(JSON.stringify(data), { ...init, headers })
}

function successResult(
  question: string,
  answer: string,
  sql: string,
  tables: string[],
  columns: string[],
  rows: Array<Array<string | number | boolean | null>>,
  chart: {
    type: 'line' | 'bar' | 'pie'
    title: string
    x_field: string
    y_field: string
    series_field: string | null
  } | null,
) {
  return {
    status: 'success',
    question,
    explanation:
      '在线演示使用首轮评估中已验证的标准问题结果快照；本地版本使用 Qwen3.7-Plus 实时生成并执行只读 SQL。',
    answer,
    chart,
    sql,
    tables,
    columns,
    rows,
    row_count: rows.length,
    row_limit: 200,
    query_elapsed_ms: 0.8,
    provider: 'evaluation-snapshot',
    model: 'qwen3.7-plus 评估快照',
    prompt_tokens: null,
    completion_tokens: null,
    interpretation_prompt_tokens: null,
    interpretation_completion_tokens: null,
  }
}

export function chatResult(question: string) {
  const normalized = question.replace(/\s+/g, '')

  if (
    normalized.includes('每天') &&
    normalized.includes('购买用户率')
  ) {
    const rows = dailyTrends.data.map((item) => [
      item.event_date,
      item.purchase_user_rate,
    ])
    return successResult(
      question,
      '观察期内每日购买用户率在 18%—20% 左右，11月27日最高，为 20.3188%。',
      'SELECT event_date, purchase_user_rate FROM agg_daily_behavior ORDER BY event_date',
      ['agg_daily_behavior'],
      ['event_date', 'purchase_user_rate'],
      rows,
      {
        type: 'line',
        title: '每日购买用户率',
        x_field: 'event_date',
        y_field: 'purchase_user_rate',
        series_field: null,
      },
    )
  }

  if (
    (normalized.includes('品类') || normalized.includes('类目')) &&
    normalized.includes('购买') &&
    (normalized.includes('前5') || normalized.toLowerCase().includes('top5'))
  ) {
    const ranking = getCategoryRanking('buy_count', 5)
    const rows = ranking.data.map((item) => [
      item.category_id,
      item.buy_count,
    ])
    return successResult(
      question,
      '购买次数排名前五的脱敏品类依次为 #2735466、#1464116、#2885642、#4145813 和 #4756105。',
      'SELECT category_id, SUM(buy_count) AS buy_count FROM agg_category_behavior GROUP BY category_id ORDER BY buy_count DESC, category_id LIMIT 5',
      ['agg_category_behavior'],
      ['category_id', 'buy_count'],
      rows,
      {
        type: 'bar',
        title: '购买次数 Top 5 品类',
        x_field: 'category_id',
        y_field: 'buy_count',
        series_field: null,
      },
    )
  }

  if (
    normalized.includes('行为') &&
    (normalized.includes('总数') || normalized.includes('记录'))
  ) {
    return successResult(
      question,
      '当前 1% 用户样本共包含 1,001,832 条用户行为记录。',
      'SELECT SUM(total_events) AS total_events FROM agg_daily_behavior',
      ['agg_daily_behavior'],
      ['total_events'],
      [[1001832]],
      null,
    )
  }

  if (normalized.includes('购买用户率') && !normalized.includes('每天')) {
    return successResult(
      question,
      '观察期内共有 9,895 名活跃用户，其中 6,692 名发生过购买，购买用户率为 67.6301%。',
      'SELECT ROUND(SUM(has_purchase) / COUNT(*) * 100, 4) AS purchase_user_rate FROM agg_user_profile',
      ['agg_user_profile'],
      ['purchase_user_rate'],
      [[67.6301]],
      null,
    )
  }

  if (
    normalized.includes('峰值') &&
    (normalized.includes('小时') || normalized.includes('时段'))
  ) {
    return successResult(
      question,
      '22:00 是行为量峰值时段，聚合行为次数为 83,357 次。',
      'SELECT event_hour, SUM(pv_count + fav_count + cart_count + buy_count) AS total_events FROM agg_hourly_behavior GROUP BY event_hour ORDER BY total_events DESC LIMIT 1',
      ['agg_hourly_behavior'],
      ['event_hour', 'total_events'],
      [[22, 83357]],
      null,
    )
  }

  return {
    status: 'unsupported',
    question,
    explanation:
      '为控制公开演示的模型调用费用，在线版仅开放页面中的标准示例问题。完整的 Qwen3.7-Plus 实时问数链路可在本地项目中运行。',
    provider: 'evaluation-snapshot',
    model: 'qwen3.7-plus 评估快照',
    prompt_tokens: null,
    completion_tokens: null,
  }
}

async function handleApi(request: Request, url: URL): Promise<Response> {
  if (request.method === 'GET' && url.pathname === '/api/health') {
    return json({
      status: 'ok',
      service: 'commerce-lens-online-demo',
      database: 'snapshot-connected',
    })
  }
  if (request.method === 'GET' && url.pathname === '/api/dataset') {
    return json(dataset)
  }
  if (request.method === 'GET' && url.pathname === '/api/overview') {
    return json(overview)
  }
  if (request.method === 'GET' && url.pathname === '/api/trends/daily') {
    return json(dailyTrends)
  }
  if (
    request.method === 'GET' &&
    url.pathname === '/api/behaviors/distribution'
  ) {
    return json(behaviorDistribution)
  }
  if (request.method === 'GET' && url.pathname === '/api/trends/hourly') {
    return json(hourlyTrends)
  }
  if (request.method === 'GET' && url.pathname === '/api/categories/top') {
    const metric = url.searchParams.get('metric') ?? 'buy_count'
    const limit = Number(url.searchParams.get('limit') ?? 10)
    return json(getCategoryRanking(metric, limit))
  }
  if (request.method === 'GET' && url.pathname === '/api/users/summary') {
    return json(userSummary)
  }
  if (request.method === 'POST' && url.pathname === '/api/chat') {
    const payload = (await request.json()) as { question?: unknown }
    const question =
      typeof payload.question === 'string' ? payload.question.trim() : ''
    if (!question || question.length > 500) {
      return json({ detail: '问题长度必须为 1 到 500 个字符' }, { status: 422 })
    }
    return json(chatResult(question), {
      headers: { 'Cache-Control': 'no-store' },
    })
  }
  return json({ detail: '接口不存在' }, { status: 404 })
}

export default {
  async fetch(request: Request): Promise<Response> {
    const url = new URL(request.url)
    if (url.pathname.startsWith('/api/')) {
      return handleApi(request, url)
    }
    return new Response(null, { status: 404 })
  },
}
