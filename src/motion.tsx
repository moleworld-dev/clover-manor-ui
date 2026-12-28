import { useCallback, useEffect, useRef, useState, type CSSProperties, type HTMLAttributes, type RefObject } from 'react'
import { Art, artLabel, cx, Motion, partList, useEvent, useKit, useReducedMotion, type Edition } from './core'
import { clipSets, clipTimes, type ClipName, type ThrowName } from './parts'

const setOf = (edition: Edition) => (edition === 'boxy' || edition === 'round' ? 'page' : edition)
const seconds = (edition: Edition, name: string) => clipTimes[setOf(edition)]?.[name]

/** 某版的动画片段分哪些组：组代号、组名、这一组有多少段。没有片段的版本是空的。 */
export const clipGroups = (edition: Edition) =>
  Object.entries(clipSets[setOf(edition)] ?? {}).map(([id, [name, clips]]) => ({ id, name, count: clips.split(' ').length }))

/** 某版有哪些动画片段；kind 只要播一遍的（once）或一直循环的（loop），group 只要某一组。投掷物砸中的那些不在里面。 */
export const clipNames = (edition: Edition, kind?: 'once' | 'loop', group?: string) => {
  const sets = clipSets[setOf(edition)] ?? {}
  const all = group ? sets[group]?.[1].split(' ') ?? [] : Object.values(sets).flatMap(([, clips]) => clips.split(' '))
  return all.filter((n) => !kind || (kind === 'once') === Boolean(seconds(edition, n))) as ClipName[]
}

export interface ClipProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'children'> {
  /** 片段名；这一版没有时什么都不显示 */
  name: ClipName
  /** 最长边的像素数；不给就用原件的自然尺寸 */
  size?: number
  /** 是否在播；停着时显示静止画面 @default true */
  playing?: boolean
  /** 本来只播一遍的也循环播 @default false */
  loop?: boolean
  /** 换一个值就从头再播 */
  run?: unknown
  /** 播完一遍时触发；一直循环的不触发 */
  onEnd?: () => void
  /** 给读屏软件的名字；不给表示纯装饰 */
  label?: string
}
/** 动画片段：原版的烟花、升级光柱、沙漏、战斗状态这些会动的小件。只播一遍的播完停在静止画面上。 */
export function Clip({ name, size, playing = true, loop, run, onEnd, label, className, style, ...rest }: ClipProps) {
  const c = useKit().cls(`a-${name}`)
  const [turn, setTurn] = useState({ name, run, playing, over: false })
  if (turn.name !== name || turn.run !== run || turn.playing !== playing) setTurn({ name, run, playing, over: false }) // 换片段、换 run、重新开播都算新的一遍
  const end = useEvent(() => { setTurn((t) => ({ ...t, over: true })); onEnd?.() })
  if (!c) return null
  return (
    <span {...rest} {...(label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true })} className={cx('mk-art mk-clip', size !== undefined && 'mk-fit', c, className)}
      data-playing={playing || undefined} style={size !== undefined ? ({ '--s': `${size}px`, ...style } as CSSProperties) : style}>
      {playing && !turn.over && <Motion run={run} loop={loop} onEnd={end} />}
    </span>
  )
}
/** 片段的中文名。 */
export const clipLabel = (edition: Edition, name: ClipName) => artLabel(edition, `a-${name}`) || name

/** 某版有哪些投掷物。 */
export const throwNames = (edition: Edition) => partList(edition, 'w-').map((n) => n.slice(2)) as ThrowName[]
/** 投掷物的中文名。 */
export const throwLabel = (edition: Edition, name: ThrowName) => artLabel(edition, `w-${name}`) || name

interface Flying { id: number; name: ThrowName; to: { x: number; y: number }; path: Keyframe[]; ms: number; hit?: boolean }

/** 原版的抛物线：弧高是水平距离的三成再加 30 像素，走 40 步起，每步 30 毫秒。 */
function arc(a: { x: number; y: number }, b: { x: number; y: number }) {
  const far = Math.hypot(b.x - a.x, b.y - a.y)
  const steps = 40 + Math.floor(far / 30)
  const rise = Math.abs(a.x - b.x) * 0.3 + 30 - Math.abs(a.y - b.y) / 400
  const mid = (a.x + b.x) / 2
  const lean = (Math.abs(b.y - a.y) / 400) * Math.abs(b.x - mid) * (b.x < a.x ? -1 : 1) * (b.y < a.y ? 1 : -1)
  const top = { x: mid + lean, y: Math.min(a.y, b.y) - rise }
  const at = (t: number, p: number, q: number, r: number) => (1 - t) ** 3 * p + 3 * t * (1 - t) * q + t ** 3 * r // 两个控制点重合的三次曲线
  const path = Array.from({ length: 25 }, (_, i) => ({ translate: `${at(i / 24, a.x, top.x, b.x).toFixed(1)}px ${at(i / 24, a.y, top.y, b.y).toFixed(1)}px` }))
  return { path, ms: steps * 30 }
}

