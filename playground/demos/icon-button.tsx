import { Badge, CloseButton, IconButton, Space } from 'clover-manor-ui'

/** 尺寸 */
export function Sizes() {
  return (
    <Space gap={16}>
      <IconButton label="家园" icon="home" size="sm" />
      <IconButton label="背包" icon="bag" />
      <IconButton label="礼物" icon="gift" size="lg" />
      <IconButton label="搜索" icon="search" disabled />
    </Space>
  )
}

/** 配角标 */
export function WithBadge() {
  return (
    <Space gap={22}>
      <Badge count={3} label="3 封未读"><IconButton label="信件" icon="mail" /></Badge>
      <Badge dot label="有新任务"><IconButton label="图鉴" icon="book" /></Badge>
    </Space>
  )
}

/** 关闭键 */
export function Close() {
  return (
    <Space gap={16}>
      <CloseButton size={24} />
      <CloseButton />
      <CloseButton big size={46} />
      <CloseButton disabled />
    </Space>
  )
}
