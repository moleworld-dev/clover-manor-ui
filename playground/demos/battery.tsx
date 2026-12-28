import { useState } from 'react'
import { Battery, Slider, Space } from 'clover-manor-ui'

/** 五种状态 */
export function States() {
  return <Space gap={18}><Battery value={100} /><Battery value={60} /><Battery value={20} /><Battery value={0} /><Battery value={45} charging /></Space>
}

/** 跟着数值变 */
export function Live() {
  const [v, setV] = useState(70)
  return <Space gap={20} align="center" style={{ maxWidth: 420 }}><Battery value={v} size={64} /><div style={{ flex: 1, minWidth: 180 }}><Slider aria-label="电量" value={v} onChange={setV} format={(n) => `${n}%`} /></div></Space>
}
