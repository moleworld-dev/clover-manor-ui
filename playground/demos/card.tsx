import { Button, Card, Icon, Tag } from 'clover-manor-ui'

/** 标题与操作 */
export function Basic() {
  return (
    <Card title="我的庄园" extra={<Tag color="green">开放中</Tag>} footer={<Button size="sm">去串门</Button>}>
      今天收成不错，南瓜熟了三个，记得给菜地浇水。
    </Card>
  )
}

/** 金框与素底 */
export function Variants() {
  return (
    <div className="pair">
      <Card variant="gold" title="荣誉证书">年度最佳园丁</Card>
      <Card variant="flat" title="便签" extra={<Icon name="pencil" />}>周六去钓鱼</Card>
    </div>
  )
}
