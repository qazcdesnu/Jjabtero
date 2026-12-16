// @doc: knowledge/semantic/design/UiLayout.md#5-나중에-불러오는-화면
import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

// /api는 백엔드 기본 주소로 넘긴다. knowledge/semantic/design/AppSkeleton.md 3절 참조.
export default defineConfig({
  plugins: [vue(), tailwindcss()],
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'vue', test: /node_modules[\\/]@?vue[\\/]/, priority: 2 },
            { name: 'datatable', test: /node_modules[\\/]primevue[\\/](datatable|paginator|virtualscroller)[\\/]/, priority: 1, includeDependenciesRecursively: false },
            { name: 'primevue-core', test: /node_modules[\\/](@primevue[\\/]core|@primeuix)[\\/]/, priority: 1 },
          ],
        },
      },
    },
  },
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
