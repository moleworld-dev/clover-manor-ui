import { useDeferredValue, useMemo, useState } from 'react'
import { Button, Input, Search, Space, useToast } from 'clover-manor-ui'
import { findHouses, House, houseInfo } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'

/** 餐厅的招牌上写店名 */
export function Shops() {
  const [sign, setSign] = useState('拉姆小馆')
  return (
    <div className="stand">
      <div className="floor">{[1330001, 1330005, 1330021, 1330022].map((id) => <House key={id} id={id} sign={sign} size={190} />)}</div>
      <Space justify="center"><Input aria-label="店名" value={sign} onChange={setSign} maxLength={8} style={{ width: 200 }} /></Space>
    </div>
  )
}

/** 全部小屋和餐厅 */
export function All() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const [turn, setTurn] = useState(1)
  const slow = useDeferredValue(q)
  const list = useMemo(() => findHouses(slow), [slow])
  return (
    <div className="library">
      <Space gap={12}><Search value={q} onChange={setQ} placeholder="名字或编号" /><Button size="sm" onClick={() => setTurn(turn + 1)}>转一下</Button></Space>
      <output aria-live="polite">{list.length} 座</output>
      <ul className="wall wide">
        {list.map((x) => <li key={x.id}><button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<House id={${x.id}} />`).then(() => toast(`已复制 <House id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}><House id={x.id} turn={(turn - 1) % (houseInfo(x.id)?.turns ?? 1) + 1} size={136} label="" /><b>{x.name}</b></button></li>)}
      </ul>
    </div>
  )
}
