import {
  createContext, forwardRef, useCallback, useContext, useEffect, useImperativeHandle, useLayoutEffect, useMemo, useRef, useState, version,
  type CSSProperties, type HTMLAttributes, type KeyboardEvent as ReactKey, type ReactNode, type RefObject,
  useSyncExternalStore,
} from 'react'
import type { RigPlayer } from './rig'
import { artLabels, moodLabels, npcTitles, ownLabels, partSets, type EmoteName, type IconName, type IllusName, type NpcMood, type NpcName, type SceneName } from './parts'

/** 界面版本：页游方正、页游圆润、手游、摩尔勇士。 */
export type Edition = 'boxy' | 'round' | 'mobile' | 'hero'
export const editions: readonly { id: Edition; name: string }[] = [
  { id: 'boxy', name: '方正版' },
  { id: 'round', name: '圆润版' },
  { id: 'mobile', name: '手游版' },
  { id: 'hero', name: '勇士版' },
]
export type Size = 'sm' | 'md' | 'lg'
/** 按键色调。 */
export type Tone = 'primary' | 'secondary' | 'info' | 'success' | 'warning' | 'danger' | 'cream' | 'pink' | 'festive'
/** 提示类组件的语气。 */
export type Mood = 'info' | 'success' | 'warning' | 'danger'
/** 标签与进度条的颜色。 */
export type Hue = 'main' | 'green' | 'blue' | 'pink' | 'violet' | 'orange'

export const cx = (...a: (string | false | null | undefined)[]) => a.filter(Boolean).join(' ')
export const clamp = (v: number, lo: number, hi: number) => Math.min(Math.max(v, lo), hi)

const prefix = { page: 'mkp', boxy: 'mkb', round: 'mkr', mobile: 'mkm', hero: 'mkh' } as const
const own = Object.fromEntries(Object.entries(partSets).map(([k, v]) => [k, new Set(v.split(' '))])) as unknown as Record<keyof typeof prefix, Set<string>>

/** 某版的部件类名；这一版没有该部件时返回 undefined。页游两版共用一部分件，手游和勇士各自独立。 */
export function partClass(edition: Edition, part: string): string | undefined {
  if (own[edition].has(part)) return `${prefix[edition]}-${part}`
  return edition === 'boxy' || edition === 'round' ? (own.page.has(part) ? `mkp-${part}` : undefined) : undefined
}
/** 列出某版的部件名，可按前缀筛选（i- 图标，e- 表情，x- 插画）。 */
export function partList(edition: Edition, startsWith = ''): string[] {
  const all = edition === 'boxy' || edition === 'round' ? [...own[edition], ...[...own.page].filter((n) => !own[edition].has(n))] : [...own[edition]]
  return all.filter((n) => n.startsWith(startsWith))
}

export interface KitInfo {
  /** 当前版本 */
  edition: Edition
  /** 要不要播放原版动画 */
  motion: boolean
  /** 这一版有没有某个部件 */
  has: (part: string) => boolean
  /** 部件类名 */
  cls: (part: string) => string | undefined
}
const info = (edition: Edition, motion = true): KitInfo => ({ edition, motion, has: (p) => Boolean(partClass(edition, p)), cls: (p) => partClass(edition, p) })
export const KitContext = createContext<KitInfo>(info('boxy'))
export const useKit = () => useContext(KitContext)
export const useKitInfo = (edition: Edition, motion: boolean) => useMemo(() => info(edition, motion), [edition, motion])

// ---------- 原件 ----------

/** 原件底板：铺在父元素底下，九宫格拉伸。父元素要有 mk-on 类。 */
export function Skin({ part, className, style }: { part: string; className?: string; style?: CSSProperties }) {
  const c = useKit().cls(part)
  return c ? <span aria-hidden="true" className={cx('mk-skin', c, className)} style={style} /> : null
}

export interface ArtProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'children'> {
  /** 部件名 */
  part: string
  /** 最长边的像素数；不给就用原件的自然尺寸 */
  size?: number
  /** 给读屏软件的名字；不给表示纯装饰 */
  label?: string
  /** 播放原版动画；这张图没有动画时照常显示 @default false */
  live?: boolean
  /** 叠在图上的内容 */
  children?: ReactNode
}
/** 原件图形：保持原比例显示。 */
export const Art = forwardRef<HTMLSpanElement, ArtProps>(function Art({ part, size, label, live = false, className, style, children, ...rest }, ref) {
  const c = useKit().cls(part)
  if (!c) return null
  return (
    <span ref={ref} {...rest} {...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true })}
      className={cx('mk-art', size !== undefined && 'mk-fit', c, className)}
      style={size !== undefined ? ({ '--s': `${size}px`, ...style } as CSSProperties) : style}>{live && <Motion />}{children}</span>
  )
})

