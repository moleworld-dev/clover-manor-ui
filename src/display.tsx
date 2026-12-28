import {
  Children, cloneElement, forwardRef, isValidElement, useCallback, useEffect, useId, useRef, useState,
  type CSSProperties, type HTMLAttributes, type ImgHTMLAttributes, type PointerEvent, type ReactElement, type ReactNode,
} from 'react'
import { Art, artLabel, cx, Float, Illus, inertWhen, Npc, npcIn, npcLabel, renderIcon, Skin, useEvent, useIso, useKit, useReducedMotion, useValue, type Hue, type IconLike, type Side, type Size, type ArtProps } from './core'
import { Checkbox } from './input'
import { Dot } from './nav'
import { Clip } from './motion'
import { type ClipName, type CoverName, type IllusName, type NpcName, type PostcardName, type StickerName } from './parts'

// ---------- 卡片 ----------

export interface CardProps extends Omit<HTMLAttributes<HTMLElement>, 'title'> {
  /** 标题 */
  title?: ReactNode
  /** 标题右侧的操作 */
  extra?: ReactNode
  /** 底部操作区 */
  footer?: ReactNode
  /** 边框款式：普通、金框、只有底色 @default 'plain' */
  variant?: 'plain' | 'gold' | 'flat'
}
/** 卡片。 */
export function Card({ title, extra, footer, variant = 'plain', className, children, ...rest }: CardProps) {
  const { edition } = useKit()
  return (
    <section className={cx('mk-card mk-on', `k-${edition}`, className)} data-variant={variant} {...rest}>
      <Skin part={variant === 'gold' ? 'card-gold' : variant === 'flat' ? 'panel' : 'card'} />
      {(title || extra) && <header>{title && <h3>{title}</h3>}{extra}</header>}
      <div className="mk-card-b">{children}</div>
      {footer && <footer>{footer}</footer>}
    </section>
  )
}

// ---------- 折叠面板 ----------

export interface CollapseItem {
  /** 唯一标识 */
  key: string
  /** 标题 */
  title: ReactNode
  /** 图标 */
  icon?: IconLike
  /** 内容 */
  children: ReactNode
  /** 禁用 */
  disabled?: boolean
}
export interface CollapseProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 面板 */
  items: readonly CollapseItem[]
  /** 展开的面板（受控） */
  value?: readonly string[]
  /** 初始展开的面板 @default [] */
  defaultValue?: readonly string[]
  /** 展开收起时触发 */
  onChange?: (keys: string[]) => void
  /** 同时只展开一个 @default false */
  accordion?: boolean
}
/** 折叠面板。 */
export function Collapse({ items, value, defaultValue = [], onChange, accordion = false, className, ...rest }: CollapseProps) {
  const [open, set] = useValue<readonly string[]>(value, defaultValue, onChange as (v: readonly string[]) => void)
  const id = useId()
  return (
    <div className={cx('mk-collapse', className)} {...rest}>
      {items.map((x, i) => {
        const on = open.includes(x.key)
        return (
          <section key={x.key} data-open={on || undefined}>
            <h3>
              <button type="button" id={`${id}-h${i}`} aria-expanded={on} aria-controls={`${id}-b${i}`} disabled={x.disabled} className="mk-on"
                onClick={() => set(on ? open.filter((k) => k !== x.key) : accordion ? [x.key] : [...open, x.key])}>
                <Skin part="bar-head" />{renderIcon(x.icon, 24)}<span>{x.title}</span><Art part="chevron" size={26} />
              </button>
            </h3>
            <div id={`${id}-b${i}`} role="region" aria-labelledby={`${id}-h${i}`} className="mk-fold" {...inertWhen(!on)}><div>{x.children}</div></div>
          </section>
        )
      })}
    </div>
  )
}

// ---------- 头像 ----------

