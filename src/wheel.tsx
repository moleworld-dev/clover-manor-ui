import { useEffect, useId, useRef, useState, type CSSProperties, type HTMLAttributes } from 'react'
import { Art, clamp, cx, renderIcon, useKit, useReducedMotion, type IconLike } from './core'
import { Clip } from './motion'

export interface Prize {
  /** 奖品名 */
  name: string
  /** 图片地址 */
  image?: string
  /** 图标 */
  icon?: IconLike
}
export interface WheelProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  /** 奖品。页游和勇士的转盘 10 格，手游 8 格，不够会循环填满 */
  prizes: readonly Prize[]
  /** 决定抽中第几个；可以是异步请求 */
  onSpin: () => number | Promise<number>
  /** 转盘停下时触发 */
  onStop?: (i: number) => void
  /** 招牌上的字，给了就连底座一起画；只有页游的转盘有底座 */
  title?: string
  /** 盘面的像素尺寸 @default 320 */
  size?: number
  /** 禁用 */
  disabled?: boolean
}

/** 某一刻各个零件在哪：disc 盘面转了多少度，hand 指针指着多少度，lit 点亮第几格（-1 是都不亮）。 */
interface Spot { disc: number; hand: number; lit: number }
interface Run { s: number; at: (t: number) => Partial<Spot> }

/** 页游：盘面不动，点亮的格子一格一格跑。头两圈每步快 0.01 秒，最后两圈每步慢 0.02 秒，满八圈后每步再慢 0.01 秒，跑到目标就停；最快一帧一格。 */
function hop({ lit: from }: Spot, land: number): Run {
  const steps: [number, number][] = [[0, from]]
  let t = 0, wait = .03, i = from, laps = 0
  do {
    t += Math.max(wait, 1 / 24)
    i = (i + 1) % 10
    if (!i) laps++
    steps.push([t, i])
    wait += laps >= 8 ? .01 : (laps < 2 ? -.01 : 0) + (laps >= 6 ? .02 : 0)
  } while (laps < 8 || i !== land)
  return { s: t, at: (now) => { let k = 0; while (k + 1 < steps.length && steps[k + 1][0] <= now) k++; return { lit: steps[k][1] } } }
}

const slow = (x: number) => 1 - (1 - x) ** 2
function bounce(x: number) {
  const k = 7.5625, d = 2.75
  if (x < 1 / d) return k * x * x
  const [at, up] = x < 2 / d ? [1.5, .75] : x < 2.5 / d ? [2.25, .9375] : [2.625, .984375]
  return k * (x - at / d) ** 2 + up
}
/** 勇士：石盘往回转两三圈，指针往前转、停稳前弹几下，比石盘多转四秒。 */
function swing({ hand: from }: Spot, land: number): Run {
  const s = 3 + Math.random() * 4, spin = 720 + Math.round(Math.random()) * 360, to = spin + 720 + land * 36 + 18
  return { s: s + 4, at: (t) => ({ disc: -spin * slow(Math.min(1, t / s)), hand: from + (to - from) * bounce(Math.min(1, t / (s + 4))) }) }
}

/** 手游：指针一秒加速到每秒 1050 度，匀速半秒，再用五秒匀减速停进目标格；指到哪格哪格亮。 */
function chase({ hand: from }: Spot, land: number): Run {
  const v0 = 6, v1 = 1050, rush = (v0 + v1) / 2 + v1 / 2
  const aim = land * 45 + 22.5 + (Math.random() - .5) * 30
  const rest = (v0 + v1) / 2 * 5
  const left = rest + (((aim - from - rush - rest) % 360) + 540) % 360 - 180
  const s = 2 * left / (v0 + v1)
  const at = (t: number) => {
    const u = clamp(t - 1.5, 0, s)
    const hand = from + (t < 1 ? v0 * t + (v1 - v0) * t * t / 2 : t < 1.5 ? (v0 + v1) / 2 + v1 * (t - 1) : rush + v1 * u - (v1 - v0) * u * u / (2 * s))
    return { hand, lit: Math.floor((hand % 360) / 45) }
  }
  return { s: 1.5 + s, at }
}

const KIND = { boxy: 'page', round: 'page', mobile: 'mobile', hero: 'hero' } as const
/** 整个转盘占多宽（原件单位）、盘面多宽：size 说的是盘面，容器不够宽时整体等比缩小。 */
const SPAN = { page: [342.65, 342.65], stand: [533.3, 342.65], mobile: [669, 669], hero: [590, 428.1] } as const
/** 每版转盘：几格、一开始的样子、怎么转、每格奖品在哪（原件里的坐标，手游和勇士从盘心量起，勇士的奖品头朝里）。 */
const WHEELS: Record<'page' | 'mobile' | 'hero', { rest: Spot; run: (now: Spot, land: number) => Run; seats: [number, number, number?][] }> = {
  page: { rest: { disc: 0, hand: 0, lit: 0 }, run: hop, seats: [[211.6, 59.2], [270.1, 98.7], [294.6, 161.7], [270.1, 235.2], [210.1, 278.7], [129.1, 281.2], [66.6, 229.2], [41.1, 156.2], [73.6, 92.7], [139.1, 58.7]] },
  mobile: { rest: { disc: 0, hand: 0, lit: -1 }, run: chase, seats: [[79, -176], [177, -70], [179, 69], [73, 174], [-71, 170], [-167, 69], [-167, -70], [-65, -176]] },
  hero: {
    rest: { disc: 0, hand: 84, lit: -1 }, run: swing,
    seats: ([[48.9, -140.9], [122.1, -89.6], [152.6, -.5], [125.3, 89.4], [48.6, 143.1], [-43.3, 145.7], [-120, 89.4], [-149.8, -.5], [-120, -89.6], [-44.4, -140.9]] as [number, number][]).map(([x, y], i) => [x, y, 198 + 36 * i]),
  },
}

