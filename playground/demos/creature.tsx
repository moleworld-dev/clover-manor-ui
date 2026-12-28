import { useDeferredValue, useMemo, useState } from 'react'
import { Art, Button, Search, Select, Space, Switch, useToast } from 'clover-manor-ui'
import { Creature, creatureMoves, evolution, findCreatures, type CreatureKind, type Direction } from 'clover-manor-ui/creatures'
import 'clover-manor-ui/creatures.css'

const pad: readonly (readonly [dir: Direction | '', text: string])[] = [['leftup', '↖'], ['up', '↑'], ['rightup', '↗'], ['left', '←'], ['', ''], ['right', '→'], ['leftdown', '↙'], ['down', '↓'], ['rightdown', '↘']]
const words: Record<Direction, string> = { up: '上', down: '下', left: '左', right: '右', leftup: '左上', rightup: '右上', leftdown: '左下', rightdown: '右下' }

/** 站和走，八个方向 */
export function Walk() {
  const [dir, setDir] = useState<Direction>('leftdown')
  const [go, setGo] = useState(true)
  return (
    <div className="stand">
      <div className="floor">{[1350159, 1350127, 1643142, 1350001].map((id) => <Creature key={id} id={id} size={170} action={go ? 'run' : 'stand'} dir={dir} />)}</div>
      <Space justify="center" gap={24}>
        <div className="pad" role="group" aria-label="方向">{pad.map(([d, t]) => (d ? <Button key={d} size="sm" aria-label={words[d]} tone={d === dir ? 'primary' : 'cream'} onClick={() => setDir(d)}>{t}</Button> : <span key="mid" />))}</div>
        <Switch checked={go} onChange={setGo}>走路</Switch>
      </Space>
    </div>
  )
}

/** 进化 */
export function Evolve() {
  return <Space gap={10} align="end">{evolution(1720020).map((x, i) => <span key={x.id} style={{ display: 'grid', justifyItems: 'center', gap: 8 }}><Creature id={x.id} size={110 + i * 26} /><b>{x.name}</b></span>)}</Space>
}

/** 按名字找 */
export function Find() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const [kind, setKind] = useState<CreatureKind | 'all'>('all')
  const slow = useDeferredValue(q)
  const list = useMemo(() => findCreatures(slow, { kind: kind === 'all' ? undefined : kind }), [slow, kind])
  return (
    <div className="library">
      <Space gap={12}><Search value={q} onChange={setQ} placeholder="名字或编号" /><Select aria-label="种类" value={kind} onChange={setKind} options={[{ value: 'all', label: '全部' }, ...(['摩灵', '骑宠', '天使', '驯兽'] as const).map((k) => ({ value: k, label: k }))]} style={{ width: 150 }} /></Space>
      <output aria-live="polite">{list.length} 只</output>
      <ul className="wall">
        {list.map((x) => (
          <li key={`${x.id}${x.young}`}>
            <button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Creature id={${x.id}}${x.young ? ' young' : ''} />`).then(() => toast(`已复制 <Creature id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
              <Creature id={x.id} young={x.young} size={104} label="" hover={creatureMoves(x.id, x.young)} />
              <b>{x.name}</b>
              <small>{x.element && <Art part={`orb-${x.element}`} size={16} />}{x.stage ?? x.kind}{x.stars ? ` ${x.stars} 星` : ''}</small>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
