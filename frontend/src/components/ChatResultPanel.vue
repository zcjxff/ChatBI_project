<script setup lang="ts">
import AButton from 'ant-design-vue/es/button'
import ATag from 'ant-design-vue/es/tag'
import * as echarts from 'echarts'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { ChatQuerySuccess } from '../types/analytics'

const props = defineProps<{ result: ChatQuerySuccess }>()
const chartElement = ref<HTMLDivElement | null>(null)
const showSql = ref(false)
let chart: echarts.ECharts | null = null

const chartData = computed(() => {
  if (!props.result.chart) return null
  const xIndex = props.result.columns.indexOf(props.result.chart.x_field)
  const yIndex = props.result.columns.indexOf(props.result.chart.y_field)
  return {
    labels: props.result.rows.map((row) => String(row[xIndex] ?? '')),
    values: props.result.rows.map((row) => Number(row[yIndex] ?? 0)),
  }
})

function renderChart(): void {
  if (!chartElement.value || !props.result.chart || !chartData.value) return
  chart ??= echarts.init(chartElement.value)
  const isPie = props.result.chart.type === 'pie'
  chart.setOption(
    {
      animationDuration: 450,
      color: ['#e45b4a', '#237c76', '#d89a20', '#58b7ad'],
      title: {
        text: props.result.chart.title,
        left: 0,
        top: 0,
        textStyle: {
          color: '#202124',
          fontFamily: 'PingFang SC, Noto Sans SC, sans-serif',
          fontSize: 15,
          fontWeight: 600,
        },
      },
      tooltip: {
        trigger: isPie ? 'item' : 'axis',
        backgroundColor: '#202124',
        borderWidth: 0,
        textStyle: { color: '#fffefc' },
      },
      grid: isPie
        ? undefined
        : { left: 8, right: 8, top: 48, bottom: 8, containLabel: true },
      xAxis: isPie
        ? undefined
        : {
            type: 'category',
            data: chartData.value.labels,
            axisTick: { show: false },
            axisLine: { lineStyle: { color: '#a7a49d' } },
            axisLabel: { color: '#6f716f', fontSize: 11 },
          },
      yAxis: isPie
        ? undefined
        : {
            type: 'value',
            axisLine: { show: false },
            axisTick: { show: false },
            splitLine: { lineStyle: { color: '#dedcd7', type: 'dashed' } },
            axisLabel: { color: '#6f716f', fontSize: 11 },
          },
      series: [
        isPie
          ? {
              type: 'pie',
              radius: ['42%', '68%'],
              data: chartData.value.labels.map((name, index) => ({
                name,
                value: chartData.value?.values[index] ?? 0,
              })),
            }
          : {
              type: props.result.chart.type,
              data: chartData.value.values,
              barMaxWidth: 42,
              symbolSize: 7,
              lineStyle: { color: '#e45b4a', width: 2.5 },
              itemStyle: {
                color: props.result.chart.type === 'bar' ? '#237c76' : '#fffefc',
                borderColor: '#e45b4a',
                borderWidth: props.result.chart.type === 'line' ? 2 : 0,
              },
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

watch(
  () => props.result,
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
  <div class="chat-result-panel">
    <div class="chat-answer">
      <p class="result-kicker">分析结论</p>
      <p>{{ result.answer }}</p>
      <div class="result-meta">
        <ATag :bordered="false">返回 {{ result.row_count }} 行</ATag>
        <ATag :bordered="false">
          查询耗时 {{ result.query_elapsed_ms.toFixed(1) }} ms
        </ATag>
        <ATag :bordered="false">{{ result.model }}</ATag>
      </div>
      <AButton
        class="sql-toggle"
        size="small"
        @click="showSql = !showSql"
      >
        {{ showSql ? '收起SQL' : '查看生成的SQL' }}
      </AButton>
      <pre v-if="showSql"><code>{{ result.sql }}</code></pre>
    </div>
    <div
      v-if="result.chart"
      ref="chartElement"
      class="chat-result-chart"
      aria-label="智能问数结果图表"
    ></div>
    <section v-if="result.columns.length && result.rows.length" class="chat-result-table">
      <div class="chat-result-table-header">
        <span>查询明细</span>
        <span>{{ result.row_count }} 行结果</span>
      </div>
      <div class="chat-result-table-scroll">
        <table>
          <thead>
            <tr>
              <th v-for="column in result.columns" :key="column">{{ column }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, rowIndex) in result.rows" :key="rowIndex">
              <td v-for="(value, columnIndex) in row" :key="columnIndex">
                {{ value ?? '-' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>
