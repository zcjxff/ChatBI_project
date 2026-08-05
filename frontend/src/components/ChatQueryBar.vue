<script setup lang="ts">
import AAlert from 'ant-design-vue/es/alert'
import AButton from 'ant-design-vue/es/button'
import AInput from 'ant-design-vue/es/input'
import { nextTick, ref } from 'vue'
import { postChatQuestion } from '../api/analytics'
import type { ChatQueryOutcome } from '../types/analytics'
import ChatResultPanel from './ChatResultPanel.vue'

withDefaults(
  defineProps<{
    variant?: 'section' | 'drawer'
  }>(),
  {
    variant: 'section',
  },
)

const suggestions = ['每日购买用户率', 'Top 5购买品类']
const suggestionQuestions: Record<string, string> = {
  每日购买用户率: '每天的购买用户率是多少？',
  'Top 5购买品类': '请按脱敏品类编号统计购买次数最多的前5个品类',
}

const question = ref('')
const loading = ref(false)
const result = ref<ChatQueryOutcome | null>(null)
const requestError = ref('')
const questionInput = ref<{ focus: () => void } | null>(null)

async function submitQuestion(): Promise<void> {
  const normalized = question.value.trim()
  if (!normalized || loading.value) return

  loading.value = true
  requestError.value = ''
  result.value = null
  try {
    result.value = await postChatQuestion(normalized)
  } catch (error) {
    requestError.value =
      error instanceof Error ? error.message : '智能问数请求失败'
  } finally {
    loading.value = false
  }
}

function useSuggestion(label: string): void {
  question.value = suggestionQuestions[label]
}

async function focusInput(): Promise<void> {
  await nextTick()
  questionInput.value?.focus()
}

defineExpose({ focusInput })
</script>

<template>
  <section
    :id="variant === 'section' ? 'chat' : undefined"
    :class="['chat-section', `chat-section-${variant}`]"
  >
    <div class="chat-introduction">
      <h2>智能问数</h2>
      <p>自然语言生成只读SQL，并返回结论、图表与明细</p>
    </div>
    <div class="chat-workspace">
      <form class="chat-form" @submit.prevent="submitQuestion">
        <label class="sr-only" for="chat-question">请输入数据分析问题</label>
        <AInput
          id="chat-question"
          ref="questionInput"
          v-model:value="question"
          :maxlength="500"
          :disabled="loading"
          placeholder="例如：购买次数最多的前5个品类是什么？"
        />
        <AButton
          type="primary"
          html-type="submit"
          :loading="loading"
          :disabled="!question.trim()"
        >
          开始分析
        </AButton>
      </form>
      <div class="chat-suggestions">
        <span>示例问题</span>
        <AButton
          v-for="suggestion in suggestions"
          :key="suggestion"
          size="small"
          @click="useSuggestion(suggestion)"
        >
          {{ suggestion }}
        </AButton>
      </div>
    </div>

    <AAlert
      v-if="requestError"
      class="chat-message"
      type="error"
      show-icon
      :message="requestError"
    />
    <AAlert
      v-else-if="result?.status === 'unsupported'"
      class="chat-message"
      type="warning"
      show-icon
      :message="result.explanation"
    />
    <AAlert
      v-else-if="result?.status === 'error'"
      class="chat-message"
      type="error"
      show-icon
      :message="result.message"
    />
    <ChatResultPanel
      v-else-if="result?.status === 'success'"
      :key="result.sql"
      :result="result"
    />
  </section>
</template>