// ---------- 会动的原件 ----------

/** 读成文字；存成 gzip 的先解开（看开头两个字节，服务器已经替你解过的照样能读）。 */
export async function unzip(r: Response): Promise<string> {
  if (!r.ok) throw new Error(String(r.status))
  const b = await r.arrayBuffer()
  const [x, y] = new Uint8Array(b, 0, 2)
  return x === 0x1f && y === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text() : new TextDecoder().decode(b)
}
const texts = new Map<string, Promise<string>>()
/** 取动图的源码；同一张只取一次。 */
export function source(url: string): Promise<string> {
  let got = texts.get(url)
  if (!got) {
    got = fetch(url).then(unzip)
    got.catch(() => texts.delete(url))
    texts.set(url, got)
    if (texts.size > 80) texts.delete(texts.keys().next().value as string)
  }
  return got
}

export interface MotionProps {
  /** 动作的部件类名；不给就用父元素那张图自己的动画 */
  cls?: string
  /** 换一个值就从头再播 */
  run?: unknown
  /** 本来只播一遍的也循环播 @default false */
  loop?: boolean
  /** 播完一遍时触发；一直循环的不触发 */
  onEnd?: () => void
}
/**
 * 动图层：放在 Art 里面，加载好以后盖掉静止图，按原件的注册点对齐，动作幅度大的会画到外面去。
 * 只播一遍的（样式里有 --md）每次都从头播：浏览器里同一个地址的动图共用一条时间轴，所以另开一个临时地址。
 */
export function Motion({ cls, run, loop = false, onEnd }: MotionProps) {
  const el = useRef<HTMLElement>(null)
  const { motion } = useKit()
  const calm = useReducedMotion()
  const end = useEvent(onEnd)
  const off = !motion || calm
  useIso(() => {
    const i = el.current
    const box = i?.parentElement
    if (!i || !box) return
    const css = getComputedStyle(i)
    const url = /url\("?(.*?)"?\)$/.exec(css.backgroundImage)?.[1]
    const once = loop ? 0 : parseFloat(css.getPropertyValue('--md')) * 1000 || 0
    let alive = true
    let temp = ''
    let timer = 0
    const done = () => { timer = window.setTimeout(() => alive && end(), once) }
    if (off || !url) {
      if (once) done()
      return () => { alive = false; clearTimeout(timer) }
    }
    const show = () => { if (alive) { i.dataset.on = ''; box.dataset.live = '' } }
    if (once) {
      delete i.dataset.on
      box.dataset.live = '' // 静止图先藏起来，免得开播前闪一下
      source(url).then((svg) => {
        if (!alive) return
        temp = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }))
        i.style.backgroundImage = `url("${temp}")`
        show()
      }, show).then(() => alive && done())
    } else {
      const img = new Image()
      img.onload = show
      img.src = url
    }
    return () => {
      alive = false
      clearTimeout(timer)
      i.style.backgroundImage = ''
      if (temp) setTimeout(URL.revokeObjectURL, 1000, temp) // 样式还没重算完就回收，浏览器会再去取一次
      delete i.dataset.on
      if (!box.querySelector(':scope > [data-on]')) delete box.dataset.live
    }
  }, [cls, run, loop, off, end])
  return <i ref={el} aria-hidden="true" className={cx('mk-motion', cls)} />
}

export interface IconProps extends Omit<ArtProps, 'part'> {
  /** 图标名 */
  name: IconName
  /** 最长边的像素数 @default 24 */
  size?: number
}
/** 图标。 */
export const Icon = forwardRef<HTMLSpanElement, IconProps>(function Icon({ name, size = 24, ...rest }, ref) {
  return <Art ref={ref} part={`i-${name}`} size={size} {...rest} className={cx('mk-sq', rest.className)} />
})

