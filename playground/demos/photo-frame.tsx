import { useState } from 'react'
import ranch from 'clover-manor-ui/assets/scenes/page/meadow-back.webp'
import { artLabel, Npc, PhotoFrame, photoFrames, Select, Space, useKit, type PhotoName } from 'clover-manor-ui'

/** 站进去合影 */
export function Pose() {
  const { edition } = useKit()
  const frames = photoFrames(edition)
  const [name, setName] = useState<PhotoName>(edition === 'mobile' ? 'beach' : 'gold')
  return (
    <Space vertical gap={14}>
      <PhotoFrame name={name} caption="毕业合影">
        <Npc name="puti" size={160} /><Npc name="meme" mood="happy" size={160} />
      </PhotoFrame>
      {frames.length > 1 && <Select aria-label="相框" value={name} onChange={setName} options={frames.map((f) => ({ value: f, label: artLabel(edition, `photo-${f}`) }))} style={{ width: 220 }} />}
    </Space>
  )
}

/** 放照片 */
export function Photo() {
  return <PhotoFrame name="meme" src={ranch} alt="牧场" caption="阳光牧场" />
}

/** 全部相框 */
export function All() {
  const { edition } = useKit()
  return <ul className="wall wide">{photoFrames(edition).map((f) => <li key={f}><PhotoFrame name={f} width={230} /><b>{artLabel(edition, `photo-${f}`)}</b><code>{f}</code></li>)}</ul>
}
