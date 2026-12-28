import {
  forwardRef, useEffect, useId, useRef, useState,
  type ButtonHTMLAttributes, type CSSProperties, type HTMLAttributes, type KeyboardEvent, type ReactElement, type ReactNode,
} from 'react'
import { Art, artLabel, clamp, cx, Emote, Npc, npcIn, npcLabel, partList, renderIcon, Skin, stepIndex, useEvent, useIso, useKit, useReducedMotion, useValue, type IconLike, type Edition } from './core'
import { Avatar, Popover, type AvatarProps } from './display'
import { IconButton, Title } from './general'
import { Clip } from './motion'
import { Pagination } from './nav'
import { type EmoteName, type MedalKind, type NameCardTheme, type NpcMood, type NpcName } from './parts'

// ---------- 物品格与背包 ----------

/** 品质：0 普通，1 良品，2 稀有，3 史诗，4 传说。 */
export type Quality = 0 | 1 | 2 | 3 | 4
const qualityText = ['普通', '良品', '稀有', '史诗', '传说']

export interface ItemSlotProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> {
  /** 物品名；空格子不用给 */
  name?: string
  /** 物品图片地址 */
  image?: string
  /** 没有图片时用图标 */
  icon?: IconLike
  /** 数量 */
  count?: number
  /** 品质 0–4 @default 0 */
  quality?: Quality
  /** 选中 */
  selected?: boolean
  /** 未解锁 */
  locked?: boolean
  /** 新获得 */
  isNew?: boolean
  /** 像素尺寸 @default 72 */
  size?: number
}
/** 物品格。 */
export const ItemSlot = forwardRef<HTMLButtonElement, ItemSlotProps>(function ItemSlot({ name, image, icon, count, quality = 0, selected, locked = false, isNew = false, size = 72, className, style, onClick, ...rest }, ref) {
  const { edition } = useKit()
  const label = locked ? '未解锁' : name ? [name, count !== undefined && `${count} 个`, quality > 0 && qualityText[quality], isNew && '新获得'].filter(Boolean).join('，') : '空格子'
  const inner = (
    <>
      <Skin part={quality ? `slot-q${quality}` : 'slot'} />
      <span className="mk-slot-i">{locked ? (edition === 'mobile' ? <Art part="i-lock" size={size * 0.42} /> : <Art part="i-key" size={size * 0.5} />) : image ? <img src={image} alt="" /> : renderIcon(icon, size * 0.62)}</span>
      {count !== undefined && count > 1 && !locked && <b>{count > 9999 ? '9999+' : count}</b>}
      {isNew && <Art part="badge-new" size={30} className="mk-new" />}
      {selected && <Skin part="slot-on" className="mk-slot-on" />}
    </>
  )
  const shared = { className: cx('mk-slot mk-on', `k-${edition}`, className), style: { '--s': `${size}px`, ...style } as CSSProperties, 'data-locked': locked || undefined, 'data-empty': !name || undefined }
  if (!onClick) return <span role="img" aria-label={label} {...shared}>{inner}</span>
  return <button ref={ref} type="button" aria-label={label} aria-pressed={selected} disabled={locked} onClick={onClick} {...shared} {...rest}>{inner}</button>
})

