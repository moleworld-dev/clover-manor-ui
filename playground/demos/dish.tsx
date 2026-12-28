import { useDeferredValue, useMemo, useState } from 'react'
import { Search, Slider, Space, useToast } from 'clover-manor-ui'
import { Dish, dishAt, dishInfo, dishStages, findDishes, type DishStage } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'

/** 从空锅到吃剩 */
export function Stages() {
  return <div className="rack">{(Object.keys(dishStages) as DishStage[]).map((s) => <figure key={s}><Dish id={1340037} stage={s} size={92} label="" /><figcaption>{dishStages[s]}</figcaption></figure>)}</div>
}

const clock = (s: number) => (s >= 3600 ? `${Math.round(s / 360) / 10} 小时` : `${Math.round(s / 60)} 分钟`)
/** 烧了多久，就成什么样 */
export function Cook() {
  const id = 1340030
  const { cook = 0, burn = 0 } = dishInfo(id) ?? {}
  const [t, setT] = useState(0)
  return (
    <Space vertical align="center" gap={14}>
      <Dish id={id} stage={dishAt(id, t)} size={150} />
      <div style={{ width: 320 }}><Slider aria-label="烧了多久" min={0} max={cook + burn * 1.2} step={60} value={t} onChange={setT} /></div>
      <output>{clock(t)}</output>
    </Space>
  )
}

/** 菜谱 */
export function Book() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const slow = useDeferredValue(q)
  const list = useMemo(() => findDishes(slow), [slow])
  return (
    <div className="library">
      <Search value={q} onChange={setQ} placeholder="菜名或编号" />
      <output aria-live="polite">{list.length} 道</output>
      <ul className="wall wide">
        {list.map((x) => <li key={x.id}><button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Dish id={${x.id}} />`).then(() => toast(`已复制 <Dish id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}><Dish id={x.id} size={96} label="" /><b>{x.name}</b>{x.cook > 0 && <small>烧 {clock(x.cook)}，{x.servings} 份</small>}</button></li>)}
      </ul>
    </div>
  )
}
