import { useState } from 'react'
import { Dice, Space } from 'clover-manor-ui'

/** 点一下掷 */
export function One() {
  return <Dice size={120} />
}

/** 两颗一起算 */
export function Two() {
  const [a, setA] = useState(3)
  const [b, setB] = useState(4)
  return (
    <Space gap={20} align="center">
      <Dice value={a} onRoll={setA} aria-label="掷第一颗" />
      <Dice value={b} onRoll={setB} aria-label="掷第二颗" />
      <output>{a + b} 点</output>
    </Space>
  )
}

/** 点数先定好 */
export function Fixed() {
  return <Dice pick={() => 6} defaultValue={1} />
}
