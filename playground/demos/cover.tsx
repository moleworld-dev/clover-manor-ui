import { artLabel, Cover, partList, Space, useKit, type CoverName } from 'clover-manor-ui'

/** 摆在一起 */
export function Shelf() {
  const { edition } = useKit()
  const names: CoverName[] = edition === 'mobile' ? ['story-1', 'story-13', 'job-farmer', 'book-1'] : edition === 'hero' ? ['archer', 'magic', 'sword', 'white-magic'] : ['meisen-diary', 'magic-class', 'knight', 'driver']
  return <Space gap={22} align="end">{names.map((n) => <Cover key={n} name={n} size={210} />)}</Space>
}

/** 全部封面 */
export function All() {
  const { edition } = useKit()
  const names = partList(edition, 'b-').map((n) => n.slice(2)) as CoverName[]
  return <ul className="wall wide">{names.map((n) => <li key={n}><Cover name={n} size={170} /><b>{artLabel(edition, `b-${n}`)}</b><code>{n}</code></li>)}</ul>
}
