<!-- @doc: knowledge/semantic/design/LibraryView.md#3-화면 -->
<!-- @doc: knowledge/semantic/design/Reader.md#6-화면 -->
<!-- @doc: knowledge/semantic/design/Citations.md#6-api와-화면 -->
<!-- @doc: knowledge/semantic/design/ReadingStatus.md#3-화면 -->
<!-- @doc: knowledge/semantic/design/CitationStyles.md#5-복사 -->
<!-- @doc: knowledge/semantic/design/AddPaper.md#5-화면 -->
<!-- @doc: knowledge/semantic/design/Tags.md#4-화면 -->
<script setup lang="ts">
import Button from 'primevue/button'
import Chip from 'primevue/chip'
import ConfirmPopup from 'primevue/confirmpopup'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import SelectButton from 'primevue/selectbutton'
import Tag from 'primevue/tag'
import Textarea from 'primevue/textarea'
import { useConfirm } from 'primevue/useconfirm'
import { computed, ref, watch } from 'vue'
import { ITEM_TYPE_LABELS, READ_STATUSES, formatDateTime } from './labels'
import { createLibraryState } from './libraryState'
import CitationLists from './CitationLists.vue'
import CiteDialog from './CiteDialog.vue'
import PaperInfoDialog from './PaperInfoDialog.vue'
import PdfPanel from './PdfPanel.vue'

const props = defineProps<{ library: ReturnType<typeof createLibraryState> }>()
const emit = defineEmits<{ read: [paper: { id: number; title: string }] }>()
const paper = computed(() => props.library.selected.value)
const removing = ref(false)
const citing = ref(false)
const editing = ref(false)
const newTag = ref('')

// 태그를 붙이거나 떼면 바로 저장한다.
async function addTag() {
  const current = paper.value
  const name = newTag.value.trim()
  if (!current || !name) return
  if (await props.library.setTags(current, [...current.tags, name])) newTag.value = ''
}

function removeTag(name: string) {
  const current = paper.value
  if (current) void props.library.setTags(current, current.tags.filter((tag) => tag !== name))
}
const confirm = useConfirm()

const note = ref('')
const savingNote = ref(false)
const noteSaved = ref(false)
const noteDirty = computed(() => (paper.value?.note ?? '') !== note.value)

watch(
  () => paper.value?.id,
  () => {
    note.value = paper.value?.note ?? ''
    noteSaved.value = false
  },
  { immediate: true },
)

async function changeStatus(value: string | null) {
  if (!paper.value || !value || value === paper.value.read_status) return
  await props.library.changeReading(paper.value, { read_status: value })
}

async function saveNote() {
  if (!paper.value) return
  savingNote.value = true
  try {
    noteSaved.value = await props.library.changeReading(paper.value, { note: note.value })
    if (noteSaved.value) {
      note.value = paper.value?.note ?? ''
      setTimeout(() => (noteSaved.value = false), 2000)
    }
  } finally {
    savingNote.value = false
  }
}

function openPdf(target: { id: number; title: string }) {
  emit('read', { id: target.id, title: target.title })
}

function askRemove(event: Event) {
  const target = paper.value
  if (!target) return
  confirm.require({
    target: event.currentTarget as HTMLElement,
    message: '이 논문을 서재에서 지울까요?',
    icon: 'pi pi-exclamation-triangle',
    rejectProps: { label: '취소', severity: 'secondary', outlined: true },
    acceptProps: { label: '삭제', severity: 'danger' },
    accept: async () => {
      removing.value = true
      try {
        await props.library.remove(target)
      } finally {
        removing.value = false
      }
    },
  })
}
</script>

