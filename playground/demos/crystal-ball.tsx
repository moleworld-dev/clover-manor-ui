import { useState } from 'react'
import { Button, CrystalBall, Space } from 'clover-manor-ui'

const words = ['今天适合去神秘湖钓鱼', '会收到一封远方的信', '记得给花浇水', '有人想和你一起跳舞', '丢了的东西会自己回来', '晚上有流星', '拉姆想出门走走']
/** 占卜 */
export function Ask() {
  const [rune, setRune] = useState<1 | 2 | 3 | 4 | 5 | 6 | 7>()
  const [busy, setBusy] = useState(false)
  const ask = () => { setBusy(true); setTimeout(() => { setRune((Math.floor(Math.random() * 7) + 1) as 1); setBusy(false) }, 1600) }
  return (
    <Space vertical gap={18} align="start">
      <CrystalBall rune={rune} busy={busy}>{rune && words[rune - 1]}</CrystalBall>
      <Button onClick={ask} loading={busy}>占卜</Button>
    </Space>
  )
}

/** 七个符文 */
export function Runes() {
  return <Space gap={16}>{([1, 2, 3, 4, 5, 6, 7] as const).map((n) => <CrystalBall key={n} rune={n} size={110} />)}</Space>
}