export interface BackpackItem {
  /** 唯一标识 */
  key: string
  /** 物品名 */
  name: string
  /** 图片地址 */
  image?: string
  /** 图标 */
  icon?: IconLike
  /** 数量 */
  count?: number
  /** 品质 0–4 */
  quality?: Quality
  /** 新获得 */
  isNew?: boolean
}
export interface BackpackProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 物品 */
  items: readonly BackpackItem[]
  /** 选中的物品（受控） */
  value?: string
  /** 初始选中 */
  defaultValue?: string
  /** 选中时触发 */
  onChange?: (key: string) => void
  /** 每行几格 @default 5 */
  columns?: number
  /** 每页几行 @default 3 */
  rows?: number
  /** 格子像素尺寸 @default 72 */
  size?: number
  /** 名称，读屏软件会念 @default '背包' */
  label?: string
}
/** 背包：方向键在格子间移动，放不下自动分页。 */
export function Backpack({ items, value, defaultValue = '', onChange, columns = 5, rows = 3, size = 72, label = '背包', className, style, ...rest }: BackpackProps) {
  const per = columns * rows
  const pages = Math.max(1, Math.ceil(items.length / per))
  const [v, set] = useValue(value, defaultValue, onChange)
  const [page, setPage] = useState(() => Math.max(0, Math.floor(items.findIndex((x) => x.key === (value ?? defaultValue)) / per)) + 1)
  const grid = useRef<HTMLDivElement>(null)
  const shown = items.slice((Math.min(page, pages) - 1) * per, Math.min(page, pages) * per)
  const at = Math.max(0, shown.findIndex((x) => x.key === v))
  const onKey = (e: KeyboardEvent) => {
    const cells = [...(grid.current?.querySelectorAll<HTMLElement>('button') ?? [])]
    const i = cells.indexOf(document.activeElement as HTMLElement)
    const j = e.key === 'ArrowUp' ? i - columns : e.key === 'ArrowDown' ? i + columns : stepIndex(e, i, cells.length, 'x')
    if (j === undefined || i < 0) return
    e.preventDefault()
    cells[j]?.focus()
  }
  return (
    <div className={cx('mk-bag', className)} style={{ '--cols': columns, '--s': `${size}px`, ...style } as CSSProperties} {...rest}>
      <div ref={grid} role="group" aria-label={label} onKeyDown={onKey}>
        {Array.from({ length: per }, (_, i) => {
          const x = shown[i]
          return x ? <ItemSlot key={x.key} {...{ name: x.name, image: x.image, icon: x.icon, count: x.count, quality: x.quality, isNew: x.isNew }} size={size} selected={x.key === v} tabIndex={i === at ? 0 : -1} onClick={() => set(x.key)} />
            : <ItemSlot key={`empty${i}`} size={size} />
        })}
      </div>
      {pages > 1 && <Pagination simple pages={pages} page={Math.min(page, pages)} onChange={setPage} />}
    </div>
  )
}

// ---------- 货币、等级、勋章、信号 ----------

