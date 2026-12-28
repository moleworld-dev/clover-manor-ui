import { useState } from 'react'
import { Art, Button, editions, partList, Title, type Edition } from 'clover-manor-ui'
import { editionsOf, entries, fits, type Entry } from '../catalog'
import { Code } from '../code'
import { demosOf, type Demo } from '../demos'
import manifest from '../manifest.json'
import props from '../props.json'
import { useEdition } from '../site'

interface Prop { name: string; type: string; required: boolean; default: string; desc: string }
interface Part { set: string; name: string; source: string; how: string }

function DemoBox({ demo }: { demo: Demo }) {
  const [open, setOpen] = useState(false)
  const { View } = demo
  return (
    <section className="demo">
      <header><h2>{demo.title}</h2><button type="button" aria-expanded={open} onClick={() => setOpen(!open)}>{open ? '收起代码' : '查看代码'}</button></header>
      <div className="stage"><View /></div>
      {open && <Code label={`${demo.title}的代码`}>{demo.code}</Code>}
    </section>
  )
}

export function PropTable({ type }: { type: string }) {
  const rows = (props as Record<string, Prop[]>)[type] ?? []
  return (
    <div className="scroll-x" tabIndex={0} role="region" aria-label={`${type} 属性表`}>
      <table className="doc">
        <caption>{type}</caption>
        <thead><tr><th>属性</th><th>类型</th><th>默认</th><th>说明</th></tr></thead>
        <tbody>{rows.map((r) => <tr key={r.name}><td><code>{r.name}</code>{r.required && <em>必填</em>}</td><td><code>{r.type}</code></td><td>{r.default ? <code>{r.default}</code> : '—'}</td><td>{r.desc}</td></tr>)}</tbody>
      </table>
    </div>
  )
}

export function ComponentPage({ entry }: { entry: Entry }) {
  const { edition, setEdition } = useEdition()
  const here = fits(entry, edition)
  const demos = here ? demosOf(entry.id).filter((d) => fits(d, edition)) : []
  const all = entries.filter((x) => x.id === entry.id || fits(x, edition))
  const at = all.findIndex((x) => x.id === entry.id)
  const near = [all[at - 1], all[at + 1]]
  const names = partList(edition).filter((n) => !/^[iexsnhtcb]-/.test(n) && entry.parts?.some((p) => (p.endsWith('-') ? n.startsWith(p) : n === p || n.startsWith(`${p}-`))))
  const from = (n: string) => (manifest as Part[]).find((x) => x.name === n && (x.set === edition || (x.set === 'page' && edition !== 'mobile')))
  return (
    <article className="page">
      <header className="head"><Title level={1} size="lg">{entry.zh}</Title><code>{entry.name}</code></header>
      {!here && (
        <div className="lost">
          <p>只有{editionsOf(entry).map((e) => editions.find((x) => x.id === e)?.name).join('、')}有原件</p>
          <Button onClick={() => setEdition(editionsOf(entry)[0] as Edition)}>换成{editions.find((x) => x.id === editionsOf(entry)[0])?.name}</Button>
        </div>
      )}
      {demos.map((d) => <DemoBox key={d.name} demo={d} />)}
      {entry.props && <section><h2>属性</h2>{entry.props.map((p) => <PropTable key={p} type={p} />)}</section>}
      {entry.keys && (
        <section>
          <h2>键盘</h2>
          <table className="doc keys"><thead><tr><th>按键</th><th>作用</th></tr></thead><tbody>{entry.keys.map(([k, v]) => <tr key={k}><td><kbd>{k}</kbd></td><td>{v}</td></tr>)}</tbody></table>
        </section>
      )}
      {names.length > 0 && (
        <section>
          <h2>用到的原件</h2>
          <ul className="parts">{names.map((n) => { const m = from(n); return <li key={n}><span className="cell"><Art part={n} size={64} /></span><b>{n}</b><small>{m?.source}{m && m.how !== '原样' && ` · ${m.how}`}</small></li> })}</ul>
        </section>
      )}
      <nav className="near" aria-label="相邻组件">
        {near.map((x, i) => (x ? <a key={x.id} href={`#/${x.id}`}>{i ? `下一个：${x.zh}` : `上一个：${x.zh}`}</a> : <span key={i} />))}
      </nav>
    </article>
  )
}
