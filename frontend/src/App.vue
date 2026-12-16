<!-- @doc: knowledge/semantic/design/AppSkeleton.md#3-프론트엔드-앱 -->
<!-- @doc: knowledge/semantic/design/UiLayout.md#3-화면-배치 -->
<!-- @doc: knowledge/semantic/design/LibraryView.md#3-화면 -->
<!-- @doc: knowledge/semantic/design/LibraryFilter.md#3-화면-상태 -->
<!-- @doc: knowledge/semantic/design/DriveSync.md#7-화면 -->
<!-- @doc: knowledge/semantic/design/Auth.md#6-화면 -->
<!-- @doc: knowledge/semantic/design/Settings.md#4-화면 -->
<!-- @doc: knowledge/semantic/design/Reader.md#6-화면 -->
<!-- @doc: knowledge/semantic/design/Citations.md#6-api와-화면 -->
<!-- @doc: knowledge/semantic/design/CitationGraph.md#4-화면 -->
<!-- @doc: knowledge/semantic/design/AiChat.md#6-화면 -->
<!-- @doc: knowledge/semantic/design/LibraryStats.md#5-화면 -->
<script setup lang="ts">
import Button from 'primevue/button'
import Splitter from 'primevue/splitter'
import SplitterPanel from 'primevue/splitterpanel'
import Tag from 'primevue/tag'
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { fetchHealth, type Health } from './api'
import { createAuthState, watchUnauthorized } from './auth'
import LoginView from './LoginView.vue'
import { createDriveState } from './driveState'
import DriveStatus from './DriveStatus.vue'
import LibraryView from './LibraryView.vue'
import { lazyView } from './lazyView'
import type { LibraryFilter } from './libraryFilter'
import { createLibraryState } from './libraryState'
import { DEFAULT_VIEW } from './navigation'
import PaperDetail from './PaperDetail.vue'
import ProfileDialog from './ProfileDialog.vue'
import { createSearchState } from './searchState'

// pdf.js가 무거우므로 리더는 처음 열 때 불러온다.
const ReaderView = lazyView(() => import('./ReaderView.vue'))
// ECharts도 무거우므로 그래프 화면을 처음 열 때 불러온다.
const GraphView = lazyView(() => import('./GraphView.vue'))
const StatsView = lazyView(() => import('./StatsView.vue'))
// 첫 화면(검색)에서 쓰지 않는 화면도 처음 열 때 불러와 첫 화면 묶음을 줄인다.
const SearchResultDetail = lazyView(() => import('./SearchResultDetail.vue'))
const SettingsView = lazyView(() => import('./SettingsView.vue'))
const RecommendView = lazyView(() => import('./RecommendView.vue'))
import SearchView from './SearchView.vue'
import Sidebar from './Sidebar.vue'

const view = ref<string>(DEFAULT_VIEW)
const search = createSearchState()
const library = createLibraryState()
const drive = createDriveState(() => library.load())
const auth = createAuthState()
// 머리줄의 계정 버튼으로 여는 프로필 창
const profileOpen = ref(false)
// 프로필에서 AI 키나 모델을 바꿀 때마다 늘려, 리더의 AI 대화 칸이 키 상태를 다시 읽게 한다.
const aiKeyVersion = ref(0)
const ready = ref(false)
// opened: 리더를 연 횟수. 판을 바꾸면 늘려 리더를 그 판으로 새로 만든다.
const reading = ref<{ id: number; title: string; opened?: number } | null>(null)

watchUnauthorized(() => auth.refresh())

watch(view, (name) => {
  reading.value = null
  if (name === 'library') library.load()
})
// 그래프에서 고른 서재 논문을 서재 화면에서 연다. 필터에 가려지지 않게 필터를 푼다.
function openInLibrary(paperId: number) {
  library.clearFilter()
  library.state.selectedId = paperId
  view.value = 'library'
}
// 통계 차트를 누르면 그 조건으로 거른 서재 화면으로 간다.
function filterLibrary(filter: LibraryFilter) {
  library.state.filter = filter
  view.value = 'library'
}
// 리더를 닫으면 서재 목록을 다시 불러와 마지막으로 읽은 시각을 보인다.
function closeReader() {
  reading.value = null
  library.load()
}
// 리더에서 다른 판을 고르면 그 판으로 리더를 다시 열고, 서재 목록의 PDF 출처를 새로 읽는다.
function switchReaderVersion() {
  if (reading.value) reading.value = { ...reading.value, opened: (reading.value.opened ?? 0) + 1 }
  library.load()
}
const health = ref<Health | null>(null)
const healthFailed = ref(false)

onUnmounted(() => drive.stop())

async function signOut() {
  drive.stop()
  await auth.signOut()
}

