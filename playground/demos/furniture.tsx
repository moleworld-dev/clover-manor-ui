import { useDeferredValue, useMemo, useState } from 'react'
import { Button, Pagination, Search, Select, Space, useToast } from 'clover-manor-ui'
import { findFurniture, Furniture, furnitureGroups, furnitureInfo, furniturePlaces, type FurnitureGroup, type FurniturePlace } from 'clover-manor-ui/home'
import 'clover-manor-ui/home.css'

/** 点一下换样子，再转个方向 */
export function Turn() {
  const [turn, setTurn] = useState(1)
  return (
    <div className="stand">
      <div className="floor plain">{[160230, 160525, 160013, 160410, 160457, 160202].map((id) => <Furniture key={id} id={id} turn={(turn - 1) % (furnitureInfo(id)?.turns ?? 1) + 1} size={118} />)}</div>
      <Space justify="center"><Button size="sm" onClick={() => setTurn(turn + 1)}>转一下</Button></Space>
    </div>
  )
}

/** 图鉴，按分类和摆放位置找 */
export function Find() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const [group, setGroup] = useState<FurnitureGroup | 'all'>('all')
  const [place, setPlace] = useState<FurniturePlace | 'all'>('all')
  const [page, setPage] = useState(1)
  const slow = useDeferredValue(q)
  const list = useMemo(() => findFurniture(slow, { group: group === 'all' ? undefined : group, place: place === 'all' ? undefined : place }), [slow, group, place])
  const pick = <T,>(set: (v: T) => void) => (v: T) => { set(v); setPage(1) }
  return (
    <div className="library">
      <Space gap={12} wrap>
        <Search value={q} onChange={pick(setQ)} placeholder="名字或编号" />
        <Select aria-label="分类" value={group} onChange={pick(setGroup)} options={[{ value: 'all', label: '全部分类' }, ...(Object.keys(furnitureGroups) as FurnitureGroup[]).map((k) => ({ value: k, label: furnitureGroups[k] }))]} style={{ width: 150 }} />
        <Select aria-label="摆在哪儿" value={place} onChange={pick(setPlace)} options={[{ value: 'all', label: '哪儿都行' }, ...(Object.keys(furniturePlaces) as FurniturePlace[]).map((k) => ({ value: k, label: furniturePlaces[k] }))]} style={{ width: 150 }} />
      </Space>
      <output aria-live="polite">{list.length} 件</output>
      <ul className="wall rooms">
        {list.slice((page - 1) * 60, page * 60).map((x) => (
          <li key={x.id}>
            <Furniture id={x.id} size={104} label={x.looks > 1 ? undefined : ''} />
            <button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Furniture id={${x.id}} />`).then(() => toast(`已复制 <Furniture id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
              <b>{x.name}</b><small>{x.turns} 向{x.looks > 1 && `，${x.looks} 样`}</small>
            </button>
          </li>
        ))}
      </ul>
      {list.length > 60 && <Pagination pages={Math.ceil(list.length / 60)} page={page} onChange={setPage} />}
    </div>
  )
}
