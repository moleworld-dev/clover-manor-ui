import {
  useCallback, useEffect, useMemo, useRef, useState,
  type ButtonHTMLAttributes, type CSSProperties, type HTMLAttributes, type ReactNode,
} from 'react'
import { Art, artLabel, clamp, cx, partList, Skin, useEvent, useKit, useReducedMotion, useValue, type Edition } from './core'
import type { Quality } from './game'
import { Clip } from './motion'
import { digitSets, type BannerName, type ClipName, type DigitFont, type FallKind, type PhotoName, type TarotName } from './parts'
import { tarot } from './tarot-data'

// ---------- 数字、倒数开场、电量 ----------

export interface DigitsProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'children'> {
  /** 要显示的数 */
  value: number | string
  /** 字形，各版有哪些见 digitFonts(edition)；这一版没有时用 digit @default 'digit' */
  font?: DigitFont
  /** 字高像素 @default 40 */
  size?: number
  /** 至少几位，不够在前面补零 @default 1 */
  pad?: number
  /** 正数前面写加号 @default false */
  sign?: boolean
}
/** 某版的图字数字有哪些字形：代号和名字。 */
export const digitFonts = (edition: Edition) => Object.entries(digitSets[edition === 'mobile' || edition === 'hero' ? edition : 'page']).map(([id, name]) => ({ id: id as DigitFont, name: name as string }))

/** 图字数字：用游戏里画好的数字拼。 */
export function Digits({ value, font = 'digit', size = 40, pad = 1, sign = false, className, style, ...rest }: DigitsProps) {
  const { edition, has } = useKit()
  const minus = String(value).startsWith('-')
  const text = String(value).replace(/^[-+]/, '').padStart(pad, '0')
  const all = `${minus ? '-' : sign ? '+' : ''}${text}`
  const kind = font === 'led' && has('led-0') ? 'led' : font !== 'digit' && has(`num-${font}-0`) ? `num-${font}` : 'digit'
  const part = (c: string) => `${kind}-${c === '+' ? 'plus' : c === '-' ? 'minus' : c}`
  return (
    <span role="img" aria-label={all} className={cx('mk-digits', `k-${edition}`, className)} data-font={kind} style={{ '--s': `${size}px`, ...style } as CSSProperties} {...rest}>
      {[...all].map((c, i) => (has(part(c)) ? <Art key={i} part={part(c)} /> : <b key={i} aria-hidden="true">{c}</b>))}
    </span>
  )
}

export interface ReadyGoProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 开始倒数；放在相对定位的容器里会盖满它 */
  open: boolean
  /** 倒数完触发 */
  onDone?: () => void
  /** 字样：READY GO 四版都有，欢呼和开始只有页游有，数三二一页游和勇士有（手游本来就是数数） @default 'classic' */
  look?: 'classic' | 'cheer' | 'start' | 'count'
  /** 手游每一拍的毫秒数；页游和勇士按原版动画的长度播 @default 900 */
  beat?: number
  /** 字高像素 @default 96 */
  size?: number
}
const spoken: Record<string, string> = { 3: '三', 2: '二', 1: '一', go: '开始' }
const looks = { classic: 'ready-go', cheer: 'ready-cheer', start: 'start', count: 'countdown' } as const
/** 倒数开场：页游和勇士播原版动画，手游是 3、2、1、GO。 */
export function ReadyGo({ open, onDone, look = 'classic', beat = 900, size = 96, className, style, ...rest }: ReadyGoProps) {
  const { edition, has } = useKit()
  const clip = has(`a-${looks[look]}`) ? looks[look] : has('a-ready-go') ? 'ready-go' : undefined
  const steps = useMemo(() => ['3', '2', '1', 'go'].filter((s) => has(`ready-${s}`)), [has])
  const [at, setAt] = useState(0)
  const done = useEvent(onDone)
  useEffect(() => {
    if (!open) { setAt(0); return }
    if (clip) return
    const t = setTimeout(() => (at < steps.length - 1 ? setAt(at + 1) : done()), beat)
    return () => clearTimeout(t)
  }, [open, at, beat, steps.length, done, clip])
  if (!open) return null
  const now = steps[at]
  return (
    <div className={cx('mk-ready', `k-${edition}`, className)} data-look={clip} style={{ '--s': `${size}px`, '--beat': `${beat}ms`, ...style } as CSSProperties} {...rest}>
      <span className="mk-sr" role="status">{clip === 'countdown' ? '三、二、一，开始' : clip ? '准备，开始' : spoken[now]}</span>
      {clip ? <Clip name={clip} onEnd={done} /> : <Art key={now} part={`ready-${now}`} />}
    </div>
  )
}

