<script setup lang="ts">
import ABadge from 'ant-design-vue/es/badge'
import AConfigProvider from 'ant-design-vue/es/config-provider'
import zhCN from 'ant-design-vue/es/locale/zh_CN'
import AResult from 'ant-design-vue/es/result'
import ASpin from 'ant-design-vue/es/spin'
import { computed, onMounted, ref } from 'vue'
import {
  getCategoryRanking,
  getDailyTrends,
  getDataset,
  getHealth,
  getHourlyTrends,
  getOverview,
  getUserSummary,
} from './api/analytics'
import AppHeader from './components/AppHeader.vue'
import BehaviorComposition from './components/BehaviorComposition.vue'
import CategoryAnalysis from './components/CategoryAnalysis.vue'
import ChatAssistantDrawer from './components/ChatAssistantDrawer.vue'
import HourlyTrendAnalysis from './components/HourlyTrendAnalysis.vue'
import KpiBand from './components/KpiBand.vue'
import TrendChart from './components/TrendChart.vue'
import UserAnalysis from './components/UserAnalysis.vue'
import type {
  CategoryRankingMetric,
  CategoryRankingResponse,
  DailyTrendsResponse,
  DatasetResponse,
  HealthResponse,
  HourlyTrendsResponse,
  OverviewResponse,
  UserSummaryResponse,
} from './types/analytics'

const health = ref<HealthResponse | null>(null)
const dataset = ref<DatasetResponse | null>(null)
const overview = ref<OverviewResponse | null>(null)
const dailyTrends = ref<DailyTrendsResponse | null>(null)
const hourlyTrends = ref<HourlyTrendsResponse | null>(null)
const categoryRanking = ref<CategoryRankingResponse | null>(null)
const userSummary = ref<UserSummaryResponse | null>(null)
const loading = ref(true)
const pageError = ref('')
const categoryLoading = ref(false)
const categoryError = ref('')
const chatOpen = ref(false)
const antTheme = {
  token: {
    colorPrimary: '#e45b4a',
    colorInfo: '#e45b4a',
    colorSuccess: '#237c76',
    colorWarning: '#d89a20',
    colorError: '#a33a30',
    colorText: '#202124',
    colorTextSecondary: '#6f716f',
    colorBorder: '#dedcd7',
    colorBgContainer: '#fffefc',
    colorBgLayout: '#f7f5f1',
    borderRadius: 3,
    controlHeight: 36,
    fontFamily:
      "'Inter Variable', 'PingFang SC', 'Noto Sans SC', 'Microsoft YaHei', sans-serif",
  },
}

const dateRangeLabel = computed(() => {
  if (!dataset.value) return ''
  return `${dataset.value.start_time.slice(0, 10)}—${dataset.value.end_time.slice(0, 10)}`
})

const recordSummary = computed(() => {
  if (!dataset.value) return ''
  return `${(dataset.value.record_count / 10000).toFixed(2)}万条行为记录`
})

onMounted(async () => {
  try {
    const [
      healthResult,
      datasetResult,
      overviewResult,
      trendsResult,
      hourlyResult,
      categoryResult,
      userResult,
    ] =
      await Promise.all([
        getHealth(),
        getDataset(),
        getOverview(),
        getDailyTrends(),
        getHourlyTrends(),
        getCategoryRanking(),
        getUserSummary(),
      ])
    health.value = healthResult
    dataset.value = datasetResult
    overview.value = overviewResult
    dailyTrends.value = trendsResult
    hourlyTrends.value = hourlyResult
    categoryRanking.value = categoryResult
    userSummary.value = userResult
  } catch (error) {
    pageError.value =
      error instanceof Error ? error.message : '分析数据加载失败'
  } finally {
    loading.value = false
  }
})

async function updateCategoryMetric(
  metric: CategoryRankingMetric,
): Promise<void> {
  categoryLoading.value = true
  categoryError.value = ''
  try {
    categoryRanking.value = await getCategoryRanking(metric)
  } catch (error) {
    categoryError.value =
      error instanceof Error ? error.message : '品类排名加载失败'
  } finally {
    categoryLoading.value = false
  }
}
</script>

<template>
  <AConfigProvider :locale="zhCN" :theme="antTheme">
    <div class="app-shell">
      <AppHeader @open-chat="chatOpen = true" />
      <main id="overview" class="page-container">
        <div v-if="loading" class="page-state" aria-live="polite">
          <ASpin size="large" tip="正在加载分析数据…" />
        </div>
        <AResult
          v-else-if="pageError"
          class="page-state-result"
          status="error"
          title="数据暂时无法加载"
          :sub-title="pageError"
        />
        <template
          v-else-if="
            dataset &&
            overview &&
            dailyTrends &&
            hourlyTrends &&
            categoryRanking &&
            userSummary
          "
        >
          <section id="scope" class="page-introduction">
            <div>
              <h1>电商用户行为分析总览</h1>
              <p>
                {{ dataset.dataset_name }} · {{ dataset.sample_ratio }}用户样本 ·
                {{ dateRangeLabel }}
              </p>
            </div>
            <div class="data-status">
              <ABadge
                :status="
                  health?.database === 'connected' ||
                  health?.database === 'snapshot-connected'
                    ? 'success'
                    : 'error'
                "
                :text="
                  health?.database === 'snapshot-connected'
                    ? '演示数据已加载'
                    : health?.database === 'connected'
                      ? '数据已连接'
                      : '数据状态异常'
                "
              />
              <strong>{{ recordSummary }}</strong>
            </div>
          </section>
          <KpiBand :dataset="dataset" :overview="overview" />
          <div class="analysis-grid">
            <TrendChart :data="dailyTrends.data" />
            <BehaviorComposition :overview="overview" />
          </div>
          <HourlyTrendAnalysis :data="hourlyTrends.data" />
          <CategoryAnalysis
            :ranking="categoryRanking"
            :loading="categoryLoading"
            :error="categoryError"
            @metric-change="updateCategoryMetric"
          />
          <UserAnalysis :summary="userSummary" />
        </template>
      </main>
      <ChatAssistantDrawer v-model:open="chatOpen" />
    </div>
  </AConfigProvider>
</template>
