/** 《摩尔时报》：历年的十四种版面，和三百多期头版。要引入 clover-manor-ui/news.css。 */
import { useId, useRef, type CSSProperties, type HTMLAttributes, type KeyboardEvent, type ReactNode } from 'react'
import { clamp, cx, renderIcon, stepIndex, useKit, useValue, type IconLike } from './core'
import { issues, layouts, type Layout } from './news-data'

const book: Record<string, Layout> = layouts
/** 版面：历年报纸的样子。 */
export type NewsLook = Exclude<keyof typeof layouts, `${string}-open`>
/** 一种版面能放什么。 */
export interface NewsLookInfo {
  /** 写在 look 里的名字 */
  look: NewsLook
  /** 中文名 */
  name: string
  /** 页签里放图标还是文字；没有就是这种版面不带页签，只能前后翻 */
  tabs?: 'icon' | 'text'
  /** 最多放得下几个页签 */
  count: number
  /** 报头上有没有写日期的地方 */
  date: boolean
  /** 报头上有没有放小图标的地方 */
  extra: boolean
}
/** 全部版面，从早到晚。 */
export const newsLooks: readonly NewsLookInfo[] = Object.entries(book).filter(([k]) => !k.endsWith('-open')).map(([look, v]) => ({ look: look as NewsLook, name: v.name, tabs: v.kind, count: v.tabs.length, date: Boolean(v.date), extra: Boolean(v.extra) }))

/** 一版。 */
export interface NewsPage {
  /** 版名，写在页签上 */
  title: string
  /** 页签上的图标；放图标的版面不给就写第几版 */
  icon?: IconLike
  /** 这一版的内容 */
  content: ReactNode
}

export interface NewspaperProps extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** 哪种版面 @default 'clip' */
  look?: NewsLook
  /** 从头版开始，一版一版的内容 */
  pages: readonly NewsPage[]
  /** 翻到第几版，从 0 数（受控） */
  at?: number
  /** 一开始翻到第几版 @default 0 */
  defaultAt?: number
  /** 翻版时触发 */
  onTurn?: (at: number) => void
  /** 印在报头上的日期、期号；有的版面没有这块地方 */
  date?: ReactNode
  /** 报头上的小图标；只有绿黑板和金夹羊皮纸有这块地方 */
  extra?: ReactNode
  /** 正文分几栏；摊开两页的版面不给就是左右各一栏 */
  columns?: number
  /** 头版的像素宽，翻开以后按原版比例变宽；放不下时跟着容器缩小 @default 720 */
  width?: number
  /** 点关闭时触发；不给就没有关闭键 */
  onClose?: () => void
  /** 给读屏软件的名字 @default '摩尔时报' */
  label?: string
}

/** 一行字有几个汉字宽。 */
const wide = (s: string) => [...s].reduce((n, c) => n + (c > '\u00ff' ? 1 : .58), 0)
const box = ([x, y, w, h]: readonly number[]) => ({ '--nx': x, '--ny': y, '--nw': w, '--nh': h }) as CSSProperties