export interface BatteryProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'children'> {
  /** 电量 0–100 */
  value: number
  /** 正在充电 @default false */
  charging?: boolean
  /** 像素宽 @default 44 */
  size?: number
}
/** 电量。只有手游有原件，页游里不显示。 */
export function Battery({ value, charging = false, size = 44, ...rest }: BatteryProps) {
  const step = charging ? 'charge' : value <= 0 ? 0 : value < 34 ? 1 : value < 80 ? 2 : 3
  return <Art part={`battery-${step}`} size={size} label={`电量 ${Math.round(value)}%${charging ? '，正在充电' : ''}`} {...rest} />
}

export interface DiceProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'value' | 'children' | 'onClick'> {
  /** 当前点数 1 到 6（受控） */
  value?: number
  /** 初始点数 @default 6 */
  defaultValue?: number
  /** 掷完触发，给出点数 */
  onRoll?: (n: number) => void
  /** 掷出几点；要由服务器定时给这个，返回 Promise 就等到有结果再转 @default 随机 */
  pick?: () => number | Promise<number>
  /** 像素尺寸 @default 96 */
  size?: number
}
/** 骰子：点一下掷一次。只有页游有原件，别的版本里不显示。 */
export function Dice({ value, defaultValue = 6, onRoll, pick = () => 1 + Math.floor(Math.random() * 6), size = 96, className, disabled, 'aria-label': name = '掷骰子', ...rest }: DiceProps) {
  const { edition, has } = useKit()
  const [cur, set] = useValue(value, defaultValue)
  const [roll, setRoll] = useState<{ n: number; run: number }>()
  const [wait, setWait] = useState(false)
  if (!has('a-roll-1')) return null
  const at = clamp(Math.round(roll?.n ?? cur), 1, 6)
  const start = async () => {
    if (roll || wait) return
    setWait(true)
    try { const n = clamp(Math.round(await pick()), 1, 6); setRoll({ n, run: Date.now() }) } finally { setWait(false) }
  }
  const busy = Boolean(roll) || wait
  return (
    <>
      <button type="button" className={cx('mk-dice mk-on', `k-${edition}`, className)} aria-label={busy ? name : `${name}（${at} 点）`} aria-busy={busy} disabled={disabled} {...rest} onClick={start}>
        <Clip name={`roll-${at}` as ClipName} size={size} playing={Boolean(roll)} run={roll?.run} onEnd={() => { if (!roll) return; set(roll.n); setRoll(undefined); onRoll?.(roll.n) }} />
      </button>
      <span className="mk-sr" role="status">{busy ? '' : `${at} 点`}</span>
    </>
  )
}

// ---------- 横幅与相框 ----------

