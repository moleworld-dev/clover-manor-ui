import { useDeferredValue, useEffect, useMemo, useState } from 'react'
import { Button, Pagination, Search, Select, Space, Switch, useToast } from 'clover-manor-ui'
import { Lamu, Mole, suit } from 'clover-manor-ui/actors'
import { Crop, cropAt, cropInfo, Livestock } from 'clover-manor-ui/farm'
import { Dish, dishAt, dishInfo, findRooms, Furniture, furnitureInfo, House, Room, roomInfo, roomKinds, Shoal, Spot, type RoomItem, type RoomKind } from 'clover-manor-ui/home'
import 'clover-manor-ui/actors.css'
import 'clover-manor-ui/farm.css'
import 'clover-manor-ui/home.css'

const start: RoomItem[] = [
  { key: 'rug', id: 160526, x: 470, y: 430 },
  { key: 'bed', id: 160525, x: 235, y: 372 },
  { key: 'robe', id: 160535, x: 742, y: 300 },
  { key: 'sofa', id: 160531, x: 700, y: 440 },
  { key: 'lamp', id: 160530, x: 100, y: 420 },
  { key: 'mirror', id: 160524, x: 398, y: 318 },
  { key: 'stool', id: 160533, x: 560, y: 500 },
  { key: 'vase', id: 160601, x: 612, y: 330 },
  { key: 'paint', id: 160522, x: 334, y: 120 },
  { key: 'light', id: 160532, x: 622, y: 142 },
]
const shelf = [160546, 160628, 160542, 160516, 160529, 160637, 160523, 160545]

/** 布置小屋：打开开关就能拖，平时点一下开灯、开柜门 */
export function Decorate() {
  const [items, setItems] = useState<readonly RoomItem[]>(start)
  const [editing, setEditing] = useState(true)
  return (
    <Space vertical gap={14} style={{ width: '100%' }}>
      <Room id={160539} items={items} onItemsChange={setItems} editing={editing} />
      <Space gap={18} justify="between" style={{ width: '100%' }}>
        <Switch checked={editing} onChange={setEditing}>布置</Switch>
        <div className="depot" role="group" aria-label="仓库">
          {shelf.map((id) => <button key={id} type="button" aria-label={`拿出${furnitureInfo(id)?.name}`} disabled={!editing} onClick={() => setItems([...items, { key: `${id}-${items.length}-${Math.round(performance.now())}`, id, x: 480, y: 420 }])}><Furniture id={id} size={52} label="" /></button>)}
        </div>
        <Button size="sm" tone="cream" onClick={() => setItems(start)}>还原</Button>
      </Space>
    </Space>
  )
}

const seeds = [1230001, 1230004, 1230012, 1230020, 1230031, 1230045, 1230060, 1230071]

/** 庄园：作物种在原版的地块上，摩尔和动物按落脚点站 */
export function Yard() {
  const plots = roomInfo(1220138)?.spots.plot ?? []
  const [day, setDay] = useState(0)
  useEffect(() => { const t = setInterval(() => setDay((d) => (d + 1) % 9), 1600); return () => clearInterval(t) }, [])
  return (
    <Room id={1220138} items={[{ key: 'well', id: 1220007, x: 770, y: 300 }, { key: 'swing', id: 1220173, x: 610, y: 262 }, { key: 'man', id: 1220014, x: 392, y: 300 }]}>
      <Spot at={[196, 288]}><House id={160652} /></Spot>
      {plots.map((at, i) => {
        const id = seeds[i % seeds.length]
        const grow = cropInfo(id)?.growth ?? []
        return <Spot key={i} at={at} ground><Crop id={id} stage={cropAt(id, [0, ...grow][Math.min((day + i) % 9 >> 1, 4)] ?? 0)} /></Spot>
      })}
      <Spot at={[470, 330]}><Livestock id={1270012} walk dir="rightdown" /></Spot>
      <Spot at={[700, 352]}><Livestock id={1270044} walk dir="left" /></Spot>
      <Spot at={[748, 470]}><Mole wear={suit('圣诞老人')} action="walk" dir="left" /></Spot>
      <Spot at={[800, 484]}><Lamu action="walk" dir="left" /></Spot>
    </Room>
  )
}

