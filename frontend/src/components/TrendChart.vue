<script setup lang="ts">
import ASegmented from 'ant-design-vue/es/segmented'
import * as echarts from 'echarts'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { DailyTrendItem } from '../types/analytics'

type TrendMetric = 'total_events' | 'pv_count' | 'cart_count' | 'buy_count'

const props = defineProps<{ data: DailyTrendItem[] }>()
const chartElement = ref<HTMLDivElement | null>(null)
const selectedMetric = ref<TrendMetric>('total_events')
let chart: echarts.ECharts | null = null

const metricOptions: Array<{ label: string; value: TrendMetric }> = [
  { label: '总行为', value: 'total_events' },
  { label: '浏览', value: 'pv_count' },
  { label: '加购', value: 'cart_count' },
  { label: '购买', value: 'buy_count' },
]

const selectedSeries = computed(() =>
  props.data.map((item) => item[selectedMetric.value]),
)

function renderChart(): void {
  if (!chartElement.value) return
  chart ??= echarts.init(chartElement.value)
  const values = selectedSeries.value

  chart.setOption(
    {
      animationDuration: 500,
      grid: { left: 2, right: 12, top: 42, bottom: 6, containLabel: true },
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
          return `${item.axisValue}<br/>行为次数&nbsp;&nbsp;${item.data.toLocaleString('zh-CN')}`
        },
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: props.data.map((item) =>
          item.event_date.slice(5).replace('-', '/'),
        ),
        axisLine: { lineStyle: { color: '#a7a49d' } },
        axisTick: { show: false },
        axisLabel: {
          color: '#6f716f',
          fontSize: 12,
          margin: 14,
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
          fontSize: 12,
          fontFamily: 'Inter, PingFang SC, sans-serif',
          formatter(value: number): string {
            return value.toLocaleString('zh-CN')
          },
        },
        splitLine: { lineStyle: { color: '#dedcd7', type: 'dashed' } },
      },
      series: [
        {
          type: 'line',
          data: values,
          symbol: 'circle',
          symbolSize: 7,
          lineStyle: { width: 2.5, color: '#e45b4a' },
          itemStyle: {
            color: '#fffefc',
            borderColor: '#e45b4a',
            borderWidth: 2.5,
          },
          areaStyle: { color: 'rgba(228, 91, 74, 0.08)' },
          label: {
            show: true,
            position: 'top',
            distance: 10,
            color: '#202124',
            fontFamily: 'Inter, PingFang SC, sans-serif',
            fontSize: 12,
            formatter(params: { dataIndex: number; value: number }): string {
              const show =
                params.dataIndex === 3 ||
                params.dataIndex === values.length - 1
              return show ? Number(params.value).toLocaleString('zh-CN') : ''
            },
          },
          markPoint:
            selectedMetric.value === 'total_events'
              ? {
                  symbolSize: 1,
                  data: [
                    {
                      coord: ['12/02', values[7]],
                      label: {
                        show: true,
                        formatter: '12月2日至3日行为量明显上升',
                        position: 'top',
                        distance: 28,
                        color: '#e45b4a',
                        backgroundColor: '#fffefc',
                        borderColor: '#e45b4a',
                        borderWidth: 1,
                        borderRadius: 4,
                        padding: [6, 9],
                        fontFamily: 'PingFang SC, Noto Sans SC, sans-serif',
                        fontSize: 12,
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
  <section id="trends" class="trend-section">
    <div class="section-heading-row">
      <div>
        <h2>每日行为趋势</h2>
        <p>单位：次</p>
      </div>
      <ASegmented
        v-model:value="selectedMetric"
        class="metric-switch"
        :options="metricOptions"
        aria-label="趋势指标选择"
      />
    </div>
    <div ref="chartElement" class="trend-chart" aria-label="每日行为趋势折线图"></div>
  </section>
</template>
