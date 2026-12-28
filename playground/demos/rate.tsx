import { useState } from 'react'
import { Rate, Space } from 'clover-manor-ui'

/** 星星与爱心 */
export function Shapes() {
  const [v, setV] = useState(3)
  return (
    <Space vertical align="start" gap={16}>
      <Rate aria-label="口味" value={v} onChange={setV} />
      <Rate aria-label="亲密度" shape="heart" defaultValue={2.5} half />
      <Rate aria-label="平均分" readOnly value={4.3} size={24} />
    </Space>
  )
}
