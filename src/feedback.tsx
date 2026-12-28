import {
  createContext, forwardRef, useCallback, useContext, useEffect, useId, useMemo, useRef, useState,
  type CSSProperties, type HTMLAttributes, type ReactElement, type ReactNode, type RefObject,
} from 'react'
import { Art, clamp, cx, Illus, inertWhen, Npc, Skin, useEvent, useIso, useKit, useReducedMotion, type Hue, type Mood, type Side, type Size } from './core'
import { barAt, BarParts, type BarLook } from './bars'
import { Popover } from './display'
import { Button, CloseButton } from './general'
import { Clip } from './motion'
import type { ClipName, IllusName, NpcMood, NpcName } from './parts'

// ---------- 对话框 ----------

/** 关闭原因：关闭键、Esc、点遮罩。 */
export type CloseWhy = 'button' | 'escape' | 'mask'

export interface ModalProps extends Omit<HTMLAttributes<HTMLDialogElement>, 'title'> {
  /** 是否打开 */
  open: boolean
  /** 要求关闭时触发；真正关闭由 open 决定 */
  onClose: (why: CloseWhy) => void
  /** 标题 */
  title: ReactNode
  /** 底部按钮 */
  footer?: ReactNode
  /** 宽度：360 / 480 / 680 像素 @default 'md' */
  size?: Size
  /** 框的样子：window 是带页眉的窗口，ask 是提示和确认用的小框、按钮放在木边上；目前只有勇士分两种 @default 'window' */
  look?: 'window' | 'ask'
  /** 点遮罩也能关 @default true */
  maskClosable?: boolean
  /** 从哪一侧滑出；不给就居中 */
  from?: 'left' | 'right' | 'bottom'
}

function useDialog(open: boolean, onClose: (why: CloseWhy) => void) {
  const el = useRef<HTMLDialogElement>(null)
  const [alive, setAlive] = useState(open)
  const close = useEvent(onClose)
  useIso(() => {
    const d = el.current
    if (!d) return
    if (open) { setAlive(true); if (!d.open) d.showModal() }
    else {
      if (d.open) d.close()
      const t = setTimeout(() => setAlive(false), 260) // 等退场动画走完再卸载内容
      return () => clearTimeout(t)
    }
  }, [open])
  return { el, show: open || alive, close }
}

/** 对话框。焦点会留在框内，关闭后回到原来的位置。 */
export const Modal = forwardRef<HTMLDialogElement, ModalProps>(function Modal({ open, onClose, title, footer, size = 'md', look = 'window', maskClosable = true, from, className, children, ...rest }, ref) {
  const { edition, has } = useKit()
  const { el, show, close } = useDialog(open, onClose)
  const id = useId()
  const ask = look === 'ask' && has('confirm')
  const down = useRef(false)
  const inlaid = edition === 'boxy' || edition === 'hero' // 这两版的原版对话框把标题写在面板里，不另挂牌子
  return (
    <dialog ref={(n) => { el.current = n; if (typeof ref === 'function') ref(n); else if (ref) ref.current = n }} aria-labelledby={id}
      className={cx('mk-dialog', from ? 'mk-drawer' : 'mk-modal', `k-${edition}`, className)} data-size={size} data-from={from} data-look={ask ? 'ask' : undefined} {...rest}
      onCancel={(e) => { e.preventDefault(); close('escape') }}
      onPointerDown={(e) => { down.current = e.target === e.currentTarget }} onClick={(e) => { if (maskClosable && down.current && e.target === e.currentTarget) close('mask') }}>
      {show && (
        <div className="mk-box mk-on">
          <Skin part={from ? 'panel' : ask ? 'confirm' : 'modal'} />
          <header>
            {from || inlaid ? <h2 id={id}>{title}</h2> : <h2 id={id} className={cx('mk-title mk-on', `k-${edition}`)} data-size="md"><Skin part="title" /><span>{title}</span></h2>}
            <CloseButton big={!from} size={from ? 32 : 42} onClick={() => close('button')} />
          </header>
          <div className="mk-box-b">{children}</div>
          {footer && <footer>{footer}</footer>}
        </div>
      )}
    </dialog>
  )
})

