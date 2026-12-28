import { useState } from 'react'
import { artLabel, Board, Button, Clip, drawTarot, FlipCard, Space, Tabs, TarotCard, tarotMeaning, tarotNames, type TarotDraw, useKit } from 'clover-manor-ui'

/** 每日运势 */
export function Daily() {
  const [card, setCard] = useState<TarotDraw>({ name: 'star', reversed: false })
  const [open, setOpen] = useState(false)
  const [topic, setTopic] = useState('career')
  const read = tarotMeaning(card.name, card.reversed)
  return (
    <Board kind="black" style={{ display: 'flex', flexWrap: 'wrap', gap: 26, alignItems: 'center', justifyContent: 'center' }}>
      <TarotCard {...card} open={open} onOpenChange={setOpen} width={150} stand once />
      <div style={{ flex: '1 1 280px', maxWidth: 420 }}>
        {open ? (
          <>
            <Tabs label={read.title} size="sm" items={[{ key: 'career', label: '学业' }, { key: 'social', label: '人际' }, { key: 'money', label: '金钱' }, { key: 'health', label: '健康' }]} value={topic} onChange={setTopic} />
            <p style={{ margin: '14px 0' }}><b>{read.title}</b><br />{read[topic as 'career' | 'social' | 'money' | 'health']}</p>
            <Button size="sm" onClick={() => { setOpen(false); setTimeout(() => setCard(drawTarot()[0]), 400) }}>再抽一张</Button>
          </>
        ) : <Button onClick={() => { setCard(drawTarot()[0]); setOpen(true) }}>翻牌</Button>}
      </div>
    </Board>
  )
}

/** 圣三角 */
export function Three() {
  const [cards, setCards] = useState<TarotDraw[]>([{ name: 'fool', reversed: false }, { name: 'lovers', reversed: true }, { name: 'sun', reversed: false }])
  const [mixing, setMixing] = useState(false)
  return (
    <Space vertical gap={20} align="start">
      <div style={{ position: 'relative', display: 'grid', placeItems: 'center' }}>
        <Space gap={34} style={{ visibility: mixing ? 'hidden' : undefined }}>{cards.map((c, i) => <TarotCard key={i + c.name} {...c} caption={['过去', '现在', '未来'][i]} />)}</Space>
        {mixing && <Clip name="shuffle" size={330} style={{ position: 'absolute' }} onEnd={() => { setCards(drawTarot(3)); setMixing(false) }} />}
      </div>
      <Button size="sm" tone="cream" disabled={mixing} onClick={() => setMixing(true)}>洗牌</Button>
    </Space>
  )
}

/** 全部牌 */
export function All() {
  const { edition } = useKit()
  return <ul className="wall wide">{tarotNames.map((n) => <li key={n}><TarotCard name={n} defaultOpen width={116} /><b>{artLabel(edition, `tarot-${n}`)}</b><code>{n}</code></li>)}<li><FlipCard back="sun" label="牌背" width={116} disabled /><b>牌背</b></li></ul>
}