export interface AvatarProps extends HTMLAttributes<HTMLSpanElement> {
  /** 图片地址；不给就用插画 */
  src?: string
  /** 名字，读屏软件会念 */
  name?: string
  /** 用哪个角色的头像 */
  npc?: NpcName
  /** 都没给时用哪张插画 @default 'face' */
  illus?: IllusName
  /** 像素尺寸 @default 56 */
  size?: number
  /** 在线状态 */
  status?: 'online' | 'busy' | 'offline'
  /** 边框款式：普通、拉姆、藤蔓（手游） @default 'plain' */
  frame?: 'plain' | 'lamu' | 'vine'
}
const statusText = { online: '在线', busy: '忙碌', offline: '离线' }
/** 头像。 */
export function Avatar({ src, npc, name: given, illus = 'face', size = 56, status, frame = 'plain', className, style, ...rest }: AvatarProps) {
  const { edition, has } = useKit()
  const name = given ?? (npc && npcLabel(edition, npc))
  const [bad, setBad] = useState(false)
  const part = frame !== 'plain' && has(`avatar-${frame}`) ? `avatar-${frame}` : 'avatar'
  return (
    <span className={cx('mk-avatar mk-on', `k-${edition}`, className)} data-frame={part} style={{ '--s': `${size}px`, ...style } as CSSProperties}
      role={name || status ? 'img' : undefined} aria-label={[name, status && statusText[status]].filter(Boolean).join('，') || undefined} {...rest}>
      <Skin part={part} />
      <span className="mk-avatar-c">{src && !bad ? <img src={src} alt="" onError={() => setBad(true)} /> : npc || !has(`x-${illus}`) ? <Npc name={npc ?? npcIn(edition, (given ?? illus) as NpcName)} head size={size} /> : <Illus name={illus} size={size} />}</span>
      {part === 'avatar-lamu' && edition !== 'mobile' && size >= 90 && name && <b className="mk-plate" aria-hidden="true">{name}</b>}
      {status && <i data-status={status} />}
    </span>
  )
}

export interface AvatarGroupProps extends HTMLAttributes<HTMLDivElement> {
  /** 最多显示几个，多出的收成数字 @default 5 */
  max?: number
  /** 像素尺寸 @default 44 */
  size?: number
}
/** 头像组：叠着排。 */
export function AvatarGroup({ max = 5, size = 44, className, children, ...rest }: AvatarGroupProps) {
  const all = Children.toArray(children).filter(isValidElement) as ReactElement<AvatarProps>[]
  return (
    <div className={cx('mk-avatars', className)} style={{ '--s': `${size}px` } as CSSProperties} {...rest}>
      {all.slice(0, max).map((a) => cloneElement(a, { size }))}
      {all.length > max && <span className="mk-avatar mk-on mk-more" style={{ '--s': `${size}px` } as CSSProperties} aria-label={`还有 ${all.length - max} 位`}><Skin part="avatar" /><b>+{all.length - max}</b></span>}
    </div>
  )
}

// ---------- 角标与标签 ----------

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  /** 数字；为 0 时隐藏 */
  count?: number
  /** 超过多少显示成加号 @default 99 */
  max?: number
  /** 只显示红点 */
  dot?: boolean
  /** 显示「新」标 */
  isNew?: boolean
  /** 读屏软件念的完整说法，比如「3 封未读」 */
  label?: string
}
/** 角标：挂在右上角。 */
export function Badge({ count, max = 99, dot = false, isNew = false, label, className, children, ...rest }: BadgeProps) {
  return (
    <span className={cx('mk-badge', className)} data-alone={children === undefined || undefined} {...rest}>
      {children}
      {isNew ? <Art part="badge-new" size={34} label={label ?? '新'} className="mk-new" /> : (dot || (count ?? 0) > 0) && <span aria-hidden={label ? true : undefined}><Dot count={dot ? undefined : count} max={max} /></span>}
      {label && !isNew && <span className="mk-sr">{label}</span>}
    </span>
  )
}

export interface TagProps extends HTMLAttributes<HTMLSpanElement> {
  /** 颜色 @default 'main' */
  color?: Hue
  /** 图标 */
  icon?: IconLike
  /** 点关闭时触发；给了才显示关闭键 */
  onClose?: () => void
}
/** 标签。 */
export function Tag({ color = 'main', icon, onClose, className, children, ...rest }: TagProps) {
  const { edition } = useKit()
  return (
    <span className={cx('mk-tag mk-on', `k-${edition}`, className)} data-color={color} {...rest}>
      <Skin part={color === 'main' ? 'tag' : `tag-${color}`} />
      {renderIcon(icon, 16)}<span>{children}</span>
      {onClose && <button type="button" aria-label="移除" onClick={onClose}><svg viewBox="0 0 10 10" width="10" height="10" aria-hidden="true"><path d="M1.5 1.5l7 7m0-7l-7 7" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /></svg></button>}
    </span>
  )
}

