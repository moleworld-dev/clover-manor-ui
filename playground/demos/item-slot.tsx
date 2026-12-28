import { ItemSlot, Space, type Quality } from 'clover-manor-ui'
import { useThings } from '../things'

/** 品质 */
export function Qualities() {
  const thing = useThings()
  return <Space gap={14}>{(['seed', 'apple', 'guitar', 'spellbook', 'ruby'] as const).map((k, i) => <ItemSlot key={k} {...thing(k)} quality={i as Quality} count={i ? undefined : 24} />)}</Space>
}

/** 状态 */
export function States() {
  const thing = useThings()
  return (
    <Space gap={14}>
      <ItemSlot {...thing('goldfish')} selected onClick={() => {}} />
      <ItemSlot {...thing('lollipop')} isNew onClick={() => {}} />
      <ItemSlot locked onClick={() => {}} />
      <ItemSlot />
    </Space>
  )
}
