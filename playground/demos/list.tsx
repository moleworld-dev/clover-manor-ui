import { Avatar, Button, List, useToast } from 'clover-manor-ui'

/** 图标、说明与操作 */
export function Basic() {
  const toast = useToast()
  return (
    <List items={[
      { key: 'a', media: <Avatar size={40} status="online" npc="huashen" />, title: '花婶', desc: '在菜地里浇水', extra: <Button size="sm">串门</Button> },
      { key: 'b', media: 'mail', title: '艾米的来信', desc: '10 分钟前', onClick: () => toast('打开了信件') },
      { key: 'c', media: 'gift', title: '今日礼包', extra: '还剩 2 个' },
    ]} />
  )
}
