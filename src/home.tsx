/** 家里的东西：家具摆设、能摆东西的地方、小屋和餐厅外观、餐厅的菜、海底养的。要引入 clover-manor-ui/home.css。 */
import { useEffect, useRef, useState, type CSSProperties, type HTMLAttributes, type KeyboardEvent, type PointerEvent } from 'react'
import { Actor, clamp, cx, useEvent, useKit, useReducedMotion, useValue } from './core'
import { goods, houses, menu, shoal } from './home-data'
import { places } from './rooms-data'

const named = (label: string) => (label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true as const })
const vars = (v: Record<string, string | number>, style?: CSSProperties) => ({ ...v, ...style }) as CSSProperties
/** 用到才建的名册。 */
function shelf<T extends { id: number }>(make: () => T[]): () => Map<number, T> {
  let all: Map<number, T> | undefined
  return () => (all ??= new Map(make().map((x) => [x.id, x])))
}
const search = <T extends { id: number; name: string }>(all: Map<number, T>, keyword: string, ok: (x: T) => boolean = () => true) => {
  const key = keyword.trim()
  return [...all.values()].filter((x) => ok(x) && (!key || x.name.includes(key) || String(x.id) === key))
}

// ---------- 家具和摆设 ----------

/** 仓库里的分类，和原版仓库面板的页签一致；海底的摆设原版另有一处，单列一类。 */
export const furnitureGroups = { furniture: '家具', appliance: '电器', decor: '装饰', gift: '礼物', honor: '荣誉', other: '其他', sea: '海底' } as const
export type FurnitureGroup = keyof typeof furnitureGroups
/** 摆在哪儿：小屋地上、铺在地上、挂墙上、庄园里、铺在草地上、海底。 */
export const furniturePlaces = { floor: '地上', rug: '地毯', wall: '墙上', yard: '庄园', lawn: '草地', sea: '海底' } as const
export type FurniturePlace = keyof typeof furniturePlaces

/** 一件家具或摆设。 */
export interface FurnitureInfo {
  /** 官方编号，也是物品编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 仓库里归哪一类 */
  group: FurnitureGroup
  /** 该摆在哪儿 */
  place: FurniturePlace
  /** 有几个朝向 */
  turns: number
  /** 有几种样子：开关灯、开关门、换颜色 */
  looks: number
  /** 会不会动 */
  moves: boolean
  /** 某种样子里睡着摩尔或玩着拉姆，能用 color 换颜色 */
  guest?: 'mole' | 'lamu'
}
const store = shelf<FurnitureInfo>(() => goods.map(([id, name, group, place, turns, looks, moves, tint]) => ({ id, name, group, place, turns, looks, moves: Boolean(moves), guest: tint ? (['mole', 'lamu'] as const)[tint - 1] : undefined })))
/** 按编号查一件。 */
export const furnitureInfo = (id: number): FurnitureInfo | undefined => store().get(id)
/** 按名字或编号找；group、place 只要某一类。 */
export const findFurniture = (keyword = '', { group, place }: { group?: FurnitureGroup; place?: FurniturePlace } = {}): FurnitureInfo[] => search(store(), keyword, (x) => (!group || x.group === group) && (!place || x.place === place))

export interface FurnitureProps extends Omit<HTMLAttributes<HTMLElement>, 'id' | 'children' | 'color'> {
  /** 官方编号，用 findFurniture('沙发') 查 */
  id: number
  /** 朝哪边，从 1 数 @default 1 */
  turn?: number
  /** 哪种样子，从 1 数（受控） */
  look?: number
  /** 一开始是哪种样子 @default 1 */
  defaultLook?: number
  /** 点一下换样子时触发 */
  onLook?: (look: number) => void
  /** 点一下能不能换样子 @default true */
  interactive?: boolean
  /** 睡在床上的摩尔、玩玩具的拉姆是什么颜色，#rrggbb */
  color?: string
  /** 最长边的像素数；放进 Room 里不用给，照原版比例 @default 120 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字 */
  label?: string
}
/** 家具和摆设：一千七百件，能转向；开得了的点一下就开。 */
export function Furniture({ id, turn = 1, look, defaultLook = 1, onLook, interactive = true, color, size = 120, label, className, style, onClick, ...rest }: FurnitureProps) {
  const [now, set] = useValue(look, defaultLook, onLook)
  const x = furnitureInfo(id)
  if (!x) return null
  const at = clamp(Math.round(now), 1, x.looks)
  const name = label ?? x.name
  const box = { className: cx('mk-actor', `mk-home-${id}`, className), style: vars({ '--s': `${size}px` }, style) }
  const art = <Actor action={`d${clamp(Math.round(turn), 1, x.turns)}s${at}`} dye={color ?? (x.guest === 'mole' ? '#ff6600' : undefined)} />
  if (x.looks < 2 || !interactive || !name) return <span {...named(name)} {...rest} onClick={onClick} {...box}>{art}</span>
  return <button type="button" aria-label={`${name}（第 ${at} 种样子，共 ${x.looks} 种）`} {...rest} {...box} onClick={(e) => { set((at % x.looks) + 1); onClick?.(e) }}>{art}</button>
}

