<script setup lang="ts">
import AStatistic from 'ant-design-vue/es/statistic'
import type { DatasetResponse, OverviewResponse } from '../types/analytics'

defineProps<{
  dataset: DatasetResponse
  overview: OverviewResponse
}>()

</script>

<template>
  <section id="core-metrics" class="kpi-band" aria-label="核心指标">
    <article class="kpi-item">
      <AStatistic :value="dataset.record_count">
        <template #title>
          <span class="kpi-label">行为记录</span>
        </template>
      </AStatistic>
      <span>PV / 收藏 / 加购 / 购买</span>
    </article>
    <article class="kpi-item">
      <AStatistic :value="overview.active_users">
        <template #title>
          <span class="kpi-label">活跃用户</span>
        </template>
      </AStatistic>
      <span>观察期去重用户</span>
    </article>
    <article class="kpi-item">
      <AStatistic :value="overview.purchase_users">
        <template #title>
          <span class="kpi-label">购买用户</span>
        </template>
      </AStatistic>
      <span>至少发生1次购买行为</span>
    </article>
    <article class="kpi-item kpi-item-highlight">
      <AStatistic
        :value="overview.purchase_user_rate"
        :precision="4"
        suffix="%"
      >
        <template #title>
          <span class="kpi-label">购买用户率</span>
        </template>
      </AStatistic>
      <span>购买用户 / 活跃用户</span>
    </article>
  </section>
</template>