export interface CoinProps extends HTMLAttributes<HTMLSpanElement> {
  /** 数额 */
  value: number
  /** 种类：摩尔豆、金豆、铜钱（页游）、银豆（手游） @default 'bean' */
  kind?: 'bean' | 'gold' | 'copper' | 'silver'
  /** 点加号时触发；给了才显示加号 */
  onAdd?: () => void
}
const coinText = { bean: '摩尔豆', gold: '金豆', copper: '铜钱', silver: '银豆' }
/** 货币。 */
export function Coin({ value, kind = 'bean', onAdd, className, ...rest }: CoinProps) {
  const { has } = useKit()
  const k = has(`coin-${kind}`) ? kind : 'bean'
  return (
    <span className={cx('mk-coin mk-on', className)} {...rest}>
      <Skin part="coin-bar" />
      <Art part={`coin-${k}`} size={30} label={coinText[kind]} />
      <b>{value.toLocaleString('zh-CN')}</b>
      {onAdd && <button type="button" aria-label={`获取${coinText[kind]}`} onClick={onAdd}><svg viewBox="0 0 14 14" width="14" height="14" aria-hidden="true"><path d="M7 2v10M2 7h10" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" /></svg></button>}
    </span>
  )
}

export interface LevelProps extends HTMLAttributes<HTMLSpanElement> {
  /** 等级：页游 1–7，手游 1–4，勇士 1–10，超出按最高级显示 */
  level: number
  /** 称号 */
  name?: string
  /** 像素尺寸 @default 48 */
  size?: number
}
/** 等级徽章。等级升上去时，页游和勇士会播原版的升级特效。 */
export function Level({ level, name, size = 48, className, ...rest }: LevelProps) {
  const { edition } = useKit()
  const top = { boxy: 7, round: 7, mobile: 4, hero: 10 }[edition]
  const n = clamp(Math.round(level), 1, top)
  const last = useRef(n)
  const [up, setUp] = useState(0)
  useEffect(() => { if (n > last.current) setUp((x) => x + 1); last.current = n }, [n])
  return (
    <span className={cx('mk-level', className)} {...rest}>
      <span className="mk-level-i"><Art part={`level-${n}`} size={size} label={`${n} 级`} />{up > 0 && <Clip name="level-up" size={size * 3.2} run={up} onEnd={() => setUp(0)} />}</span>
      {name && <b>{name}</b>}
    </span>
  )
}

/** 勋章种类。各版有的不同，可以用 medals(edition) 列出。 */
export const medals = (edition: Parameters<typeof partList>[0]) => partList(edition, 'medal-').map((n) => n.slice(6)) as MedalKind[]
export interface MedalProps extends HTMLAttributes<HTMLSpanElement> {
  /** 种类 */
  kind: MedalKind
  /** 名称 @default 官方名称 */
  name?: string
  /** 已获得；没获得时变灰 @default true */
  owned?: boolean
  /** 像素尺寸 @default 84 */
  size?: number
}
/** 勋章、奖杯和证书。 */
export function Medal({ kind, name, owned = true, size = 84, className, ...rest }: MedalProps) {
  const { edition } = useKit()
  return <span className={cx('mk-medal', className)} data-off={!owned || undefined} {...rest}><Art part={`medal-${kind}`} size={size} /><b>{name ?? artLabel(edition, `medal-${kind}`)}</b>{!owned && <span className="mk-sr">未获得</span>}</span>
}

export interface GradeProps extends HTMLAttributes<HTMLSpanElement> {
  /** 评级 */
  value: 'S' | 'A' | 'B' | 'C'
  /** 像素尺寸 @default 64 */
  size?: number
}
/** 评级。 */
export function Grade({ value, size = 64, className, style, ...rest }: GradeProps) {
  const { has } = useKit()
  const own = `grade-${value.toLowerCase()}`
  if (has(own)) return <Art part={own} size={size} label={`评级 ${value}`} className={className} style={style} {...rest} />
  if (!has('medal-shield')) return <b aria-label={`评级 ${value}`} className={className} style={{ font: `800 ${size * 0.6}px/1.2 var(--mk-display)`, ...style }} {...rest}>{value}</b>
  return <span role="img" aria-label={`评级 ${value}`} className={cx('mk-grade', className)} data-v={value} style={{ '--s': `${size}px`, ...style } as CSSProperties} {...rest}><Art part="medal-shield" size={size} /><b aria-hidden="true">{value}</b></span>
}

export interface NameCardProps extends HTMLAttributes<HTMLElement> {
  /** 名字 */
  name: string
  /** 主题。页游是个人资料里的背景，手游是「摩尔身份证」的配色 @default 每版的第一款 */
  theme?: NameCardTheme
  /** 头像用哪个角色 */
  npc?: NpcName
  /** 头像图片地址 */
  src?: string
  /** 名字下面的几行资料 */
  lines?: readonly ReactNode[]
  /** 抬头，手游版印在顶上 @default '摩尔身份证' */
  heading?: string
}
/** 某版有哪些名片主题。 */
export const nameCardThemes = (edition: Edition) => partList(edition, 'idcard-').filter((n) => !n.endsWith('-top')).map((n) => n.slice(7)) as NameCardTheme[]
/** 名片。 */
export function NameCard({ name, theme, npc, src, lines, heading = '摩尔身份证', className, children, ...rest }: NameCardProps) {
  const { edition, has, cls } = useKit()
  const look = theme && has(`idcard-${theme}`) ? theme : nameCardThemes(edition)[0]
  const mobile = edition === 'mobile'
  return (
    <article aria-label={name} className={cx('mk-idcard mk-on', `k-${edition}`, mobile && cls(`idcard-${look}`), className)} {...rest}>
      <Skin part={mobile ? `idcard-${look}` : 'card'} />
      {mobile && <header><Skin part={`idcard-${look}-top`} /><span>{heading}</span></header>}
      <div className="mk-idcard-b">
        {mobile ? <Avatar npc={npc} src={src} name="" size={92} frame="lamu" /> : <div className="mk-idcard-pic"><Art part={`idcard-${look}`} />{src ? <img src={src} alt="" /> : npc && <Npc name={npc} size={124} />}</div>}
        <div><strong>{name}</strong>{lines?.map((x, i) => <p key={i}>{x}</p>)}{children}</div>
      </div>
    </article>
  )
}

export interface SignalProps extends HTMLAttributes<HTMLSpanElement> {
  /** 强度 0–100 */
  value: number
  /** 像素宽 @default 44 */
  size?: number
}
/** 信号强度。 */
export function Signal({ value, size = 44, className, style, ...rest }: SignalProps) {
  const { edition } = useKit()
  const last = edition === 'mobile' ? 3 : 6
  const f = clamp(Math.round((value / 100) * last), 0, last)
  return <Art part="signal" size={size} label={`信号 ${value <= 0 ? '断开' : value < 40 ? '弱' : value < 75 ? '一般' : '强'}`} className={cx('mk-frame', className)} style={{ '--f': f / last, ...style } as CSSProperties} {...rest} />
}

// ---------- 聊天与对话 ----------

export interface BubbleProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 说的话 */
  children: ReactNode
  /** 名字 */
  name?: string
  /** 在哪一侧：别人在左，自己在右 @default 'left' */
  side?: 'left' | 'right'
  /** 头像设置 */
  avatar?: AvatarProps
  /** 时间 */
  time?: ReactNode
  /** 气泡皮肤。页游有 think、shout；手游有 mole pig clover coral fox cowboy penguin steel gold magic think */
  skin?: string
}
/** 聊天气泡。 */
export function Bubble({ children, name, side = 'left', avatar, time, skin, className, ...rest }: BubbleProps) {
  const { edition, has } = useKit()
  const own = skin && has(`bubble-${skin}`) ? skin : undefined
  return (
    <div className={cx('mk-talk', `k-${edition}`, className)} data-side={side} {...rest}>
      {avatar && <Avatar size={48} name={name} {...avatar} />}
      <div>
        {(name || time) && <small>{name && <b>{name}</b>}{time && <time>{time}</time>}</small>}
        <div className="mk-say mk-on" data-skin={own}><Skin part={own ? `bubble-${own}` : 'bubble'} />{!own && edition !== 'mobile' && <svg className="mk-tail" viewBox="0 0 12 16" width="12" height="16" aria-hidden="true"><path d="M12 1 1 8l11 7" /></svg>}{children}</div>
      </div>
    </div>
  )
}

