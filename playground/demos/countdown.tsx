import { useState } from 'react'
import { Button, Countdown, Space, useToast } from 'clover-manor-ui'

/** 倒计时 */
export function Basic() {
  const toast = useToast()
  const [to, setTo] = useState(() => Date.now() + 3725_000)
  return <Space gap={24}><Countdown to={to} onEnd={() => toast({ body: '作物熟了', mood: 'success' })} /><Button size="sm" tone="cream" onClick={() => setTo(Date.now() + 5000)}>改成 5 秒</Button></Space>
}
