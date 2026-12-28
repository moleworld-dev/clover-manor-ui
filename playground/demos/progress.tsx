import { useState } from 'react'
import { Button, Progress, Ring, Space } from 'clover-manor-ui'

/** 进度条 */
export function Bars() {
  const [v, setV] = useState(60)
  return (
    <Space vertical gap={14}>
      <Progress label="成长值" value={v} text={`${v} / 100`} />
      <Progress label="魅力" value={70} color="pink" />
      <Progress label="水分" value={45} color="blue" />
      <Progress label="体力" value={85} color="green" />
      <Progress label="载入场景" />
      <Space><Button size="sm" onClick={() => setV(v >= 100 ? 0 : v + 20)}>{v >= 100 ? '重来' : '浇水'}</Button></Space>
    </Space>
  )
}

/** 原版会动的 @page */
export function Panels() {
  const [v, setV] = useState(40)
  return (
    <Space vertical gap={18}>
      <Progress look="snow" label="载入六子棋" value={v} />
      <Progress look="stone" label="格里芬的体力" value={v} />
      <Progress look="cells" label="攻击" value={v} color="pink" />
      <Progress look="cells" label="敏捷" value={v + 20} color="blue" />
      <Progress look="beads" label="累计签到" value={v} text={`${v / 20} 天`} />
      <Progress look="snow" label="正在进入雪地" />
      <Space><Button size="sm" onClick={() => setV(v >= 100 ? 0 : v + 20)}>{v >= 100 ? '重来' : '往前走'}</Button></Space>
    </Space>
  )
}

/** 锻造和配药 @hero */
export function Crafts() {
  const [v, setV] = useState(40)
  return (
    <Space vertical gap={18}>
      <Progress look="forge" label="锻造青铜剑" value={v} />
      <Progress look="brew" label="配制生命之息" value={v} />
      <Progress look="forge" label="正在镶嵌宝石" />
      <Space><Button size="sm" onClick={() => setV(v >= 100 ? 0 : v + 20)}>{v >= 100 ? '重来' : '敲一锤'}</Button></Space>
    </Space>
  )
}

/** 环形 */
export function Rings() {
  return (
    <Space gap={24}>
      <Ring label="图鉴收集" value={65} />
      <Ring label="今日任务" value={3} max={4}>3/4</Ring>
      <Ring label="已完成" value={100} size={64} />
    </Space>
  )
}
