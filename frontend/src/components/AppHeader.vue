<script setup lang="ts">
import AButton from 'ant-design-vue/es/button'
import AMenu, { MenuItem as AMenuItem } from 'ant-design-vue/es/menu'
import {
  BookOpenIcon,
  SparklesIcon,
} from '@heroicons/vue/24/outline'
import { onBeforeUnmount, onMounted, ref } from 'vue'

const emit = defineEmits<{
  openChat: []
}>()

const navigation = [
  { label: '分析总览', href: '#overview' },
  { label: '趋势分析', href: '#trends' },
  { label: '品类分析', href: '#categories' },
  { label: '用户分析', href: '#users' },
]

const activeNavigation = ref('分析总览')
let scrollAnimationFrame: number | null = null
let hashScrollTimer: number | null = null
const hashAlignmentTimers: number[] = []

function updateActiveNavigation(): void {
  const headerHeight =
    document.querySelector<HTMLElement>('.app-header')?.offsetHeight ?? 0
  const readingLine = window.scrollY + headerHeight + 28
  let currentItem = navigation[0]

  for (const item of navigation) {
    const section = document.querySelector<HTMLElement>(item.href)
    if (section && section.offsetTop <= readingLine) {
      currentItem = item
    }
  }

  activeNavigation.value = currentItem.label
}

function handleScroll(): void {
  if (scrollAnimationFrame !== null) return
  scrollAnimationFrame = window.requestAnimationFrame(() => {
    updateActiveNavigation()
    scrollAnimationFrame = null
  })
}

function scrollToNavigation(
  item: (typeof navigation)[number],
  behavior: ScrollBehavior,
  updateHistory: boolean,
): boolean {
  const section = document.querySelector<HTMLElement>(item.href)
  if (!section) return false

  activeNavigation.value = item.label
  if (updateHistory) {
    window.history.pushState(null, '', item.href)
  }
  const headerHeight =
    document.querySelector<HTMLElement>('.app-header')?.offsetHeight ?? 0
  const targetTop =
    section.getBoundingClientRect().top + window.scrollY - headerHeight - 16
  const previousScrollBehavior = document.documentElement.style.scrollBehavior
  if (behavior === 'auto') {
    document.documentElement.style.scrollBehavior = 'auto'
  }
  window.scrollTo({ top: Math.max(0, targetTop), behavior })
  document.documentElement.style.scrollBehavior = previousScrollBehavior
  return true
}

function navigateTo(item: (typeof navigation)[number]): void {
  scrollToNavigation(item, 'smooth', true)
}

function restoreHashNavigation(
  item: (typeof navigation)[number],
  attempt = 0,
): void {
  if (scrollToNavigation(item, 'auto', false)) {
    for (const delay of [300, 900]) {
      hashAlignmentTimers.push(
        window.setTimeout(() => {
          scrollToNavigation(item, 'auto', false)
        }, delay),
      )
    }
    return
  }
  if (attempt >= 40) return
  hashScrollTimer = window.setTimeout(() => {
    restoreHashNavigation(item, attempt + 1)
  }, 100)
}

onMounted(() => {
  const hashItem = navigation.find((item) => item.href === window.location.hash)
  if (hashItem) {
    activeNavigation.value = hashItem.label
    restoreHashNavigation(hashItem)
  } else {
    updateActiveNavigation()
  }
  window.addEventListener('scroll', handleScroll, { passive: true })
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', handleScroll)
  if (scrollAnimationFrame !== null) {
    window.cancelAnimationFrame(scrollAnimationFrame)
  }
  if (hashScrollTimer !== null) {
    window.clearTimeout(hashScrollTimer)
  }
  for (const timer of hashAlignmentTimers) {
    window.clearTimeout(timer)
  }
})
</script>

<template>
  <header class="app-header">
    <a class="brand" href="#overview" aria-label="返回分析总览">
      <span class="brand-main">Commerce<span>Lens</span></span>
      <span class="brand-subtitle">电商行为洞察</span>
    </a>
    <AMenu
      class="main-navigation"
      mode="horizontal"
      :selected-keys="[activeNavigation]"
      aria-label="主导航"
    >
      <AMenuItem
        v-for="item in navigation"
        :key="item.label"
        @click="navigateTo(item)"
      >
        <a :href="item.href" @click.prevent>
          {{ item.label }}
        </a>
      </AMenuItem>
    </AMenu>
    <div class="header-actions">
      <AButton class="methodology-link" type="text" href="#scope">
        <template #icon>
          <BookOpenIcon aria-hidden="true" />
        </template>
        <span>数据口径</span>
      </AButton>
      <AButton
        class="chat-entry-button"
        type="primary"
        @click="emit('openChat')"
      >
        <template #icon>
          <SparklesIcon aria-hidden="true" />
        </template>
        智能问数
      </AButton>
    </div>
  </header>
</template>
