import { Button, Popconfirm, useToast } from 'clover-manor-ui'

/** 气泡确认 */
export function Basic() {
  const toast = useToast()
  return (
    <Popconfirm title="清空菜地？" body="还没成熟的作物会消失。" okText="清空" danger onConfirm={() => toast({ body: '已清空', mood: 'success' })}>
      <Button tone="danger">清空菜地</Button>
    </Popconfirm>
  )
}