export interface BannerProps extends HTMLAttributes<HTMLElement> {
  /** 哪一张。页游是官方海报，手游是活动横幅 */
  name: BannerName
  /** 裁成多宽的比例，比如 2.6；不给就用原图比例 */
  ratio?: number
  /** 裁切时对齐哪里，写法同 background-position @default 'center' */
  focus?: string
  /** 点击去哪里 */
  href?: string
  /** 给读屏软件的名字 @default 图上的字 */
  label?: string
}
/** 横幅：宽度跟着容器走。 */
export function Banner({ name, ratio, focus = 'center', href, label: said, className, style, children, ...rest }: BannerProps) {
  const { edition, cls } = useKit()
  const c = cls(`banner-${name}`)
  const label = said ?? artLabel(edition, `banner-${name}`)
  if (!c) return null
  const look = { className: cx('mk-banner', `k-${edition}`, c, className), style: { aspectRatio: ratio, backgroundPosition: focus, ...style } }
  if (href) return <a href={href} aria-label={label} {...look} {...rest}>{children}</a>
  return children ? <div {...look} {...rest}><span className="mk-sr">{label}</span>{children}</div> : <div role="img" aria-label={label} {...look} {...rest} />
}

/** 照片露出来的窗口：左、上、宽、高，按整张相框的百分比。没写的就是满幅。 */
const windows: Partial<Record<PhotoName, readonly [number, number, number, number]>> = { gold: [18.6, 31.6, 62.8, 49.4], cinema: [21.1, 4.3, 59.5, 48.7], meme: [13.4, 20.6, 73.2, 58.6] }
export interface PhotoFrameProps extends Omit<HTMLAttributes<HTMLElement>, 'children'> {
  /** 哪一款 @default 每版的第一款 */
  name?: PhotoName
  /** 照片地址，铺满窗口 */
  src?: string
  /** 照片说的是什么 @default '' */
  alt?: string
  /** 站在景里的角色，或者任意内容 */
  children?: ReactNode
  /** 说明文字。页游写在底座的铭牌上，手游写在下面 */
  caption?: ReactNode
  /** 最大宽度 @default 420 */
  width?: number
}
/** 某版有哪些相框。 */
export const photoFrames = (edition: Edition) => partList(edition, 'photo-').filter((n) => !n.endsWith('-front')).map((n) => n.slice(6)) as PhotoName[]
/** 相框：页游是么么公主的大合影，手游是照相亭的十六个景。 */
export function PhotoFrame({ name, src, alt = '', children, caption, width = 420, className, style, ...rest }: PhotoFrameProps) {
  const { edition, has, cls } = useKit()
  const look = name && has(`photo-${name}`) ? name : photoFrames(edition)[0]
  const [l, t, w, h] = windows[look] ?? [0, 0, 100, 100]
  const front = has(`photo-${look}-front`) ? `photo-${look}-front` : has('photo-gold') ? `photo-${look}` : ''
  return (
    <figure className={cx('mk-photo', `k-${edition}`, className)} data-name={look} style={{ maxWidth: width, ...style }} {...rest}>
      <div className="mk-photo-b">
        {edition === 'mobile' && <span className={cx('mk-photo-l', cls(`photo-${look}`))} data-at="back" />}
        <div className="mk-photo-in" style={{ left: `${l}%`, top: `${t}%`, width: `${w}%`, height: `${h}%` }}>{src ? <img src={src} alt={alt} /> : children}</div>
        {front && <span aria-hidden="true" className={cx('mk-photo-l', cls(front))} data-at="front" />}
        {caption && edition !== 'mobile' && <figcaption>{caption}</figcaption>}
      </div>
      {caption && edition === 'mobile' && <figcaption>{caption}</figcaption>}
    </figure>
  )
}

// ---------- 翻牌与占卜 ----------

