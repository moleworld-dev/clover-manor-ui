import { useState } from 'react'
import { Button, Drawer, List, Space } from 'clover-manor-ui'

/** 三个方向 */
export function Sides() {
  const [side, setSide] = useState<'left' | 'right' | 'bottom' | null>(null)
  const [last, setLast] = useState<'left' | 'right' | 'bottom'>('right')
  const show = (s: 'left' | 'right' | 'bottom') => () => { setLast(s); setSide(s) }
  return (
    <Space gap={16}>
      <Button tone="cream" onClick={show('left')}>左侧</Button>
      <Button tone="cream" onClick={show('right')}>右侧</Button>
      <Button tone="cream" onClick={show('bottom')}>底部</Button>
      <Drawer side={last} open={side !== null} onClose={() => setSide(null)} title="好友" footer={<Button onClick={() => setSide(null)}>邀请来玩</Button>}>
        <List items={['糯米', '麻薯', '年糕'].map((n) => ({ key: n, title: n, desc: '在线' }))} />
      </Drawer>
    </Space>
  )
}
