<script setup lang="ts">
import ADrawer from 'ant-design-vue/es/drawer'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import ChatQueryBar from './ChatQueryBar.vue'

defineProps<{
  open: boolean
}>()

const emit = defineEmits<{
  'update:open': [value: boolean]
}>()

const chatQueryBar = ref<InstanceType<typeof ChatQueryBar> | null>(null)
const isMobile = ref(false)
let mobileMediaQuery: MediaQueryList | null = null

const drawerPlacement = computed(() => (isMobile.value ? 'bottom' : 'right'))
const drawerWidth = computed(() =>
  isMobile.value ? '100%' : 'min(620px, 100vw)',
)
const drawerHeight = computed(() =>
  isMobile.value ? 'min(82vh, 720px)' : undefined,
)

function handleAfterOpenChange(isOpen: boolean): void {
  if (isOpen) {
    void chatQueryBar.value?.focusInput()
  }
}

function updateMobileState(event?: MediaQueryListEvent): void {
  isMobile.value = event?.matches ?? mobileMediaQuery?.matches ?? false
}

onMounted(() => {
  mobileMediaQuery = window.matchMedia('(max-width: 640px)')
  updateMobileState()
  mobileMediaQuery.addEventListener('change', updateMobileState)
})

onBeforeUnmount(() => {
  mobileMediaQuery?.removeEventListener('change', updateMobileState)
})
</script>

<template>
  <ADrawer
    :open="open"
    :width="drawerWidth"
    :height="drawerHeight"
    :placement="drawerPlacement"
    root-class-name="chat-assistant-drawer"
    :autofocus="true"
    :keyboard="true"
    :mask-closable="true"
    :destroy-on-close="false"
    @update:open="emit('update:open', $event)"
    @after-open-change="handleAfterOpenChange"
  >
    <template #title>
      <div class="drawer-title">
        <strong>智能问数</strong>
        <span>围绕当前淘宝用户行为样本提问</span>
      </div>
    </template>
    <ChatQueryBar ref="chatQueryBar" variant="drawer" />
  </ADrawer>
</template>
