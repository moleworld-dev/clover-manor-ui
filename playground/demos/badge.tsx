import { Badge, Button, Icon, Space } from 'clover-manor-ui'

/** 数字、红点与新品 */
export function Kinds() {
  return (
    <Space gap={34}>
      <Badge count={3} label="3 封未读"><Icon name="mail" size={44} /></Badge>
      <Badge count={128} label="128 条消息"><Icon name="horn" size={44} /></Badge>
      <Badge dot label="有更新"><Icon name="shop" size={44} /></Badge>
      <Badge isNew><Button tone="cream">集市</Button></Badge>
      <Badge count={8} />
    </Space>
  )
}