/** 牌背：sun moon 是页游的，tree wall 是手游的。 */
export type CardBack = 'sun' | 'moon' | 'tree' | 'wall' | 'bronze' | 'silver' | 'golden'
/** 手游两套官方牌面。 */
export type CardFace = 'rainbow' | 'cloud' | 'sakura' | 'beacon' | 'brick' | 'coin' | 'desert'
export interface FlipCardProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'onChange'> {
  /** 翻开了没有（受控） */
  open?: boolean
  /** 一开始就是翻开的 @default false */
  defaultOpen?: boolean
  /** 翻面时触发 */
  onOpenChange?: (open: boolean) => void
  /** 牌背 @default 每版的第一种 */
  back?: CardBack
  /** 用官方牌面，只有手游有 */
  face?: CardFace
  /** 牌面是什么，翻开后念给读屏软件 */
  label: string
  /** 翻开后不能再盖回去 @default false */
  once?: boolean
  /** 牌宽像素 @default 132 */
  width?: number
  /** 牌面内容 */
  children?: ReactNode
}
/** 翻牌：点一下翻过来。 */
export function FlipCard({ open, defaultOpen = false, onOpenChange, back, face, label, once = false, width = 132, disabled, className, style, children, onClick, ...rest }: FlipCardProps) {
  const { edition, has, cls } = useKit()
  const [on, set] = useValue(open, defaultOpen, onOpenChange)
  const behind = back && has(`back-${back}`) ? back : partList(edition, 'back-')[0].slice(5)
  const plain = (face && cls(`face-${face}`)) ?? cls(`face-${behind}`) ?? cls('card-blank')
  return (
    <button type="button" aria-label={on ? label : '没翻开的牌'} aria-pressed={on} disabled={disabled || (once && on)} className={cx('mk-flip-card', `k-${edition}`, className)} data-back={behind} data-open={on || undefined}
      style={{ '--w': `${width}px`, ...style } as CSSProperties} onClick={(e) => { onClick?.(e); if (!e.defaultPrevented) set(!on) }} {...rest}>
      <span className="mk-flip-in">
        <span className={cx('mk-flip-side', cls(`back-${behind}`))}>{edition === 'mobile' && !disabled && <em aria-hidden="true">点我翻开</em>}</span>
        <span className={cx('mk-flip-side', plain)} data-side="face">{children}</span>
      </span>
    </button>
  )
}

/** 一张抽出来的塔罗牌。 */
export interface TarotDraw {
  /** 哪张牌 */
  name: TarotName
  /** 是不是逆位 */
  reversed: boolean
}
/** 全部二十二张。 */
export const tarotNames = Object.keys(tarot) as TarotName[]
/** 抽几张不重复的牌，正逆各半。 */
export function drawTarot(count = 1, random: () => number = Math.random): TarotDraw[] {
  const pool = [...tarotNames]
  return Array.from({ length: Math.min(count, pool.length) }, () => ({ name: pool.splice(Math.floor(random() * pool.length), 1)[0], reversed: random() < 0.5 }))
}
/** 一张牌的官方解读。 */
export interface TarotMeaning {
  /** 牌名，带正位逆位 */
  title: string
  /** 工作与学业 */
  career: string
  /** 人际 */
  social: string
  /** 金钱 */
  money: string
  /** 健康 */
  health: string
}
/** 查一张牌的官方解读。 */
export function tarotMeaning(name: TarotName, reversed = false): TarotMeaning {
  const [zh, up, down] = tarot[name]
  const [career, social, money, health] = reversed ? down : up
  return { title: `${zh}${reversed ? '逆位' : '正位'}`, career, social, money, health }
}
export interface TarotCardProps extends Omit<FlipCardProps, 'back' | 'face' | 'label' | 'children'> {
  /** 哪张牌 */
  name: TarotName
  /** 逆位 @default false */
  reversed?: boolean
  /** 放在光柱里 @default false */
  stand?: boolean
  /** 牌上方的说明牌，比如「过去」 */
  caption?: ReactNode
}
/** 塔罗牌。只有页游有原件，手游里不显示。 */
export function TarotCard({ name, reversed = false, stand = false, caption, width = 132, ...rest }: TarotCardProps) {
  const { cls, has } = useKit()
  if (!has(`tarot-${name}`)) return null
  const card = <FlipCard back="sun" width={width} label={tarotMeaning(name, reversed).title} {...rest}><span className={cx('mk-tarot-f', cls(`tarot-${name}`))} data-down={reversed || undefined} /></FlipCard>
  if (!stand && !caption) return card
  return (
    <span className="mk-tarot" style={{ '--w': `${width}px` } as CSSProperties}>
      {caption && <span className="mk-tarot-c mk-on"><Skin part="divine-plate" />{[0, 1, 2, 3].map((i) => <Art key={i} part="divine-horn" />)}{caption}</span>}
      {stand ? <span className="mk-tarot-s"><Art part="divine-stand" size={width * 1.9} />{card}</span> : card}
    </span>
  )
}