export interface DrawerProps extends Omit<ModalProps, 'from'> {
  /** 从哪一侧滑出 @default 'right' */
  side?: 'left' | 'right' | 'bottom'
}
/** 抽屉。 */
export function Drawer({ side = 'right', ...rest }: DrawerProps) {
  return <Modal from={side} {...rest} />
}

// ---------- 命令式提示与确认 ----------

export interface ToastOptions {
  /** 标题；有标题就显示成右上角的通知卡片，否则是顶部居中的一句话 */
  title?: ReactNode
  /** 正文 */
  body?: ReactNode
  /** 语气 @default 'info' */
  mood?: Mood
  /** 停留毫秒，0 表示不自动消失 @default 3000，通知 5000 */
  duration?: number
  /** 附带的操作 */
  action?: { label: string; onClick: () => void }
}
export interface ToastApi {
  (what: string | ToastOptions): string
  /** 关掉某一条；不给编号就全部关掉 */
  close: (id?: string) => void
}
export interface ConfirmOptions {
  /** 问题 */
  title: ReactNode
  /** 说明后果 */
  body?: ReactNode
  /** 确认键文字 @default '确定' */
  okText?: string
  /** 取消键文字 @default '取消' */
  cancelText?: string
  /** 危险操作，确认键用红色 */
  danger?: boolean
}
interface Item extends ToastOptions { id: string; gone?: boolean }
interface Asked extends ConfirmOptions { done: (ok: boolean) => void }
const HostContext = createContext<{ toast: ToastApi; confirm: (o: ConfirmOptions) => Promise<boolean> } | null>(null)
let serial = 0

const useHost = (who: string) => {
  const h = useContext(HostContext)
  if (!h) throw new Error(`${who} 要在 ManorKit 里面使用`)
  return h
}
/** 弹出提示：toast('已保存')，或 toast({ title, body, mood })。 */
export const useToast = (): ToastApi => useHost('useToast').toast
/** 弹出确认框：if (await confirm({ title })) … */
export const useConfirm = () => useHost('useConfirm').confirm

