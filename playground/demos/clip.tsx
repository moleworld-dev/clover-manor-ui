import { useState } from 'react'
import { Button, Clip, clipGroups, clipLabel, clipNames, Empty, Search, Space, Tabs, useKit, type ClipName } from 'clover-manor-ui'

/** 循环的直接放，播一遍的换个 run 再播 */
export function Basic() {
  const { edition } = useKit()
  const [run, setRun] = useState(0)
  const [loop, once]: ClipName[] = edition === 'hero' ? ['hourglass', 'win'] : ['sand-timer', 'chest-beans']
  return (
    <Space gap={28} align="center">
      <Clip name={loop} size={120} />
      <Clip name={once} size={150} loop={false} playing={run > 0} run={run} />
      <Button size="sm" onClick={() => setRun(run + 1)}>播放</Button>
    </Space>
  )
}

/** 全部片段 */
export function All() {
  const { edition } = useKit()
  const groups = clipGroups(edition)
  const [pick, setPick] = useState('')
  const [q, setQ] = useState('')
  const [play, setPlay] = useState<{ name: ClipName; run: number }>()
  const key = q.trim().toLowerCase()
  const group = groups.some((g) => g.id === pick) ? pick : groups[0]?.id
  const find = (kind: 'once' | 'loop') => clipNames(edition, kind, key ? undefined : group).filter((n) => !key || `${n}${clipLabel(edition, n)}`.toLowerCase().includes(key))
  const loops = find('loop')
  const [wall, size] = !key && group === 'word' ? ['wall wide clips', 140] : ['wall clips', 96]  // 字样是横的，格子放宽
  const once = find('once')
  return (
    <Space vertical gap={18}>
      <Search value={q} onChange={setQ} placeholder="名字或代号" />
      {!key && <Tabs variant="pill" size="sm" label="分组" value={group} onChange={setPick} items={groups.map((g) => ({ key: g.id, label: `${g.name} ${g.count}` }))} />}
      {!loops.length && !once.length && <Empty title="没有这一段" />}
      {once.length > 0 && <section><h3 className="sub">点一下播一遍 · {once.length} 段</h3><ul className={wall}>{once.map((n) => (
        <li key={n}>
          <button type="button" aria-label={`播放${clipLabel(edition, n)}`} onClick={() => setPlay({ name: n, run: (play?.run ?? 0) + 1 })}>
            <Clip name={n} size={size} playing={play?.name === n} run={play?.run} onEnd={() => setPlay((p) => (p?.name === n ? undefined : p))} />
          </button>
          <b>{clipLabel(edition, n)}</b><code>{n}</code>
        </li>
      ))}</ul></section>}
      {loops.length > 0 && <section><h3 className="sub">一直循环 · {loops.length} 段</h3><ul className={wall}>{loops.map((n) => <li key={n}><span><Clip name={n} size={size} /></span><b>{clipLabel(edition, n)}</b><code>{n}</code></li>)}</ul></section>}
    </Space>
  )
}
