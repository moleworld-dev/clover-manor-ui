import { useState } from 'react'
import { CollectCard, Npc, Space, useKit, type Quality } from 'clover-manor-ui'
import { Creature, evolution } from 'clover-manor-ui/creatures'
import 'clover-manor-ui/creatures.css'

/** 五档品质 */
export function Qualities() {
  const names = ['普通', '良品', '优秀', '稀有', '传说']
  const who = ['meisen', 'aimi', 'ruiqi', 'meme', 'puti'] as const
  return <Space gap={18}>{who.map((n, i) => <CollectCard key={n} name={names[i]} quality={i as Quality} stars={i + 1}><Npc name={n} size={118} /></CollectCard>)}</Space>
}

/** 一条进化链 */
export function Line() {
  const { edition } = useKit()
  const [on, setOn] = useState(1720019)
  return (
    <Space gap={18}>
      {evolution(1720016).map((x, i) => (
        <CollectCard key={x.id} name={x.name} element={x.element} quality={(i + 1) as Quality} stars={x.stars} cost={edition === 'mobile' ? undefined : i + 2} equipped={on === x.id} onClick={() => setOn(x.id)}>
          <Creature id={x.id} size={116} label="" />
        </CollectCard>
      ))}
    </Space>
  )
}

/** 还没得到 */
export function Missing() {
  return <Space gap={18}><CollectCard name="飘摇水母" element="water" quality={2} stars={3} owned={false}><Creature id={1720003} size={116} label="" /></CollectCard><CollectCard name="火山石魔" element="fire" quality={4} stars={5} owned={false}><Creature id={1720084} size={116} label="" /></CollectCard></Space>
}