// ---------- 列表与表格 ----------

export interface ListItem {
  /** 唯一标识 */
  key: string
  /** 前面的图标、头像或图片 */
  media?: IconLike
  /** 标题 */
  title: ReactNode
  /** 第二行 */
  desc?: ReactNode
  /** 右侧内容 */
  extra?: ReactNode
  /** 点击时触发；给了整行可点 */
  onClick?: () => void
}
export interface ListProps extends HTMLAttributes<HTMLUListElement> {
  /** 数据 */
  items: readonly ListItem[]
  /** 没有数据时显示的内容 */
  empty?: ReactNode
}
/** 列表。 */
export function List({ items, empty = <Empty title="还没有内容" />, className, ...rest }: ListProps) {
  if (!items.length) return <>{empty}</>
  return (
    <ul className={cx('mk-list', className)} {...rest}>
      {items.map((x) => {
        const body = <><Skin part="row" />{renderIcon(x.media, 36)}<span className="mk-row-t"><b>{x.title}</b>{x.desc && <small>{x.desc}</small>}</span>{x.extra && <span className="mk-row-x">{x.extra}</span>}</>
        return <li key={x.key}>{x.onClick ? <button type="button" className="mk-row mk-on mk-press" onClick={x.onClick}>{body}</button> : <div className="mk-row mk-on">{body}</div>}</li>
      })}
    </ul>
  )
}

export interface Column<T> {
  /** 字段名，也是列的唯一标识 */
  key: string
  /** 表头 */
  title: ReactNode
  /** 自定义单元格 */
  render?: (row: T) => ReactNode
  /** 对齐 @default 'start' */
  align?: 'start' | 'center' | 'end'
  /** 列宽 */
  width?: number | string
  /** 可排序：true 按字段值，或给比较函数 */
  sort?: boolean | ((a: T, b: T) => number)
}
export interface TableProps<T> extends Omit<HTMLAttributes<HTMLDivElement>, 'onSelect'> {
  /** 列 */
  columns: readonly Column<T>[]
  /** 数据 */
  data: readonly T[]
  /** 每行的唯一标识 */
  rowKey: (row: T) => string
  /** 表格名称，读屏软件会念 */
  caption: string
  /** 初始排序 */
  defaultSort?: { key: string; desc?: boolean }
  /** 已勾选的行；给了才显示勾选列 */
  selected?: readonly string[]
  /** 勾选变化时触发 */
  onSelect?: (keys: string[]) => void
  /** 没有数据时显示的内容 */
  empty?: ReactNode
}
/** 表格。 */
export function Table<T>({ columns, data, rowKey, caption, defaultSort, selected, onSelect, empty = <Empty title="还没有内容" />, className, ...rest }: TableProps<T>) {
  const [sort, setSort] = useState(defaultSort)
  const col = columns.find((c) => c.key === sort?.key)
  const read = (r: T, k: string) => (r as Record<string, unknown>)[k]
  const rows = !sort || !col?.sort ? data : [...data].sort((a, b) => {
    const x = read(a, col.key)
    const y = read(b, col.key)
    const n = typeof col.sort === 'function' ? col.sort(a, b) : typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y), 'zh')
    return sort.desc ? -n : n
  })
  const keys = data.map(rowKey)
  const some = selected?.some((k) => keys.includes(k)) ?? false
  const all = keys.length > 0 && keys.every((k) => selected?.includes(k))
  return (
    <div className={cx('mk-tablebox', className)} {...rest}>
      <table className="mk-table">
        <caption className="mk-sr">{caption}</caption>
        <thead>
          <tr>
            {selected && <th className="mk-pick"><Skin part="thead" className="mk-thead" /><Checkbox aria-label="全选" checked={all} partial={some && !all} onChange={(on) => onSelect?.(on ? keys : [])} /></th>}
            {columns.map((c, i) => {
              const on = sort?.key === c.key
              return (
                <th key={c.key} scope="col" style={{ textAlign: c.align, width: c.width }} aria-sort={c.sort ? (on ? (sort?.desc ? 'descending' : 'ascending') : 'none') : undefined}>
                  {i === 0 && !selected && <Skin part="thead" className="mk-thead" />}
                  {c.sort ? <button type="button" onClick={() => setSort(!on ? { key: c.key } : sort?.desc ? undefined : { key: c.key, desc: true })}>{c.title}<i aria-hidden="true" data-dir={on ? (sort?.desc ? 'desc' : 'asc') : undefined} /></button> : c.title}
                </th>
              )
            })}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => {
            const k = rowKey(r)
            const on = selected?.includes(k)
            return (
              <tr key={k} data-on={on || undefined}>
                {selected && <td className="mk-pick"><Checkbox aria-label={`选择 ${k}`} checked={on} onChange={(v) => onSelect?.(v ? [...selected, k] : selected.filter((x) => x !== k))} /></td>}
                {columns.map((c) => <td key={c.key} style={{ textAlign: c.align }}>{c.render ? c.render(r) : (read(r, c.key) as ReactNode)}</td>)}
              </tr>
            )
          })}
        </tbody>
      </table>
      {!rows.length && empty}
    </div>
  )
}

