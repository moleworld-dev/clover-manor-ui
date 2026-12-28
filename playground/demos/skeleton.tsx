import { useState } from 'react'
import { Avatar, Button, List, Skeleton, Space } from 'clover-manor-ui'

/** 骨架屏 */
export function Basic() {
  const [loading, setLoading] = useState(true)
  return (
    <Space vertical gap={18}>
      <Skeleton avatar lines={2} loading={loading}>
        <List items={[{ key: 'a', media: <Avatar size={44} />, title: '青团', desc: '庄园 36 级' }]} />
      </Skeleton>
      <Space><Button size="sm" tone="cream" onClick={() => setLoading(!loading)}>{loading ? '显示内容' : '显示骨架'}</Button></Space>
    </Space>
  )
}
