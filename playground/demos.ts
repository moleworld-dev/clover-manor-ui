import type { ComponentType } from 'react'

/** only：只在哪一版有原件，写在演示标题后面，例如「四种斜签 @hero」；页游两版都有写 @page */
export interface Demo { title: string; name: string; code: string; only?: string; View: ComponentType }

const mods = import.meta.glob<Record<string, ComponentType>>('./demos/*.tsx', { eager: true })
const raws = import.meta.glob<string>('./demos/*.tsx', { eager: true, query: '?raw', import: 'default' })

/** 只留这段演示真正用到的导入。 */
function trim(head: string, body: string) {
  return head.replace(/import \{([^}]*)\} from ('[^']+')\n/g, (_, list: string, from: string) => {
    const rest = head.replace(/import [^\n]*\n/g, '') + body
    const keep = list.split(',').map((x) => x.trim()).filter((x) => x && new RegExp(`\\b${x.replace(/^type /, '')}\\b`).test(rest))
    return keep.length ? `import { ${keep.join(', ')} } from ${from}\n` : ''
  })
}

/** 一个组件的全部演示：展示的代码就是正在运行的代码。 */
export function demosOf(id: string): Demo[] {
  const key = `./demos/${id}.tsx`
  const src = raws[key]
  if (!src) return []
  const first = src.search(/^\/\*\* .+ \*\/\nexport function/m)
  const head = src.slice(0, first)
  return [...src.slice(first).matchAll(/\/\*\* (.+?) \*\/\n(export function (\w+)[\s\S]*?\n\})/g)].map(([, said, body, name]) => {
    const h = trim(head, body).trim()
    const [title, only] = said.split(' @')
    return { title, only, name, code: `${h}\n\n${body}\n`, View: mods[key][name] }
  })
}