/** 一句台词：可以带表情，也可以换个人说。 */
export type Line = string | {
  text: string
  mood?: NpcMood
  /** 这一句换谁说；手游里他站在另一边 */
  npc?: NpcName
  /** 语气。手游四种底：说话、自言自语、惊呼、旁白，别的版本都用同一种 @default 'say' */
  look?: 'say' | 'think' | 'shout' | 'aside'
}
export interface Choice {
  /** 唯一标识，选择时交给 onChoose */
  key: string
  /** 选项上的字 */
  label: string
  /** 点了会怎样，决定图标和底色：闲聊、接任务、交任务、剧情、商店、礼物、玩、战斗 @default 'talk' */
  kind?: 'talk' | 'task' | 'done' | 'plot' | 'shop' | 'gift' | 'play' | 'fight'
}
export interface DialogueProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 说话的角色 */
  npc: NpcName
  /** 名牌上的名字 @default 角色的名字 */
  name?: string
  /** 台词，一句一段，可以给每句配表情 */
  lines: readonly Line[]
  /** 说完后给出的选择 */
  options?: readonly Choice[]
  /** 选择时触发 */
  onChoose?: (key: string) => void
  /** 全部说完时触发 */
  onEnd?: () => void
  /** 给了就有关闭键 */
  onClose?: () => void
  /** 每个字的毫秒数，0 是整句直接出来 @default 手游 50，页游和勇士 0 */
  speed?: number
  /** 立绘像素尺寸，窄的地方会自己缩小 @default 每版原来的比例 */
  size?: number
}
/** 角色对话。三个游戏各用各的面板：页游带尖角的长框，手游的泡泡，勇士的木板；点一下续说，说完给选项。 */
export function Dialogue({ npc, name: given, lines, options, onChoose, onEnd, onClose, speed, size, className, style, ...rest }: DialogueProps) {
  const { edition, has, motion } = useKit()
  const calm = useReducedMotion()
  const pace = calm ? 0 : speed ?? (edition === 'mobile' ? 50 : 0)
  const [at, setAt] = useState(0)
  const [n, setN] = useState(0)
  const [away, setAway] = useState(false) // 手游换句：旧泡泡先缩回去，新的再弹出来
  const end = useEvent(onEnd)
  const said = lines.map((x) => (typeof x === 'string' ? { text: x } : x)) as Exclude<Line, string>[]
  const now = said[at] ?? { text: '' }
  const chars = [...now.text]
  const typing = pace > 0 && n < chars.length
  const last = at >= lines.length - 1
  const done = last && !typing && !away
  useEffect(() => {
    if (!typing || away) return
    const t = setTimeout(() => setN(n + 1), /[，。！？、；：…]/.test(chars[n - 1] ?? '') ? pace * 4 : pace)
    return () => clearTimeout(t)
  })
  useEffect(() => {
    if (!away) return
    const t = setTimeout(() => { setAway(false); setAt((i) => i + 1); setN(0) }, 200)
    return () => clearTimeout(t)
  }, [away])
  useEffect(() => { if (done) end() }, [done, end])
  const next = () => {
    if (away) return
    if (typing) setN(chars.length)
    else if (!last) { if (edition === 'mobile' && motion && !calm) setAway(true); else { setAt(at + 1); setN(0) } }
  }
  const who = now.npc ?? npc
  const guest = edition === 'mobile' ? said.slice(0, at + 1).reverse().find((x) => x.npc && x.npc !== npc)?.npc : undefined // 另一边站着的人，没轮到说话时变暗
  const face = (x: NpcName) => said.slice(0, at + 1).reverse().find((l) => (l.npc ?? npc) === x)?.mood
  const px = size ?? (edition === 'hero' ? 290 : edition === 'mobile' ? 270 : 250)
  const look = now.look && now.look !== 'say' && has(`dlg-${now.look}`) ? now.look : undefined
  const title = (who === npc ? given : undefined) ?? npcLabel(edition, who)
  const words = <p><span className="mk-sr" aria-live="polite">{now.text}</span><span aria-hidden="true">{pace ? <>{chars.slice(0, n).join('')}<span className="mk-ghost">{chars.slice(n).join('')}</span></> : now.text}</span></p>
  const picks = done && options && (
    <div className="mk-dlg-o" role="group" aria-label="选择">
      {options.map((o) => {
        const kind = o.kind ?? 'talk'
        return (
          <button key={o.key} type="button" className="mk-dlg-c mk-press mk-on" onClick={() => onChoose?.(o.key)}>
            {has('opt') && <Skin part={has(`opt-${kind}`) ? `opt-${kind}` : 'opt'} />}
            {has(`say-${kind}`) && <Art part={`say-${kind}`} size={edition === 'mobile' ? 22 : 20} />}
            <span data-kind={kind}>{o.label}</span>
          </button>
        )
      })}
    </div>
  )
  const inside = !has('opt') // 页游的选项写在框里面
  const portrait = (x: NpcName, side?: 'right') => <span className="mk-dlg-w" data-side={side} data-dim={(guest && x !== who) || look === 'aside' ? true : undefined}><Npc name={x} mood={face(x)} size={px} talking={typing && x === who} /></span>
  return (
    <div className={cx('mk-dlg', `k-${edition}`, className)} style={{ '--who': `${px}px`, '--picks': options?.length ?? 0, ...style } as CSSProperties} data-npc={npcIn(edition, who)} data-guest={guest ? true : undefined} {...rest}>
      <div className="mk-dlg-m">
        {portrait(edition === 'mobile' ? npc : who)}
        <div key={edition === 'mobile' ? at : 0} className="mk-dlg-b mk-on" data-look={look} data-away={away || undefined}>
          <Skin part={look ? `dlg-${look}` : 'dlg'} />
          {has('dlg-paper') ? <div className="mk-dlg-p mk-on"><Skin part="dlg-paper" />{words}</div> : words}
          {inside && picks}
          {!done && <button type="button" className="mk-dlg-k mk-press" data-to="next" onClick={next} aria-label={typing ? '跳到句尾' : '下一句'}><Art part={has('dlg-key') ? 'dlg-key' : 'dlg-next'} /></button>}
          {has('dlg-key') && at > 0 && <button type="button" className="mk-dlg-k mk-press" data-to="back" onClick={() => setAt(at - 1)} aria-label="上一句"><Art part="dlg-key" /></button>}
          {onClose && <button type="button" className="mk-dlg-x mk-press" onClick={onClose} aria-label="关闭"><Art part={has('dlg-close') ? 'dlg-close' : 'close'} size={edition === 'mobile' ? 34 : 30} /></button>}
          {look !== 'aside' && <b className="mk-dlg-n mk-on" data-side={guest && who === guest ? 'right' : undefined}>{has('dlg-foot') && <Art part="dlg-foot" />}<Skin part="dlg-name" /><span data-t={title}>{title}</span></b>}
        </div>
        {guest && portrait(guest, 'right')}
        {!inside && picks}
      </div>
    </div>
  )
}

