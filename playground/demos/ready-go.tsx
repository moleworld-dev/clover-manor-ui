import { useState } from 'react'
import { Button, ReadyGo, Scene, Space, useKit, type ReadyGoProps } from 'clover-manor-ui'

const names: Record<string, string> = { classic: 'READY GO', cheer: 'Ready! Go!', start: '开始', count: '三二一' }

/** 开场 */
export function Start() {
  const { edition } = useKit()
  const [look, setLook] = useState<ReadyGoProps['look']>()
  const looks = (edition === 'mobile' ? ['classic'] : edition === 'hero' ? ['classic', 'count'] : ['classic', 'cheer', 'start', 'count']) as NonNullable<ReadyGoProps['look']>[]
  return (
    <Scene name={edition === 'mobile' ? 'flowers' : 'meadow'} height={320} style={{ display: 'grid', placeItems: 'center' }}>
      {!look && <Space>{looks.map((x) => <Button key={x} size="lg" onClick={() => setLook(x)}>{names[x]}</Button>)}</Space>}
      <ReadyGo open={Boolean(look)} look={look} onDone={() => setLook(undefined)} />
    </Scene>
  )
}
