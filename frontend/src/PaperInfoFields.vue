<script setup lang="ts">
// 서지 정보 입력 칸. 정보 고치기 창과 직접 추가 창이 함께 쓴다.
// @doc: knowledge/semantic/design/AddPaper.md#5-화면
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import Textarea from 'primevue/textarea'
import { ITEM_TYPE_LABELS } from './labels'
import { venueLabel, type PaperInfoForm } from './paperInfoForm'

const form = defineModel<PaperInfoForm>({ required: true })
const itemTypes = Object.entries(ITEM_TYPE_LABELS).map(([value, label]) => ({ value, label }))
</script>

<template>
  <div class="grid grid-cols-[6rem_1fr] items-center gap-x-3 gap-y-2 text-sm">
    <label for="info-title" class="text-surface-500">제목</label>
    <InputText id="info-title" v-model="form.title" size="small" fluid />
    <label for="info-authors" class="self-start pt-1 text-surface-500">저자</label>
    <Textarea id="info-authors" v-model="form.authorsText" rows="3" auto-resize placeholder="한 줄에 한 명" size="small" fluid />
    <label for="info-type" class="text-surface-500">항목 종류</label>
    <Select
      v-model="form.item_type"
      input-id="info-type"
      :options="itemTypes"
      option-label="label"
      option-value="value"
      size="small"
      fluid
    />
    <label for="info-year" class="text-surface-500">연도</label>
    <InputText id="info-year" v-model="form.year" size="small" inputmode="numeric" class="w-24" />
    <label for="info-venue" class="text-surface-500">{{ venueLabel(form.item_type) }}</label>
    <InputText id="info-venue" v-model="form.venue" size="small" fluid />
    <label for="info-doi" class="text-surface-500">DOI</label>
    <div class="flex items-center gap-2">
      <InputText id="info-doi" v-model="form.doi" size="small" placeholder="10.xxxx/..." fluid />
      <slot name="doi" />
    </div>
    <label for="info-url" class="text-surface-500">URL</label>
    <InputText id="info-url" v-model="form.url" size="small" fluid />
  </div>
</template>