export interface EmotePickerProps {
  /** 选中时触发 */
  onPick: (name: EmoteName) => void
  /** 触发元素 @default 笑脸按钮 */
  children?: ReactElement<Record<string, unknown>>
  /** 每行几个 @default 6 */
  columns?: number
}
/** 表情面板。 */
export function EmotePicker({ onPick, children, columns = 6 }: EmotePickerProps) {
  const { edition } = useKit()
  const names = partList(edition, 'e-').map((n) => n.slice(2)) as EmoteName[]
  const [over, setOver] = useState<EmoteName>() // 平时不动，指到哪个哪个动
  return (
    <Popover label="表情" side="top" align="start" content={(close) => (
      <div className="mk-emotes" style={{ '--cols': columns } as CSSProperties} onKeyDown={(e) => {
        const all = [...e.currentTarget.querySelectorAll('button')]
        const i = all.indexOf(document.activeElement as HTMLButtonElement)
        const j = e.key === 'ArrowUp' ? i - columns : e.key === 'ArrowDown' ? i + columns : stepIndex(e, i, all.length, 'x')
        if (j !== undefined) { e.preventDefault(); all[j]?.focus() }
      }}>
        {names.map((n, i) => <button key={n} type="button" tabIndex={i ? -1 : 0} aria-label={artLabel(edition, `e-${n}`)} onPointerEnter={() => setOver(n)} onFocus={() => setOver(n)} onClick={() => { onPick(n); close() }}><Emote name={n} size={36} label="" live={over === n} /></button>)}
      </div>
    )}>{children ?? <IconButton label="表情" icon={<Emote name="smile" size={30} label="" />} />}</Popover>
  )
}

