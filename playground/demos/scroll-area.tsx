import { List, ScrollArea } from 'clover-manor-ui'

/** 滚动区 */
export function Basic() {
  const names = ['毛毛豆', '胡萝卜', '向日葵', '南瓜', '红色浆果', '黄金秘橘', '魔灯花', '神奇糖豆', '多彩辣椒']
  return <ScrollArea label="作物" height={220}><List items={names.map((n, i) => ({ key: n, title: n, extra: `${i * 3 + 2} 颗` }))} /></ScrollArea>
}
