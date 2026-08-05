<script setup lang="ts">
import type { TableColumnsType } from 'ant-design-vue'
import AAlert from 'ant-design-vue/es/alert'
import ASegmented from 'ant-design-vue/es/segmented'
import ASpin from 'ant-design-vue/es/spin'
import ATable from 'ant-design-vue/es/table'
import * as echarts from 'echarts'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type {
  CategoryRankingItem,
  CategoryRankingMetric,
  CategoryRankingResponse,
} from '../types/analytics'

const props = defineProps<{
  ranking: CategoryRankingResponse
  loading: boolean
  error: string
}>()

const emit = defineEmits<{
  metricChange: [metric: CategoryRankingMetric]
}>()

const chartElement = ref<HTMLDivElement | null>(null)
const selectedMetric = ref<CategoryRankingMetric>(props.ranking.metric)
let chart: echarts.ECharts | null = null
const numberFormatter = new Intl.NumberFormat('zh-CN')

const metricOptions: Array<{
  label: string
  value: CategoryRankingMetric
}> = [
  { label: '购买次数', value: 'buy_count' },
  { label: '购买用户', value: 'purchase_users' },
  { label: '加购次数', value: 'cart_count' },
  { label: '浏览次数', value: 'pv_count' },
]

const metricLabels: Record<CategoryRankingMetric, string> = {
  buy_count: '购买次数',
  purchase_users: '购买用户',
  cart_count: '加购次数',
  pv_count: '浏览次数',
}

const columns: TableColumnsType<CategoryRankingItem> = [
  { title: '排名', dataIndex: 'rank', key: 'rank', width: 58 },
  { title: '脱敏品类', dataIndex: 'category_id', key: 'category_id' },
  {
    title: '浏览',
    dataIndex: 'pv_count',
    key: 'pv_count',
    align: 'right',
  },
  {
    title: '加购',
    dataIndex: 'cart_count',
    key: 'cart_count',
    align: 'right',
  },
  {
    title: '购买',
    dataIndex: 'buy_count',
    key: 'buy_count',
    align: 'right',
  },
  {
    title: '购买用户',
    dataIndex: 'purchase_users',
    key: 'purchase_users',
    align: 'right',
  },
  {
    title: '购买用户率',
    dataIndex: 'purchase_user_rate',
    key: 'purchase_user_rate',
    align: 'right',
  },
]

const leader = computed(() => props.ranking.data[0])

function renderChart(): void {
  if (!chartElement.value) return
  chart ??= echarts.init(chartElement.value)
  const rows = [...props.ranking.data].reverse()
  const metric = props.ranking.metric

  chart.setOption(
    {
      animationDuration: 420,
      grid: { left: 12, right: 22, top: 8, bottom: 4, containLabel: true },
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: '#202124',
        borderWidth: 0,
        textStyle: { color: '#fffefc', fontSize: 12 },
        formatter(params: unknown): string {
          const item = (
            params as Array<{ name: string; value: number }>
          )[0]
          return `${item.name}<br/>${metricLabels[metric]}&nbsp;&nbsp;${numberFormatter.format(item.value)}`
        },
      },
      xAxis: {
        type: 'value',
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: {
          color: '#6f716f',
          fontSize: 11,
          formatter(value: number): string {
            return value >= 10000
              ? `${(value / 10000).toFixed(1)}万`
              : numberFormatter.format(value)
          },
        },
        splitLine: { lineStyle: { color: '#dedcd7', type: 'dashed' } },
      },
      yAxis: {
        type: 'category',
        data: rows.map((item) => `#${item.category_id}`),
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: {
          color: '#202124',
          fontSize: 11,
          fontFamily: 'Inter, PingFang SC, sans-serif',
        },
      },
      series: [
        {
          type: 'bar',
          data: rows.map((item, index) => ({
            value: item[metric],
            itemStyle: {
              color:
                index === rows.length - 1
                  ? '#e45b4a'
                  : 'rgba(35, 124, 118, 0.72)',
            },
          })),
          barWidth: 12,
          itemStyle: { borderRadius: [0, 2, 2, 0] },
        },
      ],
    },
    true,
  )
}

function changeMetric(metric: string | number): void {
  const value = metric as CategoryRankingMetric
  selectedMetric.value = value
  emit('metricChange', value)
}

function handleResize(): void {
  chart?.resize()
}

onMounted(async () => {
  await nextTick()
  renderChart()
  window.addEventListener('resize', handleResize)
})

watch(
  () => props.ranking,
  async (ranking) => {
    selectedMetric.value = ranking.metric
    await nextTick()
    renderChart()
  },
)

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>

<template>
  <section id="categories" class="analysis-section category-analysis">
    <div class="section-heading-row analysis-section-heading">
      <div>
        <span class="section-kicker">品类机会</span>
        <h2>高价值品类排名</h2>
        <p>品类编号已脱敏，排名基于当前 1% 用户样本</p>
      </div>
      <ASegmented
        :value="selectedMetric"
        class="metric-switch category-metric-switch"
        :options="metricOptions"
        aria-label="品类排名指标选择"
        @change="changeMetric"
      />
    </div>

    <ASpin :spinning="loading" tip="正在更新品类排名…">
      <AAlert
        v-if="error"
        class="category-error"
        type="error"
        show-icon
        :message="error"
      />
      <div class="category-content">
        <div
          ref="chartElement"
          class="category-chart"
          aria-label="高价值品类排名图"
        ></div>
        <ATable
          class="category-table"
          :columns="columns"
          :data-source="ranking.data"
          :pagination="false"
          :scroll="{ x: 680 }"
          row-key="category_id"
          size="small"
          aria-label="品类排名明细"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.key === 'rank'">
              <span :class="['rank-number', { 'rank-number-first': record.rank === 1 }]">
                {{ String(record.rank).padStart(2, '0') }}
              </span>
            </template>
            <template v-else-if="column.key === 'category_id'">
              #{{ record.category_id }}
            </template>
            <template v-else-if="column.key === 'purchase_user_rate'">
              {{
                record.purchase_user_rate === null
                  ? '—'
                  : `${record.purchase_user_rate.toFixed(2)}%`
              }}
            </template>
            <template v-else-if="column.key === 'pv_count'">
              {{ numberFormatter.format(record.pv_count) }}
            </template>
            <template v-else-if="column.key === 'cart_count'">
              {{ numberFormatter.format(record.cart_count) }}
            </template>
            <template v-else-if="column.key === 'buy_count'">
              {{ numberFormatter.format(record.buy_count) }}
            </template>
            <template v-else-if="column.key === 'purchase_users'">
              {{ numberFormatter.format(record.purchase_users) }}
            </template>
          </template>
        </ATable>
      </div>
    </ASpin>

    <div v-if="leader" class="analysis-insight-row">
      <strong>#{{ leader.category_id }}</strong>
      <span>
        当前按{{ metricLabels[ranking.metric] }}排名第一，购买
        {{ numberFormatter.format(leader.buy_count) }} 次、覆盖
        {{ numberFormatter.format(leader.purchase_users) }} 名购买用户。
      </span>
    </div>
  </section>
</template>
