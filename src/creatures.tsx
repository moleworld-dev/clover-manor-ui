import { useState, type CSSProperties, type HTMLAttributes } from 'react'
import { Actor, type Direction } from './core'
export type { Direction }
import { moving } from './actors-data'
import { angels } from './angels-data'
import { rows } from './creatures-data'

export type CreatureKind = '摩灵' | '骑宠' | '天使' | '驯兽'
/** 摩灵的属性。 */
export type CreatureElement = 'water' | 'fire' | 'wood' | 'light' | 'dark'
/** 一只摩灵、骑宠、天使或驯兽。 */
export interface CreatureInfo {
  /** 官方编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 种类 */
  kind: CreatureKind
  /** 属性，只有摩灵有 */
  element?: CreatureElement
  /** 星级，只有摩灵有 */
  stars?: number
  /** 阶段：骑宠分幼年成年，天使分一二三阶 */
  stage?: string
  /** 是不是骑宠的幼年模样 */
  young: boolean
  /** 进化成哪一只的编号 */
  next?: number
}
const elements = ['water', 'fire', 'wood', 'light', 'dark'] as const
let book: Map<string, CreatureInfo> | undefined
const open = () => (book ??= new Map(rows.map(([key, id, name, kind, element, star, stage, next]) => [key, { id, name, kind, element: elements[element - 1], stars: star || undefined, stage: stage || undefined, young: key.endsWith('y'), next: next || undefined }])))
const keyOf = (id: number, young?: boolean) => (young && open().has(`${id}y`) ? `${id}y` : String(id))

/** 按编号查一只。 */
export const creatureInfo = (id: number, young = false): CreatureInfo | undefined => open().get(keyOf(id, young))
/** 按名字或编号找；不给关键字就列出全部。 */
export function findCreatures(keyword = '', { kind, element }: { kind?: CreatureKind; element?: CreatureElement } = {}): CreatureInfo[] {
  const key = keyword.trim()
  return [...open().values()].filter((x) => (!kind || x.kind === kind) && (!element || x.element === element) && (!key || x.name.includes(key) || String(x.id) === key))
}
/** 一条进化链，从头到尾。 */
export function evolution(id: number): CreatureInfo[] {
  const all = [...open().values()]
  let first = creatureInfo(id)
  for (let up = first; up; up = all.find((x) => x.next === up?.id && x.id !== up?.id)) first = up
  const line: CreatureInfo[] = []
  for (let x = first; x && !line.includes(x); x = x.next ? creatureInfo(x.next) : undefined) line.push(x)
  const child = first?.kind === '骑宠' ? open().get(`${first.id}y`) : undefined
  return child ? [child, ...line] : line
}

/** 骑宠和天使会站、会走；摩灵和驯兽原版只有大图。 */
export type CreatureAction = 'stand' | 'run'
const lively = new Set(moving.creature.split(' '))
/** 这只有没有原版动作。 */
export const creatureMoves = (id: number, young = false) => lively.has(keyOf(id, young))

export interface CreatureProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findCreatures('飘摇水母') 查 */
  id: number
  /** 骑宠的幼年模样；没有就还是成年的 @default false */
  young?: boolean
  /** 最长边的像素数，原图 400 像素 @default 160 */
  size?: number
  /** 做什么动作：站着动，或走路；不给就是静止大图。只有骑宠和天使有 */
  action?: CreatureAction
  /** 朝哪个方向，给了动作才有用 @default 'down' */
  dir?: Direction
  /** 平时静止，鼠标移上来才动 @default false */
  hover?: boolean
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字 */
  label?: string
}
/** 摩灵、骑宠、天使、驯兽。要引入 clover-manor-ui/creatures.css。 */
export function Creature({ id, young = false, size = 160, action, dir = 'down', hover = false, label, className, style, onPointerEnter, onPointerLeave, ...rest }: CreatureProps) {
  const [over, setOver] = useState(false)
  const x = creatureInfo(id, young)
  if (!x) return null
  const name = label ?? x.name
  const key = keyOf(id, young)
  const now = lively.has(key) ? (action ?? (hover && over ? 'stand' : undefined)) : undefined
  return (
    <span {...(name ? { role: 'img', 'aria-label': name } : { 'aria-hidden': true })} className={`${now ? 'mk-actor' : 'mk-creature'} mk-cr-${key}${className ? ` ${className}` : ''}`} style={{ '--s': `${size}px`, ...style } as CSSProperties}
      onPointerEnter={(e) => { setOver(true); onPointerEnter?.(e) }} onPointerLeave={(e) => { setOver(false); onPointerLeave?.(e) }} {...rest}>
      {now && <Actor action={`${now}-${dir}`} />}
    </span>
  )
}