// ---------- 从外面看的小屋和餐厅 ----------

/** 一座小屋或餐厅的外观。 */
export interface HouseInfo {
  /** 官方编号；小屋的里面用同一个编号的 <Room> */
  id: number
  /** 官方名字 */
  name: string
  /** 有几个朝向 */
  turns: number
  /** 是不是餐厅：招牌上能写店名 */
  shop: boolean
}
const signs = new Map(houses.flatMap(([id, , , sign]) => (sign ? [[id, sign]] : [])))
const street = shelf<HouseInfo>(() => houses.map(([id, name, turns, sign]) => ({ id, name, turns, shop: Boolean(sign) })))
/** 按编号查一座。 */
export const houseInfo = (id: number): HouseInfo | undefined => street().get(id)
/** 按名字或编号找小屋和餐厅。 */
export const findHouses = (keyword = ''): HouseInfo[] => search(street(), keyword)

export interface HouseProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findHouses('城堡') 查 */
  id: number
  /** 朝哪边，从 1 数 @default 1 */
  turn?: number
  /** 餐厅招牌上的店名 */
  sign?: string
  /** 最长边的像素数 @default 180 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字 */
  label?: string
}
/** 小屋和餐厅从外面看的样子，摆在庄园里或街上。 */
export function House({ id, turn = 1, sign, size = 180, label, className, style, ...rest }: HouseProps) {
  const x = houseInfo(id)
  if (!x) return null
  const [l, t, w, h] = signs.get(id) ?? []
  return (
    <span {...named(label ?? (sign ? `${x.name}，${sign}` : x.name))} {...rest} className={cx('mk-actor', `mk-home-house-${id}`, className)} style={vars({ '--s': `${size}px` }, style)}>
      <Actor action={`d${clamp(Math.round(turn), 1, x.turns)}s1`} />
      {sign && w && <b className="mk-shopname" style={vars({ '--nx': l, '--ny': t, '--nw': w, '--nh': h, '--len': [...sign].length })}>{sign}</b>}
    </span>
  )
}

// ---------- 能摆东西的地方 ----------

/** 地方的种类。 */
export const roomKinds = { house: '小屋', yard: '庄园', restaurant: '餐厅', classroom: '教室', sea: '海底' } as const
export type RoomKind = keyof typeof roomKinds
type Point = readonly [x: number, y: number]
/** 一处能摆东西的地方。 */
export interface RoomInfo {
  /** 官方编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 哪一种 */
  kind: RoomKind
  /** 有几间 */
  rooms: number
  /** 是不是上下两层；两层的画面有两倍高 */
  tall: boolean
  /** 原版里东西该摆的位置，舞台坐标：地块 plot、灶台 stove、餐台 counter、餐桌 table */
  spots: Readonly<Partial<Record<'plot' | 'stove' | 'counter' | 'table', readonly Point[]>>>
}
const map = shelf<RoomInfo>(() => places.map(([id, name, kind, rooms, tall, spots]) => ({ id, name, kind, rooms, tall: Boolean(tall), spots })))
/** 按编号查一处。 */
export const roomInfo = (id: number): RoomInfo | undefined => map().get(id)
/** 按名字或编号找；kind 只要某一种。 */
export const findRooms = (keyword = '', { kind }: { kind?: RoomKind } = {}): RoomInfo[] => search(map(), keyword, (x) => !kind || x.kind === kind)

