import { useState } from 'react'
import { fallKinds, Falling, RadioGroup, Scene, Space, useKit, type FallKind } from 'clover-manor-ui'

const names: Record<FallKind, string> = { note: '音符', star: '星星', moon: '星月', petal: '花瓣', heart: '爱心', lantern: '孔明灯', bubble: '泡泡', feather: '飞羽', clover: '草叶', puzzle: '拼图', block: '方块' }
/** 换一种 */
export function Kinds() {
  const { edition } = useKit()
  const kinds = fallKinds(edition)
  const [kind, setKind] = useState<FallKind>(kinds[0])
  return (
    <Space vertical gap={14}>
      <Scene name={edition === 'mobile' ? 'aurora' : 'taotao-street'} height={340} style={{ width: '100%' }}><Falling key={kind} kind={kind} count={24} /></Scene>
      <RadioGroup aria-label="飘什么" value={kind} onChange={setKind} options={kinds.map((k) => ({ value: k, label: names[k] }))} />
    </Space>
  )
}
