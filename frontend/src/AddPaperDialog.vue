<script setup lang="ts">
// 서재의 직접 추가 창
// @doc: knowledge/semantic/design/AddPaper.md#5-화면
import Button from 'primevue/button'
import Dialog from 'primevue/dialog'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import { computed, ref, watch } from 'vue'
import { createAddPaperState } from './addPaperState'
import type { createLibraryState } from './libraryState'
import PaperInfoFields from './PaperInfoFields.vue'

const props = defineProps<{ library: ReturnType<typeof createLibraryState> }>()
const visible = defineModel<boolean>('visible', { required: true })

const add = createAddPaperState()
const state = add.state
const fileInput = ref<HTMLInputElement | null>(null)
const problem = computed(() => add.problem())
const duplicate = computed(() => props.library.state.papers.find((paper) => paper.id === state.duplicateId) ?? null)

watch(visible, (open) => {
  if (open) add.reset()
})

function onFile(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (file) void add.pickFile(file)
}

function megabytes(size: number): string {
  return `${(size / 1024 / 1024).toFixed(1)}MB`
}

async function submit() {
  const paper = await add.submit()
  if (!paper) return
  visible.value = false
  await props.library.load()
  const added = props.library.state.papers.find((item) => item.id === paper.id)
  if (added) props.library.select(added)
}

function showDuplicate() {
  if (!duplicate.value) return
  props.library.select(duplicate.value)
  visible.value = false
}
</script>

<template>
  <Dialog
    v-model:visible="visible"
    modal
    header="직접 추가"
    :style="{ width: '38rem' }"
    :breakpoints="{ '768px': '95vw' }"
    :closable="!state.saving"
    :close-on-escape="!state.saving"
  >
    <div class="mb-4 flex flex-wrap items-center gap-2 text-sm">
      <Button
        :label="state.file ? '다른 PDF 고르기' : 'PDF 고르기'"
        icon="pi pi-file-pdf"
        size="small"
        severity="secondary"
        :disabled="state.saving"
        @click="fileInput?.click()"
      />
      <input ref="fileInput" type="file" accept="application/pdf,.pdf" class="hidden" @change="onFile" />
      <template v-if="state.file">
        <span class="min-w-0 truncate" :title="state.file.name">{{ state.file.name }}</span>
        <span class="text-surface-500">
          {{ megabytes(state.file.size) }}<template v-if="state.pages">, {{ state.pages }}쪽</template>
        </span>
        <i v-if="state.reading" class="pi pi-spin pi-spinner text-surface-500" aria-label="PDF 정보 읽는 중" />
        <Button label="PDF 빼기" size="small" text severity="secondary" :disabled="state.saving" @click="add.clearFile()" />
      </template>
      <span v-else class="text-surface-500">PDF 없이 정보만 넣어도 됩니다.</span>
    </div>

    <PaperInfoFields v-model="state.form">
      <template #doi>
        <Button
          label="DOI로 채우기"
          size="small"
          severity="secondary"
          outlined
          class="shrink-0"
          :disabled="!state.form.doi.trim() || state.saving"
          :loading="state.lookingUp"
          @click="add.fillFromDoi()"
        />
      </template>
    </PaperInfoFields>
    <p v-if="state.lookupMessage" class="mt-2 text-xs text-surface-500">
      {{ state.lookupMessage }}
      <Button v-if="duplicate && !state.error" :label="`'${duplicate.title}' 보기`" size="small" text @click="showDuplicate" />
    </p>
    <div class="mt-2 grid grid-cols-[6rem_1fr] items-center gap-x-3 text-sm">
      <label for="add-tags" class="text-surface-500">태그</label>
      <InputText id="add-tags" v-model="state.tagsText" size="small" placeholder="쉼표로 나눠 적기" fluid />
    </div>

    <Message v-if="state.error" severity="error" size="small" class="mt-3">
      {{ state.error }}
      <Button v-if="duplicate" :label="`'${duplicate.title}' 보기`" size="small" text @click="showDuplicate" />
    </Message>

    <template #footer>
      <span class="mr-auto text-xs text-surface-500">{{ problem }}</span>
      <Button label="취소" severity="secondary" text size="small" :disabled="state.saving" @click="visible = false" />
      <Button label="추가" icon="pi pi-plus" size="small" :disabled="!!problem || state.reading" :loading="state.saving" @click="submit" />
    </template>
  </Dialog>
</template>
