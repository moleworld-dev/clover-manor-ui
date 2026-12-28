/** 页游里会走会动的小人：摩尔（可换装、可染色）、地图角色、拉姆。要引入 clover-manor-ui/actors.css。 */
import { useMemo, useRef, useState, type CSSProperties, type HTMLAttributes } from 'react'
import { clothes, folk, food } from './actors-data'
import { Actor, cx, source, stack, urlOf, useAct, useIso, type Direction } from './core'

export type { Direction }

interface Common extends Omit<HTMLAttributes<HTMLSpanElement>, 'children' | 'color'> {
  /** 朝哪个方向，站和走才有用 @default 'down' */
  dir?: Direction
  /** 按原版大小放大几倍；同一个画面里用同一个数，大小比例就和游戏里一样 @default 2 */
  scale?: number
  /** 直接规定最长边的像素数；给了就不看倍数 */
  size?: number
  /** 换一个值就把动作从头再做一遍 */
  run?: unknown
  /** 只做一遍的动作做完时触发 */
  onActionEnd?: () => void
  /** 给读屏软件的名字；传空串表示纯装饰 */
  label?: string
}
const zoom = (scale: number, size?: number): CSSProperties => Object.fromEntries([size ? ['--s', `${size}px`] : ['--k', `${scale}px`]])
const named = (label: string) => (label ? { role: 'img', 'aria-label': label } : { 'aria-hidden': true as const })

// ---------- 摩尔 ----------

/** 衣服穿在哪儿。 */
export const slots = { 45: '头', 65: '头饰', 35: '脸', 25: '脖子', 15: '衣服', 55: '手', 10: '翅膀', 5: '鞋' } as const
export type Slot = keyof typeof slots
export interface Cloth {
  /** 官方编号，配图用 <Item id> */
  id: number
  /** 官方名字 */
  name: string
  /** 穿在哪儿 */
  slot: Slot
  /** 属于哪一套；散件是空串 */
  suit: string
}
let closet: Map<number, Cloth> | undefined
const open = () => (closet ??= new Map(clothes.map(([id, name, slot, suit]) => [id, { id, name, slot: slot as Slot, suit }])))
/** 按编号查一件衣服。 */
export const clothInfo = (id: number) => open().get(id)
/** 按名字、套装或编号找衣服；不给关键字就列出全部。 */
export const findClothes = (keyword = '', slot?: Slot): Cloth[] => {
  const q = keyword.trim()
  return [...open().values()].filter((c) => (!slot || c.slot === slot) && (!q || c.name.includes(q) || c.suit.includes(q) || String(c.id) === q))
}
/** 全部套装：名字和里面的衣服。 */
export function suits(): { name: string; clothes: Cloth[] }[] {
  const all = new Map<string, Cloth[]>()
  for (const c of open().values()) if (c.suit) all.set(c.suit, [...(all.get(c.suit) ?? []), c])
  return [...all].map(([name, list]) => ({ name, clothes: list }))
}
/** 一整套的编号，直接交给 Mole 的 wear。 */
export const suit = (name: string) => (suits().find((s) => s.name === name)?.clothes ?? []).map((c) => c.id)

export type MoleAction = 'stand' | 'walk' | 'sit' | 'wave' | 'dance' | 'throw'
/** 动作的中文名。 */
export const moleActions: Record<MoleAction, string> = { stand: '站', walk: '走', sit: '坐', wave: '挥手', dance: '跳舞', throw: '投掷' }

export interface MoleProps extends Common {
  /** 身体的颜色，#rrggbb @default '#ff6600' */
  color?: string
  /** 穿什么：衣服编号，一个部位穿一件，后面的顶掉前面的 */
  wear?: readonly number[]
  /** 做什么；坐下后一直坐着，挥手、投掷做完回到站立 @default 'stand' */
  action?: MoleAction
}
/** 摩尔：身体、脸、影子加上衣服一层层叠起来，全部动作和游戏里一样。 */
export function Mole({ color = '#ff6600', wear = [], action = 'stand', dir = 'down', scale = 2, size, run, onActionEnd, label = '摩尔', className, style, ...rest }: MoleProps) {
  const el = useRef<HTMLSpanElement>(null)
  const [now, done] = useAct<MoleAction>(action, 'stand', ['sit'], run, onActionEnd)
  const act = now === 'sit' ? (/left|right/.test(dir) ? `sit-${dir.includes('right') ? 'rightdown' : 'leftdown'}` : 'sit-down') : now === 'stand' || now === 'walk' ? `${now}-${dir}` : (now as string)
  const key = wear.join()
  const on = useMemo(() => {
    const bySlot = new Map<number, number>()
    for (const id of key ? key.split(',').map(Number) : []) { const c = clothInfo(id); if (c) bySlot.set(c.slot, id) }
    const at = (...s: number[]) => s.flatMap((x) => (bySlot.has(x) ? [bySlot.get(x) as number] : []))
    // 从下往上的次序照原版：翅膀平时在身后，背对着的时候在最上面
    const back = /up/.test(act)
    return ['shadow', ...(back ? [] : at(10)), 'body', 'face', ...at(5, 15, 25, 35, 45, 55, 65), ...(back ? at(10) : [])]
  }, [key, act])
  const [art, setArt] = useState<Promise<string>>()
  useIso(() => {
    const urls = [...(el.current?.querySelectorAll('.mk-layer') ?? [])].map((i) => urlOf(i))
    setArt(Promise.all(urls.map((u) => (u ? source(u).catch(() => '') : ''))).then((all) => stack(all.filter(Boolean), act, all.filter(Boolean).findIndex((t) => t.includes('data-wave=') && t.includes('class="dye"')))))
  }, [on, act])
  return (
    <span ref={el} {...named(label)} className={cx('mk-actor mk-mole-body', className)} style={{ ...zoom(scale, size), ...style }} {...rest}>
      {on.map((x) => <i key={x} hidden className={`mk-layer mk-mole-${x}`} />)}
      {art && <Actor action={act} run={run} dye={color} art={art} onEnd={done} />}
    </span>
  )
}

