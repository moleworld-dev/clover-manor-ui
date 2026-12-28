import { useState } from 'react'
import { artLabel, Empty, partList, Postcard, Search, Space, useKit, type PostcardName } from 'clover-manor-ui'

/** 写一张 */
export function Written() {
  const mobile = useKit().edition === 'mobile'
  return <Postcard name={mobile ? 'photo-19' : 'mid-autumn'} width={380} to="瑞琪" from="青团">{mobile ? '还记得那天在码头吗？下次一起去。' : '月饼给你留了两块，早点回来。'}</Postcard>
}

/** 全部画面 */
export function All() {
  const { edition } = useKit()
  const [q, setQ] = useState('')
  const hit = (partList(edition, 'c-').map((n) => n.slice(2)) as PostcardName[]).filter((n) => `${n}${artLabel(edition, `c-${n}`)}`.includes(q.trim()))
  return (
    <Space vertical gap={16}>
      <Search value={q} onChange={setQ} placeholder="标题" />
      <output>{hit.length} 张</output>
      {hit.length ? <ul className="wall wide">{hit.map((n) => <li key={n}><Postcard name={n} width={140} /><b>{artLabel(edition, `c-${n}`)}</b><code>{n}</code></li>)}</ul> : <Empty title="没有这一张" />}
    </Space>
  )
}