export interface CrystalBallProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 亮出哪个符文 1–7；不给就只有球 */
  rune?: 1 | 2 | 3 | 4 | 5 | 6 | 7
  /** 正在占卜，符文轮流闪过 @default false */
  busy?: boolean
  /** 占卜结果，写在旁边的梦境气泡里 */
  children?: ReactNode
  /** 球的像素尺寸 @default 200 */
  size?: number
}
/** 水晶球。只有手游有原件，页游里不显示。 */
export function CrystalBall({ rune, busy = false, children, size = 200, className, style, ...rest }: CrystalBallProps) {
  const { has } = useKit()
  const [n, setN] = useState(1)
  useEffect(() => {
    if (!busy) return
    const t = setInterval(() => setN((x) => (x % 7) + 1), 260)
    return () => clearInterval(t)
  }, [busy])
  if (!has('crystal')) return null
  const shown = busy ? n : rune
  return (
    <div className={cx('mk-crystal', className)} aria-busy={busy || undefined} style={{ '--s': `${size}px`, ...style } as CSSProperties} {...rest}>
      <span className="mk-crystal-b"><Art part="crystal" size={size} />{shown && <Art key={busy ? 'busy' : shown} part={`rune-${shown}`} size={size * 0.46} label={busy ? undefined : `第 ${shown} 个符文`} />}</span>
      <div role="status" className="mk-crystal-t">{busy ? <span className="mk-sr">正在占卜</span> : children && <p><Art part="crystal-say" />{children}</p>}</div>
    </div>
  )
}

// ---------- 收集卡与属性牌 ----------

/** 属性：前五种是摩灵的，土是元素骑士的。 */
export type ElementKind = 'water' | 'fire' | 'wood' | 'light' | 'dark' | 'earth' | 'wind'
export const elementText: Record<ElementKind, string> = { water: '水', fire: '火', wood: '木', light: '光', dark: '暗', earth: '土', wind: '风' }
const gradeText = ['普通', '良品', '优秀', '稀有', '传说']
export interface CollectCardProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'name'> {
  /** 名字 */
  name: string
  /** 画面，通常放一张角色、怪物或物品图 */
  children?: ReactNode
  /** 品质 0–4：白绿蓝紫橙 @default 0 */
  quality?: Quality
  /** 星级 0–6 @default 0 */
  stars?: number
  /** 属性，只有页游有属性珠 */
  element?: ElementKind
  /** 角上的数字，比如费用或等级 */
  cost?: ReactNode
  /** 已装备，挂一条缎带 @default false */
  equipped?: boolean
  /** 得到了没有，没得到显示剪影 @default true */
  owned?: boolean
  /** 卡宽像素 @default 168 */
  width?: number
}
/** 收集卡：页游是元素骑士卡，手游是五色收集卡。给了 onClick 就能点。 */
export function CollectCard({ name, children, quality = 0, stars = 0, element, cost, equipped = false, owned = true, width = 168, className, style, onClick, ...rest }: CollectCardProps) {
  const { edition, has, cls } = useKit()
  const page = edition !== 'mobile'
  const about = [owned ? name : '还没得到', element && page && `${elementText[element]}属性`, gradeText[quality], stars > 0 && `${stars} 星`, equipped && '已装备'].filter(Boolean).join('，')
  const inner = (
    <>
      <span className={cx('mk-cc-bg', cls(`collect-q${quality}`))} />
      <span className="mk-cc-pic">{children}</span>
      {has('collect') && <span className={cx('mk-cc-frame', cls('collect'))} />}
      {page ? element && <Art part={`orb-${element}`} className="mk-cc-orb" /> : <Art part={`quality-${quality}`} className="mk-cc-orb" />}
      <b className="mk-cc-name">{owned ? name : '？？？'}</b>
      {stars > 0 && <span className="mk-cc-stars">{Array.from({ length: Math.min(stars, 6) }, (_, i) => <Art key={i} part={has('collect-star') ? 'collect-star' : 'rate-on'} />)}</span>}
      {cost !== undefined && <i className="mk-cc-cost">{cost}</i>}
      {equipped && (has('collect-ribbon') ? <Art part="collect-ribbon" className="mk-cc-on" /> : <Art part="result-success" className="mk-cc-on" />)}
    </>
  )
  const look = { className: cx('mk-cc', `k-${edition}`, className), style: { '--w': `${width}px`, ...style } as CSSProperties, 'data-owned': owned, 'data-q': quality }
  return onClick ? <button type="button" aria-label={about} onClick={onClick} {...look} {...rest}>{inner}</button> : <span role="img" aria-label={about} {...look}>{inner}</span>
}

