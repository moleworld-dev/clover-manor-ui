import { useState } from 'react'

const rule = /(\/\*\*?[\s\S]*?\*\/|\/\/[^\n]*)|('(?:[^'\\\n]|\\.)*'|`(?:[^`\\]|\\.)*`|"[^"\n]*")|\b(import|export|from|const|let|return|function|if|else|await|async|new|type|as|for|of|true|false|null|undefined)\b|(<\/?[A-Z][\w.]*|<\/?[a-z][\w-]*(?=[\s>/]))|\b(\d[\d_.]*)\b/g
const names = ['c', 's', 'k', 't', 'n']

/** 极简代码着色，不引第三方库。 */
function paint(src: string) {
  const out = []
  let at = 0
  for (const m of src.matchAll(rule)) {
    out.push(src.slice(at, m.index))
    out.push(<i key={m.index} className={names[m.slice(1).findIndex(Boolean)]}>{m[0]}</i>)
    at = m.index + m[0].length
  }
  out.push(src.slice(at))
  return out
}

export function Code({ children, label = '代码' }: { children: string; label?: string }) {
  const [done, setDone] = useState(false)
  const copy = () => navigator.clipboard.writeText(children).then(() => { setDone(true); setTimeout(() => setDone(false), 1500) })
  return (
    <div className="code">
      <button type="button" onClick={copy} aria-live="polite">{done ? '已复制' : '复制'}</button>
      <pre tabIndex={0} aria-label={label}><code>{paint(children)}</code></pre>
    </div>
  )
}
