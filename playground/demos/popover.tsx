import { Avatar, Button, Popover, Space } from 'clover-manor-ui'

/** 名片 */
export function Card() {
  return (
    <Popover title="么么公主" content={(close) => (
      <Space vertical gap={10}>
        <Space wrap={false}><Avatar npc="meme" size={56} /><span>庄园 36 级，今天来过 2 次</span></Space>
        <Space><Button size="sm" onClick={close}>加好友</Button><Button size="sm" tone="cream" onClick={close}>送礼</Button></Space>
      </Space>
    )}>
      <Button tone="secondary">查看名片</Button>
    </Popover>
  )
}
