/** 打包样式与图片：合并、压缩，图片原样复制成相对路径，不转成文本塞进样式表。 */
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { transformWithEsbuild } from 'vite'

const at = (p) => fileURLToPath(new URL(`../${p}`, import.meta.url))
const read = (names) => names.map((n) => readFileSync(at(`src/styles/${n}.css`), 'utf8').replace(/^@import [^\n]*\n/gm, '')).join('\n')
const core = ['base', 'controls', 'content', 'game', 'play', 'motion']
const files = {
  style: [...core, 'parts.page', 'parts.boxy', 'parts.round', 'parts.mobile', 'mobile-motion', 'rigs', 'parts.hero', 'hero-art', 'actors.spirit', 'scenes.page', 'scenes.hero'],
  boxy: [...core, 'parts.page', 'parts.boxy', 'scenes.page'],
  round: [...core, 'parts.page', 'parts.round', 'scenes.page'],
  mobile: [...core, 'parts.mobile', 'mobile-motion', 'rigs'],
  hero: [...core, 'parts.hero', 'hero-art', 'actors.spirit', 'scenes.hero'],
  items: ['items'],
  creatures: ['creatures', 'actors.creature', 'angels'],
  actors: ['actors.mole', 'actors.folk', 'actors.lamu'],
  farm: ['farm'],
  home: ['home-art', 'rooms', 'home'],
  news: ['news-art', 'news'],
  sounds: ['sounds'],
}
const used = new Set()
mkdirSync(at('dist'), { recursive: true })
for (const [name, list] of Object.entries(files)) {
  const css = read(list).replace(/url\(\.\.\/assets\/([^)]+)\)/g, (_, f) => { used.add(f); return `url(./assets/${f})` })
  const { code } = await transformWithEsbuild(css, `${name}.css`, { loader: 'css', minify: true, target: 'esnext', sourcemap: false })
  writeFileSync(at(`dist/${name}.css`), code)
  console.log(`dist/${name}.css`, `${Math.round(code.length / 1024)}KB`)
}
rmSync(at('dist/assets'), { recursive: true, force: true })
let bytes = 0
for (const f of used) {
  const to = at(`dist/assets/${f}`)
  mkdirSync(dirname(to), { recursive: true })
  cpSync(at(`src/assets/${f}`), to)
  bytes += readFileSync(to).length
}
cpSync(at('src/assets/music'), at('dist/assets/music'), { recursive: true }) // 音乐不进样式表，按文件单独引用
const font = at('playground/local-fonts/haibao-w12.ttf')
if (existsSync(font)) {
  cpSync(font, at('dist/assets/haibao-w12.ttf'))
  writeFileSync(at('dist/font.css'), "@font-face{font-family:'DFHaiBaoW12-GB';src:url(./assets/haibao-w12.ttf) format('truetype');font-weight:100 900;font-display:swap;unicode-range:U+0-2F,U+3A-10FFFF}\n")
}
console.log(`图片 ${used.size} 张，${(bytes / 1048576).toFixed(1)}MB，按需加载`)
