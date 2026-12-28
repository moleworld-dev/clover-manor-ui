import { Button, Space, Tag } from 'clover-manor-ui'

/** 横排与竖排 */
export function Direction() {
  return (
    <Space vertical gap={20}>
      <Space gap={16}><Button size="sm">播种</Button><Button size="sm" tone="success">浇水</Button><Button size="sm" tone="warning">收获</Button></Space>
      <Space justify="between"><Tag>左</Tag><Tag color="green">中</Tag><Tag color="blue">右</Tag></Space>
    </Space>
  )
}
