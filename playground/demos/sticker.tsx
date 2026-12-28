import { artLabel, partList, Scene, Sticker, useKit, type StickerName } from 'clover-manor-ui'

/** 贴在照片上 */
export function OnScene() {
  const mobile = useKit().edition === 'mobile'
  const put: [StickerName, number, number, number][] = mobile
    ? [['sky', 4, 6, -8], ['air-balloon', 76, 8, 6], ['lamus', 8, 56, 6], ['sweetheart', 70, 58, -6]]
    : [['balloons', 5, 8, -8], ['sakura', 78, 6, 10], ['puti', 8, 56, 6], ['squirrel', 74, 56, -6]]
  return (
    <Scene name={mobile ? 'sunny-town' : 'mole-castle'} height={300} style={{ maxWidth: 560 }}>
      {put.map(([name, left, top, tilt]) => <Sticker key={name} name={name} size={104} tilt={tilt} style={{ position: 'absolute', left: `${left}%`, top: `${top}%` }} />)}
    </Scene>
  )
}

/** 全部贴纸 */
export function All() {
  const { edition } = useKit()
  const names = partList(edition, 't-').map((n) => n.slice(2)) as StickerName[]
  return <ul className="wall">{names.map((n) => <li key={n}><Sticker name={n} size={84} /><b>{artLabel(edition, `t-${n}`)}</b><code>{n}</code></li>)}</ul>
}
