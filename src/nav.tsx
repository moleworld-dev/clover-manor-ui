import { cloneElement, Fragment, useEffect, useId, useRef, useState, type HTMLAttributes, type KeyboardEvent, type ReactElement, type ReactNode } from 'react'
import { Art, cx, Float, renderIcon, Skin, stepIndex, useKit, useValue, type IconLike, type Side, type Size } from './core'
import { Button } from './general'

// ---------- 页签 ----------

export interface TabItem {
  /** 唯一标识 */
  key: string
  /** 页签文字 */
  label: ReactNode
  /** 图标 */
  icon?: IconLike
  /** 角标：数字，或 true 表示红点 */
  badge?: number | true
  /** 禁用 */
  disabled?: boolean
  /** 对应的内容；给了就在下方渲染面板 */
  children?: ReactNode
}
export interface TabsProps extends Omit<HTMLAttributes<HTMLDivElement>, 'onChange' | 'defaultValue'> {
  /** 页签列表，纯文字可以直接写字符串 */
  items: readonly (string | TabItem)[]
  /** 当前页签（受控） */
  value?: string
  /** 初始页签 @default 第一个 */
  defaultValue?: string
  /** 切换时触发 */
  onChange?: (key: string) => void
  /** 书签式贴着面板，或独立胶囊 @default 圆润版 'pill'，其余 'book' */
  variant?: 'book' | 'pill'
  /** 尺寸 @default 'md' */
  size?: Size
  /** 这组页签的名字，读屏软件会念 */
  label?: string
}
/** 页签。 */
export function Tabs({ items, value, defaultValue, onChange, variant, size = 'md', label, className, ...rest }: TabsProps) {
  const { edition } = useKit()
  const list = items.map((t) => (typeof t === 'string' ? { key: t, label: t } as TabItem : t))
  const [cur, set] = useValue(value, defaultValue ?? list.find((t) => !t.disabled)?.key ?? '', onChange)
  const id = useId()
  const bar = useRef<HTMLDivElement>(null)
  const kind = variant ?? (edition === 'round' ? 'pill' : 'book')
  const at = list.findIndex((t) => t.key === cur)
  const panels = list.some((t) => t.children !== undefined)
  const onKey = (e: KeyboardEvent) => {
    const j = stepIndex(e, at, list.length, 'x', (i) => Boolean(list[i].disabled))
    if (j === undefined) return
    e.preventDefault()
    set(list[j].key)
    bar.current?.querySelectorAll<HTMLElement>('[role=tab]')[j]?.focus()
  }
  return (
    <div className={cx('mk-tabs', `k-${edition}`, className)} data-variant={kind} data-size={size} {...rest}>
      <div ref={bar} role="tablist" aria-label={label} className="mk-tabbar" onKeyDown={onKey}>
        {list.map((t, i) => {
          const on = t.key === cur
          return (
            <button key={t.key} type="button" role="tab" id={`${id}-t${i}`} aria-selected={on} aria-controls={panels ? `${id}-p` : undefined}
              tabIndex={on || (at < 0 && i === 0) ? 0 : -1} disabled={t.disabled} className="mk-tab mk-on" onClick={() => set(t.key)}>
              <Skin part={kind === 'pill' ? (on ? 'btn-primary' : 'btn-cream') : on ? 'tab-on' : 'tab-off'} />
              <span className="mk-tab-t">{renderIcon(t.icon, 24)}<span className="mk-btn-w">{t.label}</span></span>
              {t.badge !== undefined && t.badge !== 0 && <Dot count={t.badge === true ? undefined : t.badge} />}
            </button>
          )
        })}
      </div>
      {panels && (
        <div role="tabpanel" id={`${id}-p`} aria-labelledby={`${id}-t${at}`} tabIndex={0} className="mk-tabpanel mk-on">
          <Skin part="panel" />
          {list[at]?.children}
        </div>
      )}
    </div>
  )
}

/** 内部用的小圆点角标。 */
export function Dot({ count, max = 99 }: { count?: number; max?: number }) {
  return <span className="mk-dot mk-on" data-n={count === undefined ? undefined : ''}><Skin part={(count ?? 0) > 9 ? 'badge-pill' : 'badge-dot'} />{count !== undefined && <b>{count > max ? `${max}+` : count}</b>}</span>
}

// ---------- 翻页 ----------