export interface EmoteProps extends Omit<ArtProps, 'part'> {
  /** 表情名 */
  name: EmoteName
  /** 最长边的像素数 @default 36 */
  size?: number
  /** 播放原版动画 @default true */
  live?: boolean
}
/** 表情：页游和勇士的原版表情会动。 */
export function Emote({ name, size = 36, live = true, label, ...rest }: EmoteProps) {
  const { edition } = useKit()
  return <Art part={`e-${name}`} size={size} live={live} label={(label ?? artLabel(edition, `e-${name}`)) || undefined} {...rest} className={cx('mk-sq', rest.className)} />
}

export interface IllusProps extends Omit<ArtProps, 'part'> {
  /** 插画名 */
  name: IllusName
  /** 最长边的像素数 @default 120 */
  size?: number
}
/** 角色与场景插画。 */
export function Illus({ name, size = 120, ...rest }: IllusProps) {
  return <Art part={`x-${name}`} size={size} {...rest} />
}

/** 手游角色的骨骼动画层：放在立绘里面，取到以后盖掉静止图。样式里没有骨架的（--rig）什么也不画。 */
function Rig({ action }: { action: string }) {
  const el = useRef<HTMLCanvasElement>(null)
  const want = useRef(action)
  const player = useRef<RigPlayer>(undefined)
  useIso(() => {
    const page = el.current
    const box = page?.parentElement
    const [bones, skin] = page ? [urlOf(page, '--rig'), urlOf(page, '--rigt')] : []
    if (!page || !box || !bones || !skin) return
    let alive = true
    const off = whenNear(box, () => void import('./rig').then((m) => m.rig(page, bones, skin, want.current)).then((p) => {
      if (!alive) return p.stop()
      player.current = p
      p.play(want.current)
      box.dataset.live = ''
    }, () => {}))
    return () => { alive = false; off(); player.current?.stop(); player.current = undefined; delete box.dataset.live }
  }, [])
  useEffect(() => { want.current = action; player.current?.play(action) }, [action])
  return <canvas ref={el} aria-hidden="true" className="mk-rig" />
}

const moodKeys = Object.keys(moodLabels) as NpcMood[]
const bare = new RegExp(`^[nh]-|-(${moodKeys.join('|')})$`, 'g')
/** 某版有哪些角色。 */
export const npcNames = (edition: Edition) => [...new Set([...partList(edition, 'n-'), ...partList(edition, 'h-')].map((p) => p.replace(bare, '')))] as NpcName[]
const titled = (edition: Edition) => npcTitles[edition === 'mobile' || edition === 'hero' ? edition : 'page']
/** 这一版里由谁出场：有这位就是这位，没有就固定换成另一位有名字的，同一个名字每次换到的都一样。 */
export function npcIn(edition: Edition, name: NpcName): NpcName {
  if (partClass(edition, `n-${name}`) || partClass(edition, `h-${name}`)) return name
  const all = Object.keys(titled(edition)).filter((n) => partClass(edition, `n-${n}`)) as NpcName[]
  const cast = all.filter((n) => partClass(edition, `n-${n}-happy`) && !(edition === 'hero' && +n > 60)) // 有表情的才是有戏份的角色；勇士 60 号以后多是怪物和路人
  const pool = cast.length ? cast : all
  return pool.length ? pool[[...name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 9973, 7) % pool.length] : name
}
/** 某个角色在这一版有哪些表情，第一个总是平常。 */
export const npcMoods = (edition: Edition, name: NpcName) => moodKeys.filter((m) => m === 'normal' || partClass(edition, `n-${npcIn(edition, name)}-${m}`))
/** 角色在这一版里的中文名，个别人两边叫法不同。 */
export const npcLabel = (edition: Edition, name: NpcName) => titled(edition)[npcIn(edition, name)] ?? name
/** 图标、表情、插画、场景这些图在某一版叫什么；代号带前缀，例如 i-candy、s-beach；没有这张图就是空的。 */
export const artLabel = (edition: Edition, code: string) => ownLabels[edition]?.[code] ?? artLabels[code] ?? ''

