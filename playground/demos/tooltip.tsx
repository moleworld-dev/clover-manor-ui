import { Button, IconButton, Space, Tooltip } from 'clover-manor-ui'

/** 方向 */
export function Sides() {
  return (
    <Space gap={20}>
      <Tooltip text="点一下浇水"><Button size="sm">上</Button></Tooltip>
      <Tooltip side="bottom" text="点一下浇水"><Button size="sm" tone="secondary">下</Button></Tooltip>
      <Tooltip side="right" text="背包还有 12 格"><IconButton label="背包" icon="bag" /></Tooltip>
    </Space>
  )
}
