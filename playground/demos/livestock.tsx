import { useDeferredValue, useEffect, useMemo, useState } from 'react'
import { Button, Search, Select, Space, Switch, Tabs, useToast } from 'clover-manor-ui'
import { ages, findLivestock, Livestock, livestockInfo, type Age, type Direction, type LivestockInfo } from 'clover-manor-ui/farm'
import { Item, itemInfo } from 'clover-manor-ui/items'
import 'clover-manor-ui/farm.css'
import 'clover-manor-ui/items.css'

const pad: readonly (readonly [dir: Direction | '', text: string])[] = [['leftup', '↖'], ['up', '↑'], ['rightup', '↗'], ['left', '←'], ['', ''], ['right', '→'], ['leftdown', '↙'], ['down', '↓'], ['rightdown', '↘']]
const words: Record<Direction, string> = { up: '上', down: '下', left: '左', right: '右', leftup: '左上', rightup: '右上', leftdown: '左下', rightdown: '右下' }

/** 三个年纪，八个方向 */
export function Walk() {
  const [age, setAge] = useState<Age>('adult')
  const [dir, setDir] = useState<Direction>('leftdown')
  const [walk, setWalk] = useState(true)
  return (
    <div className="stand">
      <div className="floor">{[1270012, 1270044, 1270040, 1270139, 1270068].map((id) => <Livestock key={id} id={id} age={age} walk={walk} dir={dir} size={118} />)}</div>
      <Tabs variant="pill" size="sm" label="年纪" value={age} onChange={(k) => setAge(k as Age)} items={(Object.keys(ages) as Age[]).map((k) => ({ key: k, label: ages[k] }))} />
      <Space justify="center" gap={24}>
        <div className="pad" role="group" aria-label="方向">{pad.map(([d, t]) => (d ? <Button key={d} size="sm" aria-label={words[d]} tone={d === dir ? 'primary' : 'cream'} onClick={() => setDir(d)}>{t}</Button> : <span key="mid" />))}</div>
        <Switch checked={walk} onChange={setWalk}>走路</Switch>
      </Space>
    </div>
  )
}

/** 池塘里跳的鱼 */
export function Pond() {
  const fish = [1270169, 1270003, 1270172, 1270022, 1270170]
  const [n, setN] = useState(1) // 一条接一条下水，免得同时跳
  useEffect(() => {
    const t = setTimeout(() => setN(Math.min(n + 1, fish.length)), 390)
    return () => clearTimeout(t)
  }, [n, fish.length])
  return <div className="pond">{fish.slice(0, n).map((id) => <Livestock key={id} id={id} size={150} walk />)}</div>
}

const kinds: Record<LivestockInfo['kind'], string> = { land: '牧场', fish: '池塘', egg: '蛋' }
const thing = (verb: string, id?: number) => id && itemInfo(id) && <span>{verb}<Item id={id} size={22} label="" />{itemInfo(id)?.name}</span>

/** 按名字找，指到谁谁就走 */
export function Find() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const [kind, setKind] = useState<LivestockInfo['kind'] | 'all'>('all')
  const slow = useDeferredValue(q)
  const list = useMemo(() => findLivestock(slow, { kind: kind === 'all' ? undefined : kind }), [slow, kind])
  return (
    <div className="library">
      <Space gap={12}><Search value={q} onChange={setQ} placeholder="名字或编号" /><Select aria-label="养在哪儿" value={kind} onChange={setKind} options={[{ value: 'all', label: '全部' }, ...(Object.keys(kinds) as LivestockInfo['kind'][]).map((k) => ({ value: k, label: kinds[k] }))]} style={{ width: 150 }} /></Space>
      <output aria-live="polite">{list.length} 种</output>
      <ul className="wall herds">
        {list.map((x) => (
          <li key={x.id}>
            <button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Livestock id={${x.id}} />`).then(() => toast(`已复制 <Livestock id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
              <span className="herd">{x.ages.map((a) => <Livestock key={a} id={x.id} age={a} size={x.ages.length > 1 ? 64 : 92} label="" hover dir="leftdown" />)}</span>
              <b>{livestockInfo(x.id)?.name}</b>
              <small className="gives">{thing('吃', x.food)}{thing('收', x.fruit)}</small>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