/** 内部用：ManorKit 会自动带上它。 */
export function Host({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Item[]>([])
  const [asked, setAsked] = useState<Asked | null>(null)
  const [open, setOpen] = useState(false)
  const layer = useRef<HTMLDivElement>(null)
  const api = useMemo(() => {
    const toast = ((what) => {
      const id = `t${++serial}`
      setItems((all) => [...all.slice(-4), { id, ...(typeof what === 'string' ? { body: what } : what) }])
      return id
    }) as ToastApi
    toast.close = (id) => {
      setItems((all) => all.map((x) => (!id || x.id === id ? { ...x, gone: true } : x)))
      setTimeout(() => setItems((all) => all.filter((x) => !(x.gone && (!id || x.id === id)))), 500) // 等离场动画走完
    }
    const confirm = (o: ConfirmOptions) => new Promise<boolean>((done) => { setAsked({ ...o, done }); setOpen(true) })
    return { toast, confirm }
  }, [])
  useIso(() => {
    const l = layer.current
    if (!l?.showPopover) return
    // 提示区一直在，读屏软件才不会漏念；有对话框开着时重新弹出一次，压到它上面
    if (l.matches(':popover-open') && items.length && document.querySelector('dialog[open]')) l.hidePopover()
    if (!l.matches(':popover-open')) l.showPopover()
  }, [items.length])
  const answer = (ok: boolean) => { asked?.done(ok); setOpen(false) }
  const drop = api.toast.close
  return (
    <HostContext.Provider value={api}>
      {children}
      <div ref={layer} popover="manual" className="mk-toasts" role="region" aria-label="提示">
        <div aria-live="polite">{items.filter((x) => !x.title).map((x) => <Toast key={x.id} item={x} drop={drop} />)}</div>
        <div aria-live="polite">{items.filter((x) => x.title).map((x) => <Toast key={x.id} item={x} drop={drop} />)}</div>
      </div>
      {asked && (
        <Modal open={open} size="sm" look="ask" className="mk-confirm" title={asked.title} onClose={() => answer(false)}
          footer={<><Button tone="secondary" onClick={() => answer(false)}>{asked.cancelText ?? '取消'}</Button><Button tone={asked.danger ? 'danger' : 'primary'} onClick={() => answer(true)}>{asked.okText ?? '确定'}</Button></>}>
          {asked.body}
        </Modal>
      )}
    </HostContext.Provider>
  )
}

function Toast({ item, drop }: { item: Item; drop: (id: string) => void }) {
  const { mood = 'info', title, body, action, duration = title ? 5000 : 3000, id, gone } = item
  const [held, setHeld] = useState(false)
  useEffect(() => {
    if (!duration || held || gone) return
    const t = setTimeout(() => drop(id), duration)
    return () => clearTimeout(t)
  }, [duration, held, gone, drop, id])
  const act = action && <Button size="sm" tone={title ? 'primary' : 'cream'} onClick={() => { action.onClick(); drop(id) }}>{action.label}</Button>
  const hold = { onPointerEnter: () => setHeld(true), onPointerLeave: () => setHeld(false), onFocus: () => setHeld(true), onBlur: () => setHeld(false) }
  return title ? (
    <div className="mk-notice mk-on" data-mood={mood} data-gone={gone || undefined} {...hold}>
      <Skin part="card" />
      <Art part={`result-${mood}`} size={52} />
      <div><b>{title}</b>{body && <p>{body}</p>}{act}</div>
      <CloseButton size={26} onClick={() => drop(id)} />
    </div>
  ) : (
    <div className="mk-toast mk-on" data-mood={mood} data-gone={gone || undefined} {...hold}><Skin part="toast" />{mood !== 'info' && <Art part={`result-${mood}`} size={26} />}<span>{body}</span>{act}</div>
  )
}

export interface PopconfirmProps extends ConfirmOptions {
  /** 触发元素 */
  children: ReactElement<Record<string, unknown>>
  /** 点确认时触发 */
  onConfirm: () => void
  /** 点取消时触发 */
  onCancel?: () => void
  /** 方向 @default 'top' */
  side?: Side
}
/** 气泡确认：在按钮旁边再问一次。 */
export function Popconfirm({ children, title, body, okText = '确定', cancelText = '取消', danger, onConfirm, onCancel, side = 'top' }: PopconfirmProps) {
  return (
    <Popover side={side} label="请确认" content={(close) => (
      <div className="mk-ask">
        <b>{title}</b>
        {body && <p>{body}</p>}
        <div><Button size="sm" tone="secondary" onClick={() => { close(); onCancel?.() }}>{cancelText}</Button><Button size="sm" tone={danger ? 'danger' : 'primary'} data-autofocus onClick={() => { close(); onConfirm() }}>{okText}</Button></div>
      </div>
    )}>{children}</Popover>
  )
}

// ---------- 公告条 ----------

export interface BroadcastProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 要播的话，一条或几条；几条就轮流播 */
  messages: string | readonly string[]
  /** 怎么播：居中停一会儿换下一条，或从右往左滚 @default 页游停留，手游和勇士滚动 */
  mode?: 'stay' | 'scroll'
  /** 每条停多少毫秒，只对停留有效 @default 3000 */
  stay?: number
  /** 滚动速度，每秒多少像素 @default 40 */
  speed?: number
  /** 播几轮，0 表示一直播 @default 0 */
  rounds?: number
  /** 播完规定的轮数后触发 */
  onEnd?: () => void
  /** 点「前往」时触发，给出是第几条；给了才显示按键 */
  onGo?: (index: number) => void
}
/** 公告条：喇叭加一行消息，放在页面顶部。 */
export function Broadcast({ messages, mode, stay = 3000, speed = 40, rounds = 0, onEnd, onGo, className, ...rest }: BroadcastProps) {
  const { edition, has } = useKit()
  const list = typeof messages === 'string' ? [messages] : messages
  const page = edition === 'boxy' || edition === 'round'
  const how = mode ?? (page ? 'stay' : 'scroll')
  const [n, setN] = useState(0)
  const [ms, setMs] = useState(0)
  const [held, setHeld] = useState(false)
  const line = useRef<HTMLSpanElement>(null)
  const calm = useReducedMotion()
  const end = useEvent(onEnd)
  const over = rounds > 0 && n >= rounds * list.length
  const at = list.length ? n % list.length : 0
  const still = how === 'stay' || calm
  useIso(() => {
    const el = line.current
    if (el?.parentElement && !still) setMs(((el.offsetWidth + el.parentElement.offsetWidth) / speed) * 1000)
  }, [at, still, speed, messages])
  useEffect(() => {
    if (over) { end(); return }
    if (!still || held || (list.length < 2 && !rounds)) return
    const t = setTimeout(() => setN(n + 1), stay)
    return () => clearTimeout(t)
  }, [n, over, still, held, stay, list.length, rounds, end])
  if (over || !list.length) return null
  return (
    <div role="status" className={cx('mk-cast mk-on', `k-${edition}`, className)} data-mode={still ? 'stay' : 'scroll'} {...rest}
      onPointerEnter={() => setHeld(true)} onPointerLeave={() => setHeld(false)}>
      <Skin part={has('broadcast') ? 'broadcast' : 'toast'} />
      {has('broadcast-horn') ? <Art part="broadcast-horn" live className="mk-cast-h" /> : <Art part="i-horn" size={30} className="mk-cast-h" />}
      <span className="mk-cast-t">
        <span key={n} ref={line} style={still ? undefined : ({ animationDuration: `${ms}ms`, animationPlayState: held ? 'paused' : 'running' } as CSSProperties)} onAnimationEnd={() => setN(n + 1)}>{list[at]}</span>
      </span>
      {onGo && (has('broadcast-go')
        ? <button type="button" aria-label="前往" className="mk-cast-go mk-press" onClick={() => onGo(at)}><Art part="broadcast-go" /></button>
        : <Button size="sm" tone="warning" onClick={() => onGo(at)}>前往</Button>)}
    </div>
  )
}

