<script setup lang="ts">
import AStatistic from 'ant-design-vue/es/statistic'
import * as echarts from 'echarts'
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { UserBucketItem, UserSummaryResponse } from '../types/analytics'

const props = defineProps<{ summary: UserSummaryResponse }>()
const activeDaysChartElement = ref<HTMLDivElement | null>(null)
const purchaseChartElement = ref<HTMLDivElement | null>(null)
let activeDaysChart: echarts.ECharts | null = null
let purchaseChart: echarts.ECharts | null = null

function distributionOption(
  data: UserBucketItem[],
  color: string,
): echarts.EChartsOption {
  return {
    animationDuration: 420,
    grid: { left: 2, right: 12, top: 18, bottom: 4, containLabel: true },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: '#202124',
      borderWidth: 0,
      textStyle: { color: '#fffefc', fontSize: 12 },
      formatter(params: unknown): string {
        const item = (
          params as Array<{ name: string; data: { value: number; count: number } }>
        )[0]
        return `${item.name}<br/>用户占比&nbsp;&nbsp;${item.data.value.toFixed(2)}%<br/>用户数&nbsp;&nbsp;${item.data.count.toLocaleString('zh-CN')}`
      },
    },
    xAxis: {
      type: 'category',
      data: data.map((item) => item.bucket_name),
      axisLine: { lineStyle: { color: '#a7a49d' } },
      axisTick: { show: false },
      axisLabel: {
        color: '#6f716f',
        fontSize: 11,
        margin: 12,
        fontFamily: 'Inter, PingFang SC, sans-serif',
      },
    },
    yAxis: {
      type: 'value',
      max: (value: { max: number }) => Math.ceil(value.max / 10) * 10,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: '#6f716f',
        fontSize: 11,
        formatter: '{value}%',
      },
      splitLine: { lineStyle: { color: '#dedcd7', type: 'dashed' } },
    },
    series: [
      {
        type: 'bar',
        data: data.map((item) => ({
          value: item.percentage,
          count: item.user_count,
        })),
        barMaxWidth: 34,
        itemStyle: { color, borderRadius: [2, 2, 0, 0] },
        label: {
          show: true,
          position: 'top',
          color: '#202124',
          fontSize: 10,
          formatter(params: unknown): string {
            const item = params as { value: number }
            return `${Number(item.value).toFixed(1)}%`
          },
        },
      },
    ],
  }
}

function renderCharts(): void {
  if (activeDaysChartElement.value) {
    activeDaysChart ??= echarts.init(activeDaysChartElement.value)
    activeDaysChart.setOption(
      distributionOption(props.summary.active_day_distribution, '#237c76'),
      true,
    )
  }
  if (purchaseChartElement.value) {
    purchaseChart ??= echarts.init(purchaseChartElement.value)
    purchaseChart.setOption(
      distributionOption(
        props.summary.purchase_frequency_distribution,
        '#e45b4a',
      ),
      true,
    )
  }
}

function handleResize(): void {
  activeDaysChart?.resize()
  purchaseChart?.resize()
}

onMounted(async () => {
  await nextTick()
  renderCharts()
  window.addEventListener('resize', handleResize)
})

watch(
  () => props.summary,
  async () => {
    await nextTick()
    renderCharts()
  },
)

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  activeDaysChart?.dispose()
  purchaseChart?.dispose()
})
</script>

<template>
  <section id="users" class="analysis-section user-analysis">
    <div class="analysis-section-heading">
      <span class="section-kicker">用户质量</span>
      <h2>用户活跃与购买分层</h2>
      <p>从活跃深度和购买频次识别用户结构</p>
    </div>

    <div class="user-summary-band" aria-label="用户画像指标">
      <article>
        <AStatistic :value="summary.avg_active_days" :precision="2" suffix="天" />
        <span>人均活跃天数</span>
      </article>
      <article>
        <AStatistic :value="summary.avg_pv_count" :precision="2" suffix="次" />
        <span>人均浏览次数</span>
      </article>
      <article>
        <AStatistic :value="summary.avg_cart_count" :precision="2" suffix="次" />
        <span>人均加购次数</span>
      </article>
      <article class="user-summary-highlight">
        <AStatistic
          :value="summary.purchase_user_rate"
          :precision="2"
          suffix="%"
        />
        <span>购买用户率</span>
      </article>
    </div>

    <div class="user-distribution-grid">
      <article>
        <div class="distribution-heading">
          <h3>活跃天数分布</h3>
          <span>用户留存深度</span>
        </div>
        <div
          ref="activeDaysChartElement"
          class="user-distribution-chart"
          aria-label="用户活跃天数分布图"
        ></div>
      </article>
      <article>
        <div class="distribution-heading">
          <h3>购买频次分布</h3>
          <span>用户购买成熟度</span>
        </div>
        <div
          ref="purchaseChartElement"
          class="user-distribution-chart"
          aria-label="用户购买频次分布图"
        ></div>
      </article>
    </div>

    <div class="analysis-insight-row">
      <strong>{{ summary.purchase_users.toLocaleString('zh-CN') }} 人</strong>
      <span>
        在观察期内发生过购买，占全部活跃用户的
        {{ summary.purchase_user_rate.toFixed(2) }}%；行为次数不等同于订单数。
      </span>
    </div>
  </section>
</template>