/** 摆好的一件家具。 */
export interface RoomItem {
  /** 区分同样的两件 */
  key: string
  /** 家具编号 */
  id: number
  /** 落脚点离左边多远，舞台宽 960 */
  x: number
  /** 落脚点离上边多远，舞台高 560，双层小屋 1120 */
  y: number
  /** 朝哪边 @default 1 */
  turn?: number
  /** 哪种样子 @default 1 */
  look?: number
}
/** 谁压着谁，和原版一样：地毯、墙上的、其余按落脚点从远到近。 */
const depth = (place: FurniturePlace | undefined, x: number, y: number) => (place === 'rug' || place === 'lawn' ? 2 : place === 'wall' ? 3 : 10 + Math.max(0, Math.round(y)) * 1000 + clamp(Math.round(x), 0, 999))

export interface SpotProps extends HTMLAttributes<HTMLDivElement> {
  /** 落脚点，舞台坐标 */
  at: Point
  /** 贴着地面，压在所有东西下面；种地用 @default false */
  ground?: boolean
}
/** 在 Room 里占一个位置：菜、作物、动物、角色照原版比例按落脚点摆，别的内容底边居中。 */
export function Spot({ at: [x, y], ground = false, className, style, ...rest }: SpotProps) {
  return <div {...rest} className={cx('mk-spot', className)} style={vars({ '--px': x, '--py': y, zIndex: ground ? 1 : depth(undefined, x, y) }, style)} />
}

export interface RoomProps extends Omit<HTMLAttributes<HTMLDivElement>, 'id' | 'color'> {
  /** 官方编号，用 findRooms('城堡') 查 */
  id: number
  /** 第几间，从 1 数 @default 1 */
  room?: number
  /** 摆了哪些家具（受控） */
  items?: readonly RoomItem[]
  /** 一开始摆了哪些家具 */
  defaultItems?: readonly RoomItem[]
  /** 挪动、转向、换样子、收走时触发 */
  onItemsChange?: (items: RoomItem[]) => void
  /** 布置模式：拖着挪，拖出画面就收走；拖的时候 ← → 转向、↑ ↓ 换样子、退格收走，和原版一样 @default false */
  editing?: boolean
  /** 睡在床上的摩尔、玩玩具的拉姆是什么颜色，#rrggbb */
  color?: string
  /** 画面里会动的地方要不要动 @default true */
  live?: boolean
  /** 给读屏软件的名字 @default 名字 */
  label?: string
}
/** 能摆东西的地方：小屋、庄园、餐厅、教室、海底。大小随容器，里面的东西跟着一起缩放。 */
export function Room({ id, room = 1, items, defaultItems = [], onItemsChange, editing = false, color, live = true, label, children, className, style, ...rest }: RoomProps) {
  const { motion } = useKit()
  const calm = useReducedMotion()
  const [list, set] = useValue<readonly RoomItem[]>(items, defaultItems, onItemsChange as (v: readonly RoomItem[]) => void)
  const box = useRef<HTMLDivElement>(null)
  const x = roomInfo(id)
  if (!x) return null
  const nth = clamp(Math.round(room), 1, x.rooms)
  const high = x.tall && nth === 1 ? 1120 : 560
  const swap = (key: string, next?: Partial<RoomItem>) => set(next ? list.map((v) => (v.key === key ? { ...v, ...next } : v)) : list.filter((v) => v.key !== key))
  return (
    <div ref={box} role="group" aria-label={label ?? (x.rooms > 1 ? `${x.name}，第 ${nth} 间` : x.name)} {...rest} className={cx('mk-room', className)} data-editing={editing || undefined} style={vars({ '--rh': high }, style)}>
      <i aria-hidden="true" className={cx('mk-room-bg', `mk-room-${id}${x.rooms > 1 ? `-${nth}` : ''}`)} data-live={(live && motion && !calm) || undefined} />
      {list.map((v) => <Piece key={v.key} item={v} color={color} editing={editing} box={box} high={high} onChange={(next) => swap(v.key, next)} />)}
      {children}
    </div>
  )
}

