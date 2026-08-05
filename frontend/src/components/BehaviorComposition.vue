<script setup lang="ts">
import type { TableColumnsType } from 'ant-design-vue'
import ATable from 'ant-design-vue/es/table'
import * as echarts from 'echarts'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { OverviewResponse } from '../types/analytics'

const props = defineProps<{ overview: OverviewResponse }>()
const chartElement = ref<HTMLDivElement | null>(null)
let chart: echarts.ECharts | null = null
const numberFormatter = new Intl.NumberFormat('zh-CN')
type BehaviorRow = {
  label: string
  value: number
  color: string
  percentage: number
}

const columns: TableColumnsType<BehaviorRow> = [
  { title: '行为类型', dataIndex: 'label', key: 'label' },
  { title: '行为次数', dataIndex: 'value', key: 'value', align: 'right' },
  { title: '占比', dataIndex: 'percentage', key: 'percentage', align: 'right' },
]

const rows = computed(() => {
  const total =
    props.overview.pv_count +
    props.overview.cart_count +
    props.overview.fav_count +
    props.overview.buy_count
  return [
    { label: '浏览', value: props.overview.pv_count, color: '#e45b4a' },
    { label: '加购', value: props.overview.cart_count, color: '#d89a20' },
    { label: '收藏', value: props.overview.fav_count, color: '#58b7ad' },
    { label: '购买', value: props.overview.buy_count, color: '#237c76' },
  ].map((item) => ({ ...item, percentage: (item.value / total) * 100 }))
})

function renderChart(): void {
  if (!chartElement.value) return
  chart ??= echarts.init(chartElement.value)
  chart.setOption(
    {
      animationDuration: 500,
      grid: { left: 0, right: 0, top: 0, bottom: 0 },
      xAxis: { type: 'value', max: 100, show: false },
      yAxis: { type: 'category', data: ['行为构成'], show: false },
      tooltip: {
        trigger: 'item',
        backgroundColor: '#202124',
        borderWidth: 0,
        textStyle: { color: '#fffefc', fontSize: 12 },
        formatter(params: unknown): string {
          const item = params as { seriesName: string; value: number }
          return `${item.seriesName}<br/>占比&nbsp;&nbsp;${Number(item.value).toFixed(4)}%`
        },
      },
      series: rows.value.map((item, index) => ({
        name: item.label,
        type: 'bar',
        stack: 'total',
        data: [item.percentage],
        barWidth: 30,
        itemStyle: {
          color: item.color,
          borderRadius:
            index === 0
              ? [4, 0, 0, 4]
              : index === rows.value.length - 1
                ? [0, 4, 4, 0]
                : 0,
        },
        emphasis: { disabled: true },
      })),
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

watch(
  () => props.overview,
  async () => {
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
  <section id="behavior" class="behavior-section">
    <h2>行为结构</h2>
    <div ref="chartElement" class="behavior-chart" aria-label="用户行为构成图"></div>
    <ATable
      class="behavior-table"
      :columns="columns"
      :data-source="rows"
      :pagination="false"
      row-key="label"
      size="small"
      aria-label="行为构成明细"
    >
      <template #bodyCell="{ column, record }">
        <span v-if="column.key === 'label'" class="behavior-label">
          <i :style="{ backgroundColor: record.color }" aria-hidden="true"></i>
          {{ record.label }}
        </span>
        <template v-else-if="column.key === 'value'">
          {{ numberFormatter.format(record.value) }}
        </template>
        <template v-else-if="column.key === 'percentage'">
          {{ record.percentage.toFixed(4) }}%
        </template>
      </template>
    </ATable>
    <p class="behavior-insight">
      浏览行为占比最高；购买行为共
      {{ numberFormatter.format(overview.buy_count) }} 次。<br />
      行为次数不等同于订单数。
    </p>
  </section>
</template>