/** 转盘抽奖：结果由 onSpin 决定，转盘只负责转到那里。三个游戏的转法不一样，都照原版的来。 */
export function Wheel({ prizes, onSpin, onStop, title, size = 320, disabled, className, style, ...rest }: WheelProps) {
  const { edition } = useKit()
  const kind = KIND[edition]
  const { rest: start, run, seats } = WHEELS[kind]
  const root = useRef<HTMLDivElement>(null)
  const now = useRef(start)
  const [busy, setBusy] = useState(false)
  const [won, setWon] = useState<{ hit: number; land: number } | null>(null)
  const calm = useReducedMotion()
  const raf = useRef(0)
  const alive = useRef(true)
  const put = (p: Partial<Spot>) => {
    now.current = { ...now.current, ...p }
    const at = root.current?.style
    if (p.disc !== undefined) at?.setProperty('--disc', `${p.disc}deg`)
    if (p.hand !== undefined) at?.setProperty('--hand', `${p.hand}deg`)
    if (p.lit !== undefined) at?.setProperty('--lit', String(p.lit))
  }
  useEffect(() => {
    alive.current = true
    put(start)
    setBusy(false)
    setWon(null)
    return () => { alive.current = false; cancelAnimationFrame(raf.current) }
  }, [start]) // eslint-disable-line react-hooks/exhaustive-deps
  const spin = async () => {
    if (busy) return
    setBusy(true)
    setWon(null)
    try {
      const hit = await onSpin()
      if (!alive.current) return
      const same = seats.flatMap((_, i) => (i % prizes.length === hit ? [i] : []))
      const land = same[Math.floor(Math.random() * same.length)] ?? 0
      const { hand } = now.current
      const go = run({ ...now.current, hand: ((hand + 180) % 360 + 360) % 360 - 180 }, land)
      const stop = () => { put(go.at(go.s)); setBusy(false); setWon({ hit, land }); onStop?.(hit) }
      if (calm) return stop()
      const t0 = performance.now()
      const tick = () => {
        const t = (performance.now() - t0) / 1000
        if (t >= go.s) return stop()
        put(go.at(t))
        raf.current = requestAnimationFrame(tick)
      }
      tick()
    } catch (e) {
      if (alive.current) setBusy(false)
      throw e
    }
  }
  const key = { type: 'button', onClick: () => void spin(), disabled: disabled || busy, 'aria-busy': busy || undefined } as const
  const stand = kind === 'page' && title
  const span = SPAN[stand ? 'stand' : kind]
  return (
    <div {...rest} ref={root} className={cx('mk-wheel', `k-${edition}`, className)} data-kind={kind} data-stand={stand ? '' : undefined} data-busy={busy || undefined} style={{ width: (size * span[0]) / span[1], '--units': span[0], ...style } as CSSProperties}>
      <div className="mk-wheel-in">
      {stand && <><Art part="wheel-stand" /><Sign text={title} /></>}
      <div className="mk-wheel-p">
        <Art part="wheel" />
        {kind === 'mobile' && <Art part="wheel-disc" className="mk-wheel-k" />}
        {kind !== 'hero' && <Art part="wheel-lit" className="mk-wheel-l" />}
        <div className="mk-wheel-g">
          {kind === 'hero' && <Art part="wheel-disc" />}
          {seats.map(([x, y, r = 0], i) => {
            const p = prizes[i % prizes.length]
            return <span key={i} data-won={i === won?.land || undefined} style={{ '--x': x, '--y': y, '--r': `${r}deg` } as CSSProperties}>{p && (p.image ? <img src={p.image} alt="" /> : renderIcon(p.icon, 40))}</span>
          })}
        </div>
        {kind !== 'page' && <Art part="wheel-hand" className="mk-wheel-h" />}
        {kind === 'page' && <button {...key} className="mk-wheel-b mk-press"><Art part="wheel-btn" /><span className="mk-sr">抽奖</span></button>}
        {kind === 'hero' && <button {...key} className="mk-wheel-b"><Clip name="lever" playing={busy} /><Clip name="glove" className="mk-wheel-v" /><span className="mk-sr">抽奖</span></button>}
      </div>
      {kind === 'mobile' && <button {...key} className="mk-wheel-b mk-press"><Art part="btn-spin" /><b>抽奖</b></button>}
      </div>
      <span role="status" className="mk-sr">{busy ? '转动中' : won && prizes[won.hit] ? `抽中 ${prizes[won.hit].name}` : ''}</span>
    </div>
  )
}

/** 招牌上的字沿着拱形排，颜色从上到下黄变红，和原版一样。 */
function Sign({ text }: { text: string }) {
  const id = useId()
  const line = <textPath href={`#${id}a`} startOffset="50%" textAnchor="middle">{text}</textPath>
  const font = Math.min(43, 300 / Math.max(1, [...text].length))
  return (
    <svg className="mk-wheel-s" viewBox="0 0 533.3 560.9" role="img" aria-label={text} fontSize={font}>
      <path id={`${id}a`} d="M106 134.4A265 265 0 0 1 427.3 134.4" fill="none" />
      <linearGradient id={`${id}g`} gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="46" y2="128"><stop stopColor="#ff6" /><stop offset=".5" stopColor="#fb7d3a" /><stop offset="1" stopColor="#ff3000" /></linearGradient>
      <text stroke="#6ff" strokeWidth="11" strokeLinejoin="round" fill="none">{line}</text>
      <text stroke="#7a0600" strokeWidth="5" strokeLinejoin="round" fill="none">{line}</text>
      <text fill={`url(#${id}g)`}>{line}</text>
    </svg>
  )
}