// ---------- 时间轴 ----------

export interface TimelineItem {
  /** 时间 */
  time?: ReactNode
  /** 标题 */
  title: ReactNode
  /** 详情 */
  desc?: ReactNode
  /** 用图标代替圆点 */
  icon?: IconLike
  /** 状态：完成、进行中、未开始 @default 'done' */
  state?: 'done' | 'now' | 'todo'
}
export interface TimelineProps extends HTMLAttributes<HTMLOListElement> {
  /** 事件，从早到晚 */
  items: readonly TimelineItem[]
}
/** 时间轴。 */
export function Timeline({ items, className, ...rest }: TimelineProps) {
  return (
    <ol className={cx('mk-timeline', className)} {...rest}>
      {items.map((x, i) => (
        <li key={i} data-state={x.state ?? 'done'}>
          <span className="mk-tl-d">{x.icon ? renderIcon(x.icon, 28) : <Art part={`step-${x.state ?? 'done'}`} size={22} />}</span>
          <div>{x.time && <time>{x.time}</time>}<b>{x.title}</b>{x.desc && <p>{x.desc}</p>}</div>
        </li>
      ))}
    </ol>
  )
}

// ---------- 走马灯 ----------

export interface CarouselProps extends HTMLAttributes<HTMLElement> {
  /** 名称，读屏软件会念 */
  label: string
  /** 自动切换的间隔毫秒，0 表示不自动 @default 5000 */
  interval?: number
  /** 切换时触发 */
  onSlide?: (i: number) => void
}
/** 走马灯：每个子元素是一页。鼠标移入、键盘聚焦或系统要求减少动效时停止自动切换。 */
export function Carousel({ label, interval = 5000, onSlide, className, children, ...rest }: CarouselProps) {
  const pages = Children.toArray(children)
  const n = pages.length
  const [at, setAt] = useState(0)
  const [held, setHeld] = useState(false)
  const [paused, setPaused] = useState(false)
  const calm = useReducedMotion()
  const from = useRef<number | null>(null)
  const go = useEvent((i: number) => { const j = (i + n) % n; setAt(j); onSlide?.(j) })
  const auto = interval > 0 && n > 1 && !calm
  useEffect(() => {
    if (!auto || held || paused) return
    const t = setInterval(() => { if (!document.hidden) go(at + 1) }, interval)
    return () => clearInterval(t)
  }, [auto, held, paused, at, interval, go])
  const swipe = (e: PointerEvent) => {
    if (from.current === null) return
    const d = e.clientX - from.current
    from.current = null
    if (Math.abs(d) > 40) go(at + (d < 0 ? 1 : -1))
  }
  return (
    <section aria-roledescription="走马灯" aria-label={label} className={cx('mk-carousel', className)} {...rest}
      onPointerEnter={() => setHeld(true)} onPointerLeave={() => setHeld(false)} onFocus={() => setHeld(true)} onBlur={() => setHeld(false)}
      onKeyDown={(e) => {
        const mine = !(e.target as HTMLElement).closest('input, textarea, [contenteditable], [role=slider], [role=tab], [role=combobox]') // 里面的控件自己要用方向键
        if (mine && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); go(at + (e.key === 'ArrowLeft' ? -1 : 1)) }
      }}>
      <div className="mk-car-v" onPointerDown={(e) => { if (e.isPrimary) from.current = e.clientX }} onPointerUp={swipe} onPointerCancel={() => { from.current = null }}>
        <div className="mk-car-t" style={{ transform: `translateX(${-100 * at}%)` }} aria-live={auto && !held && !paused ? 'off' : 'polite'}>
          {pages.map((p, i) => <div key={i} role="group" aria-roledescription="页" aria-label={`第 ${i + 1} 页，共 ${n} 页`} {...inertWhen(i !== at)}>{p}</div>)}
        </div>
      </div>
      {n > 1 && (
        <>
          <button type="button" className="mk-arrow mk-press mk-car-l" aria-label="上一页" onClick={() => go(at - 1)}><Art part="arrow" size={34} /></button>
          <button type="button" className="mk-arrow mk-press mk-car-r" data-flip aria-label="下一页" onClick={() => go(at + 1)}><Art part="arrow" size={34} /></button>
          <div className="mk-car-d">
            {pages.map((_, i) => <button key={i} type="button" aria-label={`第 ${i + 1} 页`} aria-current={i === at || undefined} onClick={() => go(i)}><Art part={i === at ? 'step-now' : 'step-todo'} size={i === at ? 18 : 14} /></button>)}
            {auto && (
              <button type="button" className="mk-car-p" aria-label={paused ? '继续自动播放' : '暂停自动播放'} onClick={() => setPaused(!paused)}>
                <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d={paused ? 'M3 1.5v9l7-4.5z' : 'M2.5 1.5h2.6v9H2.5zM6.9 1.5h2.6v9H6.9z'} fill="currentColor" /></svg>
              </button>
            )}
          </div>
        </>
      )}
    </section>
  )
}