export interface PaginationProps extends Omit<HTMLAttributes<HTMLElement>, 'onChange'> {
  /** 总页数 */
  pages: number
  /** 当前页，从 1 开始（受控） */
  page?: number
  /** 初始页 @default 1 */
  defaultPage?: number
  /** 翻页时触发 */
  onChange?: (page: number) => void
  /** 只显示「第几页 / 共几页」 @default false */
  simple?: boolean
  /** 当前页左右各显示几个页码 @default 1 */
  siblings?: number
}
/** 翻页。 */
export function Pagination({ pages, page, defaultPage = 1, onChange, simple = false, siblings = 1, className, ...rest }: PaginationProps) {
  const { edition, has } = useKit()
  const [cur, set] = useValue(page, defaultPage, onChange)
  const keys = !simple && has('page-prev') // 圆润版有原版的「上一页、下一页」键
  const shown: (number | string)[] = []
  for (let p = 1; p <= pages; p++) {
    if (p === 1 || p === pages || Math.abs(p - cur) <= siblings || pages <= siblings * 2 + 5) shown.push(p)
    else if (typeof shown[shown.length - 1] === 'number') shown.push(`gap${p}`)
  }
  const go = (d: -1 | 1) => (
    <button type="button" className="mk-arrow mk-press" data-flip={(d > 0 && !keys) || undefined} aria-label={d < 0 ? '上一页' : '下一页'}
      disabled={d < 0 ? cur <= 1 : cur >= pages} onClick={() => set(cur + d)}><Art part={keys ? (d < 0 ? 'page-prev' : 'page-next') : 'arrow'} size={keys ? 72 : 26} /></button>
  )
  return (
    <nav aria-label="翻页" className={cx('mk-pages', `k-${edition}`, className)} {...rest}>
      {go(-1)}
      {simple ? <output aria-live="polite">{cur} / {pages}</output> : shown.map((p) => (typeof p === 'string'
        ? <span key={p} aria-hidden="true">…</span>
        : (
          <button key={p} type="button" className="mk-page mk-on mk-press" aria-label={`第 ${p} 页`} aria-current={p === cur ? 'page' : undefined} onClick={() => set(p)}>
            <Skin part={has('page-on') ? (p === cur ? 'page-on' : 'page-off') : p === cur ? 'btn-primary' : 'btn-cream'} /><b>{p}</b>
          </button>
        )))}
      {go(1)}
    </nav>
  )
}

// ---------- 面包屑 ----------

export interface CrumbItem {
  /** 文字 */
  label: ReactNode
  /** 图标 */
  icon?: IconLike
  /** 跳转地址 */
  href?: string
  /** 点击时触发 */
  onClick?: () => void
}
export interface BreadcrumbProps extends HTMLAttributes<HTMLElement> {
  /** 从上级到当前页，最后一项是当前页 */
  items: readonly (string | CrumbItem)[]
}
/** 面包屑。 */
export function Breadcrumb({ items, className, ...rest }: BreadcrumbProps) {
  return (
    <nav aria-label="当前位置" className={cx('mk-crumbs', className)} {...rest}>
      <ol>
        {items.map((x, i) => {
          const c: CrumbItem = typeof x === 'string' ? { label: x } : x
          const last = i === items.length - 1
          const body = <>{renderIcon(c.icon, 20)}{c.label}</>
          return (
            <li key={i}>
              {last ? <b aria-current="page">{body}</b>
                : c.href !== undefined ? <a href={c.href} onClick={c.onClick}>{body}</a>
                  : c.onClick ? <button type="button" onClick={c.onClick}>{body}</button> : <span>{body}</span>}
              {!last && <Art part="arrow" size={12} className="mk-flip" />}
            </li>
          )
        })}
      </ol>
    </nav>
  )
}

// ---------- 步骤条 ----------

export interface StepItem {
  /** 步骤名 */
  title: ReactNode
  /** 补充信息 */
  desc?: ReactNode
}
export interface StepsProps extends Omit<HTMLAttributes<HTMLOListElement>, 'onChange'> {
  /** 步骤 */
  items: readonly (string | StepItem)[]
  /** 正在进行第几步，从 0 开始；等于步骤数表示全部完成 */
  current: number
  /** 竖着排 @default false */
  vertical?: boolean
  /** 点步骤时触发；给了才能点 */
  onChange?: (i: number) => void
}
/** 步骤条。 */
export function Steps({ items, current, vertical = false, onChange, className, ...rest }: StepsProps) {
  return (
    <ol className={cx('mk-steps', className)} data-vertical={vertical || undefined} {...rest}>
      {items.map((x, i) => {
        const s: StepItem = typeof x === 'string' ? { title: x } : x
        const state = i < current ? 'done' : i === current ? 'now' : 'todo'
        const body = (
          <>
            <span className="mk-step-n mk-on"><Skin part={`step-${state}`} /><b>{i + 1}</b></span>
            <span className="mk-step-t"><b>{s.title}</b>{s.desc && <small>{s.desc}</small>}</span>
            <span className="mk-sr">{state === 'done' ? '已完成' : state === 'now' ? '进行中' : '未开始'}</span>
          </>
        )
        return (
          <li key={i} data-state={state} aria-current={state === 'now' ? 'step' : undefined}>
            {onChange ? <button type="button" onClick={() => onChange(i)}>{body}</button> : <div>{body}</div>}
          </li>
        )
      })}
    </ol>
  )
}

// ---------- 菜单 ----------

