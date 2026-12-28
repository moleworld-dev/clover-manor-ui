import { Timeline } from 'clover-manor-ui'

/** 时间轴 */
export function Basic() {
  return (
    <Timeline items={[
      { time: '08:00', title: '给菜地浇水' },
      { time: '12:30', title: '集市开张', desc: '南瓜灯半价', icon: 'shop' },
      { time: '现在', title: '等待作物成熟', state: 'now' },
      { time: '20:00', title: '烟花表演', state: 'todo' },
    ]} />
  )
}