export interface ThrowFieldProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onClick'> {
  /** 扔什么；这一版没有投掷物时点了没有反应 */
  name: ThrowName
  /** 从哪里扔出：横竖各占场地的几成 @default [0.5, 1] */
  from?: readonly [x: number, y: number]
  /** 快慢倍数，1 是原版速度 @default 1 */
  speed?: number
  /** 落地时触发，给出落点（相对场地左上角的像素） */
  onHit?: (point: { x: number; y: number }, name: ThrowName) => void
}
/** 投掷场：点哪里就把东西扔到哪里，落地炸开。弧线和速度照原版。 */
export function ThrowField({ name, from = [0.5, 1], speed = 1, onHit, className, children, onPointerUp, onKeyDown, ...rest }: ThrowFieldProps) {
  const { edition, has, motion } = useKit()
  const box = useRef<HTMLDivElement>(null)
  const serial = useRef(0)
  const [all, setAll] = useState<Flying[]>([])
  const calm = useReducedMotion()
  const hit = useEvent(onHit)
  const toss = (x: number, y: number) => {
    const el = box.current
    if (!el || !has(`w-${name}`)) return
    const to = { x, y }
    const { path, ms } = arc({ x: el.clientWidth * from[0], y: el.clientHeight * from[1] }, to)
    const id = ++serial.current
    setAll((a) => [...a.slice(-11), { id, name, to, path, ms: calm || !motion ? 0 : ms / speed }])
  }
  const land = useCallback((id: number) => setAll((a) => a.map((f) => (f.id === id ? { ...f, hit: true } : f))), [])
  const drop = useCallback((id: number) => setAll((a) => a.filter((f) => f.id !== id)), [])
  return (
    <div ref={box} role="button" tabIndex={0} aria-label={`扔${throwLabel(edition, name)}`} className={cx('mk-throw', className)} {...rest}
      onPointerUp={(e) => { onPointerUp?.(e); const r = e.currentTarget.getBoundingClientRect(); if (!e.defaultPrevented && e.button === 0) toss(e.clientX - r.left, e.clientY - r.top) }}
      onKeyDown={(e) => { onKeyDown?.(e); if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toss((box.current?.clientWidth ?? 0) / 2, (box.current?.clientHeight ?? 0) * 0.4) } }}>
      {children}
      <span aria-hidden="true" className="mk-throw-l">{all.map((f) => <Tossed key={f.id} fly={f} land={() => { land(f.id); hit(f.to, f.name) }} drop={() => drop(f.id)} />)}</span>
    </div>
  )
}

function Tossed({ fly, land, drop }: { fly: Flying; land: () => void; drop: () => void }) {
  const el = useRef<HTMLSpanElement>(null)
  const landed = useEvent(land)
  useEffect(() => {
    const n = el.current
    if (!n || fly.hit) return
    if (!fly.ms) { landed(); return }
    const run = n.animate(fly.path, { duration: fly.ms, fill: 'forwards' })
    run.onfinish = () => landed()
    return () => run.cancel()
  }, [fly, landed])
  return (
    <span ref={el} className="mk-tossed" style={fly.hit ? { translate: `${fly.to.x}px ${fly.to.y}px` } : { translate: fly.path[0].translate as string }}>
      {fly.hit ? <Clip name={`burst-${fly.name}` as ClipName} onEnd={drop} /> : <Art part={`w-${fly.name}`} live />}
    </span>
  )
}

export interface ClickEffectProps {
  /** 点击时放哪个片段 @default 'click' */
  name?: ClipName
  /** 最长边的像素数；不给就用原件的自然尺寸 */
  size?: number
  /** 只在这个元素里生效；不给就是整页 */
  within?: RefObject<HTMLElement | null>
}
/** 点击特效：鼠标点到哪里，就在哪里放一次原版的落点光圈。 */
export function ClickEffect({ name = 'click', size, within }: ClickEffectProps) {
  const { has, motion } = useKit()
  const calm = useReducedMotion()
  const [all, setAll] = useState<{ id: number; x: number; y: number }[]>([])
  const on = has(`a-${name}`) && motion && !calm
  useEffect(() => {
    if (!on) return
    const host: HTMLElement | Document = within?.current ?? document
    let n = 0
    const click = (e: Event) => { const { clientX: x, clientY: y } = e as PointerEvent; setAll((a) => [...a.slice(-5), { id: ++n, x, y }]) }
    host.addEventListener('pointerdown', click)
    return () => host.removeEventListener('pointerdown', click)
  }, [on, within])
  const drop = (id: number) => setAll((a) => a.filter((c) => c.id !== id))
  return <span aria-hidden="true" className="mk-clicks">{all.map((c) => <span key={c.id} style={{ left: c.x, top: c.y }}><Clip name={name} size={size} onEnd={() => drop(c.id)} /></span>)}</span>
}