// ---------- 警告条与结果 ----------

export interface AlertProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  /** 语气 @default 'info' */
  mood?: Mood
  /** 标题 */
  title?: ReactNode
  /** 右侧操作 */
  action?: ReactNode
  /** 点关闭时触发；给了才显示关闭键 */
  onClose?: () => void
}
/** 警告提示：停留在页面里的一条。 */
export function Alert({ mood = 'info', title, action, onClose, className, children, ...rest }: AlertProps) {
  return (
    <div role={mood === 'danger' || mood === 'warning' ? 'alert' : 'status'} className={cx('mk-alert mk-on', className)} data-mood={mood} {...rest}>
      <Skin part={mood === 'warning' ? 'panel' : `panel-${mood}`} />
      <Art part={`result-${mood}`} size={38} />
      <div>{title && <b>{title}</b>}{children && <p>{children}</p>}</div>
      {action}
      {onClose && <CloseButton size={24} onClick={onClose} />}
    </div>
  )
}

export interface ResultProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  /** 结果 @default 'success' */
  mood?: Mood
  /** 标题 */
  title: ReactNode
  /** 补充信息 */
  desc?: ReactNode
  /** 换一张插画 */
  illus?: IllusName
  /** 换成一段会动的，比如欢呼的学士摩尔 doctor-cheer；这一版没有时还是用插画 */
  clip?: ClipName
}
/** 结果页。子元素放下一步的操作。 */
export function Result({ mood = 'success', title, desc, illus, clip, className, children, ...rest }: ResultProps) {
  const { edition, has } = useKit()
  const pick = illus ?? (edition === 'mobile' ? ({ success: 'watering', danger: 'dry', warning: 'sign', info: 'amy' } as const)[mood] : ({ success: 'cheer', danger: 'sad', warning: 'warn', info: 'puzzled' } as const)[mood])
  const show = clip ?? (edition === 'hero' ? ({ success: 'win', danger: 'lose', warning: 'alert', info: 'talk' } as const)[mood] : undefined) // 勇士没有插画，用战斗结果那几个印
  return (
    <div className={cx('mk-result', className)} data-mood={mood} {...rest}>
      {show && has(`a-${show}`) ? <Clip name={show} size={clip ? 150 : mood === 'success' || mood === 'danger' ? 190 : 80} /> : <Illus name={pick} size={150} />}
      <b>{title}</b>
      {desc && <p>{desc}</p>}
      {children && <Row>{children}</Row>}
    </div>
  )
}
const Row = ({ children }: { children: ReactNode }) => <div className="mk-acts">{children}</div>

