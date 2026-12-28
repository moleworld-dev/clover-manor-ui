import { useState } from 'react'
import { DatePicker, Space } from 'clover-manor-ui'

/** 日期选择 */
export function Basic() {
  const [d, setD] = useState('2026-12-27')
  return (
    <Space vertical>
      <DatePicker aria-label="入园日期" value={d} onChange={setD} />
      <DatePicker aria-label="只能选本月" placeholder="只能选十二月" min="2026-12-01" max="2026-12-31" />
    </Space>
  )
}
