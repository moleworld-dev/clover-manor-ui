import { useState } from 'react'
import { Bubble, EmotePicker, Emote, Input, partList, Space, useKit, type EmoteName } from 'clover-manor-ui'

/** 一段聊天 */
export function Chat() {
  const [said, setSaid] = useState<EmoteName[]>(['cool'])
  return (
    <Space vertical gap={14}>
      <Bubble name="凯文" time="10:24" avatar={{ npc: 'kaiwen' }}>早上好！露水还没干，要不要一起去湖边？</Bubble>
      <Bubble side="right" name="青团" time="10:25" avatar={{}}>等我浇完这块地</Bubble>
      {said.map((n, i) => <Bubble key={i} side="right" avatar={{}}><Emote name={n} size={40} /></Bubble>)}
      <Space wrap={false}><EmotePicker onPick={(n) => setSaid([...said.slice(-1), n])} /><Input aria-label="说点什么" placeholder="说点什么" /></Space>
    </Space>
  )
}

/** 全部皮肤 */
export function Skins() {
  const { edition } = useKit()
  const skins = partList(edition, 'bubble-').map((n) => n.slice(7))
  if (!skins.length) return <Bubble name="凯文" avatar={{ npc: 'kaiwen' }}>这一版只有一种气泡</Bubble>
  return <Space gap={18}>{skins.map((s) => <Bubble key={s} skin={s} name={s}>周末来我家玩呀</Bubble>)}</Space>
}
