import { useState } from 'react'
import { Alert, Button, Space } from 'clover-manor-ui'

/** 四种语气 */
export function Moods() {
  const [open, setOpen] = useState(true)
  return (
    <Space vertical>
      <Alert title="今晚维护">22:00 到 23:00 暂停服务</Alert>
      <Alert mood="success" action={<Button size="sm" tone="success">领取</Button>}>作物熟了</Alert>
      {open && <Alert mood="warning" onClose={() => setOpen(false)}>背包快满了，还剩 2 格</Alert>}
      <Alert mood="danger" title="连接断开">正在重新连接</Alert>
    </Space>
  )
}
