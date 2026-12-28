import { useState } from 'react'
import { Button, Dialogue, npcNames, Scene, useKit, type Edition, type SceneName } from 'clover-manor-ui'

const place: Record<Edition, SceneName> = { boxy: 'happy-farm', round: 'happy-farm', mobile: 'windmill', hero: '11102' }

/** 每句换表情，说完给选项 */
export function Basic() {
  const { edition } = useKit()
  const [round, setRound] = useState(0)
  const again = () => setRound(round + 1)
  return (
    <Scene name={place[edition]} height="auto" style={{ width: '100%', padding: '56px 18px 18px' }}>
      <Dialogue key={round} npc="puti" onChoose={again} onClose={again}
        lines={['哟，小摩尔，今天的南瓜长得真好！', { text: '咦，我的草帽放哪儿了？', mood: 'ask' }, { text: '哎呀，差点被风吹走！愿意帮我收菜吗？', mood: 'wow' }]}
        options={[{ key: 'yes', label: '帮你收菜', kind: 'task' }, { key: 'shop', label: '买点种子', kind: 'shop' }, { key: 'no', label: '下次吧' }]} />
    </Scene>
  )
}

/** 两个人对话 */
export function Two() {
  const { edition } = useKit()
  const [a, b] = edition === 'hero' ? (['1', '39'] as const) : npcNames(edition)
  const [round, setRound] = useState(0)
  return (
    <Scene name={place[edition]} height="auto" style={{ width: '100%', padding: '56px 18px 18px', display: 'grid', gap: 14 }}>
      <Dialogue key={round} npc={a}
        lines={['听说湖边来了一只会唱歌的鸟。', { text: '真的？我昨晚就听见了！', npc: b, mood: 'happy' }, { text: '不会是同一只吧……', look: 'think' }, { text: '它在那儿！', npc: b, look: 'shout', mood: 'wow' }, { text: '两个人蹑手蹑脚地靠了过去。', look: 'aside' }]} />
      <Button size="sm" tone="cream" style={{ justifySelf: 'start' }} onClick={() => setRound(round + 1)}>从头再说</Button>
    </Scene>
  )
}