// ---------- 印章与板子 ----------

export interface StampProps extends HTMLAttributes<HTMLDivElement> {
  /** 哪种：已完成、已售罄、已领取、已拥有；勇士另有已习得、等级不足、职业不符、无法习得四种斜签。这一版没有原件的盖文字章 @default 'done' */
  kind?: 'done' | 'sold' | 'claimed' | 'owned' | 'learned' | 'low-level' | 'wrong-job' | 'cannot'
  /** 盖上没有 @default true */
  show?: boolean
  /** 像素尺寸 @default 110 */
  size?: number
}
const stamps = { done: '已完成', sold: '已售罄', claimed: '已领取', owned: '已拥有', learned: '已习得', 'low-level': '等级不足', 'wrong-job': '职业不符', cannot: '无法习得' }
/** 印章：盖在子元素上。 */
export function Stamp({ kind = 'done', show = true, size = 110, className, children, ...rest }: StampProps) {
  const { edition, has } = useKit()
  const part = kind === 'done' ? 'stamp' : `stamp-${kind}`
  const text = kind === 'owned' && edition === 'hero' ? '已获得' : stamps[kind]
  return (
    <div className={cx('mk-stamped', className)} {...rest}>
      {children}
      {show && (has(part) ? <Art part={part} size={size} label={text} className="mk-stamp" /> : <span className="mk-stamp mk-stamp-t" style={{ fontSize: size / 4.6 }}>{text}</span>)}
    </div>
  )
}

