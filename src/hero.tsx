/** 摩尔勇士的精灵图鉴。角色立绘和地图在主包里，用 Npc、Scene 就能取。 */
import { useState, type CSSProperties, type HTMLAttributes } from 'react'
import { Actor, cx, useAct } from './core'
import { pets } from './hero-data'

export type SpiritRow = (typeof pets)[number]
/** 四系属性：地、水、火、风，各 0–10 */
export type SpiritElement = readonly [earth: number, water: number, fire: number, wind: number]

export const elementNames = ['地', '水', '火', '风'] as const

const byId = new Map(pets.map((p) => [p[0], p]))
/** 全部精灵，共 176 只。 */
export const spirits = () => pets
/** 按编号取一只。 */
export const spirit = (id: string) => byId.get(id)
/** 按名字、种族或图鉴说明找精灵。 */
export const findSpirits = (text: string) => {
  const q = text.trim()
  return q ? pets.filter((p) => p[1].includes(q) || p[2] === q || p[4].includes(q)) : pets
}
/** 这只精灵最拿手的属性，四系都是 0 时返回空。 */
export const topElement = (row: SpiritRow) => {
  const top = Math.max(...row[3])
  return top ? elementNames[row[3].indexOf(top)] : ''
}

/** 战斗里的十一个动作。 */
export type SpiritAction = 'wait' | 'forward' | 'back' | 'down' | 'hurt' | 'appear' | 'recall' | 'weak' | 'dodge' | 'attack' | 'magic'
/** 动作的中文名，按常用程度排。 */
export const spiritActions: Record<SpiritAction, string> = {
  wait: '待机', attack: '攻击', magic: '魔法', hurt: '受伤', dodge: '闪避', weak: '虚弱', down: '倒下', appear: '登场', recall: '收回', forward: '前进', back: '后退',
}

export interface SpiritProps extends HTMLAttributes<HTMLSpanElement> {
  /** 精灵编号 */
  id: string
  /** 最长边的像素数 @default 96 */
  size?: number
  /** 做什么动作；不给就是静止的图鉴图。攻击、受伤这类只做一遍，做完回到待机 */
  action?: SpiritAction
  /** 换一个值就把动作从头再做一遍 */
  run?: unknown
  /** 平时静止，鼠标移上来才待机 @default false */
  hover?: boolean
  /** 只做一遍的动作做完时触发 */
  onActionEnd?: () => void
  /** 读屏软件念的名字；默认用精灵名 */
  label?: string
}
/** 一只精灵：静止时是图鉴图，给了动作就换成战斗里的样子。 */
export function Spirit({ id, size = 96, action, run, hover = false, onActionEnd, label, className, style, onPointerEnter, onPointerLeave, ...rest }: SpiritProps) {
  const [over, setOver] = useState(false)
  const [now, done] = useAct<SpiritAction>(action ?? (hover && over ? 'wait' : undefined), 'wait', ['down', 'recall'], run, onActionEnd)
  const name = label ?? byId.get(id)?.[1] ?? id
  return (
    <span role="img" aria-label={name || undefined} className={cx(now ? 'mk-actor' : 'mk-spirit', `mkh-p-${id}`, className)} style={{ '--s': `${size}px`, ...style } as CSSProperties}
      onPointerEnter={(e) => { setOver(true); onPointerEnter?.(e) }} onPointerLeave={(e) => { setOver(false); onPointerLeave?.(e) }} {...rest}>
      {now && <Actor action={now} run={run} onEnd={done} />}
    </span>
  )
}
