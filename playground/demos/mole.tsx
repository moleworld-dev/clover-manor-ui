import { useMemo, useState } from 'react'
import { Button, Search, Space, Tabs, Tag } from 'clover-manor-ui'
import { clothInfo, findClothes, Mole, moleActions, slots, suit, suits, type Direction, type MoleAction, type Slot } from 'clover-manor-ui/actors'
import { Item } from 'clover-manor-ui/items'
import 'clover-manor-ui/actors.css'
import 'clover-manor-ui/items.css'

const colors = ['#ff6600', '#ff0033', '#ff66aa', '#9933ff', '#3366ff', '#00aaff', '#33cc33', '#ffcc00', '#8b5a2b', '#666666']
const dirs: Direction[] = ['down', 'leftdown', 'left', 'leftup', 'up', 'rightup', 'right', 'rightdown']

/** 换装 */
export function Dress() {
  const [wear, setWear] = useState<number[]>(() => suit('圣诞老人'))
  const [color, setColor] = useState(colors[0])
  const [act, setAct] = useState<MoleAction>('stand')
  const [turn, setTurn] = useState(0)
  const [n, setN] = useState(0)
  const [slot, setSlot] = useState<Slot>(45)
  const [q, setQ] = useState('')
  const list = useMemo(() => findClothes(q, q ? undefined : slot), [q, slot])
  const put = (id: number) => {
    const c = clothInfo(id)
    if (c) setWear((w) => (w.includes(id) ? w.filter((x) => x !== id) : [...w.filter((x) => clothInfo(x)?.slot !== c.slot), id]))
  }
  return (
    <div className="dress">
      <div className="stand">
        <div className="floor"><Mole wear={wear} color={color} action={act} dir={dirs[turn]} run={n} scale={3.6} /></div>
        <Space justify="center" gap={8}>{(Object.keys(moleActions) as MoleAction[]).map((a) => <Button key={a} size="sm" tone={a === act ? 'primary' : 'cream'} onClick={() => { setAct(a); setN(n + 1) }}>{moleActions[a]}</Button>)}</Space>
        <Space justify="center" gap={8}><Button size="sm" tone="secondary" onClick={() => setTurn((turn + 1) % 8)}>转身</Button><Button size="sm" tone="danger" onClick={() => setWear([])}>清空</Button></Space>
        <div className="dyes" role="group" aria-label="身体颜色">{colors.map((c) => <button key={c} type="button" aria-label={c} aria-pressed={c === color} style={{ background: c }} onClick={() => setColor(c)} />)}</div>
      </div>
      <div className="closet">
        <Search value={q} onChange={setQ} placeholder="衣服或套装名" size="sm" />
        {!q && <Tabs size="sm" variant="pill" label="部位" value={String(slot)} onChange={(k) => setSlot(Number(k) as Slot)} items={([45, 65, 35, 25, 15, 55, 10, 5] as Slot[]).map((s) => ({ key: String(s), label: slots[s] }))} />}
        <ul className="hangers">{list.map((c) => (
          <li key={c.id}><button type="button" aria-pressed={wear.includes(c.id)} title={c.name} aria-label={c.name} onClick={() => put(c.id)}><Item id={c.id} size={52} label="" /></button></li>
        ))}</ul>
      </div>
    </div>
  )
}

/** 全部套装 */
export function Suits() {
  const [q, setQ] = useState('')
  const all = suits().filter((s) => s.name.includes(q.trim()))
  return (
    <Space vertical gap={14}>
      <Space><Search value={q} onChange={setQ} placeholder="套装名" /><Tag>{all.length} 套</Tag></Space>
      <ul className="wall crowd">{all.map((s, i) => <li key={s.name}><Mole wear={s.clothes.map((c) => c.id)} color={colors[i % colors.length]} dir="leftdown" scale={1.7} label={s.name} /><b>{s.name}</b></li>)}</ul>
    </Space>
  )
}
