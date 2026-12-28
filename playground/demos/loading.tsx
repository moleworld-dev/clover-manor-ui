import { useState } from 'react'
import { Button, Card, Loading, Space, Spin, useKit, type ClipName } from 'clover-manor-ui'

/** 全部动画 */
export function Variants() {
  const { edition } = useKit()
  return (
    <Space gap={48}>
      <Loading />
      <Loading variant="walk" size={84} label="正在赶来" />
      {edition === 'mobile' && <Loading variant="wave" label="正在进入游戏" />}
      {edition === 'hero' && <Loading variant="compass" size={96} label="正在打开地图" />}
    </Space>
  )
}

/** 用动画片段 */
export function Clips() {
  const { edition } = useKit()
  const all: [ClipName, string][] = edition === 'hero' ? [['hourglass', '等对方出招'], ['smith', '正在打造'], ['oven', '正在烤面包']]
    : [['sand-timer', '请稍等'], ['busy-quill', '正在写信'], ['dough-mill', '正在和面'], ['magnifier', '正在查找'], ['lamu-clock', '快好了']]
  return <Space gap={36}>{all.map(([n, t]) => <Loading key={n} clip={n} size={88} label={t} />)}</Space>
}

/** 盖住内容 */
export function Cover() {
  const [on, setOn] = useState(true)
  return (
    <Space vertical>
      <Spin loading={on}><Card title="今日收成">南瓜 3 个，毛毛豆 12 颗。</Card></Spin>
      <Space><Button size="sm" tone="cream" onClick={() => setOn(!on)}>{on ? '加载完成' : '重新加载'}</Button></Space>
    </Space>
  )
}
