import { useState } from 'react'
import { FlipCard, Icon, Space, useKit, useToast, type CardBack, type CardFace, type IconName } from 'clover-manor-ui'

/** 牌背 */
export function Backs() {
  const { edition } = useKit()
  const backs: CardBack[] = edition === 'mobile' ? ['tree', 'wall'] : edition === 'hero' ? ['bronze', 'silver', 'golden'] : ['sun', 'moon']
  return <Space gap={22}>{backs.map((b) => <FlipCard key={b} back={b} label="一颗星星"><Icon name="star" size={56} /></FlipCard>)}</Space>
}

/** 官方牌面 */
export function Faces() {
  const { edition } = useKit()
  if (edition === 'hero') return <Space gap={22}>{(['bronze', 'silver', 'golden'] as const).map((b) => <FlipCard key={b} back={b} label="空白牌" defaultOpen />)}</Space>
  if (edition !== 'mobile') return <Space gap={22}><FlipCard back="moon" label="空白牌" defaultOpen /></Space>
  const faces: [CardFace, string][] = [['rainbow', '彩虹'], ['cloud', '白云'], ['sakura', '樱花'], ['beacon', '烽火台'], ['brick', '城砖'], ['coin', '铜钱'], ['desert', '沙漠']]
  return <Space gap={18}>{faces.map(([f, zh], i) => <FlipCard key={f} back={i < 3 ? 'tree' : 'wall'} face={f} label={zh} defaultOpen width={116} />)}</Space>
}

const deck: IconName[] = ['cake', 'fire', 'cake', 'flower', 'mail', 'fire', 'flower', 'mail']
/** 翻牌配对 */
export function Pairs() {
  const toast = useToast()
  const [open, setOpen] = useState<number[]>([])
  const [won, setWon] = useState<IconName[]>([])
  const flip = (i: number) => {
    const now = [...open, i]
    setOpen(now)
    if (now.length < 2) return
    const hit = deck[now[0]] === deck[i]
    setTimeout(() => {
      setOpen([])
      if (!hit) return
      setWon((w) => [...w, deck[i]])
      if (won.length === 3) toast({ body: '全部配对', mood: 'success' })
    }, 800)
  }
  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 104px))', gap: 12 }}>
      {deck.map((n, i) => { const on = open.includes(i) || won.includes(n); return <FlipCard key={i} width={104} back="moon" label={n} open={on} disabled={on || open.length > 1} onOpenChange={() => flip(i)}><Icon name={n} size={48} /></FlipCard> })}
    </div>
  )
}
