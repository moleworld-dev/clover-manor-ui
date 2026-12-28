import type { CSSProperties, HTMLAttributes } from 'react'
import { sheets } from './items-data'

/** 物品出自哪个游戏。 */
export type ItemEdition = 'page' | 'mobile' | 'hero'
/** 一件物品：编号、官方名字、分类、出自哪个游戏。 */
export interface ItemInfo {
  /** 页游是官方编号；手游在官方编号上加 8000000，小游戏里没有官方编号的从 20000001 起；勇士在官方编号上加 7000000 */
  id: number
  /** 官方名字 */
  name: string
  /** 分类 */
  group: string
  /** 出自哪个游戏 */
  edition: ItemEdition
}
interface Spot extends ItemInfo { sheet: string; at: number; rows: number }

const COLS = 8
let book: Map<number, Spot> | undefined
/** 图鉴有两万多件，用到时才展开。 */
const open = () => (book ??= new Map(sheets.flatMap(([edition, group, text], i) => {
  const sheet = `${edition[0]}${i - sheets.findIndex((s) => s[0] === edition)}` // 雪碧图按版本各自编号
  const cells = text.split('|')
  const rows = Math.ceil(cells.length / COLS)
  return cells.map((cell, at): [number, Spot] => {
    const cut = cell.indexOf(':')
    const id = Number(cell.slice(0, cut))
    return [id, { id, name: cell.slice(cut + 1), group, edition, sheet, at, rows }]
  })
})))

/** 全部分类，按图鉴里的顺序。 */
export const itemGroups = (edition: ItemEdition = 'page') => [...new Set(sheets.filter((s) => s[0] === edition).map((s) => s[1]))]
/** 按编号查一件。 */
export const itemInfo = (id: number): ItemInfo | undefined => open().get(id)
/** 按名字或编号找物品；不给关键字就列出全部。 */
export function findItems(keyword = '', { edition = 'page', group }: { edition?: ItemEdition; group?: string } = {}): ItemInfo[] {
  const key = keyword.trim().toLowerCase()
  return [...open().values()].filter((x) => x.edition === edition && (!group || x.group === group) && (!key || x.name.toLowerCase().includes(key) || String(x.id) === key))
}

export interface ItemProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方物品编号，用 findItems('南瓜') 查 */
  id: number
  /** 像素尺寸，原图 96 像素 @default 48 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 物品名 */
  label?: string
}
const share = (n: number, of: number) => (of > 1 ? `${(n / (of - 1)) * 100}%` : '0%')
/** 物品图。要引入 clover-manor-ui/items.css。 */
export function Item({ id, size = 48, label, className, style, ...rest }: ItemProps) {
  const x = open().get(id)
  if (!x) return null
  const name = label ?? x.name
  const place: CSSProperties = { width: size, height: size, backgroundPosition: `${share(x.at % COLS, COLS)} ${share(Math.floor(x.at / COLS), x.rows)}`, ...style }
  return <span {...rest} {...(name ? { role: 'img', 'aria-label': name } : { 'aria-hidden': true })} className={`mk-thing mk-thing-${x.sheet}${className ? ` ${className}` : ''}`} style={place} />
}
