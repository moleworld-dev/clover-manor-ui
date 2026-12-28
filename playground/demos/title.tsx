import { Space, Title } from 'clover-manor-ui'

/** 尺寸 */
export function Sizes() {
  return (
    <Space vertical align="start" gap={20}>
      <Title size="lg">摩尔庄园</Title>
      <Title>我的家园</Title>
      <Title size="sm">今日任务</Title>
    </Space>
  )
}

/** 只留文字 */
export function Plain() {
  return <Title plain level={3}>庄园公告</Title>
}
