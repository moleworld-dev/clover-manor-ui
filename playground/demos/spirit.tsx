import { useState } from 'react'
import { Button, Card, Empty, Progress, Search, Space, Tag } from 'clover-manor-ui'
import { elementNames, findSpirits, Spirit, spirit, spiritActions, spirits, topElement, type SpiritAction, type SpiritRow } from 'clover-manor-ui/hero'

/** 战斗动作 */
export function Actions() {
  const [act, setAct] = useState<SpiritAction>('wait')
  const [n, setN] = useState(0)
  const play = (a: SpiritAction) => { setAct(a); setN(n + 1) }
  return (
    <div className="stand">
      <div className="floor"><Spirit id="2020" size={210} action={act} run={n} /><Spirit id="109" size={150} action={act} run={n} /></div>
      <Space gap={10} justify="center">{(Object.keys(spiritActions) as SpiritAction[]).map((a) => <Button key={a} size="sm" tone={a === act ? 'primary' : 'cream'} onClick={() => play(a)}>{spiritActions[a]}</Button>)}</Space>
    </div>
  )
}

/** 一只精灵 */
export function One() {
  const row = spirit('109') as SpiritRow
  return (
    <Card title={row[1]} extra={<Tag color="green">{row[2]}</Tag>}>
      <Space gap={22} align="start">
        <Spirit id={row[0]} size={150} action="wait" />
        <Space vertical gap={10} style={{ flex: 1, minWidth: 260 }}>
          {row[3].map((v, i) => (
            <Progress key={i} label={elementNames[i]} value={v} max={10} text={`${v} / 10`} color={(['orange', 'blue', 'pink', 'green'] as const)[i]} />
          ))}
          <p style={{ margin: 0 }}>{row[4]}</p>
        </Space>
      </Space>
    </Card>
  )
}

/** 全部精灵：鼠标移上去就动 */
export function All() {
  const [q, setQ] = useState('')
  const hit = findSpirits(q)
  return (
    <Space vertical gap={16}>
      <Search value={q} onChange={setQ} placeholder="名字、种族或图鉴说明" />
      <output>{hit.length} / {spirits().length} 只</output>
      {hit.length === 0 ? <Empty title="没找到" /> : (
        <ul className="wall wide">
          {hit.map((p) => (
            <li key={p[0]}>
              <Spirit id={p[0]} size={96} hover />
              <b>{p[1]}</b>
              <small>{p[2]}{topElement(p) && ` · ${topElement(p)}`}</small>
            </li>
          ))}
        </ul>
      )}
    </Space>
  )
}