export interface NpcProps extends Omit<ArtProps, 'part'> {
  /** 角色 */
  name: NpcName
  /** 最长边的像素数 @default 160 */
  size?: number
  /** 表情；这个角色没有该表情时用平常的 @default 'normal' */
  mood?: NpcMood
  /** 只要头像 @default false */
  head?: boolean
  /** 正在说话：手游角色会张嘴、做说话的动作 @default false */
  talking?: boolean
  /** 手游角色照原版动起来：呼吸、眨眼，每种表情有自己的动作 @default true */
  live?: boolean
}
/** 角色立绘。这一版没有这位时，固定由另一位出场。 */
export function Npc({ name, mood = 'normal', head = false, talking = false, live = true, size = 160, className, ...rest }: NpcProps) {
  const { edition, motion, has } = useKit()
  const calm = useReducedMotion()
  const who = npcIn(edition, name)
  const body = `n-${who}`, felt = `${body}-${mood}`, icon = `h-${who}`
  if (!has(body)) return <Art part={has(icon) ? icon : 'x-face'} size={size} className={className} {...rest} />
  const own = has(felt) && partClass(edition, felt)
  // 手游的表情是叠在全身图上的脸部补丁；页游和勇士每个表情是整张图，叠在平常那张的位置上，比例不变、人不挪位
  if (edition === 'mobile') {
    return (
      <Art part={body} size={size} className={cx(own && 'mk-face', own, head && 'mk-bust', className)} {...rest}>
        {live && motion && !calm && !head && <Rig key={who} action={mood === 'normal' ? (talking ? 'talk' : 'idle') : talking ? `${mood}-talk` : mood} />}
      </Art>
    )
  }
  if (head) return <Art part={own ? felt : body} size={size} className={cx('mk-bust', className)} {...rest} />
  return <Art part={body} size={size} className={className} {...rest}>{own && <i className={cx('mk-felt', own)} />}</Art>
}

export interface SceneProps extends HTMLAttributes<HTMLDivElement> {
  /** 场景名 */
  name: SceneName
  /** 高度像素 @default 320 */
  height?: number | string
  /** 画面对齐位置，写法同 background-position @default 'center' */
  focus?: string
  /** 原版会动的地方要不要动 @default true */
  live?: boolean
}
/** 场景：铺满的背景图，上面可以放角色和内容。页游和勇士的场景照原版会动。这一版没有该场景时用第一张。 */
export const Scene = forwardRef<HTMLDivElement, SceneProps>(function Scene({ name, height = 320, focus = 'center', live = true, className, style, ...rest }, ref) {
  const { edition, motion, cls } = useKit()
  const calm = useReducedMotion()
  return <div ref={ref} data-live={(live && motion && !calm) || undefined} className={cx('mk-scene', cls(`s-${name}`) ?? cls(partList(edition, 's-')[0]), className)} style={{ height, backgroundPosition: focus, ...style }} {...rest} />
})

// ---------- 会做动作的角色 ----------

/** 八个方向；没有存右边三个方向的，由左边的翻过来。 */
export type Direction = 'down' | 'leftdown' | 'left' | 'leftup' | 'up' | 'rightup' | 'right' | 'rightdown'

/** 动作图开头记着每个动作的范围：左、上、宽、高，只播一遍的后面还有秒数。 */
const range = (svg: string, name: string) => new RegExp(` data-${name}="([^"]*)"`).exec(svg.slice(0, 4000))?.[1].split(' ').map(Number)
/** 颜色换成染色矩阵，算法同原版：每个通道乘以 值÷256。 */
const dyeing = (color: string) => {
  const n = parseInt(color.replace('#', '').replace(/^(.)(.)(.)$/, '$1$1$2$2$3$3'), 16)
  const [r, g, b] = [n >> 16, n >> 8, n].map((v) => ((v & 255) / 256).toFixed(3))
  return `${r} 0 0 0 0 0 ${g} 0 0 0 0 0 ${b} 0 0 0 0 0 1 0`
}
/** 从动作图里露出一个动作。没有这个动作时返回 undefined。 */
export function pose(svg: string, action: string, { still, dye }: { still?: boolean; dye?: string } = {}) {
  const box = range(svg, action)
  if (!box) return undefined
  const [x, y, w, h, seconds = 0] = box
  let text = svg.replace(/data-a="[^"]*"/, `data-a="${action}"`).replace(/ width="[^"]*" height="[^"]*" viewBox="[^"]*"/, ` width="${w}" height="${h}" viewBox="${x} ${y} ${w} ${h}"`)
  if (dye) text = text.replace(/(class="dye" values=")[^"]*/g, `$1${dyeing(dye)}`)
  if (still) text = text.replace('<style>', '<style>*{animation-play-state:paused!important}')
  return { text, x, y, w, h, seconds }
}
/** 把几层动作图叠成一张：摩尔的身体和衣服各是一个文件，拼进同一张图里动作才能同步。第 at 张定排版范围。 */
export function stack(layers: readonly string[], action: string, at: number): string {
  const base = range(layers[at], 'base') ?? [0, 0, 1, 1]
  const axis = base[0] * 2 + base[2]
  const other = action.replace('right', 'left')
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity]
  const body = layers.map((svg) => {
    const own = range(svg, action)
    const r = own ?? range(svg, other)
    if (!r) return ''
    const x = own ? r[0] : axis - r[0] - r[2]
    x0 = Math.min(x0, x); y0 = Math.min(y0, r[1]); x1 = Math.max(x1, x + r[2]); y1 = Math.max(y1, r[1] + r[3])
    const inner = svg.replace(/^<svg [^>]*>/, `<svg data-a="${own ? action : other}" overflow="visible">`)
    return own ? inner : `<switch transform="matrix(-1 0 0 1 ${axis} 0)">${inner}</switch>` // 每层的样式会藏掉最外层的 g，所以用 switch 来包
  }).join('')
  const seconds = (range(layers[at], action) ?? range(layers[at], other))?.[4]
  const box = `${x0} ${y0} ${x1 - x0} ${y1 - y0}`
  return `<svg data-a="${action}" data-base="${base.join(' ')}" data-${action}="${box}${seconds ? ` ${seconds}` : ''}" xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="${box}">${body}</svg>`
}
/** 取样式里的地址变量。 */
export const urlOf = (el: Element, name = '--a') => /^url\("?(.*?)"?\)$/.exec(getComputedStyle(el).getPropertyValue(name).trim())?.[1]