interface PieceProps { item: RoomItem; color?: string; editing: boolean; box: { current: HTMLDivElement | null }; high: number; onChange: (next?: Partial<RoomItem>) => void }
/** 摆着的一件。平时点一下换样子；布置时拖着挪。 */
function Piece({ item, color, editing, box, high, onChange }: PieceProps) {
  const x = furnitureInfo(item.id)
  const [drag, setDrag] = useState<{ x: number; y: number; out: boolean } | null>(null)
  const from = useRef({ px: 0, py: 0, moved: false })
  const { turn = 1, look = 1 } = item
  const spin = (v: number, n: number, step: number) => ((v - 1 + step + n) % n) + 1
  /** 拖着的时候用原版的键：← → 转向，↑ ↓ 换样子，退格收走。 */
  const hold = useEvent((e: globalThis.KeyboardEvent) => {
    if (!x) return
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') onChange({ turn: spin(turn, x.turns, e.key === 'ArrowLeft' ? 1 : -1) })
    else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') onChange({ look: spin(look, x.looks, e.key === 'ArrowUp' ? 1 : -1) })
    else if (e.key === 'Backspace' || e.key === 'Delete') onChange()
    else return
    e.preventDefault()
    e.stopPropagation()
  })
  const held = drag !== null
  useEffect(() => {
    if (!held) return
    window.addEventListener('keydown', hold, true)
    return () => window.removeEventListener('keydown', hold, true)
  }, [held, hold])
  if (!x) return null
  const at = drag ?? item
  const spot = { className: 'mk-spot', 'data-drag': held || undefined, 'data-out': drag?.out || undefined, style: vars({ '--px': at.x, '--py': at.y, zIndex: held ? 2_000_000 : depth(x.place, item.x, item.y) }) }
  if (!editing) return <div {...spot}><Furniture id={item.id} turn={turn} look={look} color={color} onLook={(v) => onChange({ look: v })} /></div>
  const move = (e: PointerEvent) => {
    const r = box.current?.getBoundingClientRect()
    if (!drag || !r) return
    const k = 960 / r.width
    from.current.moved ||= Math.hypot(e.clientX - from.current.px, e.clientY - from.current.py) > 3
    setDrag({ x: Math.round(item.x + (e.clientX - from.current.px) * k), y: Math.round(item.y + (e.clientY - from.current.py) * k), out: e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom })
  }
  const drop = () => {
    if (!drag) return
    setDrag(null)
    if (drag.out) onChange()
    else if (from.current.moved) onChange({ x: drag.x, y: drag.y })
  }
  /** 只用键盘：方向键挪，R 转向，回车空格换样子，删除键收走。 */
  const press = (e: KeyboardEvent) => {
    const step = e.shiftKey ? 1 : 10
    const go = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key]
    if (go) onChange({ x: clamp(item.x + go[0], 0, 960), y: clamp(item.y + go[1], 0, high) })
    else if (e.key === 'r' || e.key === 'R') onChange({ turn: spin(turn, x.turns, e.shiftKey ? -1 : 1) })
    else if (e.key === 'Enter' || e.key === ' ') onChange({ look: spin(look, x.looks, 1) })
    else if (e.key === 'Delete' || e.key === 'Backspace') onChange()
    else return
    e.preventDefault()
  }
  return (
    <div {...spot}>
      <Furniture id={item.id} turn={turn} look={look} color={color} interactive={false} role="button" tabIndex={0} aria-roledescription="可以挪动的家具"
        label={`${x.name}，左 ${item.x}，上 ${item.y}`} aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp ArrowDown R Enter Delete" onKeyDown={press}
        onPointerDown={(e) => { if (e.button) return; e.currentTarget.setPointerCapture(e.pointerId); from.current = { px: e.clientX, py: e.clientY, moved: false }; setDrag({ x: item.x, y: item.y, out: false }) }}
        onPointerMove={move} onPointerUp={drop} onPointerCancel={() => setDrag(null)} />
    </div>
  )
}

// ---------- 餐厅的菜 ----------

/** 一道菜从空锅到吃完的七步。 */
export const dishStages = { pan: '空锅', raw: '下料', cook: '烧着', done: '出锅', burnt: '烧糊', plate: '装盘', eaten: '吃剩' } as const
export type DishStage = keyof typeof dishStages
/** 一道菜。 */
export interface DishInfo {
  /** 官方编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 要烧多少秒；官方表里没写的是 0 */
  cook: number
  /** 出锅后再过多少秒会糊 */
  burn: number
  /** 一锅几份 */
  servings: number
  /** 餐厅几级能做 */
  level: number
}
const cookbook = shelf<DishInfo>(() => menu.map(([id, name, cook, burn, servings, level]) => ({ id, name, cook, burn, servings, level })))
/** 按编号查一道菜。 */
export const dishInfo = (id: number): DishInfo | undefined => cookbook().get(id)
/** 按名字或编号找菜。 */
export const findDishes = (keyword = ''): DishInfo[] => search(cookbook(), keyword)
/** 烧了这么多秒，菜成什么样了。 */
export const dishAt = (id: number, seconds: number): DishStage => {
  const { cook = 0, burn = 0 } = dishInfo(id) ?? {}
  if (!cook) return 'done'
  return seconds < cook ? 'cook' : seconds < cook + burn ? 'done' : 'burnt'
}

