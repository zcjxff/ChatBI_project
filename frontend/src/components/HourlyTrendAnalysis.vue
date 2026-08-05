<script setup lang="ts">
import ASegmented from 'ant-design-vue/es/segmented'
import * as echarts from 'echarts'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { HourlyTrendItem } from '../types/analytics'

type HourlyMetric =
  | 'total_events'
  | 'pv_count'
  | 'cart_count'
  | 'buy_count'
  | 'active_users'

const props = defineProps<{ data: HourlyTrendItem[] }>()
const chartElement = ref<HTMLDivElement | null>(null)
const selectedMetric = ref<HourlyMetric>('total_events')
let chart: echarts.ECharts | null = null

const metricOptions: Array<{ label: string; value: HourlyMetric }> = [
  { label: '总行为', value: 'total_events' },
  { label: '浏览', value: 'pv_count' },
  { label: '加购', value: 'cart_count' },
  { label: '购买', value: 'buy_count' },
  { label: '活跃用户', value: 'active_users' },
]

const metricMeta: Record<
  HourlyMetric,
  { label: string; unit: string; color: string }
> = {
  total_events: { label: '行为量', unit: '次', color: '#e45b4a' },
  pv_count: { label: '浏览量', unit: '次', color: '#e45b4a' },
  cart_count: { label: '加购量', unit: '次', color: '#d89a20' },
  buy_count: { label: '购买量', unit: '次', color: '#237c76' },
  active_users: { label: '活跃用户', unit: '人', color: '#237c76' },
}

const selectedSeries = computed(() =>
  props.data.map((item) => item[selectedMetric.value]),
)

const peakItem = computed(() =>
  props.data.reduce(
    (peak, item) =>
      item[selectedMetric.value] > peak[selectedMetric.value] ? item : peak,
    props.data[0],
  ),
)

const selectedMeta = computed(() => metricMeta[selectedMetric.value])

function formatHour(hour: number): string {
  return `${String(hour).padStart(2, '0')}:00`
}

function renderChart(): void {
  if (!chartElement.value) return
  chart ??= echarts.init(chartElement.value)
  const meta = selectedMeta.value
  const peak = peakItem.value

  chart.setOption(
    {
      animationDuration: 450,
      grid: { left: 4, right: 15, top: 38, bottom: 8, containLabel: true },
      tooltip: {
        trigger: 'axis',
        backgroundColor: '#202124',
        borderWidth: 0,
        padding: [10, 12],
        textStyle: {
          color: '#fffefc',
          fontFamily: 'Inter, PingFang SC, sans-serif',
          fontSize: 12,
        },
        formatter(params: unknown): string {
          const item = (
            params as Array<{ axisValue: string; data: number }>
          )[0]
          return `${item.axisValue}<br/>${meta.label}&nbsp;&nbsp;${item.data.toLocaleString('zh-CN')} ${meta.unit}`
        },
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: props.data.map((item) => formatHour(item.event_hour)),
        axisLine: { lineStyle: { color: '#a7a49d' } },
        axisTick: { show: false },
        axisLabel: {
          interval: 2,
          color: '#6f716f',
          fontSize: 11,
          margin: 13,
          fontFamily: 'Inter, PingFang SC, sans-serif',
        },
      },
      yAxis: {
        type: 'value',
        min: 0,
        splitNumber: 4,
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: {
          color: '#6f716f',
          fontSize: 11,
          fontFamily: 'Inter, PingFang SC, sans-serif',
          formatter(value: number): string {
            return value >= 10000
              ? `${(value / 10000).toFixed(1)}万`
              : value.toLocaleString('zh-CN')
          },
        },
        splitLine: { lineStyle: { color: '#dedcd7', type: 'dashed' } },
      },
      series: [
        {
          type: 'line',
          data: selectedSeries.value,
          symbol: 'circle',
          symbolSize: 5,
          smooth: 0.2,
          lineStyle: { width: 2.5, color: meta.color },
          itemStyle: {
            color: '#fffefc',
            borderColor: meta.color,
            borderWidth: 2,
          },
          areaStyle: { color: `${meta.color}14` },
          markPoint: peak
            ? {
                symbol: 'circle',
                symbolSize: 8,
                data: [
                  {
                    coord: [
                      formatHour(peak.event_hour),
                      peak[selectedMetric.value],
                    ],
                    itemStyle: { color: meta.color },
                    label: {
                      show: true,
                      formatter: `峰值 ${formatHour(peak.event_hour)}`,
                      position: 'top',
                      distance: 12,
                      color: meta.color,
                      fontSize: 11,
                    },
                  },
                ],
              }
            : undefined,
        },
      ],
    },
    true,
  )
}

function handleResize(): void {
  chart?.resize()
}

onMounted(async () => {
  await nextTick()
  renderChart()
  window.addEventListener('resize', handleResize)
})

watch([() => props.data, selectedMetric], async () => {
  await nextTick()
  renderChart()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>

<template>
  <section id="hourly" class="analysis-section hourly-analysis">
    <div class="section-heading-row analysis-section-heading">
      <div>
        <span class="section-kicker">全天节奏</span>
        <h2>24 小时用户活跃趋势</h2>
        <p>聚合观察期内相同时段的用户行为</p>
      </div>
      <ASegmented
        v-model:value="selectedMetric"
        class="metric-switch hourly-metric-switch"
        :options="metricOptions"
        aria-label="小时趋势指标选择"
      />
    </div>
    <div
      ref="chartElement"
      class="hourly-chart"
      aria-label="24小时用户活跃趋势图"
    ></div>
    <div v-if="peakItem" class="analysis-insight-row">
      <strong>{{ formatHour(peakItem.event_hour) }}</strong>
      <span>
        是{{ selectedMeta.label }}峰值时段，达到
        {{ peakItem[selectedMetric].toLocaleString('zh-CN') }}
        {{ selectedMeta.unit }}；可作为活动触达与运营排期的重点时段。
      </span>
    </div>
  </section>
</template>