onMounted(async () => {
  await auth.refresh()
  ready.value = true
  if (auth.needsLogin.value) return
  library.load()
  drive.start()
  try {
    health.value = await fetchHealth()
  } catch {
    healthFailed.value = true
  }
})
</script>

<template>
  <div v-if="!ready" class="h-full bg-surface-50 dark:bg-surface-950" />
  <LoginView v-else-if="auth.needsLogin.value" />
  <div v-else class="flex h-full flex-col bg-surface-50 text-surface-800 dark:bg-surface-950 dark:text-surface-100">
    <header
      class="flex items-center justify-between border-b border-surface-200 bg-surface-0 px-4 py-2 dark:border-surface-700 dark:bg-surface-900"
    >
      <div class="flex items-center gap-2">
        <i class="pi pi-bookmark-fill text-primary text-lg" />
        <span class="text-lg font-semibold tracking-tight">Jjabtero</span>
      </div>
      <div class="flex items-center gap-3">
        <DriveStatus :drive="drive" />
        <Tag v-if="health" severity="secondary" :value="`v${health.version}`" />
        <Tag v-else-if="healthFailed" severity="danger" value="서버에 연결할 수 없음" />
        <Tag v-else severity="secondary" value="서버 확인 중" />
        <Button
          :label="auth.state.me?.email ?? '프로필'"
          icon="pi pi-user"
          size="small"
          text
          severity="secondary"
          aria-label="프로필 설정"
          title="프로필 설정"
          @click="profileOpen = true"
        />
        <Button v-if="auth.state.me?.email" label="로그아웃" icon="pi pi-sign-out" size="small" text severity="secondary" @click="signOut" />
      </div>
    </header>

    <Splitter v-if="reading" key="reader" class="min-h-0 flex-1 rounded-none border-0">
      <SplitterPanel :size="15" :min-size="10" class="overflow-auto">
        <Sidebar v-model="view" :library="library" />
      </SplitterPanel>
      <SplitterPanel :size="85" :min-size="50" class="overflow-hidden">
        <ReaderView
          :key="`${reading.id}:${reading.opened ?? 0}`"
          :paper-id="reading.id"
          :title="reading.title"
          @close="closeReader"
          @switch="switchReaderVersion"
          :ai-key-version="aiKeyVersion"
          @added="library.load()"
          @profile="profileOpen = true"
        />
      </SplitterPanel>
    </Splitter>
    <Splitter v-else-if="view === 'settings' || view === 'recommend' || view === 'graph' || view === 'stats'" key="wide" class="min-h-0 flex-1 rounded-none border-0">
      <SplitterPanel :size="15" :min-size="10" class="overflow-auto">
        <Sidebar v-model="view" :library="library" />
      </SplitterPanel>
      <SplitterPanel :size="85" :min-size="50" class="overflow-auto">
        <SettingsView v-if="view === 'settings'" />
        <RecommendView v-else-if="view === 'recommend'" @added="library.load()" />
        <StatsView
          v-else-if="view === 'stats'"
          :tags="library.state.filter.tags"
          :all-tags="library.tags.value"
          @update:tags="(names: string[]) => (library.state.filter.tags = names)"
          @untag="library.toggleTag"
          @filter="filterLibrary"
          @open="openInLibrary"
        />
        <GraphView
          v-else
          :tags="library.state.filter.tags"
          :all-tags="library.tags.value"
          @update:tags="(names: string[]) => (library.state.filter.tags = names)"
          @added="library.load()"
          @open="openInLibrary"
          @untag="library.toggleTag"
        />
      </SplitterPanel>
    </Splitter>
    <Splitter v-else key="main" class="min-h-0 flex-1 rounded-none border-0">
      <SplitterPanel :size="15" :min-size="10" class="overflow-auto">
        <Sidebar v-model="view" :library="library" />
      </SplitterPanel>
      <SplitterPanel :size="55" :min-size="30" class="overflow-auto">
        <SearchView v-if="view === 'search'" :search="search" />
        <LibraryView v-else :library="library" />
      </SplitterPanel>
      <SplitterPanel :size="30" :min-size="20" class="overflow-auto">
        <SearchResultDetail v-if="view === 'search' && search.selected.value" :search="search" />
        <PaperDetail
          v-else-if="view === 'library' && library.selected.value"
          :library="library"
          @read="(paper) => (reading = paper)"
        />
        <div v-else class="flex h-full flex-col items-center justify-center gap-2 text-surface-500">
          <i class="pi pi-file text-4xl" />
          <p>항목을 고르면 여기에 상세가 보입니다.</p>
        </div>
      </SplitterPanel>
    </Splitter>
    <ProfileDialog v-model:visible="profileOpen" :email="auth.state.me?.email ?? null" @changed="aiKeyVersion += 1" />
  </div>
</template>
