import { artLabel, Illus, partList, useKit, type IllusName } from 'clover-manor-ui'

/** 全部插画 */
export function All() {
  const { edition } = useKit()
  const names = partList(edition, 'x-').map((n) => n.slice(2)) as IllusName[]
  return <ul className="wall wide">{names.map((n) => <li key={n}><Illus name={n} size={110} /><b>{artLabel(edition, `x-${n}`)}</b><code>{n}</code></li>)}</ul>
}
