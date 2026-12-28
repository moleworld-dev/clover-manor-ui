import { useState } from 'react'
import { Button, Space } from 'clover-manor-ui'
import { Lamu, lamuActions, lamuFood, lamuLevels, type LamuAction, type LamuLevel } from 'clover-manor-ui/actors'
import { Item } from 'clover-manor-ui/items'
import 'clover-manor-ui/actors.css'
import 'clover-manor-ui/items.css'

const colors = ['#ffffff', '#ffe05c', '#ffb3d1', '#ff8a5c', '#a8e05c', '#7cd6ff', '#c9a0ff', '#ff5c5c']

/** 喂它、逗它 */
export function Feed() {
  const [level, setLevel] = useState<LamuLevel>('super')
  const [color, setColor] = useState(colors[1])
  const [act, setAct] = useState<LamuAction>('stand')
  const [item, setItem] = useState<number>()
  const [n, setN] = useState(0)
  return (
    <div className="stand">
      <div className="floor"><Lamu level={level} color={color} action={act} item={item} run={n} scale={3} onActionEnd={() => setItem(undefined)} /></div>
      <Space justify="center" gap={16}>
        <Space gap={8}>{([1, 2, 3, 4, 'super'] as LamuLevel[]).map((l) => <Button key={l} size="sm" tone={l === level ? 'primary' : 'cream'} onClick={() => { setLevel(l); setItem(undefined) }}>{lamuLevels[l]}</Button>)}</Space>
        <Space gap={8}>{(Object.keys(lamuActions) as LamuAction[]).map((a) => <Button key={a} size="sm" tone={a === act && !item ? 'secondary' : 'cream'} disabled={level === 1 && !['stand', 'walk'].includes(a)} onClick={() => { setAct(a); setItem(undefined) }}>{lamuActions[a]}</Button>)}</Space>
      </Space>
      <div className="dyes" role="group" aria-label="身体颜色">{colors.map((c) => <button key={c} type="button" aria-label={c} aria-pressed={c === color} style={{ background: c }} onClick={() => setColor(c)} />)}</div>
      <ul className="hangers">{lamuFood(level).map((f) => (
        <li key={f.id}><button type="button" title={f.name} aria-label={f.name} aria-pressed={f.id === item} onClick={() => { setItem(f.id); setN(n + 1) }}><Item id={f.id} size={46} label="" /></button></li>
      ))}</ul>
    </div>
  )
}
