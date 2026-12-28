import { useState } from 'react'
import { Button, Space } from 'clover-manor-ui'

/** 色调 */
export function Tones() {
  return (
    <Space gap={18}>
      <Button>确定</Button>
      <Button tone="secondary">取消</Button>
      <Button tone="info">查看</Button>
      <Button tone="success">领取</Button>
      <Button tone="warning">兑换</Button>
      <Button tone="danger">删除</Button>
      <Button tone="cream">继续</Button>
      <Button tone="pink">送礼</Button>
      <Button tone="festive">节庆</Button>
    </Space>
  )
}

/** 尺寸 */
export function Sizes() {
  return (
    <Space gap={18}>
      <Button size="sm">浇水</Button>
      <Button size="md">浇水</Button>
      <Button size="lg">浇水</Button>
    </Space>
  )
}

/** 带图标 */
export function WithIcon() {
  return (
    <Space gap={18}>
      <Button icon="gift">领取礼物</Button>
      <Button icon="home" tone="secondary">回家园</Button>
      <Button icon="shop" tone="cream">去商店</Button>
    </Space>
  )
}

/** 禁用与处理中 */
export function States() {
  const [busy, setBusy] = useState(false)
  const save = () => {
    setBusy(true)
    setTimeout(() => setBusy(false), 2000)
  }
  return (
    <Space gap={18}>
      <Button disabled>已领取</Button>
      <Button tone="secondary" disabled>不可用</Button>
      <Button loading={busy} onClick={save}>{busy ? '保存中' : '保存'}</Button>
    </Space>
  )
}

/** 链接与整行 */
export function LinkAndBlock() {
  return (
    <Space vertical gap={18}>
      <Button href="#/button" tone="info">当成链接用</Button>
      <Button block size="lg">进入庄园</Button>
    </Space>
  )
}
