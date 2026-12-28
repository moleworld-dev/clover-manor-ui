import { useState } from 'react'
import { Art, Scene, Select, ThrowField, throwLabel, throwNames, useKit, type ThrowName } from 'clover-manor-ui'

/** 点哪里扔到哪里 */
export function Field() {
  const { edition } = useKit()
  const [name, setName] = useState<ThrowName>('snowball')
  const [hits, setHits] = useState(0)
  return (
    <div style={{ display: 'grid', gap: 12 }}>
      <Select aria-label="扔什么" value={name} onChange={setName} options={throwNames(edition).map((n) => ({ value: n, label: throwLabel(edition, n), icon: <Art part={`w-${n}`} size={24} /> }))} style={{ width: 240 }} />
      <ThrowField name={name} onHit={() => setHits((n) => n + 1)}><Scene name="lake-pier" height={380} /></ThrowField>
      <p role="status">砸中 {hits} 次</p>
    </div>
  )
}

/** 全部投掷物 */
export function All() {
  const { edition } = useKit()
  return <ul className="wall">{throwNames(edition).map((n) => <li key={n}><Art part={`w-${n}`} size={56} /><b>{throwLabel(edition, n)}</b><code>{n}</code></li>)}</ul>
}
