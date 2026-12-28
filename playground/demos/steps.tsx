import { useState } from 'react'
import { Button, Space, Steps } from 'clover-manor-ui'

/** 横排 */
export function Horizontal() {
  const [at, setAt] = useState(1)
  return (
    <Space vertical gap={20}>
      <Steps current={at} items={[{ title: '播种', desc: '毛毛豆' }, { title: '浇水', desc: '还差 2 次' }, { title: '收获', desc: '明天 8:00' }]} />
      <Space justify="center"><Button size="sm" onClick={() => setAt((at + 1) % 4)}>{at === 3 ? '重新种' : '下一步'}</Button></Space>
    </Space>
  )
}

/** 竖排 */
export function Vertical() {
  return <Steps vertical current={2} items={[{ title: '填写昵称' }, { title: '选择颜色' }, { title: '领养拉姆', desc: '挑一只喜欢的' }, { title: '进入庄园' }]} />
}
