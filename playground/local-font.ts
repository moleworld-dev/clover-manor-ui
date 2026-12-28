/** 本机私用的华康海报体：文件在就注册，不在就用系统圆体，构建不会因此失败。数字留给圆体，海报体的数字太难认。 */
const files = import.meta.glob<string>('./local-fonts/haibao-w12.ttf', { query: '?url', import: 'default', eager: true })

// 要在入口里明确调用：包声明了只有样式有副作用，光写 import 会在打包时被删掉
export function addLocalFont() {
  const url = Object.values(files)[0]
  if (url) document.fonts.add(new FontFace('DFHaiBaoW12-GB', `url(${JSON.stringify(url)})`, { display: 'swap', weight: '100 900', unicodeRange: 'U+0-2F, U+3A-10FFFF' }))
}