export interface BoardProps extends HTMLAttributes<HTMLDivElement> {
  /** 材质。四版都有木 wood、黑板 black、便笺 paper、羊皮卷 scroll、金框 gold；页游和手游有云朵 cloud；留言板 note；手游有订单 order；勇士另有石碑 stone、带花的石碑 tablet、绿檐石框 kingdom、路牌 signpost、红边旗 flag、盾形旗 shield、公告栏 news。这一版没有的换成便笺 @default 'wood' */
  kind?: BoardKind
}
export type BoardKind = 'wood' | 'black' | 'paper' | 'scroll' | 'gold' | 'cloud' | 'note' | 'order' | 'stone' | 'tablet' | 'kingdom' | 'signpost' | 'flag' | 'shield' | 'news'
/** 某一版有哪些材质。 */
export const boardKinds = (edition: Edition) => partList(edition, 'board-').map((n) => n.slice(6)).filter((n) => n !== 'rank') as BoardKind[]
/** 板子：放一大块内容的装饰底板。 */
export function Board({ kind = 'wood', className, children, ...rest }: BoardProps) {
  const { edition, has } = useKit()
  const own = has(`board-${kind}`) ? kind : 'paper'
  return <div className={cx('mk-board mk-on', `k-${edition}`, className)} data-kind={own} {...rest}><Skin part={`board-${own}`} />{children}</div>
}

// ---------- 排行与签到 ----------

export interface RankItem {
  /** 唯一标识 */
  key: string
  /** 名字 */
  name: string
  /** 分数 */
  score: ReactNode
  /** 头像设置 */
  avatar?: AvatarProps
  /** 是不是自己 */
  me?: boolean
}
export interface RankListProps extends HTMLAttributes<HTMLOListElement> {
  /** 数据，按名次排好 */
  items: readonly RankItem[]
  /** 从第几名开始 @default 1 */
  start?: number
  /** 榜名；勇士版给了就画出整块榜单的板子 */
  title?: string
}
/** 排行榜。 */
export function RankList({ items, start = 1, title, className, ...rest }: RankListProps) {
  const { edition, has } = useKit()
  const id = useId()
  const board = title && has('board-rank')
  const list = (
    <ol className={cx('mk-ranks', `k-${edition}`, !title && className)} start={start} aria-labelledby={title ? id : undefined} {...(title ? {} : rest)}>
      {items.map((x, i) => {
        const n = start + i
        return (
          <li key={x.key} className="mk-row mk-on" data-me={x.me || undefined} aria-current={x.me || undefined}>
            <Skin part={n <= 3 && has(`rank-row-${n}`) ? `rank-row-${n}` : 'row'} />
            <span className="mk-rank-n">{n <= 3 && <Art part={`rank-${n}`} size={42} label={`第 ${n} 名`} />}{(n > 3 || edition === 'boxy' || edition === 'round') && <b aria-hidden={n <= 3 || undefined}>{n}</b>}</span>
            <Avatar size={42} {...x.avatar} />
            <span className="mk-row-t"><b>{x.name}</b></span>
            <span className="mk-row-x">{x.score}</span>
          </li>
        )
      })}
    </ol>
  )
  if (!title) return list
  return <section className={cx('mk-rankbox', board && 'mk-on', `k-${edition}`, className)} data-board={board ? '' : undefined} {...(rest as HTMLAttributes<HTMLElement>)}>{board ? <><Skin part="board-rank" /><h3 id={id} className="mk-rank-t">{title}</h3></> : <Title size="sm" id={id}>{title}</Title>}{list}</section>
}

