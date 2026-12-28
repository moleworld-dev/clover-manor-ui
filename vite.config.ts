import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'

const at = (f: string) => fileURLToPath(new URL(f, import.meta.url))

export default defineConfig(({ mode }) =>
  mode === 'lib'
    ? {
        // 样式和图片由 tools/build_css.mjs 单独处理：打包器在库模式下会把所有图片转成文本塞进样式表
        plugins: [react()],
        publicDir: false,
        build: {
          lib: { entry: { index: 'src/index.ts', items: 'src/items.tsx', creatures: 'src/creatures.tsx', actors: 'src/actors.tsx', farm: 'src/farm.tsx', home: 'src/home.tsx', news: 'src/news.tsx', hero: 'src/hero.tsx', sounds: 'src/sounds.tsx', music: 'src/music.ts' }, formats: ['es', 'cjs'], fileName: (f, name) => `${name}.${f === 'es' ? 'js' : 'cjs'}` },
          // 子路径也要排除，否则会把第二份 React 运行时打进产物
          rollupOptions: { external: /^react(-dom)?(\/|$)/, output: { banner: "'use client';" } },
        },
      }
    : {
        plugins: [react()],
        base: './',
        resolve: { alias: [
          { find: /^clover-manor-ui$/, replacement: at('./src/index.ts') },
          { find: /^clover-manor-ui\/(items|creatures|actors|farm|home|news|hero|sounds)$/, replacement: at('./src') + '/$1.tsx' },
          { find: /^clover-manor-ui\/music$/, replacement: at('./src/music.ts') },
          { find: /^clover-manor-ui\/(items|creatures|actors|farm|home|news|sounds)\.css$/, replacement: at('./src/styles') + '/$1.css' },
          { find: /^clover-manor-ui\/assets\//, replacement: at('./src/assets') + '/' },
        ] },
        // 素材上万个文件，一重出或一打包就是上万条变动通知，会把开发服务卡死好几分钟；它们改了刷新页面就行
        server: { fs: { allow: [at('.')] }, watch: { ignored: ['**/src/assets/**', '**/dist/**', '**/dist-demo/**', '**/.cache/**', '**/tests/**', '**/tools/**'] } },
        build: { outDir: '../dist-demo', emptyOutDir: true, assetsInlineLimit: 0 },
      },
)
