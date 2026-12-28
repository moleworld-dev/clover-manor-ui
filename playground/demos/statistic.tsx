import { useState } from 'react'
import { Art, Button, Space, Statistic } from 'clover-manor-ui'

/** 滚动到新数值 */
export function Basic() {
  const [n, setN] = useState(12860)
  return (
    <Space gap={40}>
      <Statistic label="摩尔豆" value={n} icon={<Art part="coin-bean" size={34} />} trend={12} />
      <Statistic label="今日访客" value={36} unit="人" trend={-4} />
      <Button size="sm" onClick={() => setN(n + 3580)}>卖南瓜</Button>
    </Space>
  )
}
