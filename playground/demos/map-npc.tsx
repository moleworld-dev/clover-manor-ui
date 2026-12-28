import { useState } from 'react'
import { Button, Search, Space, Tabs } from 'clover-manor-ui'
import { feelingText, mapNpc, MapNpc, mapNpcs, type NpcFeeling } from 'clover-manor-ui/actors'
import 'clover-manor-ui/actors.css'

/** 十六种反应 */
export function Feelings() {
  const [who, setWho] = useState('puti')
  const [how, setHow] = useState<NpcFeeling | 'walk'>('like4')
  const me = mapNpc(who)
  return (
    <div className="stand">
      <div className="floor">{['puti', 'meme-gown', 'qiqi', 'cobra'].map((n) => <button key={n} type="button" aria-label={mapNpc(n)?.name} aria-pressed={n === who} onClick={() => setWho(n)}><MapNpc name={n} action={n === who ? how : 'idle'} label="" scale={2} /></button>)}</div>
      <Space justify="center" gap={8}>
        <Button size="sm" tone={how === 'walk' ? 'primary' : 'cream'} onClick={() => setHow('walk')}>走路</Button>
        {me?.feelings.map((f) => <Button key={f} size="sm" tone={f === how ? 'primary' : 'cream'} onClick={() => setHow(f)}>{feelingText[f]}</Button>)}
      </Space>
    </div>
  )
}

/** 全部地图角色：鼠标移上去就走 */
export function All() {
  const [q, setQ] = useState('')
  const [group, setGroup] = useState('角色')
  const list = mapNpcs(q, q ? undefined : group)
  return (
    <Space vertical gap={14}>
      <Search value={q} onChange={setQ} placeholder="名字" />
      {!q && <Tabs variant="pill" size="sm" label="分组" value={group} onChange={setGroup} items={['角色', '拉姆', '动物', '怪物', '变身'].map((g) => ({ key: g, label: g }))} />}
      <ul className="wall crowd">{list.map((x) => <Walk key={x.code} code={x.code} />)}</ul>
    </Space>
  )
}
function Walk({ code }: { code: string }) {
  const [on, setOn] = useState(false)
  return <li onPointerEnter={() => setOn(true)} onPointerLeave={() => setOn(false)}><MapNpc name={code} action={on ? 'walk' : 'stand'} dir={on ? 'leftdown' : 'down'} size={104} label="" /><b>{mapNpc(code)?.name}</b><code>{code}</code></li>
}
