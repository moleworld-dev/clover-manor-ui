import { useState } from 'react'
import { Empty, moodLabels, Npc, npcLabel, npcMoods, npcNames, Search, Select, Space, Switch, Tabs, useKit, type NpcMood, type NpcName } from 'clover-manor-ui'

/** 换角色、换表情 */
export function Moods() {
  const { edition } = useKit()
  const names = npcNames(edition)
  const labels = names.map((n) => npcLabel(edition, n))
  const [pick, setName] = useState<NpcName>('meme')
  const name = names.includes(pick) ? pick : names[0]  // 换版本时上一版的角色可能不在
  const [mood, setMood] = useState<NpcMood>('normal')
  const [talking, setTalking] = useState(false)
  return (
    <Space vertical gap={16} align="center">
      <Npc name={name} mood={mood} talking={talking} size={190} />
      <Select aria-label="角色" value={name} onChange={(n) => { setName(n); setMood('normal') }} style={{ width: 240 }}
        options={names.map((n, i) => ({ value: n, label: labels.indexOf(labels[i]) === labels.lastIndexOf(labels[i]) ? labels[i] : `${labels[i]}（${n}）` }))} />
      <Tabs variant="pill" size="sm" label="表情" value={mood} onChange={(m) => setMood(m as NpcMood)} items={npcMoods(edition, name).map((m) => ({ key: m, label: moodLabels[m] }))} />
      {edition === 'mobile' && <Switch checked={talking} onChange={setTalking}>说话</Switch>}
    </Space>
  )
}

/** 按名字找：手游角色指到谁谁就动 */
export function All() {
  const { edition } = useKit()
  const [q, setQ] = useState('')
  const [on, setOn] = useState<string>()
  const key = q.trim().toLowerCase()
  const hit = npcNames(edition).filter((n) => npcLabel(edition, n).toLowerCase().includes(key) || n.includes(key))
  return (
    <Space vertical gap={16}>
      <Search value={q} onChange={setQ} placeholder="名字或拼音" />
      <output>{hit.length} 位</output>
      {hit.length ? (
        <ul className="wall wide">
          {hit.map((n) => (
            <li key={n} onPointerEnter={() => setOn(n)} onPointerLeave={() => setOn(undefined)}><Npc name={n} size={130} live={on === n} /><b>{npcLabel(edition, n)}</b><code>{n}</code>{npcMoods(edition, n).length > 1 && <small>{npcMoods(edition, n).length} 种表情</small>}</li>
          ))}
        </ul>
      ) : <Empty title="没有这个名字" />}
    </Space>
  )
}

/** 头像 */
export function Heads() {
  const { edition } = useKit()
  const want: NpcName[] = ['meme', 'puti', 'aier', 'huashen', 'ruiqi', 'kaiwen', 'luoke', 'youyou']
  const all = npcNames(edition)
  const names = want.filter((n) => all.includes(n))
  return <Space gap={14}>{(names.length ? names : all.slice(0, 8)).map((n) => <Npc key={n} head name={n} size={64} label={npcLabel(edition, n)} />)}</Space>
}
