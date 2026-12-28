import { useState } from 'react'
import { Coin, Space } from 'clover-manor-ui'

/** 货币 */
export function Kinds() {
  const [n, setN] = useState(12860)
  return <Space gap={22}><Coin value={n} onAdd={() => setN(n + 100)} /><Coin kind="gold" value={320} /><Coin kind="copper" value={88} /></Space>
}
