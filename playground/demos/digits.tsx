import { useState } from 'react'
import { Button, digitFonts, Digits, Space, useKit } from 'clover-manor-ui'

/** 全部字形 */
export function Fonts() {
  const { edition } = useKit()
  return <ul className="fonts">{digitFonts(edition).map((f) => <li key={f.id}><Digits value="0123456789" font={f.id} size={30} /><span>{f.name}<code>{f.id}</code></span></li>)}</ul>
}

/** 记分 */
export function Score() {
  const { edition } = useKit()
  const [score, setScore] = useState(120)
  return (
    <Space gap={18} align="center">
      <Digits value={score} font={edition === 'hero' ? 'yellow' : 'led'} pad={6} size={48} />
      <Button size="sm" onClick={() => setScore(score + 25)}>得分</Button>
      <Button size="sm" tone="cream" onClick={() => setScore(0)}>清零</Button>
    </Space>
  )
}

/** 大小 */
export function Sizes() {
  return <Space gap={22} align="center">{[24, 40, 64, 96].map((n) => <Digits key={n} value={36} size={n} />)}</Space>
}