// ---------- 进度 ----------

export interface ProgressProps extends HTMLAttributes<HTMLDivElement> {
  /** 当前值；不给表示进度未知 */
  value?: number
  /** 最大值 @default 100 */
  max?: number
  /** 名称 */
  label: string
  /** 颜色 @default 'main' */
  color?: Hue
  /** 右侧文字 @default 百分比 */
  text?: ReactNode
  /** 在上方显示名称和数值 @default true */
  showLabel?: boolean
  /** 高度像素 @default 20；原版那几条按各自的样子，24 到 64 */
  height?: number
  /**
   * 外观 @default 'plain'
   *
   * 原版会动的几条：页游有雪地 snow（黄拉姆推着走，身后冒小芽）、珠串 beads、能量格 cells、石框 stone；
   * 勇士有锻造 forge（锤子跟着敲）、配药 brew（十字跟着走）。这一版没有的还是普通的
   */
  look?: 'plain' | BarLook
}
const tall: Record<BarLook, number> = { snow: 34, beads: 64, cells: 24, stone: 28, forge: 36, brew: 36 }
/** 进度条。 */
export function Progress({ value, max = 100, label, color = 'main', text, showLabel = true, look = 'plain', height, className, style, ...rest }: ProgressProps) {
  const p = value === undefined ? undefined : clamp(value / max, 0, 1)
  const own = useKit().has(look) ? (look as BarLook) : undefined
  const at = p === undefined ? 0.34 : own ? barAt(own, p) : p
  return (
    <div className={cx('mk-prog', className)} style={{ '--h': `${height ?? (own ? tall[own] : 20)}px`, '--p': at, ...style } as CSSProperties} {...rest}>
      {showLabel && <span aria-hidden="true"><b>{label}</b><small>{text ?? (p === undefined ? '' : `${Math.round(p * 100)}%`)}</small></span>}
      <div role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={max} aria-valuenow={value} className="mk-track mk-on" data-look={own} data-run={p === undefined || undefined}>
        {own ? <BarParts look={own} color={color} p={p} /> : <><Skin part="track" /><span className="mk-fill mk-on" data-zero={p === 0 || undefined}><Skin part={`bar-${color}`} /></span></>}
      </div>
    </div>
  )
}

export interface RingProps extends HTMLAttributes<HTMLDivElement> {
  /** 当前值 */
  value: number
  /** 最大值 @default 100 */
  max?: number
  /** 名称 */
  label: string
  /** 像素尺寸 @default 88 */
  size?: number
  /** 中间的内容 @default 百分比 */
  children?: ReactNode
}
/** 环形进度。 */
export function Ring({ value, max = 100, label, size = 88, className, style, children, ...rest }: RingProps) {
  const { edition } = useKit()
  const p = clamp(value / max, 0, 1)
  return (
    <div role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={max} aria-valuenow={value} className={cx('mk-ring', `k-${edition}`, className)} style={{ '--s': `${size}px`, '--p': p, ...style } as CSSProperties} {...rest}>
      {edition === 'mobile' ? <><Art part="ring-track" size={size} /><Art part="ring-bar" size={size * 0.98} className="mk-ring-f" /></> : <><i /><i className="mk-ring-f" /><Art part="icon-frame" size={size} /></>}
      <b>{children ?? `${Math.round(p * 100)}%`}</b>
    </div>
  )
}