/** 报纸：外框、页签、翻页和关闭都是当年的原件，内容自己放。旧报纸翻过头版，就换成对开的内页。 */
export function Newspaper({ look = 'clip', pages, at, defaultAt = 0, onTurn, date, extra, columns, width = 720, onClose, label = '摩尔时报', className, style, ...rest }: NewspaperProps) {
  const [now, set] = useValue(at, defaultAt, onTurn)
  const { has } = useKit()
  const id = useId()
  const tabs = useRef<HTMLDivElement>(null)
  const page = clamp(Math.round(now), 0, Math.max(0, pages.length - 1))
  const kind = page > 0 && `${look}-open` in book ? `${look}-open` : look
  const bind = book[kind]
  const [bw, bh] = bind.size
  const cols = columns ?? bind.cols ?? 1
  const key = (name: 'prev' | 'next' | 'close', text: string, go: () => void, off = false) => {
    const at = bind[name]
    return at && (
      <button type="button" className="mk-news-k mk-press" data-key={name} style={box(at)} aria-label={text} disabled={off} onClick={go}>
        <span aria-hidden="true" className={cx('mk-art', `mk-news-${kind}-${name}`)} />
      </button>
    )
  }
  const press = (e: KeyboardEvent) => {
    const to = stepIndex(e, page, Math.min(pages.length, bind.tabs.length))
    if (to === undefined) return
    e.preventDefault()
    set(to)
    tabs.current?.querySelectorAll<HTMLElement>('[role=tab]')[to]?.focus()
  }
  const shown = pages[page]
  const tabbed = bind.tabs.length > 0
  return (
    <div {...rest} role="group" aria-label={label} className={cx('mk-news', className)} data-look={look} style={{ width: width * bw / book[look].size[0], '--bw': bw, '--bh': bh, '--ink': bind.ink, ...style } as CSSProperties}>
      <div className="mk-news-in">
        {bind.back && <i aria-hidden="true" className={cx('mk-news-f', `mk-news-${kind}`)} />}
        {bind.hole && <i aria-hidden="true" className="mk-news-hole" style={{ ...box(bind.hole), background: bind.paper }} />}
        <div className="mk-news-body" tabIndex={0} {...(tabbed ? { role: 'tabpanel', id: `${id}p`, 'aria-labelledby': `${id}${page}` } : { role: 'region', 'aria-label': `${shown?.title ?? ''}，第 ${page + 1} 版，共 ${pages.length} 版` })} style={{ ...box(bind.body), rotate: bind.tilt ? `${bind.tilt}deg` : undefined }}>
          <div key={page} style={{ columns: cols > 1 ? cols : undefined }} data-fold={bind.cols ? '' : undefined}>{shown?.content}</div>
        </div>
        {tabbed && (
          <div ref={tabs} role="tablist" aria-label="版面" className="mk-news-tabs" onKeyDown={press}>
            {pages.slice(0, bind.tabs.length).map((p, i) => (
              <button key={i} type="button" role="tab" id={`${id}${i}`} aria-selected={i === page} aria-controls={`${id}p`} tabIndex={i === page || (page >= bind.tabs.length && !i) ? 0 : -1} className="mk-news-k mk-press" data-tab={bind.kind} aria-label={p.title}
                style={{ ...box(bind.tabs[i]), zIndex: bind.tabs.length - i + 1 }} onClick={() => set(i)}>
                {bind.drawn && <span aria-hidden="true" className={cx('mk-art', `mk-news-${kind}-t${i + 1}`)} />}
                <span aria-hidden="true" className="mk-news-lab" style={{ ...box(bind.tabs[i].slice(4)), '--len': [...p.title].length, rotate: bind.lean ? `${bind.lean}deg` : undefined } as CSSProperties}>
                  {bind.kind !== 'icon' ? p.title : p.icon && (typeof p.icon !== 'string' || has(`i-${p.icon}`)) ? renderIcon(p.icon, 100) : i + 1}
                </span>
              </button>
            ))}
          </div>
        )}
        {bind.drawn && bind.tabs.slice(pages.length).map((b, i) => <span key={i} aria-hidden="true" className="mk-news-k" style={{ ...box(b), zIndex: bind.tabs.length - pages.length - i + 1 }}><span className={cx('mk-art', `mk-news-${kind}-t${pages.length + i + 1}`)} /></span>)}
        {bind.front && <i aria-hidden="true" className={cx('mk-news-f', `mk-news-${kind}-front`)} data-front="" />}
        {bind.over && <i aria-hidden="true" className={cx('mk-news-f', `mk-news-${kind}-over`)} data-over="" />}
        {bind.date && date && <div className="mk-news-date" style={{ ...box(bind.date), '--len': typeof date === 'string' ? wide(date) : undefined, rotate: bind.tilt ? `${bind.tilt}deg` : undefined } as CSSProperties}>{date}</div>}
        {bind.extra && extra && <div className="mk-news-extra" style={box(bind.extra)}>{extra}</div>}
        {key('prev', '上一版', () => set(page - 1), page === 0)}
        {key('next', '下一版', () => set(page + 1), page >= pages.length - 1)}
        {onClose && key('close', '关闭', onClose)}
      </div>
    </div>
  )
}

// ---------- 各期头版 ----------

/** 一期报纸。 */
export interface NewsIssue {
  /** 第几期 */
  no: number
  /** 报头上印的日期，写成 2013-05-03；头一百九十三期没有印 */
  date?: string
  /** 宽除以高 */
  ratio: number
}
const list: readonly NewsIssue[] = issues.map(([no, w, h, date]) => ({ no, date: date || undefined, ratio: w / h }))
/** 收了哪些期：2008 年到 2015 年初。 */
export const newsIssues = (): readonly NewsIssue[] => list
/** 查某一期。 */
export const newsIssue = (no: number): NewsIssue | undefined => list.find((x) => x.no === no)

export interface NewsCoverProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'children'> {
  /** 第几期 */
  no: number
  /** 像素宽，放不下时跟着容器缩小 @default 360 */
  width?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 第几期头版 */
  label?: string
}
/** 某一期的头版原样。 */
export function NewsCover({ no, width = 360, label, className, style, ...rest }: NewsCoverProps) {
  const x = newsIssue(no)
  if (!x) return null
  const name = label ?? `《摩尔时报》第 ${no} 期头版${x.date ? `，${x.date}` : ''}`
  return <span {...(name ? { role: 'img', 'aria-label': name } : { 'aria-hidden': true })} {...rest} className={cx('mk-newscover', `mk-issue-${no}`, className)} style={{ width, ...style }} />
}