<template>
  <div v-if="paper" class="flex flex-col gap-4 p-4">
    <div class="flex flex-col gap-1">
      <div class="flex items-center justify-between gap-2">
        <Tag :value="ITEM_TYPE_LABELS[paper.item_type] ?? paper.item_type" severity="secondary" />
        <div class="flex items-center">
          <Button icon="pi pi-pencil" label="정보 고치기" size="small" text @click="editing = true" />
          <Button icon="pi pi-copy" label="인용" size="small" text @click="citing = true" />
        </div>
      </div>
      <h2 class="text-lg leading-snug font-semibold">{{ paper.title }}</h2>
      <p class="text-sm text-surface-600 dark:text-surface-300">
        {{ paper.authors.join(', ') || '저자 정보 없음' }}
      </p>
    </div>

    <div class="flex flex-col gap-1">
      <SelectButton
        :model-value="paper.read_status"
        :options="[...READ_STATUSES]"
        option-label="label"
        option-value="value"
        :allow-empty="false"
        size="small"
        aria-label="읽기 상태"
        @update:model-value="changeStatus"
      />
      <!-- @doc: knowledge/semantic/design/LibraryStats.md#31-다-읽은-시각 -->
      <p v-if="paper.read_at" class="text-xs text-surface-500 tabular-nums">다 읽은 날 {{ formatDateTime(paper.read_at) }}</p>
    </div>

    <dl class="grid grid-cols-[5rem_1fr] gap-x-3 gap-y-2 text-sm">
      <dt class="text-surface-500">연도</dt>
      <dd>{{ paper.year ?? '—' }}</dd>
      <dt class="text-surface-500">게재처</dt>
      <dd>{{ paper.venue ?? '—' }}</dd>
      <!-- @doc: knowledge/semantic/design/LibraryStats.md#32-openalex-학문세부-학문 -->
      <dt class="text-surface-500">분야</dt>
      <dd>{{ [paper.field, paper.subfield].filter(Boolean).join(' › ') || '—' }}</dd>
      <dt class="text-surface-500">DOI</dt>
      <dd class="break-all">
        <a v-if="paper.doi" :href="`https://doi.org/${paper.doi}`" target="_blank" rel="noopener" class="text-primary hover:underline">{{ paper.doi }}</a>
        <span v-else>—</span>
      </dd>
      <dt class="text-surface-500">원문</dt>
      <dd class="break-all">
        <a v-if="paper.url" :href="paper.url" target="_blank" rel="noopener" class="text-primary hover:underline">{{ paper.url }}</a>
        <span v-else>—</span>
      </dd>
      <dt class="text-surface-500">태그</dt>
      <dd class="flex flex-col gap-1">
        <div class="flex flex-wrap items-center gap-1">
          <Chip v-for="tag in paper.tags" :key="tag" :label="tag" removable class="!py-0.5 !text-xs" @remove="removeTag(tag)" />
          <InputText
            v-model="newTag"
            size="small"
            class="w-36"
            placeholder="태그 더하기"
            list="paper-tag-names"
            aria-label="태그 더하기"
            @keydown.enter.prevent="addTag"
          />
          <datalist id="paper-tag-names">
            <option v-for="tag in library.tags.value" :key="tag.name" :value="tag.name" />
          </datalist>
        </div>
        <Message v-if="library.state.tagError" severity="error" size="small">{{ library.state.tagError }}</Message>
      </dd>
      <dt class="text-surface-500">추가일</dt>
      <dd class="tabular-nums">{{ formatDateTime(paper.created_at) }}</dd>
      <dt class="text-surface-500">읽은 날</dt>
      <dd class="tabular-nums">{{ formatDateTime(paper.last_read_at) }}</dd>
    </dl>

    <CiteDialog v-model:visible="citing" :work="paper" />
    <PaperInfoDialog v-model:visible="editing" :paper="paper" :library="library" />

    <PdfPanel :paper="paper" @changed="library.load()" @read="openPdf" />

    <div class="flex flex-col gap-2">
      <label for="note" class="text-sm text-surface-500">메모</label>
      <Textarea id="note" v-model="note" auto-resize rows="5" placeholder="읽으며 남길 내용을 적으세요." fluid />
      <div class="flex items-center gap-2">
        <Button label="메모 저장" icon="pi pi-save" size="small" :disabled="!noteDirty" :loading="savingNote" @click="saveNote" />
        <span v-if="noteSaved" class="text-sm text-primary"><i class="pi pi-check" /> 저장됨</span>
      </div>
      <Message v-if="library.state.readingError" severity="error">{{ library.state.readingError }}</Message>
    </div>

    <div class="border-t border-surface-200 pt-4 dark:border-surface-700">
      <CitationLists :paper-id="paper.id" @added="library.load()" />
    </div>

    <div class="flex flex-col gap-2 border-t border-surface-200 pt-4 dark:border-surface-700">
      <ConfirmPopup />
      <Button label="서재에서 삭제" icon="pi pi-trash" severity="danger" outlined :loading="removing" @click="askRemove" />
      <Message v-if="library.state.removeError" severity="error">{{ library.state.removeError }}</Message>
    </div>
  </div>
</template>
