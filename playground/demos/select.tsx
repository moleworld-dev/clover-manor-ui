import { useState } from 'react'
import { Select, Space } from 'clover-manor-ui'

/** 下拉选择 */
export function Basic() {
  const [v, setV] = useState('time')
  return (
    <Space vertical>
      <Select aria-label="排序方式" value={v} onChange={setV} options={[{ value: 'time', label: '按获得时间', icon: 'clock' }, { value: 'star', label: '按品质', icon: 'star' }, { value: 'name', label: '按名称', icon: 'book' }, { value: 'none', label: '按热度', icon: 'fire', disabled: true }]} />
      <Select aria-label="作物" placeholder="选一种作物" options={['毛毛豆', '胡萝卜', '向日葵', '南瓜', '红色浆果', '黄金秘橘', '魔灯花', '神奇糖豆', '多彩辣椒']} />
      <Select aria-label="禁用" disabled options={['小屋']} defaultValue="小屋" />
    </Space>
  )
}
