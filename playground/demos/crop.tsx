import { useDeferredValue, useMemo, useState } from 'react'
import { Checkbox, Search, Select, Slider, Space, useToast } from 'clover-manor-ui'
import { Crop, cropAt, cropInfo, cropStages, findCrops, type CropStage } from 'clover-manor-ui/farm'
import { Item, itemInfo } from 'clover-manor-ui/items'
import 'clover-manor-ui/farm.css'
import 'clover-manor-ui/items.css'

/** 从种子长到成熟 */
export function Grow() {
  const kinds = [1230001, 1230004, 1230010, 1230057, 1230067, 1230100]
  const [id, setId] = useState(kinds[1])
  const [value, setValue] = useState(500)
  const [bug, setBug] = useState(false)
  const [dry, setDry] = useState(false)
  const { growth = [] } = cropInfo(id) ?? {}
  const stage = cropAt(id, value)
  const done = stage === 'ripe'
  return (
    <div className="stand">
      <div className="floor"><Crop id={id} stage={stage} bug={bug} dry={dry} size={210} /></div>
      <output>{cropStages[stage]} · 成长值 {value} / {growth[3]}</output>
      <Slider aria-label="成长值" value={value} onChange={setValue} max={growth[3]} step={10} format={(v) => cropStages[cropAt(id, v)]} />
      <Space gap={18} justify="center">
        <Select aria-label="作物" value={String(id)} onChange={(v) => { setId(Number(v)); setValue(0) }} options={kinds.map((k) => ({ value: String(k), label: cropInfo(k)?.name ?? '' }))} style={{ width: 150 }} />
        <Checkbox checked={bug} onChange={setBug} disabled={done}>生虫</Checkbox>
        <Checkbox checked={dry} onChange={setDry} disabled={done}>缺水</Checkbox>
      </Space>
    </div>
  )
}

/** 每个阶段 */
export function Stages() {
  return (
    <div className="scroll-x" tabIndex={0} role="region" aria-label="三种作物的每个阶段">
      <table className="doc rows">
        <thead><tr>{Object.values(cropStages).map((n) => <th key={n}>{n}</th>)}</tr></thead>
        <tbody>{[1230002, 1230019, 1230051].map((id) => <tr key={id}>{(Object.keys(cropStages) as CropStage[]).map((s) => <td key={s}><Crop id={id} stage={s} size={84} /></td>)}</tr>)}</tbody>
      </table>
    </div>
  )
}

/** 按名字找 */
export function Find() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const slow = useDeferredValue(q)
  const list = useMemo(() => findCrops(slow), [slow])
  return (
    <div className="library">
      <Search value={q} onChange={setQ} placeholder="名字或编号" />
      <output aria-live="polite">{list.length} 种</output>
      <ul className="wall wide">
        {list.map((x) => (
          <li key={x.id}>
            <button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Crop id={${x.id}} />`).then(() => toast(`已复制 <Crop id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
              <Crop id={x.id} size={104} label="" />
              <b>{x.name}</b>
              {x.fruit && itemInfo(x.fruit) && <small className="gives"><span>收<Item id={x.fruit} size={22} label="" />{itemInfo(x.fruit)?.name}</span></small>}
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
