import { forwardRef, type AnchorHTMLAttributes, type ButtonHTMLAttributes, type CSSProperties, type HTMLAttributes, type ReactNode, type Ref } from 'react'
import { Art, cx, partList, renderIcon, Skin, useKit, type Edition, type IconLike, type Size, type Tone } from './core'
import { letters, type Lettering } from './parts'

const iconSize: Record<Size, number> = { sm: 20, md: 26, lg: 32 }

export interface ButtonProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'type'> {
  /** 色调 @default 'primary' */
  tone?: Tone
  /** 高度：34 / 44 / 54 像素 @default 'md' */
  size?: Size
  /** 文字前的图标 */
  icon?: IconLike
  /** 处理中：显示转圈，拦住重复点击 @default false */
  loading?: boolean
  /** 撑满一行 @default false */
  block?: boolean
  /** 给了地址就渲染成链接 */
  href?: string
  /** 链接打开方式 */
  target?: string
  /** 原生按钮类型 @default 'button' */
  type?: 'button' | 'submit' | 'reset'
}
/** 按钮。 */
export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { tone = 'primary', size = 'md', icon, loading = false, block = false, href, target, type = 'button', disabled, className, children, onClick, ...rest }, ref,
) {
  const { edition, has } = useKit()
  const shared = { className: cx('mk-btn mk-on mk-press', `k-${edition}`, block && 'mk-block', className), 'data-tone': tone, 'data-size': size }
  const inner = (
    <>
      <Skin part={disabled && has('btn-off') ? 'btn-off' : `btn-${tone}`} />
      <span className="mk-btn-t">
        {loading ? <Art part="loading" size={iconSize[size] - 2} className="mk-play" /> : renderIcon(icon, iconSize[size])}
        <span className="mk-btn-w">{children}</span>
      </span>
    </>
  )
  if (href !== undefined && !disabled) {
    return (
      <a ref={ref as unknown as Ref<HTMLAnchorElement>} href={href} target={target} rel={target === '_blank' ? 'noreferrer' : undefined}
        {...shared} {...(rest as AnchorHTMLAttributes<HTMLAnchorElement>)} onClick={onClick as never}>{inner}</a>
    )
  }
  return (
    <button ref={ref} type={type} disabled={disabled} aria-busy={loading || undefined} aria-disabled={loading || undefined}
      {...shared} {...rest} onClick={loading ? (e) => e.preventDefault() : onClick}>{inner}</button>
  )
})

export interface IconButtonProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> {
  /** 按钮的名字，读屏软件会念 */
  label: string
  /** 图标 */
  icon: IconLike
  /** 尺寸：34 / 44 / 54 像素 @default 'md' */
  size?: Size
}
/** 图标按钮。 */
export const IconButton = forwardRef<HTMLButtonElement, IconButtonProps>(function IconButton({ label, icon, size = 'md', className, type = 'button', ...rest }, ref) {
  return (
    <button ref={ref} type={type} aria-label={label} className={cx('mk-ibtn mk-on mk-press', className)} data-size={size} {...rest}>
      <Skin part="ibtn" />
      {renderIcon(icon, iconSize[size])}
    </button>
  )
})

export interface CloseButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  /** 名字 @default '关闭' */
  label?: string
  /** 像素尺寸 @default 34 */
  size?: number
  /** 用窗口右上角那种大号关闭键 @default false */
  big?: boolean
}
/** 关闭按钮。 */
export const CloseButton = forwardRef<HTMLButtonElement, CloseButtonProps>(function CloseButton({ label = '关闭', size = 34, big = false, className, style, type = 'button', ...rest }, ref) {
  const { cls } = useKit()
  return (
    <button ref={ref} type={type} aria-label={label} className={cx('mk-close mk-press', className)} style={{ '--s': `${size}px`, ...style } as CSSProperties} {...rest}>
      <span aria-hidden="true" className={cx('mk-art mk-fit', cls(big ? 'modal-close' : 'close'))} />
    </button>
  )
})

/** 某一版有哪些图字原件。 */
export const letterings = (edition: Edition) => partList(edition, 'text-').map((n) => n.slice(5)) as Lettering[]

export interface ArtButtonProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> {
  /** 哪几个字 */
  kind: Lettering
  /** 尺寸 @default 'md' */
  size?: Size
}
/** 原版图字按钮：字是原画的一部分。这一版没有这几个字时，自动换成同色普通按钮。 */
export const ArtButton = forwardRef<HTMLButtonElement, ArtButtonProps>(function ArtButton({ kind, size = 'md', className, type = 'button', ...rest }, ref) {
  const { cls } = useKit()
  const [text, tone] = letters[kind] as readonly [string, Tone]
  const c = cls(`text-${kind}`)
  if (!c) return <Button ref={ref} tone={tone} size={size} className={className} type={type} {...rest}>{text}</Button>
  return <button ref={ref} type={type} aria-label={text} className={cx('mk-artbtn mk-press', c, className)} data-size={size} {...rest} />
})

export interface TitleProps extends HTMLAttributes<HTMLHeadingElement> {
  /** 标题级别，决定标签 h1–h6 @default 2 */
  level?: 1 | 2 | 3 | 4 | 5 | 6
  /** 尺寸 @default 'md' */
  size?: Size
  /** 不要底板，只留字 @default false */
  plain?: boolean
}
/** 标题：带原版标题底板。 */
export function Title({ level = 2, size = 'md', plain = false, className, children, ...rest }: TitleProps) {
  const { edition } = useKit()
  const H = `h${level}` as 'h2'
  return (
    <H className={cx('mk-title', `k-${edition}`, plain ? 'mk-plain' : 'mk-on', className)} data-size={size} {...rest}>
      {!plain && <Skin part="title" />}
      <span>{children}</span>
    </H>
  )
}

export interface DividerProps extends HTMLAttributes<HTMLDivElement> {
  /** 中间的文字 */
  children?: ReactNode
}
/** 分割线。 */
export function Divider({ children, className, ...rest }: DividerProps) {
  const line = <span className="mk-on"><Skin part="divider" /></span>
  return (
    <div role="separator" className={cx('mk-divider', className)} {...rest}>
      {line}
      {children && <><b>{children}</b>{line}</>}
    </div>
  )
}

export interface SpaceProps extends HTMLAttributes<HTMLDivElement> {
  /** 竖着排 @default false */
  vertical?: boolean
  /** 间距像素 @default 12 */
  gap?: number
  /** 交叉轴对齐 @default 'center' */
  align?: 'start' | 'center' | 'end' | 'stretch' | 'baseline'
  /** 主轴分布 @default 'start' */
  justify?: 'start' | 'center' | 'end' | 'between'
  /** 放不下时换行 @default true */
  wrap?: boolean
}
/** 间距：把一组元素等距排开。 */
export function Space({ vertical = false, gap = 12, align = vertical ? 'stretch' : 'center', justify = 'start', wrap = true, className, style, ...rest }: SpaceProps) {
  const pos = (v: string) => (v === 'start' || v === 'end' ? `flex-${v}` : v === 'between' ? 'space-between' : v)
  return (
    <div className={cx('mk-space', className)} {...rest}
      style={{ flexDirection: vertical ? 'column' : 'row', gap, alignItems: pos(align), justifyContent: pos(justify), flexWrap: wrap && !vertical ? 'wrap' : 'nowrap', ...style }} />
  )
}