export interface DescriptionItem {
  /** 名称 */
  label: ReactNode
  /** 内容 */
  value: ReactNode
  /** 独占一行 */
  wide?: boolean
}
export interface DescriptionsProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  /** 标题 */
  title?: ReactNode
  /** 标题前面的小图，比如属性珠 */
  icon?: ReactNode
  /** 各项 */
  items: readonly DescriptionItem[]
  /** 每行几项 @default 2 */
  columns?: number
}
/** 属性牌：一项名称对一项内容。 */
export function Descriptions({ title, icon, items, columns = 2, className, style, children, ...rest }: DescriptionsProps) {
  const { edition } = useKit()
  return (
    <div className={cx('mk-desc mk-on', `k-${edition}`, className)} style={{ '--cols': columns, ...style } as CSSProperties} {...rest}>
      <Skin part="sheet" />
      {(title || icon) && <header>{icon}{title && <strong>{title}</strong>}</header>}
      <dl>{items.map((x, i) => <div key={i} data-wide={x.wide || undefined}><dt>{x.label}</dt><dd>{x.value}</dd></div>)}</dl>
      {children}
    </div>
  )
}

// ---------- 飘落 ----------

export interface FallingProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 飘什么。页游有 note star moon；手游有 petal star heart lantern bubble feather clover puzzle block */
  kind: FallKind
  /** 同时有多少片 @default 18 */
  count?: number
  /** 一片落到底要几秒 @default 9 */
  seconds?: number
  /** 每片的像素大小 @default 26 */
  size?: number
}
/** 某版能飘哪几种。 */
export const fallKinds = (edition: Edition) => [...new Set(partList(edition, 'fall-').map((n) => n.slice(5).replace(/\d+$/, '')))] as FallKind[]
/** 从 0 到 1 的假随机：同一个下标总是同一个数，服务端和浏览器画出来才一样。 */
const wobble = (i: number, salt: number) => { const x = Math.sin((i + 1) * 12.9898 + salt * 78.233) * 43758.5453; return x - Math.floor(x) }
/** 飘落：盖满外层相对定位的容器，不挡点击。灯笼和泡泡往上飘。 */
export function Falling({ kind, count = 18, seconds = 9, size = 26, className, style, ...rest }: FallingProps) {
  const { edition } = useKit()
  const parts = partList(edition, `fall-${kind}`)
  if (!parts.length) return null
  return (
    <div aria-hidden="true" className={cx('mk-falling', className)} data-up={kind === 'lantern' || kind === 'bubble' || undefined} style={style} {...rest}>
      {Array.from({ length: count }, (_, i) => {
        const long = (seconds * (0.75 + wobble(i, 1) * 0.6)).toFixed(2)
        return (
          <span key={i} style={{ left: `${(wobble(i, 2) * 100).toFixed(1)}%`, animationDuration: `${long}s`, animationDelay: `${(-wobble(i, 3) * Number(long)).toFixed(2)}s`, '--sway': `${Math.round((wobble(i, 4) - 0.5) * 120)}px`, '--spin': `${Math.round((wobble(i, 5) - 0.5) * 540)}deg` } as CSSProperties}>
            <Art part={parts[i % parts.length]} size={Math.round(size * (0.6 + wobble(i, 6) * 0.7))} />
          </span>
        )
      })}
    </div>
  )
}