// ---------- 小件 ----------

export interface EmptyProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  /** 一句话说明现状 */
  title: ReactNode
  /** 换一张插画 */
  illus?: IllusName
  /** 换成一段会动的，比如玩毛线的黑猫 cat-yarn；这一版没有时还是用图 */
  clip?: ClipName
  /** 尺寸 @default 'md' */
  size?: Size
}
/** 空状态。子元素放下一步的操作。 */
export function Empty({ title, illus, clip, size = 'md', className, children, ...rest }: EmptyProps) {
  const { has } = useKit()
  const px = { sm: 64, md: 96, lg: 140 }[size]
  return <div className={cx('mk-empty', className)} {...rest}>{clip && has(`a-${clip}`) ? <Clip name={clip} size={px} /> : illus ? <Illus name={illus} size={px} /> : <Art part="empty" size={px} />}<b>{title}</b>{children}</div>
}

export interface StatisticProps extends HTMLAttributes<HTMLDivElement> {
  /** 名称 */
  label: ReactNode
  /** 数值 */
  value: number
  /** 前面的图标 */
  icon?: IconLike
  /** 单位 */
  unit?: ReactNode
  /** 相比上期的变化，正数为涨 */
  trend?: number
  /** 小数位 @default 0 */
  digits?: number
}
/** 统计数字：数值变化时滚动过去。 */
export function Statistic({ label, value, icon, unit, trend, digits = 0, className, ...rest }: StatisticProps) {
  const calm = useReducedMotion()
  const [shown, setShown] = useState(value)
  const from = useRef(value)
  useEffect(() => {
    if (calm || from.current === value) { from.current = value; setShown(value); return }
    const a = from.current
    const start = performance.now()
    let id = requestAnimationFrame(function run(t) {
      const p = Math.min(1, (t - start) / 700)
      from.current = a + (value - a) * (1 - (1 - p) ** 3)
      setShown(from.current)
      if (p < 1) id = requestAnimationFrame(run)
      else from.current = value
    })
    return () => cancelAnimationFrame(id)
  }, [value, calm])
  const text = (v: number) => v.toLocaleString('zh-CN', { minimumFractionDigits: digits, maximumFractionDigits: digits })
  return (
    <div className={cx('mk-stat', className)} {...rest}>
      <span>{label}</span>
      <b>{renderIcon(icon, 32)}<span aria-hidden="true">{text(shown)}</span><span className="mk-sr">{text(value)}</span>{unit && <small>{unit}</small>}</b>
      {trend !== undefined && <small data-up={trend >= 0 || undefined}>{trend >= 0 ? '▲ 涨' : '▼ 跌'} {Math.abs(trend)}%</small>}
    </div>
  )
}