export interface LoadingProps extends HTMLAttributes<HTMLDivElement> {
  /** 文字 @default '加载中' */
  label?: string
  /** 动画：转圈 spin、角色走路 walk 四版都有；手游另有跳动的字母 wave，勇士另有转动的罗盘 compass。这一版没有的换成转圈 @default 'spin' */
  variant?: 'spin' | 'walk' | 'wave' | 'compass'
  /** 改用哪段动画片段，比如沙漏 sand-timer、埋头写字 busy-quill；这一版没有时还是按 variant */
  clip?: ClipName
  /** 像素尺寸 @default 56 */
  size?: number
}
/** 手游加载界面右下角的字母：横向位置、上下偏多少、宽、高，都是原件坐标。 */
const LETTERS: readonly [string, number, number, number, number][] = [
  ['L', 50, 1, 100, 100], ['o', 132.6, .6, 62, 69], ['a', 193.7, -3.8, 71, 74], ['d', 261.8, -11.6, 83, 81], ['i', 325.9, -10.3, 49, 92],
  ['n', 381.3, .8, 69, 62], ['g', 446.1, 12.3, 64, 92], ['01', 512.5, -6.9, 67, 64], ['02', 584.7, -5.6, 74, 63], ['03', 645.3, -3.6, 47, 43],
]
/** 加载。 */
export function Loading({ label = '加载中', variant = 'spin', clip, size = 56, className, ...rest }: LoadingProps) {
  const { has } = useKit()
  const kind = variant === 'wave' && !has('load-L') ? 'spin' : variant === 'compass' && !has('a-compass') ? 'spin' : variant
  return (
    <div role="status" className={cx('mk-loading', className)} data-variant={kind} {...rest}>
      {clip && has(`a-${clip}`) ? <Clip name={clip} size={size} loop /> : kind === 'wave' ? (
        <span className="mk-wave" aria-hidden="true" style={{ '--z': `${size / 150}px` } as CSSProperties}>
          {LETTERS.map(([k, x, y, w, h]) => <Art key={k} part={`load-${k}`} style={{ left: `calc(${x - w / 2} * var(--z))`, top: `calc(${75 + y - h / 2} * var(--z))`, width: `calc(${w} * var(--z))`, height: `calc(${h} * var(--z))`, animationName: `mk-load-${k}` }} />)}
        </span>
      ) : kind === 'compass' ? <Clip name="compass" size={size} /> : (
        <span className="mk-loading-i">{kind === 'walk' && <Art part="walk-ring" size={size * 1.24} className="mk-turn" />}<Art part={kind === 'walk' ? 'walk' : 'loading'} size={size} className="mk-play" /></span>
      )}
      <span>{label}</span>
    </div>
  )
}

export interface LevelUpProps {
  /** 是否打开 */
  open: boolean
  /** 点任意位置、按 Esc 或回车时触发 */
  onClose: () => void
  /** 升到几级 */
  level: number
  /** 说明 @default '等级提升' */
  text?: ReactNode
  /** 附加内容，比如新解锁的东西 */
  children?: ReactNode
}
/** 升级弹窗：盖住全屏，点任意位置继续。手游是飘带加等级牌，页游和勇士是各自的升级特效。 */
export function LevelUp({ open, onClose, level, text = '等级提升', children }: LevelUpProps) {
  const { edition } = useKit()
  const { el, show, close } = useDialog(open, onClose)
  const id = useId()
  return (
    <dialog ref={el} className={cx('mk-dialog mk-lvup', `k-${edition}`)} aria-labelledby={id} onCancel={(e) => { e.preventDefault(); close('escape') }} onClick={() => close('mask')}>
      {show && (
        <div className="mk-lvup-in">
          {edition === 'mobile' ? (
            <>
              <span className="mk-lvup-r"><Art part="lvup-ribbon" /><b id={id}>{text}</b></span>
              <span className="mk-lvup-b"><Art part="lvup-badge" label={`${level} 级`} /><i aria-hidden="true">{level}</i></span>
              <Art part="lvup-title" className="mk-lvup-t" />
            </>
          ) : (
            <>
              <Clip name={edition === 'hero' ? 'level-badge' : 'level-up'} size={edition === 'hero' ? 300 : 420} className="mk-lvup-c" />
              <span className="mk-lvup-n"><Art part={`level-${clamp(Math.round(level), 1, edition === 'hero' ? 10 : 7)}`} size={96} label={`${level} 级`} /><b id={id}>{text}</b></span>
            </>
          )}
          {children && <div className="mk-lvup-x">{children}</div>}
          <button type="button" className="mk-lvup-go">点任意位置继续</button>
        </div>
      )}
    </dialog>
  )
}

export interface SpinProps extends HTMLAttributes<HTMLDivElement> {
  /** 是否加载中 */
  loading: boolean
  /** 文字 @default '加载中' */
  label?: string
}
/** 加载遮罩：盖住里面的内容，加载完自动放开。 */
export function Spin({ loading, label, className, children, ...rest }: SpinProps) {
  return (
    <div className={cx('mk-spin', className)} aria-busy={loading || undefined} {...rest}>
      <div {...inertWhen(loading)}>{children}</div>
      {loading && <Loading label={label} size={44} />}
    </div>
  )
}

