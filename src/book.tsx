import { useEffect, useRef, useState, type CSSProperties, type HTMLAttributes, type ReactNode } from 'react'
import { Art, artLabel, cx, partList, useKit, useReducedMotion, useValue, type Edition } from './core'
import { Clip } from './motion'
import { type CoverName } from './parts'

type Rect = readonly [x: number, y: number, w: number, h: number]
interface Bind { size: readonly [number, number]; left: Rect; right: Rect; cover: Rect }
/** 四种装订：摊开的大小、左右两页和合上时封面的位置，都是原件坐标。 */
const BINDS = {
  leather: { size: [699, 476], left: [41, 1, 308, 423], right: [348, 0, 308, 423], cover: [154, 1, 391, 467] },
  battle: { size: [714, 443], left: [58, 0, 299, 400], right: [354, 0, 298, 400], cover: [146, -9, 443, 458] },
  diary: { size: [603, 407], left: [34, 26, 266, 344], right: [298, 26, 266, 344], cover: [126, -15, 381, 454] },
  notes: { size: [660, 392], left: [39, -1, 270, 355], right: [307, -1, 270, 355], cover: [102, -11, 414, 392] },
} satisfies Record<string, Bind>
const KIND: Partial<Record<CoverName, keyof typeof BINDS>> = { battle: 'battle', 'diary-pipi': 'diary', 'white-magic': 'notes' }

/** 某一版有哪些能翻的书。 */
export const bookNames = (edition: Edition) => (edition === 'hero' ? partList(edition, 'b-').map((n) => n.slice(2)) : []) as CoverName[]

export interface BookProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children' | 'onChange'> {
  /** 哪一本 @default 'archer' */
  name?: CoverName
  /** 书页内容，从左页开始一页一页给，两页一摊 */
  pages: readonly ReactNode[]
  /** 翻到第几摊，从 0 数；-1 是合上（受控） */
  at?: number
  /** 一开始翻到第几摊 @default -1 */
  defaultAt?: number
  /** 翻页、翻开、合上时触发 */
  onTurn?: (at: number) => void
  /** 摊开时的像素宽 @default 640 */
  width?: number
}
interface Turning { from: number; to: number; half: 0 | 1 }

/** 收拢到书脊的样子：o 从 1 到 0 是一页从摊平到竖起，外沿往书脊靠，同时上下各长出半页，和原版一样。 */
function fold(o: number, w: number, right: boolean) {
  const g = (o - 1) / ((2 - o) * w)
  return `matrix3d(${o / (2 - o)},0,0,${right ? g : -g},0,1,0,0,0,0,1,0,0,0,0,1)`
}

/** 翻页书：点封面翻开，点书角翻页。一页先收拢再展开，各 0.25 秒。目前只有勇士有原件。 */
export function Book({ name = 'archer', pages, at, defaultAt = -1, onTurn, width = 640, className, style, ...rest }: BookProps) {
  const { edition, has } = useKit()
  const [now, set] = useValue(at, defaultAt, onTurn)
  const [seen, setSeen] = useState(now)
  const [turning, setTurning] = useState<Turning | null>(null)
  const calm = useReducedMotion()
  const leaf = useRef<HTMLDivElement>(null)
  const last = Math.max(0, Math.ceil(pages.length / 2) - 1)
  useEffect(() => { // 相邻两摊之间才翻页；翻开、合上和跳页直接换
    if (now === seen) return
    if (!calm && now >= 0 && seen >= 0 && Math.abs(now - seen) === 1) setTurning({ from: seen, to: now, half: 0 })
    else { setTurning(null); setSeen(now) }
  }, [now]) // eslint-disable-line react-hooks/exhaustive-deps
  const kind = KIND[name] ?? 'leather'
  const bind = BINDS[kind]
  const next = turning ? turning.to > turning.from : true
  const onRight = turning ? next === (turning.half === 0) : false // 正在动的这一页在哪边
  useEffect(() => {
    const el = leaf.current
    if (!turning || !el) return
    const w = el.offsetWidth
    const steps = Array.from({ length: 9 }, (_, i) => i / 8)
    const frames = steps.map((t) => ({ transform: fold(turning.half ? Math.sin(t * Math.PI / 2) : Math.cos(t * Math.PI / 2), w, onRight) })) // 收拢越来越快，展开越来越慢
    const run = el.animate(frames, { duration: 250, fill: 'both' })
    run.onfinish = () => { if (turning.half === 0) setTurning({ ...turning, half: 1 }); else { setTurning(null); setSeen(turning.to) } }
    return () => run.cancel()
  }, [turning, onRight])
  if (!has(`b-${name}`) || !has(`spread-${kind}`)) return null
  const label = artLabel(edition, `b-${name}`) || name
  const box = ([x, y, w, h]: Rect) => ({ '--x': x, '--y': y, '--w': w, '--h': h }) as CSSProperties
  const page = (i: number, rect: Rect, moving = false, right = i % 2 === 1) => (
    <div key={moving ? 'leaf' : right ? 'r' : 'l'} ref={moving ? leaf : undefined} className="mk-book-p" data-leaf={moving || undefined} data-right={right || undefined} style={box(rect)} aria-hidden={moving || undefined}>
      {moving && <Art part={`leaf-${kind}`} />}
      <div className="mk-book-t">{pages[i]}</div>
    </div>
  )
  // 翻的过程中，底下两页分别停在新旧哪一摊：往后翻时左边还是旧的、右边已经是新的，往前翻反过来
  const under = turning ? { l: next ? turning.from : turning.to, r: next ? turning.to : turning.from } : { l: seen, r: seen }
  const flying = turning && 2 * (turning.half ? turning.to : turning.from) + (onRight ? 1 : 0)
  return (
    <div {...rest} role="group" aria-label={label} className={cx('mk-book', `k-${edition}`, className)} data-kind={kind} data-open={seen >= 0 || undefined} style={{ width, '--bw': bind.size[0], '--bh': seen < 0 ? Math.max(bind.size[1], bind.cover[3]) : bind.size[1], ...style } as CSSProperties}>
      <div className="mk-book-in">
      {seen < 0 ? (
        <button type="button" className="mk-book-c" style={box([bind.cover[0], Math.max(0, (bind.size[1] - bind.cover[3]) / 2), bind.cover[2], bind.cover[3]])} onClick={() => set(0)}><Art part={`b-${name}`} /><Clip name="glove" className="mk-book-g" /><span className="mk-sr">翻开{label}</span></button>
      ) : (
        <>
          <Art part={`spread-${kind}`} className="mk-book-s" />
          {page(2 * under.l, bind.left)}
          {page(2 * under.r + 1, bind.right)}
          {flying !== null && page(flying, onRight ? bind.right : bind.left, true)}
          {!turning && <Corner side="prev" label={now > 0 ? '上一页' : '合上书'} onClick={() => set(now - 1)} />}
          {!turning && now < last && <Corner side="next" label="下一页" onClick={() => set(now + 1)} />}
        </>
      )}
      </div>
    </div>
  )
}

/** 书角：平时压平一点，指到时卷起来。 */
function Corner({ side, label, onClick }: { side: 'prev' | 'next'; label: string; onClick: () => void }) {
  const [on, setOn] = useState(false)
  return (
    <button type="button" className="mk-book-n" data-side={side} aria-label={label} onClick={onClick} onPointerEnter={() => setOn(true)} onPointerLeave={() => setOn(false)} onFocus={() => setOn(true)} onBlur={() => setOn(false)}>
      <Clip name="corner" playing={on} />
    </button>
  )
}
