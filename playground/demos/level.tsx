import { useState } from 'react'
import { Button, Level, Space } from 'clover-manor-ui'

/** 等级徽章 */
export function All() {
  return <Space gap={20}>{[1, 2, 3, 4, 5, 6, 7].map((n) => <Level key={n} level={n} />)}<Level level={3} name="园丁" size={56} /></Space>
}

/** 升级 */
export function Up() {
  const [level, setLevel] = useState(2)
  return (
    <Space gap={26}>
      <Level level={level} name="园丁" size={64} />
      <Button disabled={level >= 7} onClick={() => setLevel(level + 1)}>升一级</Button>
      <Button tone="cream" disabled={level <= 1} onClick={() => setLevel(1)}>重来</Button>
    </Space>
  )
}
