import { useState } from 'react'
import { artLabel, Book, bookNames, Select, Space, useKit, type CoverName } from 'clover-manor-ui'

const pages = [
  <><h4>第一天</h4><p>天刚亮就出发了。行李里有一张地图、两块面包，还有奇奇送的铃铛。</p></>,
  <><h4>路上</h4><p>石头搭的桥只剩半截。我们把背包先扔过去，再一个个跳。</p></>,
  <><h4>湖边扎营</h4><p>夜里听见水声，是一只蓝色的精灵。它不怕人，还偷吃了半块面包。</p></>,
  <><h4>学到的</h4><p>先看清楚对手怕什么，再决定用哪一招。</p></>,
  <><h4>回家</h4><p>铃铛一路都在响。</p></>,
]

/** 点封面翻开，点书角翻页 */
export function Read() {
  return <Book name="diary-pipi" pages={pages} />
}

/** 全部书 */
export function All() {
  const [name, setName] = useState<CoverName>('archer')
  const { edition } = useKit()
  const names = bookNames(edition)
  return (
    <Space vertical gap={20}>
      <div style={{ width: 220 }}><Select aria-label="哪一本" value={name} onChange={(v) => setName(v as CoverName)} options={names.map((n) => ({ value: n, label: artLabel(edition, `b-${n}`) }))} /></div>
      <Book key={name} name={name} defaultAt={0} pages={pages} />
    </Space>
  )
}