export interface MenuItem {
  /** 唯一标识 */
  key: string
  /** 文字 */
  label: ReactNode
  /** 图标 */
  icon?: IconLike
  /** 右侧附加内容，比如快捷键或数量 */
  extra?: ReactNode
  /** 危险操作，标红 */
  danger?: boolean
  /** 禁用 */
  disabled?: boolean
  /** 跳转地址（侧边菜单用） */
  href?: string
}
export interface DropdownProps {
  /** 菜单项，写 'line' 是分隔线 */
  items: readonly (MenuItem | 'line')[]
  /** 选中某项时触发 */
  onSelect?: (key: string) => void
  /** 触发按钮；写文字就用默认按钮 */
  children: ReactElement<Record<string, unknown>> | string
  /** 弹出方向 @default 'bottom' */
  side?: Side
  /** 对齐方式 @default 'start' */
  align?: 'start' | 'center' | 'end'
}
/** 下拉菜单。 */
export function Dropdown({ items, onSelect, children, side = 'bottom', align = 'start' }: DropdownProps) {
  const [open, setOpen] = useState(false)
  const [at, setAt] = useState(-1)
  const id = useId()
  const box = useRef<HTMLSpanElement>(null)
  const menu = useRef<HTMLUListElement>(null)
  const acts = items.filter((x): x is MenuItem => x !== 'line')
  const show = (i: number) => { setAt(i); setOpen(true) }
  const hide = (refocus = true) => {
    setOpen(false)
    if (refocus) box.current?.querySelector<HTMLElement>('[aria-haspopup]')?.focus()
  }
  useEffect(() => { if (open && at >= 0) menu.current?.querySelectorAll<HTMLElement>('[role=menuitem]')[at]?.focus() }, [open, at])
  const first = acts.findIndex((x) => !x.disabled)
  const trigger = typeof children === 'string' ? <Button tone="cream">{children}<Art part="chevron" size={18} /></Button> : children
  return (
    <span ref={box} className="mk-anchor">
      {cloneElement(trigger as ReactElement<Record<string, unknown>>, {
        'aria-haspopup': 'menu', 'aria-expanded': open, 'aria-controls': open ? id : undefined,
        onClick: () => (open ? hide() : show(first)),
        onKeyDown: (e: KeyboardEvent) => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); show(e.key === 'ArrowDown' ? first : acts.length - 1) } },
      })}
      {open && (
        <Float anchor={box} side={side} align={align} onDismiss={(why) => hide(why === 'escape')} className="mk-pop mk-on">
          <Skin part="panel" />
          <ul ref={menu} id={id} role="menu" className="mk-menu" onKeyDown={(e) => {
            const j = stepIndex(e, at, acts.length, 'y', (i) => Boolean(acts[i].disabled))
            if (j !== undefined) { e.preventDefault(); setAt(j) } else if (e.key === 'Tab') hide(false)
          }}>
            {items.map((x, n) => {
              if (x === 'line') return <li key={`l${n}`} role="separator" className="mk-menu-line" />
              const i = acts.indexOf(x)
              return (
                <li key={x.key} role="none">
                  <button type="button" role="menuitem" tabIndex={-1} disabled={x.disabled} data-danger={x.danger || undefined} className="mk-item mk-on"
                    onPointerMove={() => { if (!x.disabled && at !== i) setAt(i) }} onClick={() => { hide(); onSelect?.(x.key) }}>
                    {renderIcon(x.icon, 22)}<span>{x.label}</span>{x.extra && <small>{x.extra}</small>}
                  </button>
                </li>
              )
            })}
          </ul>
        </Float>
      )}
    </span>
  )
}

export interface MenuGroup {
  /** 分组名 */
  title: ReactNode
  /** 组内菜单项 */
  items: readonly MenuItem[]
}
export interface MenuProps extends Omit<HTMLAttributes<HTMLElement>, 'onChange'> {
  /** 菜单项，可以分组 */
  items: readonly (MenuItem | MenuGroup)[]
  /** 当前项（受控） */
  value?: string
  /** 初始项 */
  defaultValue?: string
  /** 切换时触发 */
  onChange?: (key: string) => void
  /** 菜单的名字，读屏软件会念 @default '导航' */
  label?: string
}
/** 侧边菜单。 */
export function Menu({ items, value, defaultValue = '', onChange, label = '导航', className, ...rest }: MenuProps) {
  const [cur, set] = useValue(value, defaultValue, onChange)
  const row = (x: MenuItem) => {
    const on = x.key === cur
    const shared = { className: 'mk-item mk-on', 'aria-current': on ? ('page' as const) : undefined, 'data-danger': x.danger || undefined, onClick: () => set(x.key) }
    const body = <>{on && <Skin part="tag" />}{renderIcon(x.icon, 24)}<span>{x.label}</span>{x.extra && <small>{x.extra}</small>}</>
    return <li key={x.key}>{x.href !== undefined ? <a href={x.href} {...shared}>{body}</a> : <button type="button" disabled={x.disabled} {...shared}>{body}</button>}</li>
  }
  return (
    <nav aria-label={label} className={cx('mk-side', className)} {...rest}>
      <ul>
        {items.map((g, i) => ('items' in g
          ? <Fragment key={i}><li className="mk-side-g">{g.title}</li>{g.items.map(row)}</Fragment>
          : row(g)))}
      </ul>
    </nav>
  )
}