export interface SignDay {
  /** 奖励名 */
  name: string
  /** 奖励图片地址 */
  image?: string
  /** 奖励图标 */
  icon?: IconLike
  /** 数量 */
  count?: number
}
export interface SignInProps extends Omit<HTMLAttributes<HTMLOListElement>, 'onChange'> {
  /** 每天的奖励 */
  days: readonly SignDay[]
  /** 已经签了几天 */
  signed: number
  /** 今天能不能签 @default true */
  ready?: boolean
  /** 签到时触发 */
  onSign?: () => void
}
/** 签到：点今天的卡片领取。 */
export function SignIn({ days, signed, ready = true, onSign, className, ...rest }: SignInProps) {
  const { edition, has } = useKit()
  if (has('sign-box')) return ( // 勇士：格子上斜挂红飘带，格子之间是箭头，下面是签到键
    <ol className={cx('mk-signin mk-signin-h', className)} {...rest}>
      {days.map((d, i) => (
        <li key={i} data-done={i < signed || undefined} data-now={(i === signed && ready) || undefined}>
          {i > 0 && <Art part="sign-arrow" className="mk-sign-n" />}
          <span className="mk-sign-b"><Art part="sign-box" /><span className="mk-slot-i">{d.image ? <img src={d.image} alt="" /> : renderIcon(d.icon, 52)}</span>{d.count !== undefined && <em>×{d.count}</em>}<Art part="sign-ribbon" className="mk-sign-r" /><b>{i + 1} 天</b></span>
          <small>{d.name}</small>
          {i < signed ? <Art part="sign-done" label="已领奖" className="mk-sign-k" /> : <button type="button" className="mk-press mk-sign-k" disabled={i > signed || !ready || !onSign} onClick={onSign}><Art part="sign-go" /><span className="mk-sr">第 {i + 1} 天签到领奖</span></button>}
        </li>
      ))}
    </ol>
  )
  return (
    <ol className={cx('mk-signin', `k-${edition}`, className)} {...rest}>
      {days.map((d, i) => {
        const done = i < signed
        const now = i === signed && ready
        const body = (
          <>
            <Skin part={now ? 'day-now' : 'day-cell'} />
            <b>第 {i + 1} 天</b>
            <span className="mk-slot-i">{d.image ? <img src={d.image} alt="" /> : renderIcon(d.icon, 44)}</span>
            <small>{d.name}{d.count !== undefined && ` ×${d.count}`}</small>
            {done && <Art part="stamp" size={74} label="已领取" className="mk-stamp" />}
          </>
        )
        return <li key={i} data-done={done || undefined}>{now && onSign ? <button type="button" className="mk-sign mk-on" onClick={onSign}>{body}<span className="mk-sr">，点击领取</span></button> : <div className="mk-sign mk-on">{body}</div>}</li>
      })}
    </ol>
  )
}

// ---------- 倒计时 ----------

export interface CountdownProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'children'> {
  /** 结束时间：时间戳毫秒，或日期 */
  to: number | Date
  /** 归零时触发 */
  onEnd?: () => void
  /** 显示天数 @default 超过一天时显示 */
  days?: boolean
}
/** 倒计时。 */
export function Countdown({ to, onEnd, days, className, ...rest }: CountdownProps) {
  const { edition, has } = useKit()
  const aim = Number(to)
  const [left, setLeft] = useState(() => Math.max(0, Math.ceil((aim - Date.now()) / 1000)))
  const end = useEvent(onEnd)
  const id = useId()
  useIso(() => {
    const tick = () => { const s = Math.max(0, Math.ceil((aim - Date.now()) / 1000)); setLeft(s); return s }
    if (!tick()) return
    const t = setInterval(() => { if (!tick()) { clearInterval(t); end() } }, 250)
    return () => clearInterval(t)
  }, [aim, end])
  const d = Math.floor(left / 86400)
  const two = (n: number) => String(n).padStart(2, '0')
  const showDays = days ?? d > 0
  const h = showDays ? Math.floor((left % 86400) / 3600) : Math.floor(left / 3600)
  return (
    <span role="timer" aria-labelledby={id} className={cx('mk-count-down', className)} data-end={left === 0 || undefined} {...rest}>
      {has('a-hourglass') ? <Clip name="hourglass" size={edition === 'hero' ? 44 : 56} playing={left > 0} /> : <Art part="i-clock" size={36} />}
      <b id={id} suppressHydrationWarning>{showDays && <>{d} 天 </>}{two(h)}:{two(Math.floor((left % 3600) / 60))}:{two(left % 60)}</b>
    </span>
  )
}
