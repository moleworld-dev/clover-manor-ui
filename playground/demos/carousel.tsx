import { Board, Carousel, Npc, Title } from 'clover-manor-ui'

/** 走马灯 */
export function Basic() {
  const slides = [
    { title: '南瓜节', text: '收集 10 个南瓜换南瓜伞', npc: 'meisen' },
    { title: '公主的茶会', text: '周六下午三点，城堡花园', npc: 'meme' },
  ] as const
  return (
    <Carousel label="活动推荐">
      {slides.map((s) => (
        <div key={s.title} className="slide">
          <Npc name={s.npc} size={160} />
          <div><Title plain level={3} size="lg">{s.title}</Title><p>{s.text}</p></div>
        </div>
      ))}
      <Board kind="scroll" className="slide-b"><Title plain level={3}>庄园公告</Title><p>今晚 8 点湖边放烟花</p></Board>
    </Carousel>
  )
}
