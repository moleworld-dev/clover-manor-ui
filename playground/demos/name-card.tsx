import { useState } from 'react'
import { artLabel, NameCard, nameCardThemes, Select, Space, useKit, type NameCardTheme } from 'clover-manor-ui'

/** 换主题 */
export function Themes() {
  const { edition } = useKit()
  const themes = nameCardThemes(edition)
  const [theme, setTheme] = useState<NameCardTheme>(themes[0])
  return (
    <Space vertical gap={18}>
      <NameCard theme={theme} npc="puti" name="菩提大伯" lines={['在 001 服务器', '入园 520 天']} />
      <Select aria-label="主题" value={theme} onChange={setTheme} options={themes.map((t) => ({ value: t, label: artLabel(edition, `idcard-${t}`) }))} style={{ width: 240 }} />
    </Space>
  )
}

/** 全部主题 */
export function All() {
  const { edition } = useKit()
  return <Space gap={18}>{nameCardThemes(edition).map((t) => <NameCard key={t} theme={t} npc="meme" name={artLabel(edition, `idcard-${t}`)} lines={[t]} style={{ width: 330 }} />)}</Space>
}