// ---------- 音乐播放器 ----------

/** 一首曲子。 */
export interface MusicTrack {
  /** 音频地址 */
  src: string
  /** 曲名 */
  title: string
  /** 曲名下面的小字，比如哪张地图 */
  note?: string
}
export interface MusicPlayerProps extends Omit<HTMLAttributes<HTMLElement>, 'onChange' | 'title'> {
  /** 曲目 */
  tracks: readonly MusicTrack[]
  /** 正在放第几首（受控） */
  index?: number
  /** 一开始放第几首 @default 0 */
  defaultIndex?: number
  /** 换歌时触发 */
  onIndexChange?: (index: number) => void
  /** 放完之后：all 接着放下一首，one 重放这一首，none 停下 @default 'all' */
  loop?: 'all' | 'one' | 'none'
  /** 显示曲目表 @default false */
  list?: boolean
  /** 一开始的音量 0–1 @default 0.6 */
  defaultVolume?: number
  /** 名称，读屏软件会念 @default '音乐播放器' */
  label?: string
}
const clock = (s: number) => (Number.isFinite(s) ? `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}` : '0:00')
const words = (s: number) => (s >= 60 ? `${Math.floor(s / 60)} 分 ` : '') + `${Math.floor(s % 60)} 秒`
/** 音乐播放器：页游是「拉姆艺术课」的播放条，手游是 DJ 唱盘。 */
export function MusicPlayer({ tracks, index, defaultIndex = 0, onIndexChange, loop = 'all', list = false, defaultVolume = 0.6, label = '音乐播放器', className, ...rest }: MusicPlayerProps) {
  const { edition, has } = useKit()
  const page = edition !== 'mobile'
  const audio = useRef<HTMLAudioElement>(null)
  const [at, setAt] = useValue(index, defaultIndex, onIndexChange)
  const [playing, setPlaying] = useState(false)
  const [time, setTime] = useState(0)
  const [length, setLength] = useState(0)
  const [volume, setVolume] = useState(defaultVolume)
  const [muted, setMuted] = useState(false)
  const [broken, setBroken] = useState(false)
  const want = useRef(false) // 换歌以后要不要接着放
  const calm = useReducedMotion()
  const now = tracks[at]
  const play = useCallback(() => { want.current = true; audio.current?.play().catch((e: DOMException) => { if (e.name !== 'AbortError') setPlaying(false) }) }, [])
  const pause = () => { want.current = false; audio.current?.pause() }
  const go = (n: number, start = want.current) => {
    want.current = start
    const to = (n + tracks.length) % tracks.length
    if (to === at) { if (audio.current) audio.current.currentTime = 0; if (start) play() } else setAt(to)
  }
  useEffect(() => { setTime(0); setLength(0); setBroken(false); if (want.current) play() }, [now?.src, play])
  useEffect(() => { if (audio.current) { audio.current.volume = volume; audio.current.muted = muted } }, [volume, muted, now?.src])
  const ended = () => { if (loop === 'one') go(at, true); else if (loop === 'all' || at < tracks.length - 1) go(at + 1, true); else { want.current = false; setTime(0) } }
  const key = (part: string, name: string, act: () => void, extra?: ButtonHTMLAttributes<HTMLButtonElement>) => <button type="button" className="mk-pl-k mk-press" aria-label={name} title={name} onClick={act} {...extra}><Art part={part} /></button>
  const p = length ? clamp(time / length, 0, 1) : 0
  const sound = muted || volume === 0 ? 'sound-off' : volume < 0.4 && has('sound-low') ? 'sound-low' : 'sound-on'
  return (
    <section aria-label={label} className={cx('mk-pl mk-on', `k-${edition}`, className)} data-playing={playing || undefined} {...rest}>
      <Skin part={page ? 'player' : 'card'} />
      {now && <audio ref={audio} src={now.src} preload="metadata" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} onEnded={ended} onError={() => { setBroken(true); setPlaying(false) }}
        onTimeUpdate={(e) => setTime(e.currentTarget.currentTime)} onDurationChange={(e) => setLength(e.currentTarget.duration)} />}
      {!page && <div className="mk-pl-deck" aria-hidden="true"><Art part="player-deck" /><Art part="player-platter" /><Art part="player-disc" className="mk-pl-disc" /><Art part="player-arm" className="mk-pl-arm" /></div>}
      <div className="mk-pl-b">
        <div className="mk-pl-t mk-on"><Skin part="player-title" /><b>{now?.title ?? '没有曲目'}</b></div>
        {(now?.note || broken) && <small role={broken ? 'alert' : undefined}>{broken ? '这首放不出来' : now?.note}</small>}
        <div className="mk-pl-line" style={{ '--p': p } as CSSProperties}>
          <span className="mk-pl-track mk-on" aria-hidden="true"><Skin part={page ? 'player-track' : 'track'} /><i className="mk-on">{!page && <Skin part="bar-main" />}</i></span>
          <Art part={page ? 'player-dot' : 'thumb'} className="mk-pl-dot" />
          {playing && page && !calm && <span className="mk-pl-notes" aria-hidden="true">{[1, 2, 3].map((n) => <Art key={n} part={`fall-note${n}`} size={20} />)}</span>}
          <input type="range" aria-label="播放进度" min={0} max={Math.max(1, Math.floor(length))} step={1} value={Math.floor(time)} aria-valuetext={`${words(time)}，共 ${words(length)}`} disabled={!length}
            onChange={(e) => { const s = Number(e.target.value); setTime(s); if (audio.current) audio.current.currentTime = s }} />
        </div>
        <div className="mk-pl-time"><time>{clock(time)}</time><time>{clock(length)}</time></div>
        <div className="mk-pl-c">
          <span className="mk-pl-ks">
            {page ? key('player-prev', '上一首', () => go(at - 1)) : key('arrow', '上一首', () => go(at - 1))}
            {page && key('player-stop', '停止', () => { pause(); if (audio.current) audio.current.currentTime = 0; setTime(0) })}
            {key(playing ? 'player-pause' : 'player-play', playing ? '暂停' : '播放', () => (playing ? pause() : play()), { disabled: !now || broken, 'data-main': '' } as ButtonHTMLAttributes<HTMLButtonElement>)}
            {page ? key('player-next', '下一首', () => go(at + 1)) : key('arrow', '下一首', () => go(at + 1), { className: 'mk-pl-k mk-press mk-flip' })}
          </span>
          <span className="mk-pl-v" style={{ '--p': muted ? 0 : volume } as CSSProperties}>
            {key(sound, muted ? '取消静音' : '静音', () => setMuted(!muted), { 'aria-pressed': muted })}
            <span className="mk-pl-vol"><span className="mk-on" aria-hidden="true"><Skin part={page ? 'player-vol' : 'track'} />{!page && <i className="mk-on"><Skin part="bar-main" /></i>}</span><Art part={page ? 'player-knob' : 'thumb'} />
              <input type="range" aria-label="音量" min={0} max={100} step={5} value={Math.round((muted ? 0 : volume) * 100)} onChange={(e) => { setMuted(false); setVolume(Number(e.target.value) / 100) }} /></span>
          </span>
        </div>
        {list && (
          <ol className="mk-pl-list" tabIndex={-1}>
            {tracks.map((t, i) => <li key={t.src}><button type="button" aria-current={i === at || undefined} onClick={() => go(i, true)}><span>{i + 1}</span><b>{t.title}</b>{t.note && <small>{t.note}</small>}</button></li>)}
          </ol>
        )}
      </div>
    </section>
  )
}
