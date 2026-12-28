import { useState } from 'react'
import { Table, Tag, type Column } from 'clover-manor-ui'

type Crop = { name: string; day: string; count: number; state: string }
const crops: Crop[] = [
  { name: '毛毛豆', day: '12-24', count: 12, state: '已收' },
  { name: '南瓜', day: '12-27', count: 3, state: '可收' },
  { name: '向日葵', day: '12-30', count: 8, state: '生长中' },
]
const columns: Column<Crop>[] = [
  { key: 'name', title: '作物', sort: true },
  { key: 'day', title: '收成日', sort: true },
  { key: 'count', title: '数量', sort: true, align: 'end' },
  { key: 'state', title: '状态', render: (r) => <Tag color={r.state === '可收' ? 'green' : r.state === '已收' ? 'blue' : 'main'}>{r.state}</Tag> },
]

/** 排序与勾选 */
export function Sortable() {
  const [picked, setPicked] = useState<string[]>(['南瓜'])
  return <Table caption="我的作物" columns={columns} data={crops} rowKey={(r) => r.name} defaultSort={{ key: 'count', desc: true }} selected={picked} onSelect={setPicked} />
}

/** 没有数据 */
export function NoData() {
  return <Table caption="空表" columns={columns} data={[]} rowKey={(r) => r.name} />
}