// ---------- 新手引导 ----------

export interface TourStep {
  /** 圈住哪个元素；不给就居中显示 */
  target?: RefObject<HTMLElement | null>
  /** 标题 */
  title: ReactNode
  /** 正文 */
  body?: ReactNode
  /** 引导角色的表情 */
  mood?: NpcMood
}
export interface TourProps {
  /** 步骤 */
  steps: readonly TourStep[]
  /** 是否进行中 */
  open: boolean
  /** 结束时触发，finished 表示走完了全部步骤 */
  onClose: (finished: boolean) => void
  /** 引导角色 @default 'molele'，手游为 'aimi' */
  guide?: NpcName
}
/** 新手引导：逐个圈出界面元素，由角色来讲。 */
export function Tour({ steps, open, onClose, guide }: TourProps) {
  const { edition } = useKit()
  const [at, setAt] = useState(0)
  const [hole, setHole] = useState<{ x: number; y: number; w: number; h: number } | null>(null)
  const calm = useReducedMotion()
  const { el, show, close } = useDialog(open, () => onClose(false))
  const id = useId()
  const step = steps[Math.min(at, steps.length - 1)]
  const last = at >= steps.length - 1
  const measure = useCallback(() => {
    const r = step?.target?.current?.getBoundingClientRect()
    setHole(r ? { x: r.left - 8, y: r.top - 8, w: r.width + 16, h: r.height + 16 } : null)
  }, [step])
  useEffect(() => { if (open) setAt(0) }, [open])
  useIso(() => {
    if (!open) return
    step?.target?.current?.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' })
    measure()
    window.addEventListener('scroll', measure, { capture: true, passive: true })
    window.addEventListener('resize', measure)
    return () => { window.removeEventListener('scroll', measure, { capture: true }); window.removeEventListener('resize', measure) }
  }, [open, step, measure, calm])
  const under = hole ? hole.y + hole.h / 2 < window.innerHeight / 2 : false
  const point = edition === 'hero' ? (under ? 'guide' : 'arrow-up') : 'arrow' // 原版的指引箭头；手游没有
  return (
    <dialog ref={el} className={cx('mk-dialog mk-tour', `k-${edition}`)} aria-labelledby={id} onCancel={(e) => { e.preventDefault(); close('escape') }}>
      {show && step && (
        <>
          <i className="mk-hole" style={hole ? { left: hole.x, top: hole.y, width: hole.w, height: hole.h } : { left: '50%', top: '50%', width: 0, height: 0 }} />
          {hole && <span className="mk-point" data-under={under || undefined} style={{ left: hole.x + hole.w, top: under ? hole.y : hole.y + hole.h }}><Clip name={point} size={point === 'guide' ? 120 : 66} /></span>}
          <div className="mk-guide" style={hole ? { left: clamp(hole.x + hole.w / 2, Math.min(236, window.innerWidth / 2), Math.max(window.innerWidth / 2, window.innerWidth - 236)), ...(under ? { top: hole.y + hole.h + 14 } : { bottom: window.innerHeight - hole.y + 14 }) } : { left: '50%', top: '40%' }}>
            <Npc name={guide ?? (edition === 'mobile' ? 'aimi' : 'molele')} mood={step.mood} size={124} />
            <div className="mk-guide-b mk-on">
              <Skin part="panel" />
              <b id={id}>{step.title}</b>
              {step.body && <p>{step.body}</p>}
              <div className="mk-acts">
                <small>{at + 1} / {steps.length}</small>
                {!last && <Button size="sm" tone="cream" onClick={() => onClose(false)}>跳过</Button>}
                {at > 0 && <Button size="sm" tone="secondary" onClick={() => setAt(at - 1)}>上一步</Button>}
                <Button size="sm" onClick={() => (last ? onClose(true) : setAt(at + 1))}>{last ? '完成' : '下一步'}</Button>
              </div>
            </div>
          </div>
        </>
      )}
    </dialog>
  )
}
