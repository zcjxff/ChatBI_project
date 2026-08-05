import { requestJson } from './client'
import type {
  CategoryRankingMetric,
  CategoryRankingResponse,
  ChatQueryOutcome,
  DailyTrendsResponse,
  DatasetResponse,
  HealthResponse,
  HourlyTrendsResponse,
  OverviewResponse,
  UserSummaryResponse,
} from '../types/analytics'

export function getHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>('/api/health')
}

export function getDataset(): Promise<DatasetResponse> {
  return requestJson<DatasetResponse>('/api/dataset')
}

export function getOverview(): Promise<OverviewResponse> {
  return requestJson<OverviewResponse>('/api/overview')
}

export function getDailyTrends(): Promise<DailyTrendsResponse> {
  return requestJson<DailyTrendsResponse>('/api/trends/daily')
}

export function getHourlyTrends(): Promise<HourlyTrendsResponse> {
  return requestJson<HourlyTrendsResponse>('/api/trends/hourly')
}

export function getCategoryRanking(
  metric: CategoryRankingMetric = 'buy_count',
  limit = 10,
): Promise<CategoryRankingResponse> {
  const query = new URLSearchParams({
    metric,
    limit: String(limit),
  })
  return requestJson<CategoryRankingResponse>(`/api/categories/top?${query}`)
}

export function getUserSummary(): Promise<UserSummaryResponse> {
  return requestJson<UserSummaryResponse>('/api/users/summary')
}

export function postChatQuestion(question: string): Promise<ChatQueryOutcome> {
  return requestJson<ChatQueryOutcome>('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ question }),
  })
}
