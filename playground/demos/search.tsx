import { useState } from 'react'
import { List, Search, Space } from 'clover-manor-ui'

const all = ['毛毛豆', '胡萝卜', '向日葵', '南瓜', '红色浆果', '黄金秘橘']

/** 边输边筛 */
export function Filter() {
  const [q, setQ] = useState('')
  return (
    <Space vertical>
      <Search value={q} onChange={setQ} placeholder="搜索作物" />
      <List items={all.filter((x) => x.includes(q)).slice(0, 3).map((x) => ({ key: x, title: x }))} empty={<p>没有找到「{q}」</p>} />
    </Space>
  )
}
