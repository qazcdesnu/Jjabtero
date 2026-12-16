<script setup lang="ts">
// 논문 상세의 정보 고치기 창
// @doc: knowledge/semantic/design/AddPaper.md#5-화면
import Button from 'primevue/button'
import Dialog from 'primevue/dialog'
import Message from 'primevue/message'
import { computed, ref, watch } from 'vue'
import type { Paper } from './api'
import type { createLibraryState } from './libraryState'
import PaperInfoFields from './PaperInfoFields.vue'
import { emptyForm, formFromPaper, formProblem, infoFromForm } from './paperInfoForm'

const props = defineProps<{ paper: Paper; library: ReturnType<typeof createLibraryState> }>()
const visible = defineModel<boolean>('visible', { required: true })

const form = ref(emptyForm())
const error = ref('')
const saving = ref(false)
const problem = computed(() => formProblem(form.value))

watch(visible, (open) => {
  if (!open) return
  form.value = formFromPaper(props.paper)
  error.value = ''
})

async function save() {
  if (problem.value) return
  saving.value = true
  try {
    error.value = await props.library.changeInfo(props.paper, infoFromForm(form.value))
    if (!error.value) visible.value = false
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <Dialog v-model:visible="visible" modal header="정보 고치기" :style="{ width: '36rem' }" :breakpoints="{ '768px': '95vw' }">
    <PaperInfoFields v-model="form" />
    <Message v-if="error" severity="error" size="small" class="mt-3">{{ error }}</Message>
    <template #footer>
      <span class="mr-auto text-xs text-surface-500">{{ problem }}</span>
      <Button label="취소" severity="secondary" text size="small" @click="visible = false" />
      <Button label="저장" icon="pi pi-save" size="small" :disabled="!!problem" :loading="saving" @click="save" />
    </template>
  </Dialog>
</template>