// ---------- 地图角色 ----------

/** 点一下角色时的反应：八种情绪，好感度正五档、负三档。 */
export type NpcFeeling = 'idle' | 'touch' | 'happy' | 'angry' | 'sad' | 'idea' | 'lost' | 'bored' | 'like0' | 'like1' | 'like2' | 'like3' | 'like4' | 'hate1' | 'hate2' | 'hate3'
/** 反应的中文名。 */
export const feelingText: Record<NpcFeeling, string> = {
  idle: '待机', touch: '触发', happy: '高兴', angry: '生气', sad: '悲伤', idea: '灵感', lost: '失望', bored: '无聊',
  like0: '好感平常', like1: '好感一档', like2: '好感二档', like3: '好感三档', like4: '好感四档', hate1: '反感一档', hate2: '反感二档', hate3: '反感三档',
}
export interface MapNpcInfo {
  /** 代号；和立绘 Npc 的代号一致的，是同一个人 */
  code: string
  /** 名字 */
  name: string
  /** 角色、拉姆、动物、怪物、变身 */
  group: string
  /** 有哪些反应 */
  feelings: NpcFeeling[]
}
let people: Map<string, MapNpcInfo> | undefined
const crowd = () => (people ??= new Map(folk.map(([code, name, group, moods]) => [code, { code, name, group, feelings: (moods ? moods.split(' ') : []) as NpcFeeling[] }])))
/** 按代号查一个地图角色。 */
export const mapNpc = (code: string) => crowd().get(code)
/** 全部地图角色，可按分组或名字筛。 */
export const mapNpcs = (keyword = '', group?: string) => [...crowd().values()].filter((x) => (!group || x.group === group) && (!keyword.trim() || x.name.includes(keyword.trim()) || x.code === keyword.trim()))

export interface MapNpcProps extends Common {
  /** 代号，用 mapNpcs('菩提') 查 */
  name: string
  /** 做什么：站、走，或一种反应；没有这种反应时站着 @default 'stand' */
  action?: 'stand' | 'walk' | NpcFeeling
}
/** 地图上的小人：角色、拉姆、动物、怪物和变身，都能朝八个方向走。 */
export function MapNpc({ name, action = 'stand', dir = 'down', scale = 2, size, run, onActionEnd, label, className, style, ...rest }: MapNpcProps) {
  const x = mapNpc(name)
  if (!x) return null
  const act = action === 'walk' || action === 'stand' || !x.feelings.includes(action) ? `${action === 'walk' ? 'walk' : 'stand'}-${dir}` : action
  return (
    <span {...named(label ?? x.name)} className={cx('mk-actor', `mk-folk-${name}`, className)} style={{ ...zoom(scale, size), ...style }} {...rest}>
      <Actor action={act} run={run} onEnd={onActionEnd} />
    </span>
  )
}

// ---------- 拉姆 ----------

export type LamuLevel = 1 | 2 | 3 | 4 | 'super'
/** 等级的叫法。 */
export const lamuLevels: Record<LamuLevel, string> = { 1: '一级', 2: '二级', 3: '三级', 4: '四级', super: '超级拉姆' }
export type LamuAction = 'stand' | 'walk' | 'bathe' | 'tomato' | 'dance'
/** 动作的中文名。 */
export const lamuActions: Record<LamuAction, string> = { stand: '站', walk: '走', bathe: '洗澡', tomato: '吃西红柿', dance: '跳舞' }
/** 这一级能用的道具：吃的、洗的、玩的，每种都有一段动画。 */
export const lamuFood = (level: LamuLevel) => food.filter((f) => f[2].split(' ').includes(String(level))).map(([id, name]) => ({ id, name }))

export interface LamuProps extends Common {
  /** 等级，决定头上的叶子 @default 'super' */
  level?: LamuLevel
  /** 身体的颜色，#rrggbb @default '#ffffff' */
  color?: string
  /** 做什么；一级只会站和走 @default 'stand' */
  action?: LamuAction
  /** 给它用一样道具（官方编号），播完一遍触发 onActionEnd */
  item?: number
}
/** 拉姆：五个等级，能染色，能喂六十多种道具。 */
export function Lamu({ level = 'super', color = '#ffffff', action = 'stand', item, dir = 'down', scale = 2, size, run, onActionEnd, label = '拉姆', className, style, ...rest }: LamuProps) {
  const using = item !== undefined && lamuFood(level).some((f) => f.id === item)
  const plain = action === 'stand' || action === 'walk' || level === 1
  return (
    <span {...named(label)} className={cx('mk-actor', `mk-lamu-${level}${using ? `-${item}` : ''}`, className)} style={{ ...zoom(scale, size), ...style }} {...rest}>
      <Actor action={using ? 'use' : plain ? `${action === 'walk' ? 'walk' : 'stand'}-${dir}` : action} run={using ? `${item}-${String(run)}` : run} dye={color} onEnd={onActionEnd} />
    </span>
  )
}