export interface DishProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findDishes('南瓜') 查 */
  id: number
  /** 做到哪一步 @default 'plate' */
  stage?: DishStage
  /** 最长边的像素数，各步共用一个框；放进 Room 里不用给 @default 90 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字和哪一步 */
  label?: string
}
/** 菜：空锅、下料、烧着、出锅、烧糊、装盘、吃剩。 */
export function Dish({ id, stage = 'plate', size = 90, label, className, style, ...rest }: DishProps) {
  const x = dishInfo(id)
  if (!x) return null
  return <span {...named(label ?? `${x.name}（${dishStages[stage]}）`)} {...rest} className={cx('mk-actor', `mk-home-dish-${id}`, className)} style={vars({ '--s': `${size}px` }, style)}><Actor action={stage} /></span>
}

// ---------- 海底养的 ----------

/** 海底生物的年纪。 */
export const fishAges = { baby: '幼年', young: '少年', adult: '成年' } as const
export type FishAge = keyof typeof fishAges
/** 游、转身、吃东西、饿晕。 */
export const fishActs = { swim: '游', turn: '转身', eat: '吃', weak: '饿晕' } as const
export type FishAct = keyof typeof fishActs
/** 一种海底生物。 */
export interface FishInfo {
  /** 官方编号 */
  id: number
  /** 官方名字 */
  name: string
  /** 画了哪几个年纪；大个头的只有成年 */
  ages: readonly FishAge[]
  /** 游得多快：每帧几像素，原版每秒 24 帧 */
  speed: number
  /** 成长值到第一个数长成少年，到第二个数长成成年 */
  growth: readonly number[]
  /** 几颗星 */
  stars?: number
  /** 官方简介 */
  intro?: string
  /** 画了饿晕的样子没有 */
  faints: boolean
}
const tank = shelf<FishInfo>(() => shoal.map(([id, name, steps, faints, speed, growth, stars, intro]) => ({ id, name, ages: (Object.keys(fishAges) as FishAge[]).slice(-steps), speed, growth, stars: stars || undefined, intro: intro || undefined, faints: Boolean(faints) })))
/** 按编号查一种。 */
export const fishInfo = (id: number): FishInfo | undefined => tank().get(id)
/** 按名字或编号找海底生物。 */
export const findFish = (keyword = ''): FishInfo[] => search(tank(), keyword)

export interface FishProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'id' | 'children'> {
  /** 官方编号，用 findFish('菠萝') 查 */
  id: number
  /** 年纪；没画这个年纪的用成年 @default 'adult' */
  age?: FishAge
  /** 在做什么 @default 'swim' */
  act?: FishAct
  /** 脸朝哪边；转身是转到这一边 @default 'left' */
  facing?: 'left' | 'right'
  /** 换一个值就从头再做一遍 */
  run?: unknown
  /** 转身、吃完时触发 */
  onActEnd?: () => void
  /** 成年时最长边的像素数，小的时候照原版比例更小；放进 Room 里不用给 @default 90 */
  size?: number
  /** 给读屏软件的名字；传空串表示纯装饰 @default 名字 */
  label?: string
}
/** 海底生物：三个年纪，会游、转身、吃东西，饿久了翻白眼。给了 onClick 就是个按钮。 */
export function Fish({ id, age = 'adult', act = 'swim', facing = 'left', run, onActEnd, size = 90, label, className, style, onClick, ...rest }: FishProps) {
  const x = fishInfo(id)
  if (!x) return null
  const old = x.ages.includes(age) ? age : 'adult'
  const name = label ?? x.name
  const box = { className: cx('mk-actor', `mk-home-fish-${id}`, className), style: vars({ '--s': `${size}px` }, style) }
  const art = <Actor action={`${old}-${act === 'weak' && !x.faints ? 'swim' : act}-${facing}`} run={run} onEnd={onActEnd} />
  if (!onClick) return <span {...named(name)} {...rest} {...box}>{art}</span>
  return <button type="button" aria-label={name} {...rest} {...box} onClick={onClick}>{art}</button>
}