export interface ActorProps {
  /** 动作名 */
  action: string
  /** 换一个值就从头再做一遍 */
  run?: unknown
  /** 染色，#rrggbb；只对能染色的角色有效 */
  dye?: string
  /** 动作图的内容，自己拼的角色用；不给就取父元素样式里的 --a */
  art?: Promise<string>
  /** 做完一遍时触发；一直循环的动作不触发 */
  onEnd?: () => void
}
/**
 * 动作层：放在带 mk-actor 类的元素里。一个角色的全部动作在同一张图里，取一次就够，换动作只改标记。
 * 按注册点（脚底）对齐，转身、出招时身体不会跳；没有存右边方向的，拿左边的绕中线翻过来。
 */
export function Actor({ action, run, dye, art, onEnd }: ActorProps) {
  const el = useRef<HTMLElement>(null)
  const { motion } = useKit()
  const calm = useReducedMotion()
  const end = useEvent(onEnd)
  const still = !motion || calm
  useIso(() => {
    const host = el.current
    const box = host?.parentElement
    const url = box && urlOf(box)
    if (!host || !box || !(art ?? url)) return
    let alive = true
    let timer = 0
    const stop = whenNear(box, () => void (art ?? source(url as string)).then((svg) => {
      if (!alive) return
      const other = action.replace('right', 'left')
      const got = pose(svg, action, { still, dye }) ?? pose(svg, other, { still, dye })
      const base = range(svg, `base-${/^d\d+/.exec(action)?.[0]}`) ?? range(svg, 'base') // 家具每个朝向各有一个排版框
      if (!got || !base) return
      const flip = !range(svg, action)
      const img = new Image()
      const src = URL.createObjectURL(new Blob([got.text], { type: 'image/svg+xml' }))
      img.alt = ''
      img.draggable = false
      img.style.cssText = `--x:${((flip ? base[0] * 2 + base[2] - got.x - got.w : got.x) - base[0]).toFixed(1)};--y:${(got.y - base[1]).toFixed(1)};--w:${got.w};--h:${got.h};${flip ? 'transform:scaleX(-1)' : ''}`
      img.onload = () => {
        setTimeout(URL.revokeObjectURL, 1000, src)
        if (!alive) return
        host.replaceChildren(img)
        box.style.setProperty('--ax', String(base[0])) // 排版框的左上角在注册点的哪儿：摆进 Room 时按落脚点对齐
        box.style.setProperty('--ay', String(base[1]))
        box.dataset.live = ''
        if (got.seconds) timer = window.setTimeout(() => alive && end(), got.seconds * 1000)
      }
      img.src = src
    }, () => { if (alive) end() }))
    return () => { alive = false; stop(); clearTimeout(timer) }
  }, [action, run, dye, art, still, end])
  return <i ref={el} aria-hidden="true" className="mk-act" />
}

