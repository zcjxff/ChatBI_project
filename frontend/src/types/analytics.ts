export interface HealthResponse {
  status: string
  service: string
  database: string
}

export interface DatasetResponse {
  dataset_name: string
  sample_ratio: string
  record_count: number
  user_count: number
  item_count: number
  category_count: number
  start_time: string
  end_time: string
}

export interface OverviewResponse {
  pv_count: number
  fav_count: number
  cart_count: number
  buy_count: number
  active_users: number
  purchase_users: number
  purchase_user_rate: number
}

export interface DailyTrendItem {
  event_date: string
  total_events: number
  pv_count: number
  fav_count: number
  cart_count: number
  buy_count: number
  active_users: number
  purchase_users: number
  purchase_user_rate: number
}

export interface DailyTrendsResponse {
  start_date: string
  end_date: string
  day_count: number
  data: DailyTrendItem[]
}

export interface HourlyTrendItem {
  event_hour: number
  total_events: number
  pv_count: number
  fav_count: number
  cart_count: number
  buy_count: number
  active_users: number
}

export interface HourlyTrendsResponse {
  hour_count: number
  data: HourlyTrendItem[]
}

export type CategoryRankingMetric =
  | 'pv_count'
  | 'cart_count'
  | 'buy_count'
  | 'purchase_users'

export interface CategoryRankingItem {
  rank: number
  category_id: number
  pv_count: number
  fav_count: number
  cart_count: number
  buy_count: number
  view_users: number
  purchase_users: number
  purchase_user_rate: number | null
}

export interface CategoryRankingResponse {
  metric: CategoryRankingMetric
  limit: number
  start_date: string
  end_date: string
  result_count: number
  data: CategoryRankingItem[]
}

export interface UserBucketItem {
  bucket_code: string
  bucket_name: string
  user_count: number
  percentage: number
}

export interface UserSummaryResponse {
  total_users: number
  purchase_users: number
  non_purchase_users: number
  purchase_user_rate: number
  avg_active_days: number
  avg_pv_count: number
  avg_fav_count: number
  avg_cart_count: number
  avg_buy_count: number
  active_day_distribution: UserBucketItem[]
  purchase_frequency_distribution: UserBucketItem[]
}

export type JSONScalar = string | number | boolean | null

export interface ChatChart {
  type: 'line' | 'bar' | 'pie'
  title: string
  x_field: string
  y_field: string
  series_field: string | null
}

export interface ChatQuerySuccess {
  status: 'success'
  question: string
  explanation: string
  answer: string
  chart: ChatChart | null
  sql: string
  tables: string[]
  columns: string[]
  rows: JSONScalar[][]
  row_count: number
  row_limit: number
  query_elapsed_ms: number
  provider: string
  model: string
  prompt_tokens: number | null
  completion_tokens: number | null
  interpretation_prompt_tokens: number | null
  interpretation_completion_tokens: number | null
}

export interface ChatQueryUnsupported {
  status: 'unsupported'
  question: string
  explanation: string
  provider: string
  model: string
  prompt_tokens: number | null
  completion_tokens: number | null
}

export interface ChatQueryFailure {
  status: 'error'
  question: string
  error_type: string
  message: string
  mysql_errno: number | null
  elapsed_ms: number | null
  provider: string | null
  model: string | null
}

export type ChatQueryOutcome =
  | ChatQuerySuccess
  | ChatQueryUnsupported
  | ChatQueryFailure