/** 鱼群里的一条。 */
export interface Swimmer {
  /** 区分同样的两条 */
  key: string
  /** 海底生物编号 */
  id: number
  /** 年纪 @default 'adult' */
  age?: FishAge
}
export interface ShoalProps {
  /** 养了哪些 */
  fish: readonly Swimmer[]
  /** 点到一条鱼时触发 */
  onPick?: (fish: Swimmer) => void
}
/** 放在海底的 Room 里，鱼自己游来游去：每五秒挑个新去处，碰到边就掉头，指着它就停下。走法和速度照原版。 */
export function Shoal({ fish, onPick }: ShoalProps) {
  return <>{fish.map((f) => <Swim key={f.key} fish={f} onPick={onPick} />)}</>
}
const SEA = { x: 50, y: 35, w: 860, h: 420 } // 原版让鱼游的范围
/** 名字换成 0 到 1 的数：第一眼的位置要在服务器和浏览器里算得一样。 */
const seed = (s: string, n: number) => Math.abs(Math.sin([...s].reduce((v, c) => (v * 31 + c.charCodeAt(0)) % 9973, 7) * 12.9898 + n * 78.233) * 43758.5453) % 1
function Swim({ fish, onPick }: { fish: Swimmer; onPick?: (fish: Swimmer) => void }) {
  const { motion } = useKit()
  const calm = useReducedMotion()
  const el = useRef<HTMLDivElement>(null)
  const stop = useRef(false)
  const [first] = useState(() => ({ x: SEA.x + 60 + seed(fish.key, 1) * (SEA.w - 120), y: SEA.y + 40 + seed(fish.key, 2) * (SEA.h - 80), right: seed(fish.key, 3) > .5 }))
  const [face, setFace] = useState<{ right: boolean; turning: boolean }>({ right: first.right, turning: false })
  const x = fishInfo(fish.id)
  const speed = x?.speed ?? 3
  const still = !motion || calm
  useEffect(() => {
    if (still) return
    const p = { x: first.x, y: first.y, vx: first.right ? .8 : -.8, vy: 0, right: first.right }
    let [frame, last, wait, raf] = [0, performance.now(), Math.random() * 120, 0]
    const tick = (now: number) => {
      raf = requestAnimationFrame(tick)
      const n = Math.min(4, (now - last) / 1000 * 24) // 切走再回来不要一下子窜出去
      last = now
      if (stop.current || !el.current) return
      frame += n
      if (frame >= wait) { // 该换个去处了：多半只是左右游，偶尔上下也动
        wait = frame + 120
        const tx = SEA.x + Math.random() * SEA.w - p.x
        const ty = Math.random() < 1 / 3 ? SEA.y + Math.random() * SEA.h - p.y : 0
        const far = Math.hypot(tx, ty) || 1
        const want = speed * Math.min(1, far / 100)
        let [fx, fy] = [tx / far * want - p.vx, ty / far * want - p.vy]
        const f = Math.hypot(fx, fy)
        if (f > 1) [fx, fy] = [fx / f, fy / f]
        p.vx += fx
        p.vy += fy
      }
      p.x += p.vx * n
      p.y += p.vy * n
      if (p.x < SEA.x + 30 || p.x > SEA.x + SEA.w - 30) { p.x = clamp(p.x, SEA.x + 30, SEA.x + SEA.w - 30); p.vx *= -1 }
      if (p.y < SEA.y + 30 || p.y > SEA.y + SEA.h - 30) { p.y = clamp(p.y, SEA.y + 30, SEA.y + SEA.h - 30); p.vy = 0 }
      el.current.style.setProperty('--px', p.x.toFixed(1))
      el.current.style.setProperty('--py', p.y.toFixed(1))
      if (p.vx && p.vx > 0 !== p.right) { p.right = p.vx > 0; setFace({ right: p.right, turning: true }) }
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [still, speed, first])
  if (!x) return null
  const hold = (on: boolean) => () => { stop.current = on }
  return (
    <div ref={el} className="mk-spot" style={vars({ '--px': first.x, '--py': first.y, zIndex: 1_500_000 })} onPointerEnter={hold(true)} onPointerLeave={hold(false)} onFocus={hold(true)} onBlur={hold(false)}>
      <Fish className="mk-swim" id={fish.id} age={fish.age} act={face.turning ? 'turn' : 'swim'} facing={face.right ? 'right' : 'left'} onActEnd={() => setFace((v) => ({ ...v, turning: false }))} onClick={onPick && (() => onPick(fish))} />
    </div>
  )
}
