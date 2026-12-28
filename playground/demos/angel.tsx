import { useDeferredValue, useMemo, useState } from 'react'
import { Button, Progress, Search, Select, Space, Switch, useToast } from 'clover-manor-ui'
import { Angel, angelInfo, findAngels, type AngelInfo, type Direction } from 'clover-manor-ui/creatures'
import 'clover-manor-ui/creatures.css'

/** 从花苞养到大 */
export function Grow() {
  const kinds = [1353224, 1353279, 1353290, 1353300]
  const [seed, setSeed] = useState(kinds[0])
  const [age, setAge] = useState(0)
  const [asleep, setAsleep] = useState(false)
  const [into] = angelInfo(seed)?.grows ?? []
  const grown = age >= 100 && into
  return (
    <div className="stand">
      <div className="floor">{grown ? <Angel id={into.id} size={200} asleep={asleep} /> : <Angel id={seed} size={180} bud={age < 50} asleep={asleep} />}</div>
      <Progress label={grown ? angelInfo(into.id)?.name ?? '' : age < 50 ? '花苞' : '幼年'} value={age} />
      <Space gap={14} justify="center">
        <Select aria-label="种子" value={String(seed)} onChange={(v) => { setSeed(Number(v)); setAge(0) }} options={kinds.map((k) => ({ value: String(k), label: angelInfo(k)?.name ?? '' }))} style={{ width: 150 }} />
        <Button size="sm" onClick={() => setAge(age >= 100 ? 0 : age + 25)}>{age >= 100 ? '再种一颗' : '浇水'}</Button>
        <Switch checked={asleep} onChange={setAsleep} disabled={age < 50}>打盹</Switch>
      </Space>
    </div>
  )
}

const pad: readonly (readonly [dir: Direction | '', text: string])[] = [['leftup', '↖'], ['up', '↑'], ['rightup', '↗'], ['left', '←'], ['', ''], ['right', '→'], ['leftdown', '↙'], ['down', '↓'], ['rightdown', '↘']]
const words: Record<Direction, string> = { up: '上', down: '下', left: '左', right: '右', leftup: '左上', rightup: '右上', leftdown: '左下', rightdown: '右下' }

/** 八个方向走 */
export function Walk() {
  const [dir, setDir] = useState<Direction>('leftdown')
  const [walk, setWalk] = useState(true)
  return (
    <div className="stand">
      <div className="floor">{[1354189, 1354181, 1354075, 1354217].map((id) => <Angel key={id} id={id} size={130} walk={walk} dir={dir} />)}</div>
      <Space justify="center" gap={24}>
        <div className="pad" role="group" aria-label="方向">{pad.map(([d, t]) => (d ? <Button key={d} size="sm" aria-label={words[d]} tone={d === dir ? 'primary' : 'cream'} onClick={() => setDir(d)}>{t}</Button> : <span key="mid" />))}</div>
        <Switch checked={walk} onChange={setWalk}>走路</Switch>
      </Space>
    </div>
  )
}

/** 按名字找，指到谁谁就动 */
export function Find() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const [kind, setKind] = useState('all')
  const slow = useDeferredValue(q)
  const list = useMemo(() => findAngels(slow, { seed: kind === 'all' ? undefined : kind === 'seed' }), [slow, kind])
  const note = (x: AngelInfo) => (x.seed ? x.grows.map((g) => `${g.chance}% ${angelInfo(g.id)?.name}`).join('，') : x.walks ? '会走' : x.moves ? '会动' : '一张图')
  return (
    <div className="library">
      <Space gap={12}><Search value={q} onChange={setQ} placeholder="名字或编号" /><Select aria-label="种类" value={kind} onChange={setKind} options={[{ value: 'all', label: '全部' }, { value: 'seed', label: '种子' }, { value: 'grown', label: '长大的' }]} style={{ width: 150 }} /></Space>
      <output aria-live="polite">{list.length} 只</output>
      <ul className="wall wide">
        {list.map((x) => (
          <li key={x.id}>
            <button type="button" className="pick" onClick={() => navigator.clipboard.writeText(`<Angel id={${x.id}} />`).then(() => toast(`已复制 <Angel id={${x.id}} />`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
              <span style={{ display: 'flex', alignItems: 'end' }}>{x.seed && <Angel id={x.id} bud size={56} label="" hover />}<Angel id={x.id} size={x.seed ? 72 : 100} label="" hover /></span>
              <b>{x.name}</b>
              <small>{note(x)}</small>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
