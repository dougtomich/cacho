import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The original Cacho hair page now lives at cacho55.com/old/.
// The site root is the chemical lookup in /lookup, copied into dist by the build script.
export default defineConfig({
  plugins: [react()],
  base: '/old/',
  build: { outDir: 'dist/old', emptyOutDir: true },
})