// ---------- 天使乐园 ----------

/** 一只乐园天使。 */
export interface AngelInfo {
  /** 官方编号，头像用 <Item id> */
  id: number
  /** 官方名字 */
  name: string
  /** 是种子（花苞、幼年两个样子），还是已经长大的 */
  seed: boolean
  /** 种子会长成哪几只，各有百分之几的机会；长大的是空的 */
  grows: readonly { id: number; chance: number }[]
  /** 有没有原版动作；没有的只画了一张 */
  moves: boolean
  /** 能不能朝八个方向走 */
  walks: boolean
}
let park: Map<number, AngelInfo> | undefined
const enter = () => (park ??= new Map(angels.map(([id, name, can, grows]) => [id, { id, name, seed: grows.length > 0, grows: grows.map(([to, chance]) => ({ id: to, chance })), moves: can % 2 === 1, walks: can > 1 }])))
/** 按编号查一只乐园天使。 */
export const angelInfo = (id: number): AngelInfo | undefined => enter().get(id)
/** 按名字或编号找乐园天使；seed 只要种子（true）或只要长大的（false）。 */
export function findAngels(keyword = '', { seed }: { seed?: boolean } = {}): AngelInfo[] {
  const key = keyword.trim()
  return [...enter().values()].filter((x) => (seed === undefined || x.seed === seed) && (!key || x.name.includes(key) || String(x.id) === key))
}

export interface AngelProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findAngels('小灰灰') 查 */
  id: number
  /** 种子还没开的花苞模样；长大的没有 @default false */
  bud?: boolean
  /** 打盹 @default false */
  asleep?: boolean
  /** 走路；只有 walks 的能走 @default false */
  walk?: boolean
  /** 朝哪个方向站或走，给了就换成满地走的样子；只有 walks 的有 @default 走路时 'down' */
  dir?: Direction
  /** 平时静止，鼠标移上来才动 @default false */
  hover?: boolean
  /** 最长边的像素数 @default 140 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字 */
  label?: string
}
/** 天使乐园的天使：花苞、幼年、长大、打盹，一半多能朝八个方向走。要引入 clover-manor-ui/creatures.css。 */
export function Angel({ id, bud = false, asleep = false, walk = false, dir, hover = false, size = 140, label, className, style, onPointerEnter, onPointerLeave, ...rest }: AngelProps) {
  const [over, setOver] = useState(false)
  const x = angelInfo(id)
  if (!x) return null
  const name = label ?? x.name
  const roam = x.walks && (walk || dir !== undefined)
  const shape = roam ? '-walk' : bud && x.seed ? '-bud' : ''
  const act = roam ? `${walk ? 'walk' : 'stand'}-${dir ?? 'down'}` : shape ? 'bud' : asleep ? 'sleep' : x.seed ? 'young' : 'stand'
  return (
    <span {...(name ? { role: 'img', 'aria-label': name } : { 'aria-hidden': true })} className={`mk-actor mk-an-${id}${shape}${className ? ` ${className}` : ''}`} style={{ '--s': `${size}px`, ...style } as CSSProperties}
      onPointerEnter={(e) => { setOver(true); onPointerEnter?.(e) }} onPointerLeave={(e) => { setOver(false); onPointerLeave?.(e) }} {...rest}>
      {x.moves && (!hover || over || roam) && <Actor key={shape} action={act} />}
    </span>
  )
}
