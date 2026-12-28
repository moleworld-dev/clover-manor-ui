import { useDeferredValue, useMemo, useState } from 'react'
import { Art, artLabel, editions, ManorKit, moodLabels, Npc, npcLabel, Search, Select, Title, useToast, type Edition, type NpcMood, type NpcName } from 'clover-manor-ui'
import manifest from '../manifest.json'
import { useEdition } from '../site'

interface Part { set: 'page' | Edition; name: string; w: number; h: number; states: number; source: string; how: string }
const sets = { page: '页游共用', boxy: '方正版', round: '圆润版', mobile: '手游版', hero: '勇士版' }
const kinds = { all: '全部类型', ui: '控件', i: '图标', e: '表情', x: '插画', n: '角色', h: '角色头像', s: '场景', t: '贴纸', c: '明信片', b: '封面', banner: '横幅', photo: '相框', medal: '勋章', a: '动画片段', num: '图字数字' }
type Kind = keyof typeof kinds
const kindOf = (n: string): Kind => (/^[iexsnhtcba]-/.test(n) ? n[0] as Kind : /^(digit|led)-/.test(n) ? 'num' : (/^(banner|photo|medal|num)-/.exec(n)?.[1] as Kind | undefined) ?? 'ui')
const title = (p: Part) => {
  const [kind, who, mood] = p.name.split('-')
  if (kindOf(p.name) !== 'n' && kindOf(p.name) !== 'h') return artLabel(p.set === 'page' ? 'boxy' : p.set, p.name)
  return npcLabel(p.set === 'mobile' ? 'mobile' : 'boxy', who as NpcName) + (kind === 'n' && mood ? ` ${moodLabels[mood as NpcMood]}` : '')
}
const usage = (n: string) => ({ ui: `<Art part="${n}" />`, i: `<Icon name="${n.slice(2)}" />`, e: `<Emote name="${n.slice(2)}" />`, x: `<Illus name="${n.slice(2)}" />`, n: `<Npc name="${n.slice(2).replace(/-(\w+)$/, '" mood="$1')}" />`, h: `<Art part="${n}" />`, s: `<Scene name="${n.slice(2)}" />`, t: `<Sticker name="${n.slice(2)}" />`, c: `<Postcard name="${n.slice(2)}" />`, b: `<Cover name="${n.slice(2)}" />`, banner: `<Banner name="${n.slice(7)}" />`, photo: `<PhotoFrame name="${n.slice(6).replace(/-front$/, '')}" />`, medal: `<Medal kind="${n.slice(6)}" />`, a: `<Clip name="${n.slice(2)}" />`, num: `<Digits font="${/^num-(.+)-\w+$/.exec(n)?.[1] ?? n.split('-')[0]}" value={${n.split('-').pop()}} />`, all: '' })[kindOf(n)]

export function Assets() {
  const toast = useToast()
  const [q, setQ] = useState('')
  const { edition } = useEdition()
  const [set, setSet] = useState<'all' | Part['set']>(edition)
  const [kind, setKind] = useState<Kind>('all')
  const slow = useDeferredValue(q.trim())
  const shown = useMemo(() => (manifest as Part[]).filter((p) => (set === 'all' || p.set === set) && (kind === 'all' || kindOf(p.name) === kind) && (!slow || `${p.name}${title(p)}${p.source}`.toLowerCase().includes(slow.toLowerCase()))), [slow, set, kind])
  return (
    <article className="page wide-page">
      <header className="head"><Title level={1} size="lg">素材库</Title><output aria-live="polite">{shown.length} 件</output></header>
      <div className="filters">
        <Search value={q} onChange={setQ} placeholder="名称或出处" />
        <Select aria-label="版本" value={set} onChange={setSet} options={[{ value: 'all', label: '全部版本' }, ...(Object.entries(sets) as [Part['set'], string][]).map(([value, label]) => ({ value, label }))]} />
        <Select aria-label="类型" value={kind} onChange={setKind} options={(Object.entries(kinds) as [Kind, string][]).map(([value, label]) => ({ value, label }))} />
      </div>
      <div className="bins">
        {([...editions.map((e) => e.id)] as Edition[]).map((e) => {
          const own = shown.filter((p) => p.set === e || (p.set === 'page' && e === 'boxy'))
          return own.length > 0 && (
            <ManorKit key={e} edition={e} className="bin">
              {own.map((p) => (
                <button key={p.set + p.name} type="button" className="asset" onClick={() => navigator.clipboard.writeText(usage(p.name)).then(() => toast(`已复制 ${usage(p.name)}`), () => toast({ body: '浏览器不让复制', mood: 'danger' }))}>
                  <span className="cell">{kindOf(p.name) === 'n' ? <Npc name={p.name.split('-')[1] as NpcName} mood={p.name.split('-')[2] as NpcMood} size={76} /> : <Art part={p.name} size={76} className="mk-frame" />}</span>
                  {title(p) && <b>{title(p)}</b>}
                  <code>{p.name}</code>
                  <small>{sets[p.set]} · {p.w}×{p.h}{p.states > 1 ? ` · ${p.states} 态` : ''}</small>
                  <small>{p.source}{p.how !== '原样' && ` · ${p.how}`}</small>
                </button>
              ))}
            </ManorKit>
          )
        })}
      </div>
    </article>
  )
}
