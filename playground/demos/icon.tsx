import { artLabel, Icon, partList, Space, useKit, type IconName } from 'clover-manor-ui'

/** 尺寸 */
export function Sizes() {
  return (
    <Space gap={16}>
      <Icon name="home" size={20} />
      <Icon name="home" size={32} />
      <Icon name="home" size={48} />
      <Icon name="gift" size={64} label="礼物" />
    </Space>
  )
}

/** 全部图标 */
export function All() {
  const { edition } = useKit()
  const names = partList(edition, 'i-').map((n) => n.slice(2)) as IconName[]
  return (
    <ul className="wall">
      {names.map((n) => (
        <li key={n}><Icon name={n} size={44} /><b>{artLabel(edition, `i-${n}`)}</b><code>{n}</code></li>
      ))}
    </ul>
  )
}
