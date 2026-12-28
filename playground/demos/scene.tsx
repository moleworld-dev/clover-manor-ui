import { useState } from 'react'
import { artLabel, Empty, Npc, partList, Scene, Search, Space, Switch, Title, useKit, type SceneName } from 'clover-manor-ui'

/** 放上角色和标题 */
export function Basic() {
  const { edition } = useKit()
  return (
    <Scene name={edition === 'mobile' ? 'windmill' : 'theater'} height={280} focus="50% 70%">
      <Title style={{ position: 'absolute', left: 20, top: 18 }}>今天天气真好</Title>
      <Npc name="meme" size={170} style={{ position: 'absolute', right: '16%', bottom: 14 }} />
    </Scene>
  )
}

/** 照原版会动 */
export function Live() {
  const { edition } = useKit()
  const [live, setLive] = useState(true)
  const names: SceneName[] = edition === 'hero' ? ['11102', '11209'] : ['rainbow-falls', 'moon-forest']
  return (
    <Space vertical gap={14}>
      <Switch checked={live} onChange={setLive}>会动</Switch>
      {names.map((n) => <Scene key={n} name={n} live={live} height={340} style={{ width: '100%' }} />)}
    </Space>
  )
}

/** 全部场景：鼠标移上去就动 */
export function All() {
  const { edition } = useKit()
  const [q, setQ] = useState('')
  const [on, setOn] = useState<string>()
  const hit = (partList(edition, 's-').map((n) => n.slice(2)) as SceneName[]).filter((n) => `${n}${artLabel(edition, `s-${n}`)}`.includes(q.trim()))
  return (
    <Space vertical gap={16}>
      <Search value={q} onChange={setQ} placeholder="地名" />
      <output>{hit.length} 处</output>
      {hit.length ? <ul className="wall wide">{hit.map((n) => <li key={n} onPointerEnter={() => setOn(n)} onPointerLeave={() => setOn(undefined)}><Scene name={n} live={on === n} height={132} style={{ width: '100%' }} /><b>{artLabel(edition, `s-${n}`)}</b><code>{n}</code></li>)}</ul> : <Empty title="没有这个地方" />}
    </Space>
  )
}