export interface PictureProps extends ImgHTMLAttributes<HTMLImageElement> {
  /** 图片说明 */
  alt: string
  /** 宽高比，比如 '16 / 9' */
  ratio?: string
}
/** 图片：加载中占位，失败时显示说明文字。 */
export function Picture({ alt, ratio, className, style, ...rest }: PictureProps) {
  const [state, setState] = useState<'wait' | 'ok' | 'bad'>('wait')
  const el = useRef<HTMLImageElement>(null)
  useIso(() => { const i = el.current; if (i?.complete) setState(i.naturalWidth ? 'ok' : 'bad') }, [rest.src])
  return (
    <span className={cx('mk-pic', className)} data-state={state} style={{ aspectRatio: ratio, ...style }}>
      <img ref={el} alt={alt} {...rest} onLoad={(e) => { setState('ok'); rest.onLoad?.(e) }} onError={(e) => { setState('bad'); rest.onError?.(e) }} />
      {state === 'bad' && <span><Art part="empty" size={56} />{alt}</span>}
    </span>
  )
}

export interface StickerProps extends Omit<ArtProps, 'part'> {
  /** 贴纸名 */
  name: StickerName
  /** 最长边的像素数 @default 96 */
  size?: number
  /** 歪着贴，单位是度 @default 0 */
  tilt?: number
}
/** 贴纸。 */
export function Sticker({ name, size = 96, tilt = 0, label, style, ...rest }: StickerProps) {
  const { edition } = useKit()
  return <Art part={`t-${name}`} size={size} label={(label ?? artLabel(edition, `t-${name}`)) || undefined} style={tilt ? { rotate: `${tilt}deg`, ...style } : style} {...rest} />
}

export interface PostcardProps extends HTMLAttributes<HTMLElement> {
  /** 哪一张。页游是官方明信片，手游是剧情照片和明信片 */
  name: PostcardName
  /** 画面宽度 @default 320 */
  width?: number
  /** 写给谁 */
  to?: string
  /** 署名 */
  from?: string
  /** 留言 */
  children?: ReactNode
}
/** 明信片：上面是官方画面，下面写留言。 */
export function Postcard({ name, width = 320, to, from, className, style, children, ...rest }: PostcardProps) {
  const { edition } = useKit()
  return (
    <figure className={cx('mk-postcard', `k-${edition}`, className)} style={{ '--w': `${width}px`, ...style } as CSSProperties} {...rest}>
      <Art part={`c-${name}`} size={width} label={artLabel(edition, `c-${name}`)} />
      {(to || from || children) && <figcaption>{to && <b>{to}：</b>}<span>{children}</span>{from && <i>{from}</i>}</figcaption>}
    </figure>
  )
}

export interface CoverProps extends Omit<ArtProps, 'part'> {
  /** 哪一本。页游是书和手册，手游是剧情章节、职业卡和魔法书 */
  name: CoverName
  /** 最长边的像素数 @default 220 */
  size?: number
}
/** 封面。 */
export function Cover({ name, size = 220, label, className, ...rest }: CoverProps) {
  const { edition } = useKit()
  return <Art part={`b-${name}`} size={size} label={(label ?? artLabel(edition, `b-${name}`)) || undefined} className={cx('mk-cover', className)} {...rest} />
}

