import { useState } from 'react'
import { Slider, Space } from 'clover-manor-ui'

/** 滑动条 */
export function Basic() {
  const [v, setV] = useState(40)
  return (
    <Space vertical gap={20}>
      <Slider aria-label="音量" value={v} onChange={setV} format={(n) => `${n}%`} />
      <Slider aria-label="画质" min={0} max={3} defaultValue={2} marks={['流畅', '普通', '精细', '极致']} format={(n) => ['流畅', '普通', '精细', '极致'][n]} />
      <Slider aria-label="禁用" defaultValue={60} disabled />
    </Space>
  )
}