/** 快滚到眼前时才开始：长列表里的角色不用一次全取。返回取消函数。 */
export function whenNear(el: Element, go: () => void): () => void {
  if (typeof IntersectionObserver === 'undefined') { go(); return () => {} }
  const eye = new IntersectionObserver((all) => { if (all.some((e) => e.isIntersecting)) { eye.disconnect(); go() } }, { rootMargin: '240px' })
  eye.observe(el)
  return () => eye.disconnect()
}

/** 只做一遍的动作做完以后回到待机；倒下、收回这类停在最后的样子。返回 (现在该做的动作, 做完时调用)。 */
export function useAct<T extends string>(action: T | undefined, idle: T, hold: readonly T[], run: unknown, onEnd?: () => void): [T | undefined, () => void] {
  const [over, setOver] = useState(false)
  const end = useEvent(onEnd)
  useIso(() => setOver(false), [action, run])
  const done = useCallback(() => { setOver(true); end() }, [end])
  return [over && action && !hold.includes(action) ? idle : action, done]
}

/** 图标位：图标名或任意节点都行。 */
export type IconLike = IconName | Exclude<ReactNode, string>
export const renderIcon = (icon: IconLike | undefined, size: number) =>
  typeof icon === 'string' ? <Icon name={icon as IconName} size={size} /> : icon

// ---------- 状态 ----------

/** 让一块内容不可聚焦、不可点。React 19 认布尔值，18 只认空字符串。 */
export const inertWhen = (on: boolean) => ({ inert: (parseInt(version) >= 19 ? on : on ? '' : undefined) as boolean })

export const useIso = typeof window === 'undefined' ? useEffect : useLayoutEffect

/** 受控与非受控二合一。 */
export function useValue<T>(value: T | undefined, initial: T, onChange?: (v: T) => void): [T, (v: T) => void] {
  const [inner, setInner] = useState(initial)
  const current = value === undefined ? inner : value
  const latest = useRef({ current, onChange, controlled: value !== undefined })
  latest.current = { current, onChange, controlled: value !== undefined }
  const set = useCallback((v: T) => {
    if (Object.is(v, latest.current.current)) return
    if (!latest.current.controlled) setInner(v)
    latest.current.onChange?.(v)
  }, [])
  return [current, set]
}

const CALM = '(prefers-reduced-motion: reduce)'
const watchCalm = (tell: () => void) => { const q = matchMedia(CALM); q.addEventListener('change', tell); return () => q.removeEventListener('change', tell) }
/** 永远拿到最新闭包的稳定函数。 */
export function useEvent<A extends unknown[], R>(fn: ((...a: A) => R) | undefined): (...a: A) => R | undefined {
  const ref = useRef(fn)
  useIso(() => { ref.current = fn })
  return useCallback((...a: A) => ref.current?.(...a), [])
}

export const useReducedMotion = (): boolean => useSyncExternalStore(watchCalm, () => matchMedia(CALM).matches, () => false)

/** 方向键换算成下一个可用下标；不是导航键时返回 undefined。 */
export function stepIndex(e: ReactKey | KeyboardEvent, i: number, n: number, axis: 'x' | 'y' | 'both' = 'both', skip: (i: number) => boolean = () => false): number | undefined {
  const back = (axis !== 'y' && e.key === 'ArrowLeft') || (axis !== 'x' && e.key === 'ArrowUp')
  const next = (axis !== 'y' && e.key === 'ArrowRight') || (axis !== 'x' && e.key === 'ArrowDown')
  if (!n || !(back || next || e.key === 'Home' || e.key === 'End')) return undefined
  const dir = back || e.key === 'End' ? -1 : 1
  let j = e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : i < 0 ? (dir > 0 ? 0 : n - 1) : (i + dir + n) % n
  for (let k = 0; k < n && skip(j); k++) j = (j + dir + n) % n
  return skip(j) ? undefined : j
}

// ---------- 弹层 ----------

export type Side = 'top' | 'bottom' | 'left' | 'right'
const opposite: Record<Side, Side> = { top: 'bottom', bottom: 'top', left: 'right', right: 'left' }
const layers: object[] = [] // 从下到上叠着的弹层；Esc 只关最上面一个

