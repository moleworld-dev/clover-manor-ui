import { useDeferredValue, useMemo, useState } from 'react'
import { Button, Search, Space, Tabs, useToast } from 'clover-manor-ui'
import { findFish, Fish, fishActs, fishAges, type FishAct, type FishAge } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'

/** 三个年纪，会转身、吃东西 */
export function Acts() {
  const [age, setAge] = useState<FishAge>('adult')
  const [act, setAct] = useState<FishAct>('swim')
  const [right, setRight] = useState(false)
  const [run, setRun] = useState(0)
  const go = (a: FishAct) => { setAct(a); setRun(run + 1); if (a === 'turn') setRight(!right) }
  return (
    <div className="stand">
      <div className="floor sea">{[1623000, 1623002, 1623010, 1623015, 1623019, 1623030].map((id) => <Fish key={id} id={id} age={age} act={act} facing={right ? 'right' : 'left'} run={run} size={110} onActEnd={() => setAct('swim')} />)}</div>
      <Tabs variant="pill" size="sm" label="年纪" value={age} onChange={(k) => setAge(k as FishAge)} items={(Object.keys(fishAges) as FishAge[]).map((k) => ({ key: k, label: fishAges[k] }))} />
      <Space justify="center">{(Object.keys(fishActs) as FishAct[]).map((a) => <Button key={a} size="sm" tone={a === act ? 'primary' : 'cream'} onClick={() => go(a)}>{fishActs[a]}</Button>)}</Space>
    </div>
  )
}

/** 图鉴 */
export function Book() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const slow = useDeferredValue(q)
  const list = useMemo(() => findFish(slow), [slow])
  return (
    <div className="library">
      <Search value={q} onChange={setQ} placeholder="名字或编号" />
      <output aria-live="polite">{list.length} 种</output>
      <ul className="wall herds">
        {list.map((x) => (
          <li key={x.id}>
            <button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Fish id={${x.id}} />`).then(() => toast(`已复制 <Fish id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
              <span className="herd">{x.ages.map((a) => <Fish key={a} id={x.id} age={a} size={x.ages.length > 1 ? 72 : 100} label="" />)}</span>
              <b>{x.name}</b>{x.intro && <small>{x.intro}</small>}
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
