import { useLayoutEffect, useRef, useState } from 'react'
import { Button, editions, ManorKit, Title, type Edition, type Tone } from 'clover-manor-ui'

const colors: [string, string][] = [['--mk-ink', '正文'], ['--mk-soft', '次要文字'], ['--mk-faint', '占位文字'], ['--mk-link', '链接'], ['--mk-good', '成功'], ['--mk-bad', '错误'], ['--mk-accent', '强调'], ['--mk-line', '描边'], ['--mk-hover', '悬停底'], ['--mk-well', '凹槽'], ['--mk-paper', '纸面'], ['--mk-ground', '页面底']]
const texts = new Set(['--mk-ink', '--mk-soft', '--mk-faint', '--mk-link', '--mk-good', '--mk-bad'])
const tones: [Tone, string][] = [['primary', '主要'], ['secondary', '次要'], ['info', '信息'], ['success', '成功'], ['warning', '提醒'], ['danger', '危险'], ['cream', '奶油'], ['pink', '粉色'], ['festive', '节庆']]
const lum = (hex: string) => {
  const n = parseInt(hex.slice(1).replace(/^(.)(.)(.)$/, '$1$1$2$2$3$3'), 16)
  const [r, g, b] = [n >> 16, (n >> 8) & 255, n & 255].map((v) => { const c = v / 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4 })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}
export const contrast = (a: string, b: string) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05) }

function Column({ edition, name }: { edition: Edition; name: string }) {
  const box = useRef<HTMLDivElement>(null)
  const [v, setV] = useState<Record<string, string>>({})
  useLayoutEffect(() => {
    const s = getComputedStyle(box.current!)
    setV(Object.fromEntries([...colors.map(([k]) => k), '--mk-r', '--mk-h-sm', '--mk-h-md', '--mk-h-lg'].map((k) => [k, s.getPropertyValue(k).trim()])))
  }, [])
  const ground = v['--mk-ground'] ?? '#ffffff'
  return (
    <ManorKit ref={box} edition={edition} ground className="spec">
      <Title level={2} size="sm">{name}</Title>
      <ul className="swatches">
        {colors.map(([k, zh]) => <li key={k}><i style={{ background: `var(${k})` }} /><span><b>{zh}</b><code>{k}</code></span><small>{v[k]}{texts.has(k) && v[k] && <> · {contrast(v[k], ground).toFixed(1)}:1</>}</small></li>)}
      </ul>
      <h3>按键</h3>
      <div className="tones">{tones.map(([t, zh]) => <Button key={t} tone={t} size="sm">{zh}</Button>)}</div>
      <h3>尺寸</h3>
      <div className="sizes"><Button size="sm">{v['--mk-h-sm']}</Button><Button size="md">{v['--mk-h-md']}</Button><Button size="lg">{v['--mk-h-lg']}</Button></div>
      <h3>文字</h3>
      <p style={{ font: '800 32px/1.3 var(--mk-display)' }}>展示字 32</p>
      <p style={{ font: '800 20px/1.4 var(--mk-display)' }}>展示字 20</p>
      <p>正文 15，行高 1.6</p>
      <p style={{ fontSize: 13, color: 'var(--mk-soft)' }}>辅助 13</p>
    </ManorKit>
  )
}
export function Tokens() {
  return (
    <article className="page wide-page">
      <header className="head"><Title level={1} size="lg">设计规范</Title></header>
      <div className="specs">{editions.map((e) => <Column key={e.id} edition={e.id} name={e.name} />)}</div>
    </article>
  )
}
