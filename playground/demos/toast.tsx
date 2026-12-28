import { Button, Space, useToast } from 'clover-manor-ui'

/** 一句话提示 */
export function Short() {
  const toast = useToast()
  return (
    <Space gap={16}>
      <Button size="sm" onClick={() => toast('已保存')}>普通</Button>
      <Button size="sm" tone="success" onClick={() => toast({ body: '领取成功', mood: 'success' })}>成功</Button>
      <Button size="sm" tone="danger" onClick={() => toast({ body: '摩尔豆不够', mood: 'danger' })}>失败</Button>
      <Button size="sm" tone="cream" onClick={() => toast({ body: '已丢弃南瓜', action: { label: '撤销', onClick: () => toast('南瓜回来了') } })}>带操作</Button>
    </Space>
  )
}

/** 通知 */
export function Notice() {
  const toast = useToast()
  return <Button tone="info" onClick={() => toast({ title: '庄园公告', body: '今晚 8 点湖边有烟花表演。', action: { label: '去看看', onClick: () => {} } })}>发一条通知</Button>
}