const cooking = [[1340002, 0], [1340006, 110], [1340022, 320], [1340030, 460], [1340013, 780], [1340044, 60]] as const
/** 餐厅：灶上的菜按烧了多久变样，做好的端上餐台 */
export function Kitchen() {
  const { stove = [], counter = [] } = roomInfo(1330023)?.spots ?? {}
  const [t, setT] = useState(0)
  useEffect(() => { const k = setInterval(() => setT((v) => v + 40), 1000); return () => clearInterval(k) }, [])
  return (
    <Room id={1330023}>
      {stove.slice(0, cooking.length).map((at, i) => {
        const [id, late] = cooking[i]
        const { cook = 300, burn = 300 } = dishInfo(id) ?? {}
        return <Spot key={i} at={at}><Dish id={id} stage={dishAt(id, ((t + late) % 900) / 900 * (cook + burn * 1.4))} /></Spot>
      })}
      {counter.map((at, i) => <Spot key={i} at={at}><Dish id={[1340018, 1340024, 1340048, 1340056, 1340061, 1340066][i % 6]} /></Spot>)}
    </Room>
  )
}

const school = [[1623000, 'adult'], [1623001, 'young'], [1623005, 'adult'], [1623006, 'baby'], [1623015, 'adult'], [1623016, 'young'], [1623022, 'adult'], [1623028, 'adult'], [1623003, 'adult'], [1623023, 'young']] as const
/** 海底：鱼自己游，指着它会停下 */
export function Sea() {
  const toast = useToast()
  return (
    <Room id={1633044} items={[{ key: 'a', id: 1633029, x: 300, y: 500 }, { key: 'b', id: 1633010, x: 690, y: 470 }, { key: 'c', id: 1633047, x: 500, y: 520 }]}>
      <Shoal fish={school.map(([id, age], i) => ({ key: `f${i}`, id, age }))} onPick={(f) => toast(`点到了 ${f.key}`)} />
    </Room>
  )
}

/** 全部地方，点一下复制 */
export function Places() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const [kind, setKind] = useState<RoomKind | 'all'>('all')
  const [page, setPage] = useState(1)
  const slow = useDeferredValue(q)
  const list = useMemo(() => findRooms(slow, { kind: kind === 'all' ? undefined : kind }).flatMap((x) => Array.from({ length: x.rooms }, (_, i) => ({ ...x, nth: i + 1 }))), [slow, kind])
  return (
    <div className="library">
      <Space gap={12}><Search value={q} onChange={(v) => { setQ(v); setPage(1) }} placeholder="名字或编号" /><Select aria-label="哪一种" value={kind} onChange={(v) => { setKind(v); setPage(1) }} options={[{ value: 'all', label: '全部' }, ...(Object.keys(roomKinds) as RoomKind[]).map((k) => ({ value: k, label: roomKinds[k] }))]} style={{ width: 150 }} /></Space>
      <output aria-live="polite">{list.length} 张</output>
      <ul className="wall banners">
        {list.slice((page - 1) * 12, page * 12).map((x) => {
          const code = `<Room id={${x.id}}${x.rooms > 1 ? ` room={${x.nth}}` : ''} />`
          return <li key={`${x.id}-${x.nth}`}><button type="button" className="pick" onClick={() => navigator.clipboard.writeText(code).then(() => toast(`已复制 ${code}`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}><Room id={x.id} room={x.nth} live={false} /><b>{x.name}{x.rooms > 1 && ` ${x.nth}`}</b></button></li>
        })}
      </ul>
      {list.length > 12 && <Pagination pages={Math.ceil(list.length / 12)} page={page} onChange={setPage} />}
    </div>
  )
}