export interface SkeletonProps extends HTMLAttributes<HTMLDivElement> {
  /** 正在加载；为 false 时显示子元素 @default true */
  loading?: boolean
  /** 文字行数 @default 3 */
  lines?: number
  /** 带头像位 @default false */
  avatar?: boolean
  /** 读屏软件念的文字 @default '内容加载中' */
  label?: string
}
/** 骨架屏。 */
export function Skeleton({ loading = true, lines = 3, avatar = false, label = '内容加载中', className, children, ...rest }: SkeletonProps) {
  if (!loading) return <>{children}</>
  return (
    <div role="status" className={cx('mk-skel', className)} {...rest}>
      <span className="mk-sr">{label}</span>
      {avatar && <i className="mk-skel-a" />}
      <div aria-hidden="true">{Array.from({ length: lines }, (_, i) => <i key={i} style={{ width: i === lines - 1 && lines > 1 ? '62%' : i === 0 ? '92%' : '100%' }} />)}</div>
    </div>
  )
}

// ---------- 文字提示与气泡卡片 ----------

export interface TooltipProps {
  /** 提示文字 */
  text: ReactNode
  /** 被提示的元素，要能聚焦 */
  children: ReactElement<Record<string, unknown>>
  /** 方向 @default 'top' */
  side?: Side
  /** 一直显示 */
  open?: boolean
}
/** 文字提示：移入或聚焦时出现。 */
export function Tooltip({ text, children, side = 'top', open }: TooltipProps) {
  const [on, setOn] = useState(false)
  const id = useId()
  const box = useRef<HTMLSpanElement>(null)
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined)
  const set = (v: boolean, wait = 0) => { clearTimeout(timer.current); timer.current = setTimeout(() => setOn(v), wait) }
  useEffect(() => () => clearTimeout(timer.current), [])
  const show = open ?? on
  return (
    <span ref={box} className="mk-anchor" onPointerEnter={(e) => { if (e.pointerType !== 'touch') set(true, 120) }} onPointerLeave={() => set(false, 80)}
      onFocus={(e) => { if ((e.target as HTMLElement).matches(':focus-visible')) set(true) }} onBlur={() => set(false)}>
      {cloneElement(children, { 'aria-describedby': show ? id : undefined })}
      {show && <Float anchor={box} side={side} align="center" gap={9} role="tooltip" id={id} className="mk-tip mk-on" onDismiss={(why) => { if (why === 'escape') setOn(false) }}><Skin part="tip" />{text}<Beak /></Float>}
    </span>
  )
}
/** 气泡尖角：朝向锚点，颜色跟着提示底色走。 */
const Beak = () => <svg className="mk-beak" viewBox="0 0 18 10" width="18" height="10" aria-hidden="true"><path d="M1 0 9 9 17 0" /></svg>

export interface PopoverProps {
  /** 弹出的内容；函数形式可以拿到关闭方法 */
  content: ReactNode | ((close: () => void) => ReactNode)
  /** 触发元素 */
  children: ReactElement<Record<string, unknown>>
  /** 标题 */
  title?: ReactNode
  /** 方向 @default 'bottom' */
  side?: Side
  /** 对齐 @default 'center' */
  align?: 'start' | 'center' | 'end'
  /** 是否打开（受控） */
  open?: boolean
  /** 打开关闭时触发 */
  onOpenChange?: (open: boolean) => void
  /** 弹层的名字，读屏软件会念 @default '更多内容' */
  label?: string
}
/** 气泡卡片：点击弹出，可以放任意内容。 */
export function Popover({ content, children, title, side = 'bottom', align = 'center', open, onOpenChange, label = '更多内容' }: PopoverProps) {
  const [on, set] = useValue(open, false, onOpenChange)
  const box = useRef<HTMLSpanElement>(null)
  const pop = useRef<HTMLDivElement>(null)
  const id = useId()
  const close = useCallback(() => { set(false); box.current?.querySelector<HTMLElement>('[aria-haspopup]')?.focus() }, [set])
  useEffect(() => { if (on) (pop.current?.querySelector<HTMLElement>('[data-autofocus], input:not([type=hidden]), button, a[href], [tabindex="0"]') ?? pop.current)?.focus() }, [on])
  return (
    <span ref={box} className="mk-anchor">
      {cloneElement(children, { 'aria-haspopup': 'dialog', 'aria-expanded': on, 'aria-controls': on ? id : undefined, onClick: () => set(!on) })}
      {on && (
        <Float ref={pop} anchor={box} side={side} align={align} gap={10} id={id} role="dialog" aria-label={typeof title === 'string' ? title : label} tabIndex={-1} className="mk-pop mk-pad mk-on"
          onDismiss={(why) => (why === 'escape' ? close() : set(false))}>
          <Skin part="panel" />
          {title && <b className="mk-pop-h">{title}</b>}
          {typeof content === 'function' ? content(close) : content}
        </Float>
      )}
    </span>
  )
}

