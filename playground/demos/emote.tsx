import { useState } from 'react'
import { artLabel, Emote, EmotePicker, partList, Space, useKit, type EmoteName } from 'clover-manor-ui'

/** 表情面板 */
export function Picker() {
  const [n, setN] = useState<EmoteName>('smile')
  return <Space gap={18}><EmotePicker onPick={setN} /><Emote name={n} size={64} /></Space>
}

/** 全部表情 */
export function All() {
  const { edition } = useKit()
  const names = partList(edition, 'e-').map((x) => x.slice(2)) as EmoteName[]
  return <ul className="wall">{names.map((x) => <li key={x}><Emote name={x} size={44} /><b>{artLabel(edition, `e-${x}`)}</b><code>{x}</code></li>)}</ul>
}