export interface FloatProps extends HTMLAttributes<HTMLDivElement> {
  anchor: RefObject<HTMLElement | null>
  /** 点外面或按 Esc 时触发 */
  onDismiss?: (why: 'outside' | 'escape') => void
  side?: Side
  align?: 'start' | 'center' | 'end'
  gap?: number
  /** 至少和锚点一样宽 */
  match?: boolean
}
/** 贴着锚点的弹层。渲染在浏览器顶层，不会被父元素裁掉；空间不够时自动翻到另一侧。 */
export const Float = forwardRef<HTMLDivElement, FloatProps>(function Float({ anchor, onDismiss, side = 'bottom', align = 'start', gap = 6, match, className, ...rest }, ref) {
  const el = useRef<HTMLDivElement>(null)
  useImperativeHandle(ref, () => el.current as HTMLDivElement)
  const dismiss = useEvent(onDismiss)
  useIso(() => {
    const f = el.current
    const a = anchor.current
    if (!f || !a) return
    if (!f.matches(':popover-open')) f.showPopover?.()
    const place = () => {
      const r = a.getBoundingClientRect()
      const vw = document.documentElement.clientWidth
      const vh = window.innerHeight
      if (match) f.style.minWidth = `${r.width}px`
      f.style.removeProperty('--room')
      const w = f.offsetWidth
      let h = f.offsetHeight
      const upright = side === 'top' || side === 'bottom'
      const room = { top: r.top, bottom: vh - r.bottom, left: r.left, right: vw - r.right }
      const need = (upright ? h : w) + gap + 8
      const s = room[side] < need && room[opposite[side]] > room[side] ? opposite[side] : side
      if (upright) {
        f.style.setProperty('--room', `${Math.max(120, Math.floor(room[s] - gap - 10))}px`) // 放不下时限高，里面滚动
        h = f.offsetHeight
      }
      const along = (lo: number, len: number, own: number, max: number) =>
        clamp(align === 'start' ? lo : align === 'end' ? lo + len - own : lo + (len - own) / 2, 8, Math.max(8, max - own - 8))
      const x = upright ? along(r.left, r.width, w, vw) : s === 'left' ? r.left - gap - w : r.right + gap
      const y = upright ? (s === 'top' ? r.top - gap - h : r.bottom + gap) : along(r.top, r.height, h, vh)
      f.style.left = `${Math.round(x)}px`
      f.style.top = `${Math.round(y)}px`
      f.dataset.side = s
      f.style.setProperty('--tip', `${Math.round(upright ? clamp(r.left + r.width / 2 - x, 16, w - 16) : clamp(r.top + r.height / 2 - y, 14, h - 14))}px`)
    }
    place()
    const ro = new ResizeObserver(place)
    ro.observe(f)
    ro.observe(a)
    window.addEventListener('scroll', place, { capture: true, passive: true })
    window.addEventListener('resize', place)
    return () => {
      ro.disconnect()
      window.removeEventListener('scroll', place, { capture: true })
      window.removeEventListener('resize', place)
    }
  }, [anchor, side, align, gap, match])
  useEffect(() => {
    const me = {}
    layers.push(me)
    const down = (e: PointerEvent) => {
      const t = e.target as Node
      if (!el.current?.contains(t) && !anchor.current?.contains(t)) dismiss('outside')
    }
    const key = (e: KeyboardEvent) => {
      if (e.key !== 'Escape' || layers[layers.length - 1] !== me) return
      e.preventDefault() // 不让外层对话框跟着关
      e.stopPropagation()
      dismiss('escape')
    }
    document.addEventListener('pointerdown', down, true)
    document.addEventListener('keydown', key, true)
    return () => {
      layers.splice(layers.indexOf(me), 1)
      document.removeEventListener('pointerdown', down, true)
      document.removeEventListener('keydown', key, true)
    }
  }, [anchor, dismiss])
  return <div ref={el} popover="manual" className={cx('mk-float', className)} {...rest} />
})

// ---------- 表单项上下文 ----------

export interface FieldInfo { id?: string; labelId?: string; describedBy?: string; invalid?: boolean; required?: boolean; disabled?: boolean }
export const FieldContext = createContext<FieldInfo>({})
/** 控件从外层表单项拿编号、报错状态和说明关联。 */
export function useField(own: { id?: string; invalid?: boolean; disabled?: boolean; required?: boolean }) {
  const f = useContext(FieldContext)
  return {
    id: own.id ?? f.id,
    labelId: f.labelId,
    invalid: own.invalid ?? f.invalid,
    disabled: own.disabled ?? f.disabled,
    required: own.required ?? f.required,
    aria: { 'aria-describedby': f.describedBy, 'aria-invalid': (own.invalid ?? f.invalid) || undefined } as const,
  }
}