// ---------- 滚动区 ----------

export interface ScrollAreaProps extends HTMLAttributes<HTMLDivElement> {
  /** 高度 @default 220 */
  height?: number | string
  /** 名称，读屏软件会念 */
  label: string
}
/** 滚动区：用原版滚动条。 */
export const ScrollArea = forwardRef<HTMLDivElement, ScrollAreaProps>(function ScrollArea({ height = 220, label, className, style, children, ...rest }, ref) {
  const { edition, has } = useKit()
  const view = useRef<HTMLDivElement | null>(null)
  const rail = useRef<HTMLDivElement>(null)
  const [bar, setBar] = useState({ size: 1, at: 0 })
  const drag = useRef<{ y: number; top: number } | null>(null)
  const sync = useCallback(() => {
    const v = view.current
    if (!v) return
    const size = v.clientHeight / v.scrollHeight
    setBar({ size, at: v.scrollHeight > v.clientHeight ? v.scrollTop / (v.scrollHeight - v.clientHeight) : 0 })
  }, [])
  useIso(() => {
    const v = view.current
    if (!v) return
    sync()
    const ro = new ResizeObserver(sync)
    ro.observe(v)
    if (v.firstElementChild) ro.observe(v.firstElementChild)
    return () => ro.disconnect()
  }, [sync])
  const nudge = (d: number) => view.current?.scrollBy({ top: d, behavior: 'smooth' })
  const need = bar.size < 0.995
  const h = `${Math.max(bar.size * 100, 14)}%`
  return (
    <div className={cx('mk-scroll', `k-${edition}`, className)} style={{ height, ...style }} data-need={need || undefined} {...rest}>
      <div ref={(n) => { view.current = n; if (typeof ref === 'function') ref(n); else if (ref) ref.current = n }} className="mk-scroll-v" role="region" aria-label={label} tabIndex={0} onScroll={sync}><div>{children}</div></div>
      {need && (
        <div className="mk-bar" aria-hidden="true">
          {has('scroll-tri') && <button type="button" tabIndex={-1} onClick={() => nudge(-60)}>{has('scroll-box') && <Art part="scroll-box" />}<Art part="scroll-tri" /></button>}
          <div ref={rail} className="mk-bar-r mk-on" onPointerDown={(e) => {
            const v = view.current
            const r = rail.current?.getBoundingClientRect()
            if (!v || !r) return
            e.preventDefault()
            e.currentTarget.setPointerCapture(e.pointerId)
            const thumb = r.height * Math.max(bar.size, 0.14)
            const top = bar.at * (r.height - thumb)
            const y = e.clientY - r.top
            if (y < top || y > top + thumb) v.scrollTop = ((y - thumb / 2) / (r.height - thumb)) * (v.scrollHeight - v.clientHeight)
            drag.current = { y: e.clientY, top: v.scrollTop }
          }} onPointerMove={(e) => {
            const v = view.current
            const r = rail.current?.getBoundingClientRect()
            if (!drag.current || !v || !r) return
            v.scrollTop = drag.current.top + ((e.clientY - drag.current.y) / (r.height * (1 - Math.max(bar.size, 0.14)))) * (v.scrollHeight - v.clientHeight)
          }} onPointerUp={() => { drag.current = null }} onPointerCancel={() => { drag.current = null }}>
            <Skin part="scroll-track" />
            <span className="mk-bar-t mk-on" style={{ height: h, top: `calc(${bar.at} * (100% - ${h}))` }}><Skin part="scroll-thumb" /><Art part="scroll-grip" /></span>
          </div>
          {has('scroll-tri') && <button type="button" tabIndex={-1} className="mk-flipy" onClick={() => nudge(60)}>{has('scroll-box') && <Art part="scroll-box" />}<Art part="scroll-tri" /></button>}
        </div>
      )}
    </div>
  )
})

