import { useState } from 'react'
import { Empty, ItemSlot, Pagination, Search, Select, Space, useKit, useToast } from 'clover-manor-ui'
import { findItems, Item, itemGroups, itemInfo } from 'clover-manor-ui/items'
import 'clover-manor-ui/items.css'

/** 放进物品格 */
export function InSlot() {
  const { edition } = useKit()
  const ids = edition === 'hero' ? [7080001, 7080005, 7310010, 7210003] : edition === 'mobile' ? [8500003, 8520001, 8100100, 8800301] : [190022, 190028, 1340030, 12011]
  return (
    <Space gap={14}>
      {ids.map((id, i) => <ItemSlot key={id} icon={<Item id={id} size={50} label="" />} name={itemInfo(id)?.name} count={i * 7 + 1} quality={i as 0 | 1 | 2 | 3} />)}
    </Space>
  )
}

/** 图鉴，点一下复制 */
export function Book() {
  const kit = useKit().edition
  const edition = kit === 'mobile' || kit === 'hero' ? kit : 'page'
  const toast = useToast()
  const [q, setQ] = useState('')
  const [group, setGroup] = useState('')
  const [page, setPage] = useState(1)
  const hit = findItems(q, { edition, group: group || undefined })
  const copy = (id: number) => navigator.clipboard.writeText(`<Item id={${id}} />`).then(() => toast(`已复制 <Item id={${id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))
  return (
    <Space vertical gap={16}>
      <Search value={q} onChange={(v) => { setQ(v); setPage(1) }} placeholder="名字或编号" />
      <Select aria-label="分类" value={group} onChange={(v) => { setGroup(v); setPage(1) }} options={[{ value: '', label: '全部分类' }, ...itemGroups(edition).map((g) => ({ value: g, label: g }))]} style={{ width: 200 }} />
      <output>{hit.length} 件</output>
      {hit.length ? (
        <ul className="wall">
          {hit.slice((page - 1) * 60, page * 60).map((x) => (
            <li key={x.id}><button type="button" className="pick" onClick={() => copy(x.id)}><Item id={x.id} size={64} label="" /><b>{x.name}</b><code>{x.id}</code></button></li>
          ))}
        </ul>
      ) : <Empty title="没有这件物品" />}
      {hit.length > 60 && <Pagination pages={Math.ceil(hit.length / 60)} page={page} onChange={setPage} />}
    </Space>
  )
}
