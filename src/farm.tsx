/** 庄园里种的和养的：作物、牧场动物、池塘里的鱼。要引入 clover-manor-ui/farm.css。 */
import { useState, type CSSProperties, type HTMLAttributes } from 'react'
import { Actor, cx, type Direction } from './core'
import { crops, herd } from './farm-data'

export type { Direction }

/** 作物的阶段。 */
export const cropStages = { seed: '种子', sprout: '发芽', leaf: '长叶', bloom: '开花', ripe: '成熟', wither: '枯萎', gone: '收过' } as const
export type CropStage = keyof typeof cropStages
const order = Object.keys(cropStages) as CropStage[]

/** 一种作物。 */
export interface CropInfo {
  /** 官方编号，也是种子的物品编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 画了哪几个阶段；有的没有「收过」那一张 */
  stages: readonly CropStage[]
  /** 官方表里的成长值：到了第几个数，就长成第几步之后的样子 */
  growth: readonly number[]
  /** 收获什么，物品编号，配图用 <Item id> */
  fruit?: number
}
let fields: Map<number, CropInfo> | undefined
const plots = () => (fields ??= new Map(crops.map(([id, name, steps, growth, fruit]) => [id, { id, name, stages: order.slice(0, steps), growth, fruit: fruit || undefined }])))
/** 按编号查一种作物。 */
export const cropInfo = (id: number): CropInfo | undefined => plots().get(id)
/** 按名字或编号找作物；不给关键字就列出全部。 */
export function findCrops(keyword = ''): CropInfo[] {
  const key = keyword.trim()
  return [...plots().values()].filter((x) => !key || x.name.includes(key) || String(x.id) === key)
}
/** 成长值到了这么多，长在哪个阶段。 */
export const cropAt = (id: number, value: number): CropStage => order[(cropInfo(id)?.growth ?? []).filter((v) => value >= v).length] ?? 'ripe'

const named = (label: string) => (label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true as const })

export interface CropProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findCrops('胡萝卜') 查 */
  id: number
  /** 长到哪个阶段 @default 'ripe' */
  stage?: CropStage
  /** 生虫；种子到开花这四个阶段才有 @default false */
  bug?: boolean
  /** 缺水；同上 @default false */
  dry?: boolean
  /** 最长边的像素数，各阶段共用一个框，长大时位置不跳 @default 100 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字和阶段 */
  label?: string
}
/** 作物：种子、发芽、长叶、开花、成熟、枯萎，生虫和缺水都是原版的画。 */
export function Crop({ id, stage = 'ripe', bug = false, dry = false, size = 100, label, className, style, ...rest }: CropProps) {
  const x = cropInfo(id)
  if (!x) return null
  const at = x.stages.includes(stage) ? stage : x.stages[x.stages.length - 1]
  const sick = order.indexOf(at) < 4
  const name = label ?? `${x.name}（${cropStages[at]}${sick && bug ? '，生虫' : ''}${sick && dry ? '，缺水' : ''}）`
  return (
    <span {...named(name)} {...rest} className={cx('mk-actor', `mk-farm-${id}`, className)} style={{ '--s': `${size}px`, ...style } as CSSProperties}>
      <Actor action={`${at}${sick && bug ? '-bug' : ''}${sick && dry ? '-dry' : ''}`} />
    </span>
  )
}

/** 动物的年纪。 */
export const ages = { baby: '幼年', young: '少年', adult: '成年' } as const
export type Age = keyof typeof ages

/** 一种动物。 */
export interface LivestockInfo {
  /** 官方编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 牧场里走的 land、池塘里跳的 fish、会孵的蛋 egg */
  kind: 'land' | 'fish' | 'egg'
  /** 画了哪几个年纪 */
  ages: readonly Age[]
  /** 官方表里的成长值：到第一个数长成少年，到第二个数长成成年，到第三个数长足 */
  growth: readonly number[]
  /** 吃什么，物品编号 */
  food?: number
  /** 收获什么，物品编号 */
  fruit?: number
  /** 官方的量词，比如「只肥肥的」 */
  unit?: string
}
let pens: Map<number, LivestockInfo> | undefined
const barn = () => (pens ??= new Map(herd.map(([id, name, kind, steps, growth, food, fruit, unit]) => [id, { id, name, kind, ages: (Object.keys(ages) as Age[]).slice(-steps), growth, food: food || undefined, fruit: fruit || undefined, unit: unit || undefined }])))
/** 按编号查一种动物。 */
export const livestockInfo = (id: number): LivestockInfo | undefined => barn().get(id)
/** 按名字或编号找动物；kind 只要某一类。 */
export function findLivestock(keyword = '', { kind }: { kind?: LivestockInfo['kind'] } = {}): LivestockInfo[] {
  const key = keyword.trim()
  return [...barn().values()].filter((x) => (!kind || x.kind === kind) && (!key || x.name.includes(key) || String(x.id) === key))
}
/** 成长值到了这么多，是哪个年纪。 */
export const ageAt = (id: number, value: number): Age => {
  const [young = 0, adult = 0] = livestockInfo(id)?.growth ?? []
  return value < young ? 'baby' : value < adult ? 'young' : 'adult'
}

export interface LivestockProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findLivestock('奶牛') 查 */
  id: number
  /** 年纪；没画这个年纪的用成年 @default 'adult' */
  age?: Age
  /** 走路，鱼是跳出水面，蛋是晃；不走就停着 @default false */
  walk?: boolean
  /** 朝哪个方向，牧场动物才有用 @default 'down' */
  dir?: Direction
  /** 平时停着，鼠标移上来才走 @default false */
  hover?: boolean
  /** 成年时最长边的像素数，小的时候照原版比例更小 @default 110 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字 */
  label?: string
}
/** 牧场和池塘里养的：一百多种动物，三个年纪，朝八个方向走。 */
export function Livestock({ id, age = 'adult', walk = false, dir = 'down', hover = false, size = 110, label, className, style, onPointerEnter, onPointerLeave, ...rest }: LivestockProps) {
  const [over, setOver] = useState(false)
  const x = livestockInfo(id)
  if (!x) return null
  const old = x.ages.includes(age) ? age : 'adult'
  return (
    <span {...named(label ?? x.name)} {...rest} className={cx('mk-actor', `mk-farm-${id}`, className)} style={{ '--s': `${size}px`, ...style } as CSSProperties}
      onPointerEnter={(e) => { setOver(true); onPointerEnter?.(e) }} onPointerLeave={(e) => { setOver(false); onPointerLeave?.(e) }}>
      <Actor action={`${old}-${walk || (hover && over) ? '' : 'still-'}${x.kind === 'land' ? dir : 'down'}`} />
    </span>
  )
}
